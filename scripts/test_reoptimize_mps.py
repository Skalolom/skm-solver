"""Public MPS reoptimization and independent original-model checks."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from mps_solution import TOL, parse_solution
from run_mps_benchmark import ROOT, build_binary


def floor_model(cost):
    return ("NAME EXTREME\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
            f" X FLOOR 1 COST {cost}\nRHS\n R FLOOR {{}}\nENDATA\n")


@dataclass(frozen=True)
class ExpectedOptimum:
    rhs: float
    x: float
    objective: float
    y: float | None = None


@dataclass(frozen=True)
class FixedProductCase:
    order: str
    scale: float
    target: str
    coefficients: dict[str, float]

    def model(self, fixed_rhs=0):
        columns = {name: f" {name} {self.target} {a}\n" for name, a in self.coefficients.items()}
        columns["X"] = " X FLOOR 1 COST 1\n"
        bounds = "".join(f" FX V {name} {self.scale}\n" for name in self.coefficients)
        row = " E CANCEL\n" if self.target == "CANCEL" else ""
        rhs = f" R CANCEL {fixed_rhs}\n" if row else ""
        return (f"NAME PRODUCTS\nROWS\n N COST\n G FLOOR\n{row}COLUMNS\n"
                + "".join(columns[name] for name in self.order)
                + "RHS\n R FLOOR {}\n" + rhs + "BOUNDS\n"
                + bounds + "ENDATA\n")


class ReoptimizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = build_binary(["cargo", "build", "--locked", "--message-format=json-render-diagnostics"])

    def run_pair(self, initial, changed, mode="eta", *options):
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ("initial.mps", "changed.mps")]
            for path, model in zip(paths, (initial, changed)):
                path.write_text(model)
            return subprocess.run([self.binary, "--reoptimize-mps", "--basis=" + mode, *options, *paths],
                                  cwd=ROOT, capture_output=True, text=True)

    @staticmethod
    def large_product_model(order, target, fixed_rhs=0):
        fixed_row = target == "CANCEL"
        row = " E CANCEL\n" if fixed_row else ""
        rhs = f" R CANCEL {fixed_rhs}\n" if fixed_row else ""
        columns = "".join(f" {name} {target} {'-' if name in 'CD' else ''}1e154\n"
                          for name in order)
        bounds = "".join(f" FX B {name} 1e154\n" for name in order)
        return (f"NAME LARGE\nROWS\n N COST\n G FLOOR\n{row}COLUMNS\n{columns}"
                f" X FLOOR 1 COST 1\nRHS\n R FLOOR {{}}\n{rhs}BOUNDS\n{bounds}ENDATA\n")

    def large_product_cases(self):
        for target in ("COST", "CANCEL"):
            for order in permutations("ABCD"):
                yield target, "".join(order), self.large_product_model(order, target)

    def check_cancellation_optimum(self, path, model, fixed_coefficients):
        from mps_solution import read_test_model, validate_solution
        from run_dual_cold_benchmark import measure

        path.write_text(model.format(1))
        original = read_test_model(path)
        for algorithm, run in measure(self.binary, path).items():
            with self.subTest(algorithm=algorithm):
                self.assertEqual(run["algorithm"], algorithm)
                self.assertEqual(run["basis_mode"], "eta")
                self.assertEqual(run["status"], "optimal")
                parsed = parse_solution(run["solution"])
                validate_solution(original, *parsed, 1)
                values = parsed[2]
                fixed_activity = sum(Fraction(a) * Fraction(values[name])
                                     for name, a in fixed_coefficients.items())
                self.assertEqual(fixed_activity, 0)
                self.assertAlmostEqual(values["X"], 1, delta=TOL)

    def test_large_product_cancellation(self):
        product = Fraction(1e154) ** 2
        self.assertLess(product, sys.float_info.max)
        self.assertGreater(2 * product, sys.float_info.max)
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "initial.mps"
        for target, order, model in self.large_product_cases():
            with self.subTest(target=target, order=order):
                coefficients = {"A": 1e154, "B": 1e154, "C": -1e154, "D": -1e154}
                self.check_cancellation_optimum(path, model, coefficients)

    def test_large_product_cancellation_with_basis_warm_start(self):
        for target, order, model in self.large_product_cases():
            with self.subTest(target=target, order=order):
                infeasible = None
                if target == "CANCEL":
                    # The fixed row remains zero regardless of the floor on X.
                    conflict = self.large_product_model(order, target, fixed_rhs=1)
                    infeasible = (model.format(1), conflict.format(1))
                self.check_rhs_changes(model, [(1, 2, 2, 1, {"X": 2})], infeasible,
                                       require_exchange=False)

    def check_fixed_product_rhs(self, case):
        model = case.model()
        infeasible = None
        if case.target == "CANCEL":
            infeasible = (model.format(1), case.model(fixed_rhs=1).format(1))
        expected = dict.fromkeys(case.coefficients, case.scale) | {"X": 2}
        self.check_rhs_changes(model, [(1, 2, 2, 1, expected)], infeasible, require_exchange=False)

    def test_three_overflowing_products(self):
        scale = 1e155
        coefficients = {"A": scale, "B": scale, "C": -2 * scale}
        products = [Fraction(a) * Fraction(scale) for a in coefficients.values()]
        self.assertGreater(min(map(abs, products)), sys.float_info.max)
        self.assertEqual(sum(products), 0)
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "triple.mps"
        for target in ("COST", "CANCEL"):
            for order in permutations("ABCX"):
                with self.subTest(target=target, order=order):
                    case = FixedProductCase("".join(order), scale, target, coefficients)
                    self.check_cancellation_optimum(path, case.model(), coefficients)
                    self.check_fixed_product_rhs(case)

    def check_pair_metrics(self, metrics, algorithm):
        self.assertEqual(metrics["initial_algorithm"], algorithm)
        for stage in ("initial", "warm"):
            self.assertGreaterEqual(metrics[stage]["solve_ns"], 0)
        self.assertGreater(metrics["end_to_end_ns"], 0)

    def check_extreme_pair(self, model, before, after, *, prices=None):
        from mps_cli import invoke
        from mps_solution import read_test_model, validate_solution
        from run_reoptimization_benchmark import validate_pair

        def verify(original, solution, expected, actual_prices):
            parsed = parse_solution(solution)
            self.assertAlmostEqual(parsed[2]["X"], expected.x, delta=TOL)
            if expected.y is not None:
                self.assertAlmostEqual(parsed[2]["Y"], expected.y, delta=TOL)
            validate_solution(original, *parsed, Fraction(expected.objective))
            if actual_prices is not None and prices is not None:
                for actual, target in zip(actual_prices, prices, strict=True):
                    self.assertAlmostEqual(actual, target, delta=TOL)

        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ("initial.mps", "changed.mps")]
            for path, expected in zip(paths, (before, after)):
                path.write_text(model.format(expected.rhs))
            originals = [read_test_model(path) for path in paths]
            for algorithm in ("primal", "dual"):
                for mode in ("full", "eta"):
                    with self.subTest(algorithm=algorithm, mode=mode):
                        options = ("--algorithm=" + algorithm, "--basis=" + mode)
                        for path, original, expected in zip(paths, originals, (before, after)):
                            status, metrics, cold = invoke(self.binary, "--benchmark-mps", *options, path)
                            self.assertEqual(status, "optimal")
                            self.assertEqual((metrics["algorithm"], metrics["basis_mode"]), (algorithm, mode))
                            verify(original, cold, expected, metrics["prices"] if algorithm == "dual" else None)
                            if algorithm == "dual":
                                validate_pair(original, cold, "", metrics["prices"])
                        status, stats, warm = invoke(self.binary, "--reoptimize-mps", *options, *paths)
                        self.assertEqual(status, "optimal")
                        self.check_pair_metrics(stats, algorithm)
                        verify(originals[1], warm, after, stats["prices"])
                        validate_pair(originals[1], warm, cold, stats["prices"])

    def test_extreme_normal_cancellation(self):
        from run_dual_cold_benchmark import measure

        m = 2.0 ** 1023
        columns = {"X": f" X BAL {m} COST 1\n", "Y": f" Y BAL {-m} Q 1\n"}
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "changed.mps"
        for order in ("XY", "YX"):
            with self.subTest(order=order):
                model = ("NAME NORMAL\nROWS\n N COST\n E BAL\n E Q\nCOLUMNS\n"
                         + "".join(columns[j] for j in order)
                         + "RHS\n R BAL {balance} Q {quantity}\nENDATA\n")
                self.check_extreme_pair(model.format(balance=0, quantity="{}"), ExpectedOptimum(1, 1, 1, y=1),
                                        ExpectedOptimum(2, 2, 2, y=2))
                # X = 2 + 1/M rounds to 2, violating BAL by one in original units.
                conflict = model.format(balance="{}", quantity=2)
                path.write_text(conflict.format(1))
                for algorithm, run in measure(self.binary, path).items():
                    self.check_unverifiable_rhs(conflict, 0, 1, algorithm, run)

    def test_extreme_transpose_cancellation(self):
        m = 2.0 ** 1023
        columns = {"X": f" X BAL {m} Q {-m}\n", "Y": " Y Q 1 COST 2\n"}
        for rows in permutations(("BAL", "Q")):
            for order in ("XY", "YX"):
                with self.subTest(rows=rows, order=order):
                    model = ("NAME TRANSPOSE\nROWS\n N COST\n"
                             + "".join(f" E {name}\n" for name in rows)
                             + "COLUMNS\n" + "".join(columns[j] for j in order)
                             + "RHS\n R BAL {0} Q {0}\nENDATA\n")
                    # The exact original BAL row detects even X = 0 at b = 1.
                    self.check_extreme_pair(model, ExpectedOptimum(1, 1 / m, 4, y=2),
                                            ExpectedOptimum(2, 2 / m, 8, y=4), prices=(2, 2))

    def test_extreme_basis_solves(self):
        big = 2.0 ** 1023
        self.check_extreme_pair(floor_model(1), ExpectedOptimum(1, 1, 1), ExpectedOptimum(big, big, big))
        self.check_extreme_pair(floor_model(big), ExpectedOptimum(0.5, 0.5, big / 2), ExpectedOptimum(1, 1, big))

    def test_extreme_basis_row_sum(self):
        big = 2.0 ** 1023
        model = ("NAME TRIANGLE\nROWS\n N COST\n E SUM\n E FIXY\nCOLUMNS\n"
                 f" X SUM {big} COST 1\n Y SUM {big} FIXY {big}\n Y COST 2\n"
                 f"RHS\n R SUM {big} FIXY {{}}\nENDATA\n")
        # X + Y = 1, so X + 2Y = 1 + Y.
        self.check_extreme_pair(model, ExpectedOptimum(big / 2, 0.5, 1.5), ExpectedOptimum(big / 4, 0.75, 1.25))

    def test_extreme_three_products(self):
        scale = 2.0 ** 1022
        for order in permutations("ABCX"):
            with self.subTest(order=order):
                case = FixedProductCase("".join(order), scale, "COST",
                                        {"A": scale, "B": scale, "C": -2 * scale})
                self.check_extreme_pair(case.model(), ExpectedOptimum(1, 1, 1), ExpectedOptimum(2, 2, 2))

    def test_initial_solve_failures_without_metrics(self):
        from mps_cli import invoke
        from run_reoptimization_benchmark import measure_pair

        cap = ("NAME CAP\nROWS\n N COST\n L CAP\nCOLUMNS\n X COST 1 CAP 1\n"
               "RHS\n R CAP {}\nENDATA\n")
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        initial, changed = directory / "initial.mps", directory / "changed.mps"
        for model, rhs, reason in ((cap, -1, "infeasible"),
                                   (floor_model(2.0 ** 1023), 2, "numerical failure: nonfinite objective")):
            initial.write_text(model.format(rhs))
            changed.write_text(model.format(1))
            for algorithm in ("primal", "dual"):
                with self.subTest(algorithm=algorithm, reason=reason):
                    option = "--algorithm=" + algorithm
                    cold, _, _ = invoke(self.binary, "--benchmark-mps", option, changed)
                    self.assertEqual(cold, "optimal")
                    status, metrics, output = invoke(self.binary, "--reoptimize-mps", option, initial, changed)
                    self.assertEqual(status, "initial solve: " + reason)
                    self.assertFalse(output)
                    self.assertEqual(set(metrics), {"end_to_end_ns"})
                    self.assertGreater(metrics["end_to_end_ns"], 0)

                    status, metrics, output = invoke(self.binary, "--reoptimize-mps", option, changed, initial)
                    self.assertEqual(status, reason)
                    self.assertFalse(output)
                    self.check_pair_metrics(metrics, algorithm)
                    self.assertEqual(metrics["prices"], [])
            with self.subTest(benchmark=reason), self.assertRaisesRegex(ValueError, "initial solve: " + reason):
                measure_pair(self.binary, initial, changed)

    def test_initial_solve_malformed_output(self):
        from mps_cli import invoke
        from unittest.mock import patch

        diagnostic = "b: initial solve: infeasible"
        for stderr, stdout, code in (
                ("{broken", "", 1), ("b: initial solve: garbage", "", 1),
                ("wrong: initial solve: infeasible", "", 1), (diagnostic, "solution", 1),
                (diagnostic, "", 2), ("{broken\n" + diagnostic, "", 1),
                ("{}\n" + diagnostic, "", 1), ("b: initial solve: numerical failure: ", "", 1)):
            with self.subTest(stderr=stderr, stdout=stdout, code=code):
                run = subprocess.CompletedProcess([self.binary, "--reoptimize-mps", "a", "b"], code, stdout, stderr)
                with patch("subprocess.run", return_value=run), self.assertRaises(ValueError):
                    invoke(*run.args)

    def test_warm_failure_requires_matching_diagnostic(self):
        from mps_cli import invoke
        from unittest.mock import patch

        model = floor_model(2.0 ** 1023)
        run = self.run_pair(model.format(1), model.format(2))
        metrics, _ = run.stderr.splitlines()
        for reason in ("garbage", "", "initial solve: infeasible", "numerical failure: "):
            with self.subTest(reason=reason):
                run.stderr = f"{metrics}\n{run.args[-1]}: {reason}\n"
                with patch("subprocess.run", return_value=run), self.assertRaises(ValueError):
                    invoke(*run.args)

    def fixed_pair_cases(self):
        for target, scale in (("FLOOR", 1e8), ("FLOOR", 1e154), ("COST", 1e155), ("CANCEL", 1e155)):
            for order in permutations("ABX"):
                yield FixedProductCase("".join(order), scale, target, {"A": scale, "B": -scale})

    def test_fixed_pair_cancellation(self):
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "pair.mps"
        for case in self.fixed_pair_cases():
            with self.subTest(case=case):
                if case.scale == 1e155:
                    self.assertGreater(Fraction(case.scale) ** 2, sys.float_info.max)
                self.check_cancellation_optimum(path, case.model(), case.coefficients)

    def test_fixed_pair_basis_warm_start(self):
        for case in self.fixed_pair_cases():
            with self.subTest(case=case):
                self.check_fixed_product_rhs(case)

    def check_unverifiable_rhs(self, model, before, after, algorithm, run):
        self.assertEqual(run["algorithm"], algorithm)
        self.assertEqual(run["basis_mode"], "eta")
        self.assertTrue(run["status"].startswith("numerical failure"), run["status"])
        self.assertFalse(run["solution"])
        warm = self.run_pair(model.format(before), model.format(after), "eta", "--algorithm=" + algorithm)
        self.assertNotEqual(warm.returncode, 0)
        self.assertFalse(warm.stdout)
        self.assertIn(": numerical failure", warm.stderr)
        self.assertNotIn("initial solve", warm.stderr)
        self.assertEqual(json.loads(warm.stderr.splitlines()[0])["initial_algorithm"], algorithm)

    def test_fixed_pair_cancellation_preserves_small_cost(self):
        from run_dual_cold_benchmark import measure

        # A = B = 2^26. The row reduces to 3X >= b, and A contributes
        # exactly one to the objective. At b = 1, rounding X to binary64
        # loses that entire unit. No such point can verify the minimum.
        model = ("NAME GAP\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
                 " A FLOOR 67108864 COST 1.4901161193847656e-08\n B FLOOR -67108864 COST -268435456\n"
                 " X FLOOR 3 COST 54043195528445952\nRHS\n R FLOOR {}\n"
                 "BOUNDS\n FX V A 67108864\n FX V B 67108864\nENDATA\n")
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "gap.mps"
        path.write_text(model.format(1))
        for algorithm, run in measure(self.binary, path).items():
            with self.subTest(algorithm=algorithm):
                # At b = 3/4 the optimum X = 1/4 and its cost are representable.
                self.check_unverifiable_rhs(model, 0.75, 1, algorithm, run)

    def test_nonzero_fixed_activity_preserves_small_cost(self):
        from mps_solution import read_test_model, validate_solution
        from run_dual_cold_benchmark import measure

        # A contributes one to both the row and the cost. The exact
        # objective is 1 + 2^54 (3X - 1), including at the printed point.
        def objective(x):
            return 1 + 2**54 * (3 * Fraction(x) - 1)

        self.assertEqual(objective(Fraction(1, 3)), 1)
        self.assertEqual(objective(1 / 3), 0)
        self.assertEqual(objective(1 / 4), -4503599627370495)
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "gap.mps"
        columns = {"A": " A FLOOR 1.4901161193847656e-08 COST 1.4901161193847656e-08\n",
                   "B": " B COST -18014398509481984\n", "X": " X FLOOR 3 COST 54043195528445952\n"}
        for order in permutations("ABX"):
            model = ("NAME FIXED\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
                     + "".join(columns[name] for name in order)
                     + "RHS\n R FLOOR {}\nBOUNDS\n FX V A 67108864\n FX V B 1\nENDATA\n")
            path.write_text(model.format(1.75))
            original = read_test_model(path)
            for algorithm, run in measure(self.binary, path).items():
                with self.subTest(order=order, algorithm=algorithm, rhs=1.75):
                    self.assertEqual(run["status"], "optimal")
                    parsed = parse_solution(run["solution"])
                    validate_solution(original, *parsed, objective(1 / 4))
                    self.assertAlmostEqual(parsed[2]["X"], 0.25, delta=TOL)
            path.write_text(model.format(2))
            for algorithm, run in measure(self.binary, path).items():
                with self.subTest(order=order, algorithm=algorithm, rhs=2):
                    self.check_unverifiable_rhs(model, 1.75, 2, algorithm, run)

    def test_lower_bound_preserves_small_cost_with_fixed_variable(self):
        from run_dual_cold_benchmark import measure

        # At B's lower bound, A and B each contribute 1. Increasing B
        # only raises its cost and the minimum X. D costs -(2^54 + 1).
        self.assertEqual(3602879701896397 * 5, 2**54 + 1)
        q = 2.0**-26
        model = ("NAME BOUND\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
                 f" A FLOOR {q} COST {q}\n B FLOOR {-q} COST {q}\n"
                 " D COST -3602879701896397\n X FLOOR 3 COST 54043195528445952\n"
                 "RHS\n R FLOOR {}\nBOUNDS\n FX V A 67108864\n LO V B 67108864\n FX V D 5\nENDATA\n")
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "bound.mps"
        path.write_text(model.format(1))
        for algorithm, run in measure(self.binary, path).items():
            with self.subTest(algorithm=algorithm):
                self.check_unverifiable_rhs(model, 0.75, 1, algorithm, run)

    def test_fixed_cost_gap_at_tolerance(self):
        from run_dual_cold_benchmark import measure

        # At b = 1, X rounds down to 1. Its objective error is exactly
        # scale * A. Both errors below round to the same binary64 value.
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "tolerance.mps"
        for scale, fixed in ((10, 1e-8), (1, 1e-7)):
            gap = scale * Fraction(fixed)
            self.assertEqual(float(gap), TOL)
            cost = scale * 2**30
            model = ("NAME LIMIT\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
                     f" A FLOOR {-2.0**-30} COST {-2.0**-51}\n X FLOOR 1 COST {cost}\n"
                     "RHS\n R FLOOR {}\nBOUNDS\n" + f" FX V A {fixed}\nENDATA\n")
            path.write_text(model.format(1))
            for algorithm, run in measure(self.binary, path).items():
                with self.subTest(scale=scale, algorithm=algorithm):
                    if gap > TOL:
                        self.check_unverifiable_rhs(model, 0, 1, algorithm, run)
                    else:
                        self.assertEqual(run["status"], "optimal")
                        self.assertEqual(parse_solution(run["solution"])[1], cost)

    def test_fixed_pair_unmatched_overflow(self):
        from run_dual_cold_benchmark import measure

        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "overflow.mps"
        # Removing the negative term or changing just its low bits must
        # leave the oversized positive product unmatched.
        for cost in (0, -1.0000000000000001e155, -2e155):
            self.assertNotEqual(cost, -1e155)
            case = FixedProductCase("ABX", 1e155, "COST", {"A": 1e155, "B": cost})
            path.write_text(case.model().format(1))
            for algorithm, run in measure(self.binary, path).items():
                with self.subTest(cost=cost, algorithm=algorithm):
                    self.assertTrue(run["status"].startswith("numerical failure"), run["status"])
                    self.assertFalse(run["solution"])

    def test_large_products_without_cancellation(self):
        from run_dual_cold_benchmark import measure

        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "overflow.mps"
        path.write_text(self.large_product_model("AB", "COST").format(1))
        for algorithm, run in measure(self.binary, path).items():
            with self.subTest(algorithm=algorithm):
                self.assertTrue(run["status"].startswith("numerical failure"), run["status"])
                self.assertFalse(run["solution"])

    def test_large_product_cancellation_at_objective_tolerance(self):
        from run_dual_cold_benchmark import measure

        # At X = 1 the closest binary64 objective is 1e16. Rounding
        # the absolute error alone would make it equal to the tolerance.
        error = Fraction(1e-8) * 10
        self.assertGreater(error, TOL)
        self.assertEqual(float(error), TOL)
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "gap.mps"
        for cost, fixed in [(1e-8, 10), (-1e-8, 10), (1e-7, 1), (-1e-7, 1)]:
            path.write_text(
                "NAME GAP\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
                " A COST 1e154\n B COST 1e154\n C COST -1e154\n D COST -1e154\n"
                f" E COST {cost}\n X FLOOR 1 COST 1e16\nRHS\n R FLOOR 1\nBOUNDS\n"
                f" FX V A 1e154\n FX V B 1e154\n FX V C 1e154\n FX V D 1e154\n FX V E {fixed}\nENDATA\n")
            for algorithm, run in measure(self.binary, path).items():
                with self.subTest(cost=cost, fixed=fixed, algorithm=algorithm):
                    if abs(Fraction(cost) * fixed) > TOL:
                        self.assertTrue(run["status"].startswith("numerical failure"), run["status"])
                        self.assertFalse(run["solution"])
                    else:
                        self.assertEqual(run["status"], "optimal")
                        self.assertEqual(parse_solution(run["solution"])[1], 1e16)

    def test_duplicate_rhs_in_either_model_prevents_basis_reuse(self):
        model = "NAME LP\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP -1 COST 1\nRHS\n R CAP {}\nENDATA\n"
        invalid = model.format("-1\n R CAP -2")
        for initial, changed in [(invalid, model.format(-2)), (model.format(-1), invalid)]:
            for algorithm in ("primal", "dual"):
                with self.subTest(algorithm=algorithm, invalid_initial=initial == invalid):
                    run = self.run_pair(initial, changed, "eta", "--algorithm=" + algorithm)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn("duplicate RHS for row CAP", run.stderr)
                    self.assertFalse(run.stdout)

    def test_repeated_row_entries_allow_basis_reuse_across_orders(self):
        from run_dual_cold_benchmark import measure

        model = ("NAME LP\nROWS\n N COST\n L CAP\nCOLUMNS\n X COST 1\n"
                 " X CAP {} CAP {}\n X CAP {}\nRHS\n R CAP {}\nENDATA\n")
        initial = model.format("1e16", "-1", "-1e16", -1)
        changed = model.format("-1", "-1e16", "1e16", -2)
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "changed.mps"
        path.write_text(changed)
        for algorithm, cold in measure(self.binary, path).items():
            with self.subTest(algorithm=algorithm):
                self.assertEqual(cold["status"], "optimal")
                run = self.run_pair(initial, changed, "eta", "--algorithm=" + algorithm)
                self.assertEqual(run.returncode, 0, run.stderr)
                stats = json.loads(run.stderr)
                self.assertEqual(stats["initial_algorithm"], algorithm)
                self.assertEqual(stats["warm"]["lu"], stats["warm"]["verification_lu"])
                for solution in (run.stdout, cold["solution"]):
                    _, objective, values = parse_solution(solution)
                    self.assertAlmostEqual(values["X"], 2, delta=TOL)
                    self.assertAlmostEqual(objective, 2, delta=TOL)

    def test_standmps_infeasible_cold_starts(self):
        from documented_application import import_mps
        from run_dual_cold_benchmark import measure
        from run_reoptimization_benchmark import minimum_row_activity, scenarios

        with tempfile.TemporaryDirectory() as directory:
            changed, = (path for name, _, path in scenarios(Path(directory))
                        if name == "STANDMPS-infeasible")
            original = import_mps(changed)
            # KIN1..T1 is fixed at 1. KIN3..T1 and KIN5..T1 cannot reduce the sum.
            row = original["model"]["rows"][original["row_names"].index("LY....T1")]
            self.assertEqual(float.fromhex(row["upper"]), 0.9)
            self.assertEqual(minimum_row_activity(row, original["model"]["bounds"]), 1)
            for algorithm, run in measure(self.binary, changed).items():
                with self.subTest(algorithm=algorithm):
                    self.assertEqual(run["algorithm"], algorithm)
                    self.assertEqual(run["basis_mode"], "eta")
                    self.assertEqual(run["status"], "infeasible")
                    self.assertFalse(run["solution"])

    def test_retained_optimum_updates_values_without_pivot_or_lu(self):
        model = "NAME LP\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1 COST -2\nRHS\n R CAP {}\nENDATA\n"
        run = self.run_pair(model.format(4), model.format(3))
        self.assertEqual(run.returncode, 0, run.stderr)
        _, objective, values = parse_solution(run.stdout)
        self.assertAlmostEqual(values["X"], 3, delta=1e-9)
        self.assertAlmostEqual(objective, -6, delta=1e-9)
        stats = json.loads(run.stderr)
        self.assertGreater(stats["initial"]["lu"], 0)
        self.assertEqual((stats["warm"]["pivots"], stats["warm"]["lu"]), (0, 0))
        self.assertAlmostEqual(stats["prices"][0], -2, delta=1e-9)

    def test_reuse_dual_cold_basis_after_rhs_change(self):
        # Increasing the first cap beyond the second changes which one binds.
        model = ("NAME LP\nROWS\n N COST\n L A\n L B\nCOLUMNS\n X A 1 B 1\n X COST -2\n"
                 "RHS\n R A {} B 4\nENDATA\n")
        for cap, objective, exchange in [(3, -6, False), (5, -8, True)]:
            run = self.run_pair(model.format(2), model.format(cap), "eta", "--algorithm=dual")
            self.assertEqual(run.returncode, 0, run.stderr)
            stats = json.loads(run.stderr)
            self.assertEqual(stats["initial_algorithm"], "dual")
            self.assertEqual(stats["warm"]["pivots"] > 0, exchange)
            self.assertAlmostEqual(parse_solution(run.stdout)[1], objective, delta=1e-7)

    def check_rhs_changes(self, model, changes, infeasible=None, *, require_exchange=True):
        from mps_cli import invoke
        from mps_solution import read_test_model
        from run_reoptimization_benchmark import validate_pair

        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "changed.mps"
        for algorithm in ("primal", "dual"):
            option = "--algorithm=" + algorithm
            for before, after, optimum, price, expected in changes:
                with self.subTest(algorithm=algorithm, rhs=after):
                    changed = model.format(after)
                    path.write_text(changed)
                    status, metrics, cold = invoke(self.binary, "--benchmark-mps", "--basis=eta", option, path)
                    self.assertEqual(status, "optimal")
                    self.assertEqual(metrics["algorithm"], algorithm)
                    run = self.run_pair(model.format(before), changed, "eta", option)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    stats = json.loads(run.stderr)
                    self.assertEqual(stats["initial_algorithm"], algorithm)
                    self.assertAlmostEqual(stats["prices"][0], price, delta=TOL)
                    warm = stats["warm"]
                    if require_exchange:
                        self.assertGreater(warm["eta"], 0)
                    self.assertEqual(warm["lu"], warm["verification_lu"])
                    original = read_test_model(path)
                    validate_pair(original, run.stdout, cold, stats["prices"])
                    if algorithm == "dual":
                        self.assertAlmostEqual(metrics["prices"][0], price, delta=TOL)
                        validate_pair(original, cold, run.stdout, metrics["prices"])
                    for solution in (run.stdout, cold):
                        _, objective, values = parse_solution(solution)
                        self.assertAlmostEqual(objective, optimum, delta=TOL)
                        for name, value in expected.items():
                            self.assertAlmostEqual(values[name], value, delta=TOL)

            if infeasible is None:
                continue
            initial, changed = infeasible
            path.write_text(changed)
            status, _, _ = invoke(self.binary, "--benchmark-mps", "--basis=eta", option, path)
            self.assertEqual(status, "infeasible")
            run = self.run_pair(initial, changed, "eta", option)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(run.stdout)
            self.assertTrue(run.stderr.strip().endswith(": infeasible"), run.stderr)

    def test_reuse_basis_when_rhs_crosses_zero(self):
        model = ("NAME CROSS\nROWS\n N COST\n L LOW\nCOLUMNS\n X LOW -1 COST 1\n"
                 "RHS\n R LOW {}\nENDATA\n")
        # -X >= 1 conflicts with X >= 0 after a feasible start at -X >= -1.
        cap = model.replace(" L LOW", " G LOW")
        self.check_rhs_changes(
            model, [(1, -3, 3, -1, {"X": 3}), (-3, 1, 0, 0, {"X": 0})],
            (cap.format(-1), cap.format(1)))

    def test_row_crosses_negative_variable_floor_with_retained_basis(self):
        model = ("NAME FLOOR\nROWS\n N COST\n G NEED\nCOLUMNS\n X NEED 1 COST 1\n"
                 "RHS\n R NEED {}\nBOUNDS\n LO B X -3\n UP B X 2\nENDATA\n")
        self.check_rhs_changes(
            model, [(1, -4, -3, 0, {"X": -3}), (-4, 1, 1, 1, {"X": 1})],
            (model.format(1), model.format(3)))

    def test_free_variable_changes_sign_with_retained_basis(self):
        model = ("NAME FREE\nROWS\n N COST\n G NEED\n L CAP\nCOLUMNS\n X NEED 1 CAP 1\n"
                 " X COST 1\nRHS\n R NEED {} CAP 3\nBOUNDS\n FR B X\nENDATA\n")
        self.check_rhs_changes(
            model, [(-2, 1, 1, 1, {"X": 1}), (1, -2, -2, 1, {"X": -2})],
            (model.format(1), model.format(4)))

    def test_coupled_fractional_price_survives_rhs_sign_change(self):
        model = ("NAME MIX\nROWS\n N COST\n E LINK\nCOLUMNS\n X COST 1 LINK 3\n Y COST 1 LINK 1\n"
                 "RHS\n R LINK {}\nBOUNDS\n FR B X\nENDATA\n")
        # X + Y = b/3 + 2Y/3. Only Y = 0 attains the lower bound.
        # A downward step at exactly 1e9 would exceed the gap tolerance.
        self.check_rhs_changes(model, [
            (1, -2, -2 / 3, 1 / 3, {"X": -2 / 3, "Y": 0}),
            (-2, 1, 1 / 3, 1 / 3, {"X": 1 / 3, "Y": 0}),
            (-2, 3_000_000_000, 1e9, 1 / 3, {"X": 1e9, "Y": 0}),
        ])

    def test_raise_demand_past_cheapest_capacity(self):
        model = ("NAME DEMAND\nROWS\n N COST\n G NEED\nCOLUMNS\n X NEED 1 COST 1\n"
                 " Y NEED 1 COST 2\nRHS\n R NEED {}\nBOUNDS\n UP B X 3\nENDATA\n")
        for mode in ("eta", "full"):
            run = self.run_pair(model.format(1), model.format(5), mode)
            self.assertEqual(run.returncode, 0, run.stderr)
            _, objective, values = parse_solution(run.stdout)
            self.assertAlmostEqual(values["X"], 3, delta=1e-9)
            self.assertAlmostEqual(values["Y"], 2, delta=1e-9)
            self.assertAlmostEqual(objective, 7, delta=1e-9)
            stats = json.loads(run.stderr)
            self.assertAlmostEqual(stats["prices"][0], 2, delta=1e-9)
            self.assertGreater(stats["warm"]["pivots"], 0)
            self.assertEqual(stats["warm"]["eta"] > 0, mode == "eta")

    def test_infeasible_changes_need_a_certificate(self):
        for rows, column, rhs in [
            (" G NEED\n L CAP", " NEED 1 CAP 1", " NEED {} CAP 2"),
            (" E FIX\n E COPY", " FIX 1 COPY 1", " FIX {} COPY 1"),
        ]:
            model = f"NAME LP\nROWS\n N COST\n{rows}\nCOLUMNS\n X{column}\nRHS\n R{rhs}\nENDATA\n"
            run = self.run_pair(model.format(1), model.format(3))
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(run.stdout)
            self.assertTrue(run.stderr.strip().endswith(": infeasible"), run.stderr)

    def test_degenerate_dual_tie_avoids_an_unusable_pivot(self):
        # X and Y have the same zero reduced cost. X has a tiny pivot
        # relative to its coefficient in CAP. Y can restore feasibility.
        model = ("NAME TIE\nROWS\n N COST\n L NEED\n L CAP\nCOLUMNS\n"
                 " Z NEED 1 COST -1\n X NEED -1e-14 CAP 1\n Y NEED -1\n"
                 "RHS\n R NEED {} CAP 1\nBOUNDS\n FX B Z 2\nENDATA\n")
        run = self.run_pair(model.format(3), model.format(1))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertAlmostEqual(parse_solution(run.stdout)[2]["Y"], 1, delta=1e-9)
        unsafe = model.replace(" Y NEED -1\n", "")
        run = self.run_pair(unsafe.format(3), unsafe.format(1))
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(run.stdout)
        self.assertIn("numerical failure", run.stderr)

    def test_limit_rebuilds_lu_during_dual_pivots(self):
        def demand(b):
            rows = "".join(f" G D{i}\n" for i in range(10))
            columns = "".join(f" X{i} D{i} 1 COST 1\n Y{i} D{i} 1 COST 2\n" for i in range(10))
            rhs = "".join(f" R D{i} {b}\n" for i in range(10))
            bounds = "".join(f" UP B X{i} 3\n" for i in range(10))
            return f"NAME MANY\nROWS\n N COST\n{rows}COLUMNS\n{columns}RHS\n{rhs}BOUNDS\n{bounds}ENDATA\n"

        run = self.run_pair(demand(1), demand(5))
        self.assertEqual(run.returncode, 0, run.stderr)
        stats = json.loads(run.stderr)["warm"]
        self.assertGreater(stats["limit_lu"], 0)
        self.assertGreater(stats["eta"], 0)
        self.assertAlmostEqual(parse_solution(run.stdout)[1], 70, delta=1e-9)

    def test_infeasibility_with_a_fractional_multiplier(self):
        # X = 1/3, so lowering its cap below 1/3 is infeasible.
        model = ("NAME THIRD\nROWS\n N COST\n E FIX\n L CAP\nCOLUMNS\n"
                 " X FIX 3 CAP 1\nRHS\n R FIX 1 CAP {}\nENDATA\n")
        run = self.run_pair(model.format(1), model.format("0.25"))
        self.assertNotEqual(run.returncode, 0)
        self.assertTrue(run.stderr.strip().endswith(": infeasible"), run.stderr)

    def test_requires_matching_matrix_bounds_costs_and_rows(self):
        model = ("NAME LP\nROWS\n N COST\n L A\nCOLUMNS\n X A 1 COST -1\n"
                 "RHS\n R A 1\nBOUNDS\n UP B X 3\nENDATA\n")
        for before, after in (("X A 1", "X A 2"), ("COST -1", "COST -2"),
                              ("L A", "G A"), ("X 3", "X 2")):
            run = self.run_pair(model, model.replace(before, after))
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(run.stdout)
            self.assertIn("only RHS", run.stderr)

    def test_reflection_and_fixed_only_row_survive_reoptimization(self):
        model = ("NAME LP\nROWS\n N COST\n E FIX\n E TOTAL\nCOLUMNS\n"
                 " X TOTAL 1 COST 2\n Z FIX 1 TOTAL 1\nRHS\n R FIX 2 TOTAL {}\n"
                 "BOUNDS\n UP B X -1\n FX B Z 2\nENDATA\n")
        run = self.run_pair(model.format(1), model.format(-1))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertAlmostEqual(parse_solution(run.stdout)[2]["X"], -3, delta=1e-9)
        self.assertEqual(len(json.loads(run.stderr)["prices"]), 2)
        run = self.run_pair(model.format(1), model.format(-1).replace("R FIX 2", "R FIX 3"))
        self.assertTrue(run.stderr.strip().endswith(": infeasible"), run.stderr)

    def test_tiny_negative_basic_value_cannot_hide_material_objective_error(self):
        model = ("NAME TINY\nROWS\n N COST\n E EQ\nCOLUMNS\n"
                 " X EQ 1 COST 1e12\n Y EQ -1 COST 1\nRHS\n R EQ {}\nENDATA\n")
        run = self.run_pair(model.format(1), model.format("-1e-10"))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertAlmostEqual(parse_solution(run.stdout)[1], 1e-10, delta=1e-12)

    def test_independent_check_rejects_bad_prices_and_accepts_alternate_optima(self):
        from documented_application import import_mps
        from run_reoptimization_benchmark import validate_pair

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "lp.mps"
            path.write_text("NAME LP\nROWS\n N COST\n L A\nCOLUMNS\n X A 1 COST -1\n"
                            " Y A 1 COST -1\nRHS\n R A 1\nENDATA\n")
            original = import_mps(path)
        header = "LP rows=1 variables=2 pivots=1\nobjective=-1\n"
        warm, cold = header + "X 1\nY 0\n", header + "X 0\nY 1\n"
        validate_pair(original, warm, cold, [-1.])
        for bad in ([0.], [1.], [-2.], []):
            with self.assertRaises(ValueError):
                validate_pair(original, warm, cold, bad)

    def test_free_variable_requires_zero_reduced_cost_at_zero_value(self):
        from mps_solution import read_test_model
        from run_reoptimization_benchmark import validate_pair

        # Every row price gives dual objective zero. Only price 2 makes
        # the reduced cost of the free variable vanish.
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "free.mps"
        path.write_text("NAME FREE\nROWS\n N COST\n E FIX\nCOLUMNS\n X FIX 1 COST 2\n"
                        "RHS\n R FIX 0\nBOUNDS\n FR B X\nENDATA\n")
        original = read_test_model(path)
        solution = "FREE rows=1 variables=1 pivots=1\nobjective=0\nX 0\n"
        validate_pair(original, solution, None, [2.])
        for price in (1., 3.):
            with self.assertRaisesRegex(ValueError, "nonzero reduced cost"):
                validate_pair(original, solution, None, [price])
        # A lower bound cannot limit improvement toward positive infinity.
        path.write_text(path.read_text().replace(" E FIX", " G FIX"))
        with self.assertRaisesRegex(ValueError, "unbounded dual residual"):
            validate_pair(read_test_model(path), solution, None, [2. + 1e-10])

    def test_free_variable_requires_both_duality_gaps(self):
        from mps_solution import read_test_model
        from run_reoptimization_benchmark import validate_pair

        # A zero price misses 0.1 of attainable improvement. X = 0 matches
        # only the uncorrected dual objective and X = -1e9 only the corrected one.
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "free.mps"
        path.write_text("NAME FREE\nROWS\n N COST\n L LIMIT\nCOLUMNS\n X LIMIT -1 COST 1e-10\n"
                        "RHS\n R LIMIT 1e9\nBOUNDS\n FR B X\nENDATA\n")
        original = read_test_model(path)
        for x, objective in [(0, 0), (-1e9, -0.1)]:
            solution = f"FREE rows=1 variables=1 pivots=1\nobjective={objective}\nX {x}\n"
            with self.assertRaisesRegex(ValueError, "objective mismatch"):
                validate_pair(original, solution, None, [0.])

    def test_small_gap_cannot_hide_wrong_reduced_cost_at_a_bound(self):
        from documented_application import import_mps
        from run_reoptimization_benchmark import validate_pair

        # The full objective range is only 1e-8, but the reduced cost
        # exceeds tolerance and determines which endpoint must be active.
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "narrow.mps"
        header = "LP rows=0 variables=1 pivots=0\n"
        for cost, optimum in [(-1e-4, 1e-4), (1e-4, 0.)]:
            path.write_text(f"NAME LP\nROWS\n N COST\nCOLUMNS\n X COST {cost}\n"
                            "RHS\nBOUNDS\n LO B X 0\n UP B X 0.0001\nENDATA\n")
            original = import_mps(path)
            valid = header + f"objective={cost*optimum}\nX {optimum}\n"
            validate_pair(original, valid, None, [])
            for x in (1e-4 - optimum, 5e-5):
                invalid = header + f"objective={cost*x}\nX {x}\n"
                for pair in [(invalid, valid), (valid, invalid)]:
                    with self.assertRaisesRegex(ValueError, "reduced cost"):
                        validate_pair(original, *pair, [])

    def test_tiny_pivot_cannot_hide_a_cheaper_long_step(self):
        # X = 1e14, Y = 0 attains -2. Pivoting on Y instead looks dual
        # feasible to 1e-14 but loses a whole unit of objective.
        model = ("NAME LONG\nROWS\n N COST\n L NEED\n L CAP\nCOLUMNS\n"
                 " Z NEED 1 COST -1\n X NEED -1e-14 CAP 1\n Y NEED -1 COST 1\n"
                 "RHS\n R NEED {} CAP 1e15\nBOUNDS\n FX B Z 2\nENDATA\n")
        run = self.run_pair(model.format(3), model.format(1))
        if run.returncode:
            self.assertFalse(run.stdout)
            self.assertIn("numerical failure", run.stderr)
        else:
            self.assertAlmostEqual(parse_solution(run.stdout)[1], -2, delta=1e-9)

    def test_tiny_reduced_cost_is_charged_at_changed_capacity(self):
        model = ("NAME CHANGE\nROWS\n N COST\n L A\nCOLUMNS\n X A 1 COST -1e-10\n"
                 "RHS\n R A {}\nENDATA\n")
        run = self.run_pair(model.format(0), model.format("1e10"))
        if run.returncode:
            self.assertFalse(run.stdout)
            self.assertIn("numerical failure", run.stderr)
        else:
            self.assertAlmostEqual(parse_solution(run.stdout)[1], -1, delta=1e-9)

    def test_zero_rounded_slack_needs_a_material_correction(self):
        model = ("NAME EXACT\nROWS\n N COST\n E EQ\n L CAP\nCOLUMNS\n X EQ 3 CAP 1\n"
                 " Y EQ 1 COST 1e12\nRHS\n R EQ 1 CAP {}\nENDATA\n")
        run = self.run_pair(model.format(1), model.format("0.3333333333333333"))
        if run.returncode:
            self.assertFalse(run.stdout)
            self.assertIn("numerical failure", run.stderr)
        else:
            self.assertAlmostEqual(parse_solution(run.stdout)[1], 1e12 * 2**-54, delta=1e-9)

    def test_validate_a_single_success_and_charge_unmatched_price(self):
        from documented_application import import_mps
        from run_reoptimization_benchmark import check, validate_pair

        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "lp.mps"
            p.write_text("NAME LP\nROWS\n N COST\n L A\nCOLUMNS\n X A 1 COST -1e-10\n"
                         "RHS\n R A 1e10\nENDATA\n")
            original = import_mps(p)
        header = "LP rows=1 variables=1 pivots=0\n"
        wrong = header + "objective=0\nX 0\n"
        with self.assertRaises(ValueError):
            validate_pair(original, wrong, wrong, [0.])
        for stage, key in (("warm", "solution"), ("cold", "reference")):
            stats = dict(pivots=0, lu=0, solve_ns=1)
            sample = dict(warm=stats, initial=stats, cold=stats, warm_status="numerical failure",
                          cold_status="numerical failure", prices=[-1e-10], solution="", reference="")
            sample[stage + "_status"] = "optimal"
            sample[key] = header + "objective=1e-10\nX -1\n"
            with self.assertRaises(ValueError):
                check(original, sample)

if __name__ == "__main__":
    unittest.main()
