"""Public checks for the two-variable cold start regression suite."""
from collections import Counter
from fractions import Fraction
import hashlib
from pathlib import Path
import tempfile
import unittest

from run_dual_regression import COHORT_SHA256, SIGNED_SHA256, cases, check, reference, run, signed_cases
from mps_cli import build_binary, invoke
from mps_solution import TOL, parse_solution


class DualRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = build_binary(["cargo", "build", "--locked", "--message-format=json-render-diagnostics"])

    def test_recovered_price_gap_includes_unrounded_primal_cost(self):
        # Rounding 0.7 X down can hide an excessive gap at this scale.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large.mps"
            path.write_text("NAME LARGE\nROWS\n N COST\n G NEED\nCOLUMNS\n X COST 0.7 NEED 0.1\n"
                            "RHS\n R NEED 5623332.6\nENDATA\n")
            status, metrics, output = invoke(
                self.binary, "--benchmark-mps", "--algorithm=dual", "--basis=eta", path)
        self.assertEqual(status, "optimal")
        _, reported, values = parse_solution(output)
        dual = Fraction(5623332.6) * Fraction(metrics["prices"][0])
        primal = Fraction(0.7) * Fraction(values["X"])
        self.assertLessEqual(abs(Fraction(reported) - dual), TOL)
        self.assertLessEqual(abs(primal - dual), TOL)

    def test_seed_129_matches_original_cohort(self):
        digest = hashlib.sha256()
        counts = Counter()
        for costs, rows, mps in cases():
            digest.update(mps.encode("ascii"))
            counts[reference(costs, rows)[0]] += 1
        self.assertEqual(counts, {"infeasible": 305, "optimal": 125, "unbounded": 70})
        self.assertEqual(digest.hexdigest(), COHORT_SHA256)

    def test_comparison_requires_dual_prices_and_allows_alternate_optima(self):
        metrics = dict(algorithm="dual", basis_mode="eta", prices=[-1.])
        lp = ((-1, -1), [(1, 1, 2, "L")], "optimal", -2)
        header = "RANDOM rows=1 variables=2 pivots=1\nobjective=-2\n"
        for point in ["X 2\nY 0\n", "X 0\nY 2\n"]:
            check(*lp, "optimal", metrics, header + point)
        for change in [dict(algorithm="primal"), dict(basis_mode="full"), dict(prices=[0.])]:
            with self.assertRaises(ValueError):
                check(*lp, "optimal", metrics | change, header + "X 1\nY 1\n")
        # Small violations on opposite sides of the optimum must not
        # mask a gap greater than the absolute tolerance.
        with self.assertRaisesRegex(ValueError, "duality gap"):
            check(*lp, "optimal", metrics | dict(prices=[-1.00000008]),
                  header.replace("=-2", "=-2.00000008") + "X 2.00000008\nY 0\n")

    def test_reference_checks_feasibility_before_improving_direction(self):
        self.assertEqual(reference((0, -1), [(3, 0, 1, "E"), (1, 0, 0, "L")]),
                         ("infeasible", None))

    def test_both_cold_starts_against_exact_reference(self):
        for algorithm in ("primal", "dual"):
            with self.subTest(algorithm=algorithm), tempfile.TemporaryDirectory() as directory:
                report = run(self.binary, Path(directory), algorithm=algorithm)
                self.assertEqual(report["input_sha256"], COHORT_SHA256)
                self.assertEqual(report["failures"], [])
                self.assertEqual(report["verified"], {"infeasible": 305, "optimal": 125, "unbounded": 70})

    def test_signed_variants_preserve_the_exact_lp_outcome(self):
        variants = signed_cases()
        for costs, rows, _ in cases():
            expected = reference(costs, rows)
            for i, (a, b, rhs, sense) in enumerate(rows):
                if sense == "E" or not rhs:
                    continue
                objective, signed, _ = next(variants)
                self.assertEqual(objective, costs)
                self.assertEqual(signed[i], (-a, -b, -rhs, {"L": "G", "G": "L"}[sense]))
                self.assertEqual(signed[:i] + signed[i+1:], rows[:i] + rows[i+1:])
                self.assertEqual(reference(objective, signed), expected)
        self.assertIsNone(next(variants, None))

    def test_both_cold_starts_on_signed_variants(self):
        for algorithm in ("primal", "dual"):
            with self.subTest(algorithm=algorithm), tempfile.TemporaryDirectory() as directory:
                report = run(self.binary, Path(directory), cohort=signed_cases, algorithm=algorithm)
                self.assertEqual(report["input_sha256"], SIGNED_SHA256)
                self.assertEqual(report["failures"], [])
                self.assertEqual(report["verified"], {"infeasible": 620, "optimal": 169, "unbounded": 88})
