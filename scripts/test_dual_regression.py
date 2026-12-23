"""Public checks for the two-variable dual cold start regression suite."""
from collections import Counter
import hashlib
from pathlib import Path
import tempfile
import unittest

from run_dual_regression import COHORT_SHA256, cases, check, reference, run
from run_mps_benchmark import build_binary


class DualRegressionTests(unittest.TestCase):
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
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tie.mps"
            path.write_text("NAME TIE\nROWS\n N COST\n L CAP\nCOLUMNS\n X COST -1 CAP 1\n"
                            " Y COST -1 CAP 1\nRHS\n R CAP 2\nENDATA\n")
            header = "TIE rows=1 variables=2 pivots=1\nobjective=-2\n"
            for point in ["X 2\nY 0\n", "X 0\nY 2\n"]:
                check(path, "optimal", -2, "optimal", metrics, header + point)
            for change in [dict(algorithm="primal"), dict(basis_mode="full"), dict(prices=[0.])]:
                with self.assertRaises(ValueError):
                    check(path, "optimal", -2, "optimal", metrics | change, header + "X 1\nY 1\n")

    def test_reference_checks_feasibility_before_improving_direction(self):
        self.assertEqual(reference((0, -1), [(3, 0, 1, "E"), (1, 0, 0, "L")]),
                         ("infeasible", None))

    def test_dual_cold_starts_against_exact_reference(self):
        binary = build_binary(["cargo", "build", "--locked", "--message-format=json-render-diagnostics"])
        with tempfile.TemporaryDirectory() as directory:
            report = run(binary, Path(directory))
            self.assertEqual(report["failures"], [])
            self.assertEqual(report["verified"], {"infeasible": 305, "optimal": 125, "unbounded": 70})
