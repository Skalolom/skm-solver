"""Run with python3 scripts/test_solve_mps.py. Set SKM_MPS_BASIS=full for the control."""
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import islice, permutations
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

from documented_application import import_mps
from mps_solution import TOL, parse_solution, read_test_model, validate_solution

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs/benchmarks"
AFIRO = ARCHIVE / "mathematical-benchmark-v1/afiro.mps"
AFIRO_OPTIMUM = -464.7531428571428


def run_mps(path):
    option = [f"--basis={os.environ['SKM_MPS_BASIS']}"] if "SKM_MPS_BASIS" in os.environ else []
    return subprocess.run(
        ["cargo", "run", "--quiet", "--locked", "--", "--solve-mps", *option, path],
        cwd=ROOT, capture_output=True, text=True,
    )


class FileSolveTests(unittest.TestCase):
    def check_failure(self, path, reason):
        run = run_mps(path)
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(run.stdout)
        self.assertRegex(run.stderr, rf"(?m)^{re.escape(str(path))}: {re.escape(reason)}\b")

    def read_solution(self, path):
        run = run_mps(path)
        self.assertEqual(run.returncode, 0, run.stderr)
        return parse_solution(run.stdout)

    def check_solution(self, path, optimum, *, objective_tol=TOL):
        original = read_test_model(path)
        header, reported, named = self.read_solution(path)
        validate_solution(original, header, reported, named, optimum, objective_tol=objective_tol)
        return named

    def model_path(self, name):
        return Path(self.enterContext(tempfile.TemporaryDirectory())) / name

    def test_name_annotation_preserves_model_name_and_solution(self):
        path = self.model_path("annotated.mps")
        # Minimize X - Y with X + Y = 5 and Y <= 3, giving (2, 3).
        body = (
            "\nROWS\n N COST\n E SUM\n L CAP\nCOLUMNS\n"
            " X SUM 1 COST 1\n Y SUM 1 COST -1\n Y CAP 1\n"
            "RHS\n CONST SUM 5 CAP 3\nENDATA\n"
        )
        for name, note in [
            ("STANDMPS", "STANDATA"), ("BLEND", "BASE"),
            ("A(1)B", "V2"), ("(A)B(C)", "V3"),
        ]:
            with self.subTest(name=name):
                path.write_text(f"NAME {name}" + body)
                plain_header, plain_cost, plain = self.read_solution(path)
                self.assertEqual(plain_header[0], name)
                self.assertAlmostEqual(plain_cost, -1, delta=TOL)
                self.assertEqual(set(plain), {"X", "Y"})
                self.assertAlmostEqual(plain["X"], 2, delta=TOL)
                self.assertAlmostEqual(plain["Y"], 3, delta=TOL)

                path.write_text(f"NAME {name} ({note})" + body)
                header, cost, values = self.read_solution(path)
                self.assertEqual(header[:2], [name, "rows=2"])
                self.assertAlmostEqual(cost, plain_cost, delta=TOL)
                self.assertEqual(set(values), set(plain))
                for variable, expected in plain.items():
                    self.assertAlmostEqual(values[variable], expected, delta=TOL)

    def test_invalid_name_headers_produce_no_solution(self):
        path = self.model_path("bad-name.mps")
        for header, reason in [
            ("NAME", "missing model name"),
            ("NAME (BASE)", "missing model name"),
            ("NAME BLEND(", "invalid model name"),
            ("NAME BLEND)", "invalid model name"),
            ("NAME BLEND (BASE", "invalid NAME annotation"),
            ("NAME BLEND BASE)", "invalid NAME annotation"),
            ("NAME BLEND (BASE))", "invalid NAME annotation"),
            ("NAME BLEND ()", "invalid NAME annotation"),
            ("NAME BLEND EXTRA", "invalid NAME annotation"),
            ("NAME BLEND (BASE) EXTRA", "invalid NAME annotation"),
            ("NAME BLEND (BASE) (OTHER)", "invalid NAME annotation"),
        ]:
            with self.subTest(header=header):
                path.write_text(
                    f"{header}\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                    " X FIX 1 COST 1\nRHS\n CONST FIX 2\nENDATA\n"
                )
                self.check_failure(path, reason)

    def test_fixed_variable_contributes_to_row_and_objective(self):
        path = self.model_path("fixed.mps")
        # X + Y = 5, so 3X + Y = 5 + 2X.
        for x, y, objective in [(2, 3, 9), (0, 5, 5), (-2, 7, 1)]:
            with self.subTest(x=x):
                path.write_text(
                    "NAME FIXED\nROWS\n N COST\n E SUM\nCOLUMNS\n"
                    " X SUM 1 COST 3\n Y SUM 1 COST 1\nRHS\n CONST SUM 5\n"
                    f"BOUNDS\n FX LIMIT X {x}\nENDATA\n"
                )
                values = self.check_solution(path, objective)
                self.assertAlmostEqual(values["X"], x, delta=TOL)
                self.assertAlmostEqual(values["Y"], y, delta=TOL)

    def test_all_fixed_variables_preserve_named_values(self):
        path = self.model_path("all-fixed.mps")
        # A negative value, a zero and a positive value in a different
        # order from COLUMNS. Both rows are satisfied at the fixed point.
        path.write_text(
            "NAME ALL_FIXED\nROWS\n N COST\n E SUM\n G FLOOR\nCOLUMNS\n"
            " X SUM 1 COST 3\n Y SUM 1 FLOOR 1\n Y COST 2\n Z SUM 1 COST -5\n"
            "RHS\n CONST SUM 3 FLOOR 4\nBOUNDS\n"
            " FX LIMIT Z 0\n FX LIMIT X -2\n FX LIMIT Y 5\nENDATA\n"
        )
        values = self.check_solution(path, 4)
        for name, expected in [("X", -2), ("Y", 5), ("Z", 0)]:
            self.assertAlmostEqual(values[name], expected, delta=TOL)

    def test_all_fixed_variables_with_cancelling_row_terms(self):
        # At (-3, 5), the row is 9 - 10 = -1. No basis solve is needed.
        path = self.model_path("fixed-cancellation.mps")
        model = (
            "NAME FIXED_CANCELLATION\nROWS\n N COST\n E SUM\nCOLUMNS\n"
            " X SUM -3 COST 3\n Y SUM -2 COST -1\nRHS\n CONST SUM {}\n"
            "BOUNDS\n FX B X -3\n FX B Y 5\nENDATA\n"
        )
        path.write_text(model.format(-1))
        self.check_solution(path, -14)
        path.write_text(model.format(-1 + 2**-40))
        self.check_failure(path, "infeasible")

    def test_all_fixed_variables_with_rounded_products(self):
        path = self.model_path("fixed-products.mps")
        # Neither product is exact in f64, but their sum is exactly zero.
        path.write_text(
            "NAME CANCEL\nROWS\n N COST\n E SUM\nCOLUMNS\n"
            " X SUM 0.1 COST 3\n Y SUM -0.1 COST 2\n"
            "RHS\n CONST SUM 0\nBOUNDS\n FX B X 0.1\n FX B Y 0.1\nENDATA\n"
        )
        self.check_solution(path, 0.5)
        # (1 + eps) * (1 + eps) * MIN_POSITIVE rounds to the RHS.
        # The positive residual is too small to represent, even with FMA.
        path.write_text(
            "NAME TINY\nROWS\n N COST\n E SUM\nCOLUMNS\n"
            " X SUM 1.0000000000000002 COST 1\nRHS\n CONST SUM 2.2250738585072024e-308\n"
            "BOUNDS\n FX B X 2.225073858507202e-308\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_fixed_variable_objective_must_be_representable_within_tolerance(self):
        path = self.model_path("fixed-objective.mps")
        # 10^16 + 1 rounds to 10^16, losing much more than the absolute tolerance.
        path.write_text(
            "NAME LARGE\nROWS\n N COST\nCOLUMNS\n X COST 1e16\n Y COST 1\n"
            "BOUNDS\n FX B X 1\n FX B Y 1\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")
        # A product with an unrepresentable residual cannot be verified either.
        path.write_text(
            "NAME TINY\nROWS\n N COST\nCOLUMNS\n X COST 1.0000000000000002\n"
            "BOUNDS\n FX B X 2.225073858507202e-308\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_tiny_objective_with_representable_product_residual(self):
        path = self.model_path("tiny-objective.mps")
        # The product rounds, but the FMA residual fits in a subnormal.
        path.write_text(
            "NAME TINY\nROWS\n N COST\n E SUM\nCOLUMNS\n X SUM 1 COST 1.5\n"
            "RHS\n CONST SUM 1.0000000000000002e-292\nENDATA\n"
        )
        values = self.check_solution(path, 1.5000000000000003e-292, objective_tol=1e-308)
        self.assertAlmostEqual(values["X"], 1.0000000000000002e-292, delta=1e-308)

    def test_fixed_variables_in_a_row_leave_other_variables_independent(self):
        path = self.model_path("fixed-row.mps")
        model = (
            "NAME FIXED_ROW\nROWS\n N COST\n E SUM\nCOLUMNS\n"
            " X SUM 3 COST 1\n Y SUM 5 COST 2\n Z COST {}\n"
            "RHS\n CONST SUM {}\nBOUNDS\n FX B X 2\n FX B Y 3\nENDATA\n"
        )
        # 3X + 5Y is always 21. Only Z can change the objective.
        path.write_text(model.format(-1, 21))
        self.check_failure(path, "unbounded")
        path.write_text(model.format(1, 21))
        self.check_solution(path, 8)
        path.write_text(model.format(-1, 20))
        self.check_failure(path, "infeasible")

    def test_fixed_variable_does_not_limit_an_independent_ray(self):
        path = self.model_path("fixed-ray.mps")
        model = (
            "NAME FIXED_RAY\nROWS\n N COST\n L CAP\nCOLUMNS\n"
            " X CAP 49 COST 3\n Y COST -1\nRHS\n CONST CAP 98\nBOUNDS\n"
        )
        # At X = 2, Y can increase indefinitely unless it has its own cap.
        path.write_text(model + " FX B X 2\nENDATA\n")
        self.check_failure(path, "unbounded")
        path.write_text(model + " FX B X 2\n UP B Y 4\nENDATA\n")
        values = self.check_solution(path, 2)
        self.assertAlmostEqual(values["X"], 2, delta=TOL)
        self.assertAlmostEqual(values["Y"], 4, delta=TOL)
        # The same direction cannot prove unboundedness when X violates CAP.
        path.write_text(model + " FX B X 3\nENDATA\n")
        self.check_failure(path, "infeasible")

    def test_variable_upper_bound_limits_an_improving_ray(self):
        path = self.model_path("capped.mps")
        model = (
            "NAME CAPPED\nROWS\n N COST\n G FLOOR\nCOLUMNS\n"
            " X FLOOR 1 COST -1\nRHS\n CONST FLOOR 2\n"
        )
        path.write_text(model + "BOUNDS\n UP LIMIT X 5\nENDATA\n")
        values = self.check_solution(path, -5)
        self.assertAlmostEqual(values["X"], 5, delta=TOL)
        path.write_text(model + "BOUNDS\n UP LIMIT X 1\nENDATA\n")
        self.check_failure(path, "infeasible")
        # Without the cap, X = 2 + t stays feasible and decreases -X.
        path.write_text(model + "ENDATA\n")
        self.check_failure(path, "unbounded")

    def test_variable_upper_bounds_apply_by_name_without_rows(self):
        path = self.model_path("only-bounds.mps")
        path.write_text(
            "NAME ONLY_BOUNDS\nROWS\n N COST\nCOLUMNS\n"
            " X COST -3\n Y COST -2\n Z COST 1\nRHS\nBOUNDS\n"
            " UP LIMIT Y 4\n UP LIMIT X -0e-500\nENDATA\n"
        )
        values = self.check_solution(path, -8)
        for name, expected in [("X", 0), ("Y", 4), ("Z", 0)]:
            self.assertAlmostEqual(values[name], expected, delta=TOL)

    def test_negative_variable_upper_bound_preserves_original_sign(self):
        path = self.model_path("negative-upper.mps")
        # X + Y = 1 and X <= -2 imply Y >= 3. Minimize Y - X.
        path.write_text(
            "NAME NEGATIVE_UPPER\nROWS\n N COST\n E SUM\nCOLUMNS\n"
            " X SUM 1 COST -1\n Y SUM 1 COST 1\nRHS\n CONST SUM 1\n"
            "BOUNDS\n UP LIMIT X -2\nENDATA\n"
        )
        values = self.check_solution(path, 5)
        self.assertAlmostEqual(values["X"], -2, delta=TOL)
        self.assertAlmostEqual(values["Y"], 3, delta=TOL)

    def test_negative_variable_upper_bound_has_no_implicit_lower_bound(self):
        path = self.model_path("negative-ray.mps")
        path.write_text(
            "NAME NEGATIVE_RAY\nROWS\n N COST\nCOLUMNS\n X COST 1\n"
            "BOUNDS\n UP LIMIT X -2\nENDATA\n"
        )
        self.check_failure(path, "unbounded")

    def test_mixed_variable_upper_bounds_at_a_single_feasible_point(self):
        # 4X + Y >= 5 requires both caps to be tight. The second row
        # is slack at the only feasible point (2, -3).
        path = self.model_path("mixed-bounds.mps")
        path.write_text(
            "NAME TIGHT\nROWS\n N COST\n G FLOOR\n L CAP\nCOLUMNS\n"
            " X FLOOR 4 COST -2\n X CAP 2\n Y FLOOR 1 COST 3\n Y CAP 4\n"
            "RHS\n CONST FLOOR 5 CAP 3\nBOUNDS\n UP B Y -3\n UP B X 2\nENDATA\n"
        )
        values = self.check_solution(path, -13)
        self.assertAlmostEqual(values["X"], 2, delta=TOL)
        self.assertAlmostEqual(values["Y"], -3, delta=TOL)

    def test_variable_upper_bound_conflict_hidden_by_underflow(self):
        # FIX forces X = 0, but the row product at the cap rounds to zero.
        path = self.model_path("underflow.mps")
        path.write_text(
            "NAME UNDERFLOW\nROWS\n N COST\n E FIX\nCOLUMNS\n"
            " X COST -1e200 FIX 1e-200\nRHS\n CONST FIX 0\n"
            "BOUNDS\n UP B X -1e-200\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_equal_lower_and_upper_bounds_fix_the_named_variable(self):
        path = self.model_path("fixed.mps")
        for value in (-2, 0, 2):
            with self.subTest(value=value):
                path.write_text(
                    "NAME FIXED\nROWS\n N COST\nCOLUMNS\n X COST 3\nRHS\nBOUNDS\n"
                    f" UP B X {value}\n LO B X {value}\nENDATA\n"
                )
                self.assertAlmostEqual(self.check_solution(path, 3 * value)["X"], value, delta=TOL)

    def test_free_variable_leaves_other_variables_nonnegative(self):
        # X + Y = -3 gives X + 2Y = -3 + Y. Only X is free.
        path = self.model_path("free.mps")
        path.write_text(
            "NAME MIX\nROWS\n N COST\n E SUM\nCOLUMNS\n X SUM 1 COST 1\n Y SUM 1 COST 2\n"
            "RHS\n C SUM -3\nBOUNDS\n FR B X\nENDATA\n"
        )
        values = self.check_solution(path, -3)
        self.assertAlmostEqual(values["X"], -3, delta=TOL)
        self.assertAlmostEqual(values["Y"], 0, delta=TOL)

    def test_invalid_variable_bound_records(self):
        path = self.model_path("invalid-bounds.mps")
        for records, reason in [
            (" LO B UNKNOWN 1", "unknown bound variable"),
            (" LO B X 0\n LO B X 1", "duplicate LO bound"),
            (" LO B X -1\n UP OTHER X 2", "multiple bound sets unsupported"),
            (" LO B X -inf", "nonfinite number"),
            (" LO B X NaN", "nonfinite number"),
            (" LO B X", "invalid LO record"),
            (" LO B X 1\n FX B X 1", "duplicate FX bound or conflicting bounds"),
            (" FX B X 1\n LO B X 1", "duplicate LO bound or conflicting bounds"),
            (" UP B UNKNOWN 1", "unknown bound variable"),
            (" UP B X 1\n UP B X 2", "duplicate UP bound"),
            (" UP B X 1\n UP OTHER Y 2", "multiple bound sets unsupported"),
            (" UP B X NaN", "nonfinite number"),
            (" UP B X 1e400", "nonfinite number"),
            (" UP B X -1e-500", "number underflow"),
            (" UP B X invalid", "invalid number"),
            (" UP B X", "invalid UP record"),
            (" UP B X 5 extra", "invalid UP record"),
            (" FX B X 1\n FX B X 1", "duplicate FX bound"),
            (" FX B X 1\n FX B X 2", "duplicate FX bound"),
            (" UP B X 2\n FX B X 1", "duplicate FX bound or conflicting bounds"),
            (" FX B X 1\n UP B X 2", "duplicate UP bound or conflicting bounds"),
            (" FX B X 1\n UP OTHER Y 2", "multiple bound sets unsupported"),
            (" FX B UNKNOWN 1", "unknown bound variable"),
            (" FX B X NaN", "nonfinite number"),
            (" FX B X", "invalid FX record"),
            (" FR B", "invalid FR record"),
            (" FR B X 0", "invalid FR record"),
            (" FR B UNKNOWN", "unknown bound variable"),
            (" FR B X\n FR B X", "duplicate FR bound"),
            (" FR B X\n FR OTHER Y", "multiple bound sets unsupported"),
            (" MI B X", "unsupported bound type"),
            *[(f" FR B X\n {kind} B X 0", "duplicate " + kind + " bound or conflicting bounds")
              for kind in ("LO", "UP", "FX")],
            *[(f" {kind} B X 0\n FR B X", "duplicate FR bound or conflicting bounds")
              for kind in ("LO", "UP", "FX")],
            ("", "empty BOUNDS section"),
        ]:
            with self.subTest(records=records):
                path.write_text(
                    "NAME INVALID\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                    " X CAP 1 COST -1\n Y CAP 1\nRHS\n CONST CAP 5\n"
                    f"BOUNDS\n{records}\nENDATA\n"
                )
                self.check_failure(path, reason)

    def test_lower_row_and_upper_row_bound_x(self):
        path = self.model_path("interval.mps")
        for cap in (5, 1):
            with self.subTest(cap=cap):
                path.write_text(
                    "NAME INTERVAL\nROWS\n N COST\n G FLOOR\n L CAP\nCOLUMNS\n"
                    f" X FLOOR 1 CAP 1\n X COST 1\nRHS\n CONST FLOOR 2 CAP {cap}\nENDATA\n"
                )
                if cap < 2:
                    self.check_failure(path, "infeasible")
                else:
                    values = self.check_solution(path, 2)
                    self.assertAlmostEqual(values["X"], 2, delta=TOL)

    def test_zero_rhs_lower_row_with_equality_and_upper_row(self):
        # X >= Y, X + Y = 6 and X <= 4 give 3 <= X <= 4.
        path = self.model_path("mixed.mps")
        for cost, x, y in [(1, 3, 3), (-1, 4, 2)]:
            with self.subTest(cost=cost):
                path.write_text(
                    "NAME MIXED\nROWS\n N COST\n G ORDER\n E TOTAL\n L CAP\nCOLUMNS\n"
                    f" X ORDER 1 TOTAL 1\n X CAP 1 COST {cost}\n Y ORDER -1 TOTAL 1\n"
                    "RHS\n CONST ORDER 0 TOTAL 6\n CONST CAP 4\nENDATA\n"
                )
                values = self.check_solution(path, cost * x)
                self.assertAlmostEqual(values["X"], x, delta=TOL)
                self.assertAlmostEqual(values["Y"], y, delta=TOL)

    def test_zero_rhs_lower_rows_allow_a_coupled_ray(self):
        # Both rows are tight along (X, Y) = (2t, t), with cost -t.
        path = self.model_path("coupled-ray.mps")
        path.write_text(
            "NAME COUPLED_RAY\nROWS\n N COST\n G A\n G B\nCOLUMNS\n"
            " X A 1 B -0.9999999994\n X COST 1\n"
            " Y A -2 B 1.9999999988\n Y COST -3\nRHS\n CONST A 0 B 0\nENDATA\n"
        )
        self.check_failure(path, "unbounded")

    def test_lower_row_ray_with_cancelling_objective_terms(self):
        # (1 + 1e16*t, t, 1e16*t, t) is feasible with objective 1 - t/2.
        path = self.model_path("cancelling-ray.mps")
        path.write_text(
            "NAME CANCELLING_RAY\nROWS\n N COST\n G FLOOR\n E FIX2\n E FIX3\nCOLUMNS\n"
            " X1 FLOOR 1 COST 1\n X2 FIX2 1 COST -1\n X3 FIX3 1 COST -1\n"
            " Y FLOOR -1e16 FIX2 -1\n Y FIX3 -1e16 COST 0.5\n"
            "RHS\n CONST FLOOR 1\nENDATA\n"
        )
        self.check_failure(path, "unbounded")

    def test_lower_and_upper_rows_allow_a_fractional_start(self):
        # X = 1/3 satisfies both rows exactly, and Y can increase freely.
        path = self.model_path("rounded-interval.mps")
        path.write_text(
            "NAME ROUNDED_INTERVAL\nROWS\n N COST\n G FLOOR\n L CAP\nCOLUMNS\n"
            " X FLOOR 3 CAP 3\n Y COST -1\nRHS\n CONST FLOOR 1 CAP 1\nENDATA\n"
        )
        self.check_failure(path, "unbounded")

    def single_equality(self, coefficient, rhs):
        path = self.model_path("signed-equality.mps")
        path.write_text(
            "NAME SIGNED_EQUALITY\nROWS\n N COST\n E FIX\nCOLUMNS\n"
            f" X FIX {coefficient} COST 1\nRHS\n CONST FIX {rhs}\nENDATA\n"
        )
        return path

    def test_equality_with_either_rhs_sign_fixes_the_same_value(self):
        for sign in (-1, 1):
            with self.subTest(sign=sign):
                values = self.check_solution(self.single_equality(sign, 2 * sign), 2)
                self.assertAlmostEqual(values["X"], 2, delta=TOL)

    def test_small_equality_contradicts_nonnegativity(self):
        # Both forms force X below zero by less than the feasibility tolerance.
        for coefficient, rhs in [(-1, 1e-10), (1, -1e-10)]:
            with self.subTest(rhs=rhs):
                self.check_failure(self.single_equality(coefficient, rhs), "infeasible")

    def test_signed_equality_with_tied_optima(self):
        # Both forms fix X + Y at one, so every feasible point costs three.
        path = self.model_path("signed-tie.mps")
        for coefficient in (5, -5):
            with self.subTest(coefficient=coefficient):
                path.write_text(
                    "NAME SIGNED_TIE\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                    f" X FIX {coefficient} COST 3\n Y FIX {coefficient} COST 3\n"
                    f"RHS\n CONST FIX {coefficient}\nENDATA\n"
                )
                self.check_solution(path, 3)

    def test_signed_equality_bounds_x_in_infeasibility_proof(self):
        # Either sign fixes X at one. OFFSET would then require Y = -1.
        path = self.model_path("signed-conflict.mps")
        for coefficient in (3, -3):
            with self.subTest(coefficient=coefficient):
                path.write_text(
                    "NAME SIGNED_CONFLICT\nROWS\n N COST\n E FIX\n E OFFSET\nCOLUMNS\n"
                    f" X FIX {coefficient} OFFSET 1\n Y OFFSET -1 COST -1\n"
                    f"RHS\n CONST FIX {coefficient} OFFSET 2\nENDATA\n"
                )
                self.check_failure(path, "infeasible")

    def test_negative_rhs_with_both_inequalities_slack(self):
        # Neither end of the interval binds at the equality X = 2.
        path = self.model_path("negative-cap.mps")
        path.write_text(
            "NAME NEGATIVE_CAP\nROWS\n N COST\n E FIX\n L LOW\n G HIGH\nCOLUMNS\n"
            " X FIX -1 COST 1\n X LOW -1 HIGH -1\nRHS\n R FIX -2 LOW -1\n R HIGH -3\nENDATA\n"
        )
        self.assertAlmostEqual(self.check_solution(path, 2)["X"], 2, delta=TOL)

    def test_small_feasible_equality(self):
        # The usual absolute tolerance would also accept X = 0 and cost 0.
        values = self.check_solution(self.single_equality(1, 1e-10), 1e-10, objective_tol=1e-15)
        self.assertAlmostEqual(values["X"], 1e-10, delta=1e-15)

    def test_contradictory_and_identical_equalities(self):
        path = self.model_path("equalities.mps")
        for rhs in (2, 1):
            with self.subTest(rhs=rhs):
                path.write_text(
                    "NAME EQUALITIES\nROWS\n N COST\n E A\n E B\nCOLUMNS\n"
                    " X A 1 B 1\n X COST 1\nRHS\n"
                    f" CONST A 1 B {rhs}\nENDATA\n"
                )
                if rhs == 2:
                    self.check_failure(path, "infeasible")
                else:
                    values = self.check_solution(path, 1, objective_tol=1e-15)
                    self.assertAlmostEqual(values["X"], 1, delta=1e-15)

    def test_nearly_parallel_and_contradictory_equalities(self):
        path = self.model_path("nearly-parallel.mps")
        for first, second in [("A", "B"), ("B", "A")]:
            for delta in (2**-33, 0):
                with self.subTest(first=first, delta=delta):
                    path.write_text(
                        f"NAME NEARLY_PARALLEL\nROWS\n N COST\n E {first}\n E {second}\nCOLUMNS\n"
                        " X A 1 B 1\n X COST 1\n"
                        f" Y A -1 B {-1 + delta}\nRHS\n CONST A 1 B 2\nENDATA\n"
                    )
                    # Subtract A from B to get delta * Y = 1.
                    if delta == 0:
                        self.check_failure(path, "infeasible")
                    else:
                        values = self.check_solution(path, 8589934593)
                        self.assertAlmostEqual(values["X"], 8589934593, delta=TOL)
                        self.assertAlmostEqual(values["Y"], 8589934592, delta=TOL)

    def test_nearly_parallel_equalities_with_an_overflowing_direction(self):
        # A and B require a positive Y. Increasing it by one would
        # increase X by 1e310, so the direction cannot be represented.
        path = self.model_path("overflowing-direction.mps")
        path.write_text(
            "NAME OVERFLOW\nROWS\n N COST\n E FIX\n E A\n E B\nCOLUMNS\n"
            " X FIX 1e-10\n Z A 1 B 1\n Z COST 1\n"
            f" Y A -1 B {-1 + 2**-33}\n Y FIX -1e300\n"
            f"RHS\n CONST A 1 B {1 + 2**-46}\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_nearly_parallel_equalities_with_hidden_row_violation(self):
        # Y = 2^35 / 3 rounds. At the computed point, rounding 7Y/8
        # before subtracting hides a residual of -3 * 2^-22 in A.
        path = self.model_path("hidden-violation.mps")
        path.write_text(
            "NAME HIDDEN_VIOLATION\nROWS\n N COST\n E A\n E B\nCOLUMNS\n"
            " X A 1 B 1\n X COST 1e-12\n"
            f" Y A -0.875 B {-0.875 + 3 * 2**-35}\nRHS\n CONST A 1 B 2\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_contradiction_hidden_by_rounded_row_activities(self):
        # Subtracting the equations forces X = 1, which violates both.
        # At X = 1 - 2^-45, both activities round to their respective RHS.
        path = self.model_path("rounded-rows.mps")
        a = 2**45
        path.write_text(
            "NAME ROUNDED_ROWS\nROWS\n N COST\n E A\n E B\nCOLUMNS\n"
            f" X A {a} B {a-1}\n X COST 1\nRHS\n"
            f" CONST A {a-1} B {a-2}\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_identical_equalities_with_a_rounded_solution(self):
        path = self.model_path("third.mps")
        path.write_text(
            "NAME THIRD\nROWS\n N COST\n E A\n E B\nCOLUMNS\n"
            " X A 3 B 3\n X COST 1\nRHS\n CONST A 1 B 1\nENDATA\n"
        )
        values = self.check_solution(path, 1 / 3)
        self.assertAlmostEqual(values["X"], 1 / 3, delta=TOL)

    def test_rounded_value_cannot_hide_a_violated_upper_bound(self):
        # X = 1e7 and Y = X + 1e-10 force Y above its cap, even though
        # the nearest binary64 value for Y is exactly the cap.
        path = self.model_path("rounded-cap.mps")
        path.write_text(
            "NAME ROUNDED_CAP\nROWS\n N COST\n E FIX\n E OFFSET\n L CAP\nCOLUMNS\n"
            " X FIX 2 OFFSET -1\n X COST 1\n Y OFFSET 1 CAP 1\n"
            "RHS\n CONST FIX 2e7 OFFSET 1e-10\n CONST CAP 1e7\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_redundant_scaled_equality_preserves_an_improving_ray(self):
        # A = 49 B. The dependent column Y cannot remove a redundant
        # equality, and X = Z = t with Y = 0 decreases the cost without limit.
        path = self.model_path("redundant.mps")
        path.write_text(
            "NAME DEP\nROWS\n N COST\n E A\n E B\nCOLUMNS\n"
            " X A 49 B 1\n Y A -4900000000 B -100000000\n Y COST 1\n"
            " Z A -49 B -1\n Z COST -1\nRHS\n R A 0 B 0\nENDATA\n"
        )
        self.check_failure(path, "unbounded")

    def test_refined_price_cannot_hide_a_small_improvement(self):
        # X = Z = Y cancels the large costs exactly, leaving -1e-10 Y.
        path = self.model_path("price-sign.mps")
        model = (
            "NAME PRICE_SIGN\nROWS\n N COST\n E A\n E B\nCOLUMNS\n"
            " X A 25 COST 1e25\n Z B 1 COST -1e25\n"
            " Y A -25 B -1\n Y COST -1e-10\nRHS\n CONST A 0 B 0\n"
        )
        path.write_text(model + "ENDATA\n")
        self.check_failure(path, "unbounded")
        path.write_text(model + "BOUNDS\n UP S Y 1e10\nENDATA\n")
        values = self.check_solution(path, -1)
        for value in values.values():
            self.assertAlmostEqual(value, 1e10, delta=TOL)

    def test_reduced_cost_rounded_to_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "zero-rounded.mps"
            path.write_text(
                "NAME ZERO_ROUNDED\nROWS\n N COST\n L CAP\n E FIX\nCOLUMNS\n"
                " X CAP 5 COST -1152921504606846976\n"
                " Y CAP 2.2737367544323206e-13 COST -52428.8\n"
                " W FIX 1 COST 1152921504606846976\n"
                "RHS\n CONST CAP 5 FIX 1\nENDATA\n"
            )
            values = self.check_solution(path, -64)
            self.assertAlmostEqual(values["X"], 0, delta=TOL)
            self.assertAlmostEqual(values["Y"], 21990232555520, delta=TOL)
            self.assertAlmostEqual(values["W"], 1, delta=TOL)

    def test_reduced_cost_with_repeated_cancellation(self):
        scale = 2**60
        square = scale**2
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "repeated-cancellation.mps"
            path.write_text(
                "NAME REPEATED_CANCELLATION\nROWS\n N COST\n L R1\n L R2\n L R3\n L R4\n"
                " E F1\n E F2\nCOLUMNS\n"
                " X1 R1 1 COST -1\n X2 R2 1 COST -1\n X3 R3 1 COST -1\n X4 R4 1 COST -1\n"
                f" Y R1 {scale} R2 -1\n Y R3 {-scale} R4 {square}\n Y COST {-square}\n"
                f" W1 F1 1 COST {32 * scale}\n W2 F2 1 COST {32 * square}\nRHS\n"
                f" CONST R1 {32 * scale} R4 {32 * square}\n CONST F1 1 F2 1\nENDATA\n"
            )
            # At the best X values for each Y, the objective is -Y with 0 <= Y <= 32.
            self.check_solution(path, -32)

    def test_refined_reduced_cost_of_a_scaled_tie(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scaled-tie.mps"
            path.write_text(
                "NAME SCALED_TIE\nROWS\n N COST\n L CAP\n E FIX\nCOLUMNS\n"
                " X CAP 33 COST -63410682753376583680\n"
                " Y CAP 15 COST -28823037615171174400\n"
                " W FIX 1 COST 63410682753376583680\n"
                "RHS\n CONST CAP 33 FIX 1\nENDATA\n"
            )
            # Both columns have the same cost per unit of CAP, so the optimum is zero.
            self.check_solution(path, 0)

    def test_small_reduced_cost_on_bounded_lp(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bounded.mps"
            path.write_text(
                "NAME BOUNDED\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                " X CAP 1 COST -5e-10\nRHS\n CONST CAP 1e9\nENDATA\n"
            )
            values = self.check_solution(path, -0.5)
        self.assertAlmostEqual(values["X"], 1e9, delta=TOL)

    def test_small_reduced_cost_on_unbounded_lp(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unbounded.mps"
            path.write_text(
                "NAME UNBOUNDED\nROWS\n N COST\n L LOWER\nCOLUMNS\n"
                " X LOWER -1 COST -5e-10\nRHS\n CONST LOWER 0\nENDATA\n"
            )
            self.check_failure(path, "unbounded")

    def test_unbounded_ray_preserves_signed_equalities(self):
        path = self.model_path("third-ray.mps")
        for a, b, rhs, point, ray in [
            (3, -1, 0, (0, 0), (1, 3)),
            (3, -1, 3, (1, 0), (1, 3)),
            (3, -1, 1, (1, 2), (1, 3)),
            (-3, 1, -1, (1, 2), (1, 3)),
            (-1, 1, -1, (1, 0), (1, 1)),
        ]:
            with self.subTest(a=a, b=b, rhs=rhs):
                path.write_text(
                    "NAME SIGNED_RAY\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                    f" X FIX {a}\n Y FIX {b} COST -1\nRHS\n CONST FIX {rhs}\nENDATA\n"
                )
                # Check the constant and linear terms separately for every
                # t >= 0 along point + t * ray. All entries are integers.
                original = import_mps(path)
                self.assertEqual(original["column_names"], ["X", "Y"])
                model = original["model"]
                self.assertGreaterEqual(min(point + ray), 0)
                self.assertGreater(ray[1], 0)
                (row,) = model["rows"]
                self.assertEqual(float.fromhex(row["lower"]), rhs)
                self.assertEqual(float.fromhex(row["upper"]), rhs)
                for vector, activity, cost in [(point, rhs, -point[1]), (ray, 0, -ray[1])]:
                    self.assertEqual(
                        sum(float.fromhex(a) * vector[j] for j, a in row["a"]), activity
                    )
                    self.assertEqual(
                        sum(float.fromhex(c) * x for c, x in zip(model["c"], vector)), cost
                    )
                self.check_failure(path, "unbounded")

    def test_rescaled_ray_with_a_bound(self):
        path = self.model_path("bounded-third.mps")
        for rhs, optimum_y in [(0, 3), (1, 2)]:
            with self.subTest(rhs=rhs):
                path.write_text(
                    "NAME BOUNDED_THIRD\nROWS\n N COST\n E FIX\n L CAP\nCOLUMNS\n"
                    " X FIX 3 CAP 1\n Y FIX -1 COST -1\nRHS\n"
                    f" CONST FIX {rhs} CAP 1\nENDATA\n"
                )
                values = self.check_solution(path, -optimum_y)
                self.assertAlmostEqual(values["X"], 1, delta=TOL)
                self.assertAlmostEqual(values["Y"], optimum_y, delta=TOL)

    def test_rescaled_ray_without_improvement(self):
        path = self.model_path("flat-third.mps")
        path.write_text(
            "NAME FLAT_THIRD\nROWS\n N COST\n E FIX\nCOLUMNS\n"
            " X FIX 3\n Y FIX -1 COST 0\nRHS\n CONST FIX 0\nENDATA\n"
        )
        self.check_solution(path, 0)

    def test_rescaled_ray_must_preserve_an_almost_parallel_upper_row(self):
        # Binary64 1/3 is strictly below 1/3. The direction (1, 3) satisfies
        # FIX but violates CAP even though its activity rounds to zero.
        path = self.model_path("almost-parallel-cap.mps")
        path.write_text(
            "NAME ALMOST_PARALLEL\nROWS\n N COST\n E FIX\n L CAP\nCOLUMNS\n"
            " X FIX 3 CAP 1\n Y FIX -1 COST -1\n Y CAP -0.3333333333333333\n"
            "RHS\n CONST FIX 0 CAP 0\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_unbounded_ray_preserves_scaled_equality(self):
        # (2, 0) + t (1.5, 1) preserves 2X - 3Y = 4 and reduces X - 2Y.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scaled-equality.mps"
            path.write_text(
                "NAME SCALED_EQUALITY\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                " X FIX 2 COST 1\n Y FIX -3 COST -2\nRHS\n CONST FIX 4\nENDATA\n"
            )
            self.check_failure(path, "unbounded")

    def test_roundoff_in_reduced_cost_on_tied_optimum(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tied.mps"
            for coefficient, cost in [
                ("49", "-1"),
                ("4.4565240386873484e-11", "-9.094947017729282e-13"),
            ]:
                with self.subTest(coefficient=coefficient):
                    path.write_text(
                        "NAME TIED\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                        f" X CAP 49 COST -1\n Y CAP {coefficient} COST {cost}\n"
                        "RHS\n CONST CAP 49\nENDATA\n"
                    )
                    self.check_solution(path, -1.0)

    def test_small_phase_one_blocker_prevents_infeasible_exchange(self):
        # A tiny but exact blocker forces X = 0. Only Y can satisfy TOTAL.
        path = self.model_path("phase-one-blocker.mps")
        path.write_text(
            "NAME BLOCKER\nROWS\n N COST\n E TOTAL\n L CAP\nCOLUMNS\n"
            " X TOTAL 1 CAP 1e-14\n X COST 1\n Y TOTAL 1 COST 1\n"
            "RHS\n R TOTAL 1\nENDATA\n"
        )
        values = self.check_solution(path, 1.)
        self.assertAlmostEqual(values["X"], 0., delta=TOL)
        self.assertAlmostEqual(values["Y"], 1., delta=TOL)

    def test_small_artificial_cannot_force_a_negative_variable(self):
        # Z is one million. Dividing the remaining ulp by -0.001 would
        # introduce a negative X well outside the feasibility tolerance.
        path = self.model_path("small-artificial.mps")
        path.write_text(
            "NAME ARTIFICIAL\nROWS\n N COST\n E BALANCE\n E FIX\nCOLUMNS\n"
            " X BALANCE -0.001 COST 1\n Z BALANCE 1 FIX 3\n"
            "RHS\n R BALANCE 1000000.0000000001 FIX 3000000\nENDATA\n"
        )
        self.check_failure(path, "numerical failure")

    def test_small_pivot_can_block_an_improving_step(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "blocking-row.mps"
            path.write_text(
                "NAME BLOCKING\nROWS\n N COST\n L CAP\n L ZERO\nCOLUMNS\n"
                " X CAP 1 COST -5e-10\n X ZERO 1e-18\n"
                " Y CAP 1e-12 COST -1e-21\n Y ZERO 1e-30\n"
                "RHS\n CONST CAP 1e9 ZERO 0\nENDATA\n"
            )
            # The ZERO row and nonnegativity force both variables to zero.
            self.check_solution(path, 0.0)

    def test_inexact_step_can_lose_a_material_objective_improvement(self):
        # The exact step 2^42 / 3 cannot be represented. Rounding X leaves
        # a gap of 2^-12 even though the row activity rounds to one.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inexact-step.mps"
            # An equality takes this step during Phase I, before the
            # objective is available to assess the pivot.
            for kind in ("L", "E"):
                with self.subTest(kind=kind):
                    path.write_text(
                        f"NAME INEXACT\nROWS\n N COST\n {kind} CAP\n E FIX\nCOLUMNS\n"
                        f" X CAP {3 * 2.0**-42} COST -3\n Y FIX 1 COST 4398046511104\n"
                        "RHS\n CONST CAP 1 FIX 1\nENDATA\n"
                    )
                    self.check_failure(path, "numerical failure")

    def test_exact_alternative_to_an_inexact_small_pivot(self):
        # Both columns have the same cost per unit of CAP, but only Z
        # can fill the row exactly with a binary64 value.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "alternative.mps"
            path.write_text(
                "NAME ALTERNATIVE\nROWS\n N COST\n L CAP\n E FIX\nCOLUMNS\n"
                f" X CAP {3 * 2.0**-42} COST -3\n Z CAP 1 COST -4398046511104\n"
                " Y FIX 1 COST 4398046511104\nRHS\n CONST CAP 1 FIX 1\nENDATA\n"
            )
            self.check_solution(path, 0)

    def test_exact_ratio_tie_with_extreme_row_scales(self):
        # Both rows cap X at 2. Only the second pivot is reliable, and
        # multiplying the two row scales directly underflows or overflows.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exact-tie.mps"
            for small, large in [(2.0**-600, 2.0**-500), (2.0**500, 2.0**600)]:
                with self.subTest(small=small, large=large):
                    path.write_text(
                        "NAME EXACT_TIE\nROWS\n N COST\n L A\n L B\nCOLUMNS\n"
                        f" X A {small} B {large}\n X COST -1\nRHS\n"
                        f" CONST A {2 * small} B {2 * large}\nENDATA\n"
                    )
                    self.check_solution(path, -2.0)

    def test_archived_afiro(self):
        self.check_solution(AFIRO, AFIRO_OPTIMUM)


    def test_doubled_afiro(self):
        # Preserve fixed-field positions, including COST in the second row/value pair.
        def double_cost(match):
            field = match[1]
            return "COST" + str(2 * Decimal(field.strip())).rjust(len(field))

        doubled, count = re.subn(r"COST( +[-.0-9]+)", double_cost, AFIRO.read_text())
        self.assertEqual(count, 5)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "doubled.mps"
            path.write_text(doubled)
            self.check_solution(path, 2 * AFIRO_OPTIMUM)

    def test_unrepresentable_objective(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overflow.mps"
            path.write_text(
                "NAME OVERFLOW\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                " X FIX 1 COST 1e200\nRHS\n RHS1 FIX 1e200\nENDATA\n"
            )
            self.check_failure(path, "numerical failure: nonfinite objective")

    def test_sc50b(self):
        path = ARCHIVE / "application-evidence-v1/sc50b.mps"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                         "bfc47ffcf8f037552130a75142a203dc768d82d15c3b7b9f718c444ffa472f15")
        # Independent Netlib optimum in application-evidence-v1/netlib-readme.txt.
        self.check_solution(path, -70.0)

    def test_tied_columns_with_an_indirect_bound(self):
        # 3Z = 1 and 7(X + Y) <= Z. W is forced to zero, even when its
        # blocker is too small to pivot on. Either split of X + Y is optimal.
        path = self.model_path("indirect-tie.mps")
        for blocker in (1, 1e-14):
            with self.subTest(blocker=blocker):
                path.write_text(
                    "NAME INDIRECT_TIE\nROWS\n N COST\n L CAP\n E FIX\n L A\n L B\nCOLUMNS\n"
                    " X CAP 7 COST -61\n Y CAP 7 COST -61\n Z CAP -1 FIX 3\n"
                    f" W A {blocker} B -1\n W COST -1e-11\nRHS\n CONST CAP 0 FIX 1\nENDATA\n"
                )
                values = self.check_solution(path, -61 / 21)
                self.assertAlmostEqual(values["X"] + values["Y"], 1 / 21, delta=TOL)

    def test_small_reduced_cost_on_a_degenerate_step(self):
        # A scaled Beale cycling example. Deferring a zero-length pivot
        # on X lets a slack re-enter and restores the starting basis.
        path = self.model_path("cycle.mps")
        # Scale the variables up and costs down, keeping the optimum fixed.
        for scale in [1, 2**23]:
            with self.subTest(scale=scale):
                path.write_text(
                    "NAME CYCLE\nROWS\n N COST\n L A\n L B\n L C\nCOLUMNS\n"
                    f" X A 0.015625 B 0.015625\n X C 0.03125 COST {-3.125e-10 / scale}\n"
                    f" Y A -5.5 B -1.5\n Y COST {57e-9 / scale}\n"
                    f" Z A -2.5 B -0.5\n Z COST {9e-9 / scale}\n"
                    f" W A 9 B 1\n W COST {24e-9 / scale}\nRHS\n CONST C {10000 * scale}\nENDATA\n"
                )
                values = self.check_solution(path, -1e-5)
                self.assertAlmostEqual(values["X"], 320000 * scale, delta=TOL)
                self.assertAlmostEqual(values["Z"], 10000 * scale, delta=TOL)

    def test_nearly_tied_columns_with_a_material_improvement(self):
        # 7(X + Y) <= Z and 3Z = 100000. Moving from X to Y gains
        # only 5e-10 per unit, but more than 1e-7 over the full step.
        path = self.model_path("near-tie.mps")
        path.write_text(
            "NAME NEAR_TIE\nROWS\n N COST\n L CAP\n E FIX\nCOLUMNS\n"
            " X CAP 7 COST -61\n Y CAP 7 COST -61.0000000005\n Z CAP -1 FIX 3\n"
            "RHS\n CONST CAP 0 FIX 100000\nENDATA\n"
        )
        values = self.check_solution(path, -61.0000000005 * 100000 / 21)
        self.assertAlmostEqual(values["X"], 0, delta=TOL)
        self.assertAlmostEqual(values["Y"], 100000 / 21, delta=TOL)

    def test_archived_adlittle(self):
        path = ARCHIVE / "application-evidence-v1/adlittle.mps"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                         "db211f7bf735518a246a2a0e385ec51abc09cd601da7ae50d6c3fe083cb6f94b")
        model = import_mps(path)["model"]
        self.assertEqual(model["bounds"], [[0.0.hex(), None]] * 97)
        rows = model["rows"]
        self.assertEqual(len(rows), 56)
        self.assertEqual(sum(row["lower"] == row["upper"] for row in rows), 15)
        self.assertEqual(sum(row["lower"] is None for row in rows), 40)
        self.assertEqual(sum(row["upper"] is None for row in rows), 1)

        # Archived HiGHS objective in docs/application-evidence-investigation.md.
        values = self.check_solution(path, 225494.9631623805)
        self.assertEqual(len(values), 97)

    def check_refinery_solution(self, path, name, digest, equalities, optimum):
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
        original = import_mps(path)
        self.assertEqual(original["model_name"], name)
        rows = original["model"]["rows"]
        self.assertEqual(len(rows), equalities + 199)
        self.assertEqual(sum(row["lower"] == row["upper"] for row in rows), equalities)
        self.assertEqual(sum(row["lower"] is None for row in rows), 199)
        bounds = original["model"]["bounds"]
        self.assertEqual(len(bounds), 1075)
        self.assertEqual(bounds.count([0.0.hex(), None]), 955)
        self.assertEqual(sum(lo == hi for lo, hi in bounds), 16)
        self.assertEqual(sum(lo == 0.0.hex() and hi is not None and hi != lo
                             for lo, hi in bounds), 104)

        # Netlib references in application-evidence-v1/netlib-readme.txt.
        values = self.check_solution(path, optimum)
        self.assertEqual(len(values), 1075)

    def test_archived_standata(self):
        self.check_refinery_solution(
            ARCHIVE / "documented-application-v1/standata.mps", "STANDATA",
            "a513e8587cb8d72ac1f6fb07b33642a212f55646fb2c04521cdfd04b959c6fb1",
            equalities=160, optimum=1257.6995,
        )

    def test_archived_standmps(self):
        self.check_refinery_solution(
            ARCHIVE / "documented-application-v1/standmps.mps", "STANDMPS",
            "93bd6bc6251b7fee0f943e1c69a7b7e836b4b34e4c011c1a871be66a1cb7e00d",
            equalities=268, optimum=1406.0175,
        )


class ColdStartTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from mps_cli import build_binary
        cls.binary = build_binary(["cargo", "build", "--locked", "--message-format=json-render-diagnostics"])

    def setUp(self):
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "signed.mps"

    def check_import_error(self, model, diagnostic):
        self.path.write_text(model)
        for algorithm in ("primal", "dual"):
            with self.subTest(algorithm=algorithm):
                run = subprocess.run(
                    [self.binary, "--solve-mps", "--basis=eta", f"--algorithm={algorithm}", self.path],
                    capture_output=True, text=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(diagnostic, run.stderr)
                self.assertFalse(run.stdout)

    def test_duplicate_rhs_is_invalid_even_for_zero_or_equal_values(self):
        model = "NAME RHS\nROWS\n N COST\n L CAP\nCOLUMNS\n X COST 1 CAP 1\nRHS\n R CAP {}\nENDATA\n"
        for a, b in [(-1, 1), (1, -1), (1, 1), (0, 1), (1, 0)]:
            for separator in (" ", "\n R "):
                with self.subTest(a=a, b=b, separator=separator):
                    self.check_import_error(model.format(f"{a}{separator}CAP {b}"), "duplicate RHS for row CAP")
        self.check_optimum(model.format(1), 0, X=0)
        self.check_failure(model.format(-1), "infeasible")

    def test_distinct_rhs_assignments_leave_omitted_rows_at_zero(self):
        self.check_optimum(
            "NAME RHS\nROWS\n N COST\n L A\n L B\n L C\nCOLUMNS\n"
            " X A 1 COST -1\n Y B 1 COST -1\n Z C 1 COST -1\nRHS\n R A 1 C 2\nENDATA\n",
            -3, X=1, Y=0, Z=2)

    def cancellation_cases(self):
        for entries in [("-1",), *permutations(("1e16", "-1", "-1e16")),
                        ("1e308", "1e308", "-1", "-1e308", "-1e308")]:
            coefficient = sum(Fraction(c) for c in entries)
            self.assertEqual(coefficient, -1)
            yield entries, coefficient

    def test_repeated_row_entries_preserve_the_feasible_region(self):
        from run_dual_cold_benchmark import measure

        for entries, coefficient in self.cancellation_cases():
            terms = "".join(f" X CAP {c}\n" for c in entries)
            self.path.write_text(
                f"NAME SUM\nROWS\n N COST\n L CAP\nCOLUMNS\n X COST 1\n{terms}"
                "RHS\n R CAP -1\nENDATA\n")
            with self.subTest(entries=entries):
                for algorithm, run in measure(self.binary, self.path).items():
                    with self.subTest(algorithm=algorithm):
                        self.assertEqual(run["algorithm"], algorithm)
                        self.assertEqual(run["basis_mode"], "eta")
                        self.assertEqual(run["status"], "optimal")
                        _, objective, values = parse_solution(run["solution"])
                        self.assertLessEqual(coefficient * Fraction(values["X"]), -1 + TOL)
                        self.assertAlmostEqual(values["X"], 1, delta=TOL)
                        self.assertAlmostEqual(objective, 1, delta=TOL)

    def test_repeated_row_entries_stay_with_their_row_and_variable(self):
        from run_dual_cold_benchmark import measure

        # -X - 2Y <= -5 and X + 3Y <= 7 imply 2X + Y >= 4
        # by taking five times the first row plus three times the second.
        self.path.write_text(
            "NAME MIX\nROWS\n N COST\n L A\n L B\nCOLUMNS\n"
            " X A 1e16 B 1e16\n Y A -1e17 B 1e17\n X A -1 B 1\n Y A -2 B 3\n"
            " X A -1e16 B -1e16\n Y A 1e17 B -1e17\n X COST 2\n Y COST 1\n"
            "RHS\n R A -5 B 7\nENDATA\n")
        for algorithm, run in measure(self.binary, self.path).items():
            with self.subTest(algorithm=algorithm):
                self.assertEqual(run["status"], "optimal")
                _, objective, values = parse_solution(run["solution"])
                self.assertAlmostEqual(values["X"], 1, delta=TOL)
                self.assertAlmostEqual(values["Y"], 2, delta=TOL)
                self.assertAlmostEqual(objective, 4, delta=TOL)

    def test_repeated_objective_entries_preserve_the_improving_direction(self):
        from run_dual_cold_benchmark import measure

        for entries, cost in self.cancellation_cases():
            terms = "".join(f" X COST {c}\n" for c in entries)
            for sense in ("L", "G"):
                self.path.write_text(
                    f"NAME SUM\nROWS\n N COST\n {sense} LIMIT\nCOLUMNS\n{terms}"
                    " X LIMIT 1\nRHS\n R LIMIT 1\nENDATA\n")
                for algorithm, run in measure(self.binary, self.path).items():
                    with self.subTest(entries=entries, sense=sense, algorithm=algorithm):
                        self.assertEqual(run["algorithm"], algorithm)
                        self.assertEqual(run["basis_mode"], "eta")
                        if sense == "G":
                            # X = 1 + t stays feasible and decreases cost by t.
                            self.assertEqual(run["status"], "unbounded")
                            self.assertFalse(run["solution"])
                        else:
                            self.assertEqual(run["status"], "optimal")
                            _, reported, values = parse_solution(run["solution"])
                            x = Fraction(values["X"])
                            self.assertLessEqual(abs(x - 1), TOL)
                            self.assertLessEqual(abs(cost * x - Fraction(reported)), TOL)
                            self.assertAlmostEqual(reported, -1, delta=TOL)

    def test_unrepresentable_repeated_coefficients(self):
        # Neither the overflowing sum nor the finite sum 2^53 + 1 fits in binary64.
        for a, b in [("1e308", "1e308"), ("9007199254740992", "1")]:
            for row, other in [("COST", "CAP"), ("CAP", "COST")]:
                with self.subTest(a=a, b=b, row=row):
                    self.check_import_error(
                        f"NAME SUM\nROWS\n N COST\n L CAP\nCOLUMNS\n X {row} {a} {row} {b}\n"
                        f" X {other} 1\nRHS\n R CAP 1\nENDATA\n", "numerical failure")

    def check_unbounded(self, model, point, ray):
        self.path.write_text(model)
        original = read_test_model(self.path)
        data = original["model"]

        def check_bounds(value, direction, lower, upper):
            if lower is not None:
                self.assertGreaterEqual(value, Fraction(float.fromhex(lower)))
                self.assertGreaterEqual(direction, 0)
            if upper is not None:
                self.assertLessEqual(value, Fraction(float.fromhex(upper)))
                self.assertLessEqual(direction, 0)

        for value, direction, bounds in zip(point, ray, data["bounds"], strict=True):
            check_bounds(value, direction, *bounds)
        for row in data["rows"]:
            def activity(vector):
                return sum(Fraction(float.fromhex(a)) * vector[j] for j, a in row["a"])
            check_bounds(activity(point), activity(ray), row["lower"], row["upper"])
        self.assertLess(sum(Fraction(float.fromhex(c)) * d
                            for c, d in zip(data["c"], ray, strict=True)), 0)
        self.check_failure(model, "unbounded")

    @staticmethod
    def case_340_mps():
        from run_dual_regression import cases

        _, _, model = next(islice(cases(), 340, None))
        return model

    def test_rounding_cannot_raise_the_minimum_row_activity(self):
        # A + B - C + D reaches exactly 0.1 at C = 1 and D = 0.
        # Summing the minimizing terms in column order would reject it.
        self.assertGreater((1 + 0.1) - 1, 0.1)
        model = ("NAME TIGHT\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                 " A CAP 1\n B CAP 1\n C CAP -1\n D CAP 1 COST 1\nRHS\n R CAP 0.1\n"
                 "BOUNDS\n FX V A 1\n FX V B 0.1\n UP V C 1\nENDATA\n")
        self.check_optimum(model, 0, A=1, B=0.1, C=1, D=0)

    def test_fractional_start_case_340(self):
        self.check_unbounded(self.case_340_mps(), (0, Fraction(1, 3)), (1, 1))

    def test_fractional_start_with_a_rescaled_ray(self):
        model = ("NAME ROUNDED_START\nROWS\n N COST\n E FIX\n E THIRD\nCOLUMNS\n"
                 " X FIX 3\n Y FIX -1 COST -1\n Z THIRD 3\n"
                 "RHS\n CONST FIX 1 THIRD 1\nENDATA\n")
        self.check_unbounded(model, (1, 2, Fraction(1, 3)), (1, 3, 0))
        # Z = 1/131 exceeds the denominator search. The same ray alone
        # cannot establish unboundedness.
        self.check_failure(model.replace("Z THIRD 3", "Z THIRD 131"), "numerical failure")

    def test_fractional_start_does_not_certify_a_rounded_ray(self):
        # (1, 2, 1/3) is feasible, but (1, 3, 0) increases CAP.
        a = 0.3333333333333333
        self.assertEqual(1 - 3*a, 0)
        self.assertGreater(1 - 3*Fraction(a), 0)
        model = ("NAME ALMOST_PARALLEL\nROWS\n N COST\n E FIX\n L CAP\n E THIRD\nCOLUMNS\n"
                 f" X FIX 3 CAP 1\n Y FIX -1 COST -1\n Y CAP {-a}\n Z THIRD 3\n"
                 "RHS\n CONST FIX 1 CAP 1\n CONST THIRD 1\nENDATA\n")
        self.check_failure(model, "numerical failure")

    def test_fractional_start_case_340_with_a_cap(self):
        capped = self.case_340_mps().replace("ENDATA", "BOUNDS\n UP B Y {}\nENDATA")
        self.check_optimum(capped.format(1), -1, X=2 / 3, Y=1)
        self.check_failure(capped.format(0), "infeasible")

    def check_optimum(self, model, optimum, **expected):
        from run_dual_cold_benchmark import measure
        from run_reoptimization_benchmark import validate_pair

        self.path.write_text(model)
        original = read_test_model(self.path)
        sample = measure(self.binary, self.path)
        for algorithm, run in sample.items():
            self.assertEqual(run["algorithm"], algorithm)
            self.assertEqual(run["status"], "optimal", algorithm)
            parsed = parse_solution(run["solution"])
            validate_solution(original, *parsed, optimum)
            for name, value in expected.items():
                self.assertAlmostEqual(parsed[2][name], value, delta=TOL)
        validate_pair(original, sample["dual"]["solution"], sample["primal"]["solution"],
                      sample["dual"]["prices"])

    def test_free_variable_bounded_only_by_rows(self):
        for cost, x in [(1, -3), (-1, 5)]:
            with self.subTest(cost=cost):
                model = ("NAME FREE\nROWS\n N COST\n G LOW\n L HIGH\nCOLUMNS\n"
                         f" X LOW 1 HIGH 1\n X COST {cost}\nRHS\n R LOW -3 HIGH 5\n"
                         "BOUNDS\n FR B X\nENDATA\n")
                self.check_optimum(model, cost * x, X=x)

    def test_free_and_bounded_variables_in_one_equality(self):
        # 2X + Y = 2 - Y is minimized at Y = 3, forcing X = -2.
        model = ("NAME MIXED\nROWS\n N COST\n E SUM\nCOLUMNS\n X COST 2 SUM 1\n Y COST 1 SUM 1\n"
                 "RHS\n R SUM 1\nBOUNDS\n FR B X\n UP B Y 3\nENDATA\n")
        self.check_optimum(model, -1, X=-2, Y=3)

    def test_two_free_variables_keep_their_names_and_prices(self):
        model = ("NAME BOTH\nROWS\n N COST\n E SUM\n E DIFF\nCOLUMNS\n"
                 " X SUM 1 DIFF 1\n X COST 1\n Y SUM 1 DIFF -1\n Y COST 2\n"
                 "RHS\n R SUM 1 DIFF -5\nBOUNDS\n FR B Y\n FR B X\nENDATA\n")
        self.check_optimum(model, 4, X=-2, Y=3)

    def test_free_variable_with_coupled_fractional_price(self):
        model = ("NAME MIX\nROWS\n N COST\n E LINK\nCOLUMNS\n X COST 1 LINK 3\n Y COST 1 LINK 1\n"
                 "RHS\n R LINK 1\nBOUNDS\n FR B X\nENDATA\n")
        self.check_optimum(model, 1 / 3, X=1 / 3, Y=0)

    def test_coupled_fractional_price_includes_upper_bound(self):
        # 3(X - Y) = 1 - 4Y. The dual bound needs the contribution at Y = 4.
        model = ("NAME CAP\nROWS\n N COST\n E LINK\nCOLUMNS\n X COST 1 LINK 3\n Y COST -1 LINK 1\n"
                 "RHS\n R LINK 1\nBOUNDS\n FR B X\n UP B Y 4\nENDATA\n")
        self.check_optimum(model, -5, X=-1, Y=4)

    def test_coupled_free_variable_with_tiny_improvement(self):
        # The origin is feasible. Moving by (-1, 3) preserves LINK and
        # improves the objective by 3e-9, below the gap tolerance.
        model = ("NAME RAY\nROWS\n N COST\n E LINK\nCOLUMNS\n X COST 3 LINK 3\n"
                 " Y COST 0.999999999 LINK 1\nRHS\n R LINK 0\nBOUNDS\n FR B X\nENDATA\n")
        self.check_failure(model, "unbounded")

    def test_coupled_fractional_price_cannot_hide_an_improving_ray(self):
        from run_dual_cold_benchmark import measure
        from run_reoptimization_benchmark import validate_pair

        # At the printed price, Y appears to have zero reduced cost.
        # At exactly 1/3 it is negative, so (-1, 3) improves the objective.
        self.path.write_text(
            "NAME RAY\nROWS\n N COST\n E LINK\nCOLUMNS\n X COST 1 LINK 3\n"
            " Y COST 0.3333333333333333 LINK 1\nRHS\n R LINK 0\nBOUNDS\n FR B X\nENDATA\n")
        for algorithm, run in measure(self.binary, self.path).items():
            self.assertIn(run["status"].split(":")[0], ("unbounded", "numerical failure"), algorithm)
            self.assertFalse(run["solution"])
        origin = "RAY rows=1 variables=2 pivots=0\nobjective=0\nX 0\nY 0\n"
        with self.assertRaisesRegex(ValueError, "unbounded dual residual"):
            validate_pair(read_test_model(self.path), origin, None, [1 / 3])

    def test_free_variable_with_fractional_row_price(self):
        # A binary64 price cannot make 3 * price exactly equal to 1.
        for cost in (1, -1):
            with self.subTest(cost=cost):
                model = ("NAME THIRD\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                         f" X FIX 3 COST {cost}\nRHS\n R FIX 1\nBOUNDS\n FR B X\nENDATA\n")
                self.check_optimum(model, cost / 3, X=1 / 3)

    def test_free_variable_without_rows_has_two_improving_directions(self):
        # With no rows the origin is feasible and -sign(cost) is an improving ray.
        for cost in (1, -1):
            with self.subTest(cost=cost):
                model = (f"NAME FREE\nROWS\n N COST\nCOLUMNS\n X COST {cost}\n"
                         "BOUNDS\n FR B X\nENDATA\n")
                self.check_failure(model, "unbounded")

    def test_rowless_free_variable_with_flat_objective(self):
        # Every finite X is optimal. No RHS or row prices are needed.
        model = "NAME FLAT\nROWS\n N COST\nCOLUMNS\n X COST 0\nBOUNDS\n FR B X\nENDATA\n"
        self.check_optimum(model, 0)

    def test_free_variable_ray_requires_verified_feasibility(self):
        # Decreasing Y improves the objective, but the available denominator
        # search cannot verify X = 1/131. A rounded X is insufficient.
        model = ("NAME SHORT\nROWS\n N COST\n E FIX\nCOLUMNS\n X FIX 131\n Y COST 1\n"
                 "RHS\n R FIX 1\nBOUNDS\n FR B Y\nENDATA\n")
        self.check_failure(model, "numerical failure")

    def test_explicit_lower_bound_preserves_equality_and_cost(self):
        model = ("NAME FLOOR\nROWS\n N COST\n E SUM\nCOLUMNS\n X COST 3 SUM 1\n Y COST 1 SUM 1\n"
                 "RHS\n R SUM 5\nBOUNDS\n LO B X 2\nENDATA\n")
        self.check_optimum(model, 9, X=2)

    def test_explicit_lower_bound_without_rows(self):
        for lower in (0, 3, -3):
            with self.subTest(lower=lower):
                model = ("NAME ONLY\nROWS\n N COST\nCOLUMNS\n X COST 1\n"
                         f"RHS\nBOUNDS\n LO B X {lower}\nENDATA\n")
                self.check_optimum(model, lower, X=lower)

    def test_explicit_lower_bound_on_negative_interval_in_either_order(self):
        for bounds in [" LO B X -5\n UP B X -2", " UP B X -2\n LO B X -5"]:
            for cost, x in [(1, -5), (-1, -2)]:
                with self.subTest(bounds=bounds, cost=cost):
                    model = (f"NAME INTERVAL\nROWS\n N COST\nCOLUMNS\n X COST {cost}\n"
                             f"RHS\nBOUNDS\n{bounds}\nENDATA\n")
                    self.check_optimum(model, cost * x, X=x)

    def test_signed_variables_match_shifted_nonnegative_model(self):
        # Set X = P - 3 and Y = Q - 2. Then P + Q = 6 and
        # 2X + Y = 2P + Q - 8. Exercise each end of the X interval.
        for sign, x, cost in [(1, -3, -2), (-1, 2, -3)]:
            with self.subTest(sign=sign):
                model = ("NAME SHIFT\nROWS\n N COST\n E SUM\nCOLUMNS\n"
                         f" X SUM 1 COST {2*sign}\n Y SUM 1 COST {sign}\n"
                         "RHS\n R SUM {}\nBOUNDS\n{}ENDATA\n")
                self.check_optimum(model.format(1, " LO B X -3\n UP B X 2\n LO B Y -2\n UP B Y 4\n"),
                                   cost, X=x)
                self.check_optimum(model.format(6, " UP B X 5\n UP B Y 6\n"), cost + 8*sign, X=x + 3)

    def test_equality_forces_both_variables_to_their_negative_floors(self):
        # The maximum of -4X - 3Y is 18, attained only at (-3, -2).
        model = ("NAME TIGHT\nROWS\n N COST\n E FIX\nCOLUMNS\n X FIX -4 COST 1\n Y FIX -3 COST -1\n"
                 "RHS\n R FIX 18\nBOUNDS\n LO B X -3\n LO B Y -2\nENDATA\n")
        self.check_optimum(model, -1, X=-3)

    def check_failure(self, model, expected):
        from run_dual_cold_benchmark import measure

        self.path.write_text(model)
        for algorithm, run in measure(self.binary, self.path).items():
            with self.subTest(expected=expected, algorithm=algorithm):
                self.assertEqual(run["algorithm"], algorithm)
                self.assertEqual(run["basis_mode"], "eta")
                self.assertEqual(run["status"].split(":")[0], expected)
                self.assertFalse(run["solution"])

    def test_negative_lower_bounds_against_exact_reference(self):
        from run_dual_regression import cases, reference, render_mps

        # Translate the original feasible region by (-3, -2). The
        # independent reference still works on nonnegative variables.
        for index, (costs, rows, _) in enumerate(cases()):
            with self.subTest(index=index):
                shifted = [(a, b, rhs - 3*a - 2*b, sense) for a, b, rhs, sense in rows]
                model = render_mps(costs, shifted).replace(
                    "ENDATA", "BOUNDS\n LO B X -3\n LO B Y -2\nENDATA")
                status, optimum = reference(costs, rows)
                if status == "optimal":
                    self.check_optimum(model, optimum - 3*costs[0] - 2*costs[1])
                else:
                    self.check_failure(model, status)

    def test_explicit_lower_bound_certificates(self):
        conflict = ("NAME CONFLICT\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1 COST 1\n"
                    "RHS\n R CAP 1\nBOUNDS\n LO B X 2\nENDATA\n")
        # Starting at X = -3, direction +1 strictly decreases -X.
        ray = "NAME RAY\nROWS\n N COST\nCOLUMNS\n X COST -1\nRHS\nBOUNDS\n LO B X -3\nENDATA\n"
        crossed = ray.replace(" LO B X -3", " UP B X -1\n LO B X 0")
        self.check_failure(conflict, "infeasible")
        self.check_failure(crossed, "infeasible")
        self.check_failure(ray, "unbounded")

    def test_signed_inequalities_bound_both_ends_of_interval(self):
        for sign, low, high in [(-1, "L", "G"), (1, "G", "L")]:
            for cost, x in [(1, 3), (-1, 5)]:
                with self.subTest(sign=sign, cost=cost):
                    model = (f"NAME INTERVAL\nROWS\n N COST\n {low} LOW\n {high} HIGH\nCOLUMNS\n"
                             f" X LOW {sign} HIGH {sign}\n X COST {cost}\n"
                             f"RHS\n R LOW {3*sign} HIGH {5*sign}\nENDATA\n")
                    self.check_optimum(model, cost * x, X=x)

    def test_signed_inequalities_with_equality_zero_rhs_and_variable_cap(self):
        # X + Y = 5 and Y <= 1 raise the minimum from 3 to 4.
        model = ("NAME MIXED\nROWS\n N COST\n L LOW\n G HIGH\n E SUM\n G ORDER\nCOLUMNS\n"
                 " X LOW -1 HIGH -1\n X COST 1 SUM 1\n X ORDER 1\n Y SUM 1 ORDER -1\n"
                 "RHS\n R LOW -3 HIGH -5\n R SUM 5 ORDER 0\nBOUNDS\n UP B Y 1\nENDATA\n")
        self.check_optimum(model, 4, X=4)

    def test_signed_inequality_certificates(self):
        # X = 3 and direction +1 prove unboundedness unless the cap conflicts.
        ray = "NAME RAY\nROWS\n N COST\n L LOW\nCOLUMNS\n X LOW -1 COST -1\nRHS\n R LOW -3\nENDATA\n"
        conflict = ("NAME CONFLICT\nROWS\n N COST\n L LOW\n G HIGH\nCOLUMNS\n"
                    " X LOW -1 HIGH -1\n X COST -1\nRHS\n R LOW -3 HIGH -2\nENDATA\n")
        # A rounded X = 1/131 cannot establish a feasible point for the Y ray.
        uncertain = ("NAME SHORT\nROWS\n N COST\n L LOW\n G HIGH\nCOLUMNS\n"
                     " X LOW -131 HIGH -131\n Y COST -1\nRHS\n R LOW -1 HIGH -1\nENDATA\n")
        self.check_failure(ray, "unbounded")
        self.check_failure(conflict, "infeasible")
        self.check_failure(uncertain, "numerical failure")
        self.check_failure(uncertain.replace("ENDATA", "BOUNDS\n LO B X -1\nENDATA"), "numerical failure")


if __name__ == "__main__":
    unittest.main()
