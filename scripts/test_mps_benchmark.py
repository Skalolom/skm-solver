"""Public MPS benchmark interface and retained solution checks."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


class BenchmarkTests(unittest.TestCase):
    def run_file(self, model, command="--benchmark-mps", *options):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probe.mps"
            path.write_text(model)
            return subprocess.run(
                ["cargo", "run", "--quiet", "--locked", "--", command, *options, path],
                capture_output=True, text=True,
            )

    def metrics(self, result):
        records = [json.loads(line) for line in result.stderr.splitlines() if line.startswith("{")]
        self.assertEqual(len(records), 1, result.stderr)
        return records[0]

    def check_counts(self, row, expected):
        self.assertEqual((row["initial_lu"], row["refactor_lu"], row["auxiliary_lu"]), expected)

    def test_measurement_preserves_solution_and_counts_phase_transition(self):
        model = ("NAME FIX\nROWS\n N COST\n E SUM\nCOLUMNS\n X SUM 1 COST 1\n"
                 "RHS\n R SUM 2\nENDATA\n")
        normal = self.run_file(model, "--solve-mps")
        measured = self.run_file(model)
        self.assertEqual(normal.returncode, 0, normal.stderr)
        self.assertEqual(measured.returncode, 0, measured.stderr)
        self.assertEqual(measured.stdout, normal.stdout)
        control = self.run_file(model, "--benchmark-mps", "--basis=full")
        self.assertEqual(control.returncode, 0, control.stderr)
        self.assertEqual(control.stdout, normal.stdout)
        self.check_counts(self.metrics(control), (1, 2, 0))
        self.assertNotIn("initial_lu", normal.stderr)
        self.assertIn("pivots=1", measured.stdout)
        row = self.metrics(measured)
        # One exchange in Phase I, then Phase II starts on the same basis.
        self.check_counts(row, (1, 2, 0))
        for key in ("load_ns", "parse_import_ns", "solve_ns"):
            self.assertGreaterEqual(row[key], 0)

    def test_explicit_cold_start_algorithms(self):
        from mps_solution import parse_solution

        model = ("NAME BOTH\nROWS\n N COST\n L CAP\n G NEED\nCOLUMNS\n"
                 " X CAP 1 COST -2\n Y NEED 1 COST 3\nRHS\n R CAP 4 NEED 2\nENDATA\n")
        for algorithm in ("dual", "primal"):
            run = self.run_file(model, "--benchmark-mps", "--basis=eta", "--algorithm=" + algorithm)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertAlmostEqual(parse_solution(run.stdout)[1], -2., delta=1e-7)
            row = self.metrics(run)
            self.assertEqual(row["algorithm"], algorithm)
            if algorithm == "dual":
                for actual, expected in zip(row["prices"], [-2., 3.], strict=True):
                    self.assertAlmostEqual(actual, expected, delta=1e-7)
                self.assertGreater(row["phase_one_pivots"], 0)
                self.assertGreater(row["pivots"], row["phase_one_pivots"])
        self.assertEqual(self.run_file(model, "--solve-mps", "--algorithm=other").returncode, 2)

    def test_cold_comparison_rejects_a_primal_run_as_dual(self):
        from documented_application import import_mps
        from run_dual_cold_benchmark import check, measure
        from run_mps_benchmark import build_binary, pinned_cases

        binary = build_binary(["cargo", "build", "--locked", "--message-format=json-render-diagnostics"])
        path, reference = next(pinned_cases())
        original = import_mps(path)
        sample = measure(binary, path)
        self.assertLessEqual(check(original, reference, sample)["max_dual_violation"], 1e-7)
        actual = sample["dual"]
        sample["dual"] = dict(actual, phase_one_pivots=0)
        with self.assertRaisesRegex(ValueError, "phase"):
            check(original, reference, sample)
        sample["dual"] = sample["primal"]
        with self.assertRaisesRegex(ValueError, "algorithm"):
            check(original, reference, sample)

    def test_inconclusive_dual_phase_one_is_not_unbounded(self):
        model = ("NAME TINY\nROWS\n N COST\n L A\n L B\nCOLUMNS\n"
                 " X A 1e-14 B 1\n X COST -1\nRHS\n R A 1 B 2\nENDATA\n")
        run = self.run_file(model, "--benchmark-mps", "--algorithm=dual")
        self.assertEqual(run.returncode, 1)
        self.assertFalse(run.stdout)
        self.assertIn("numerical failure", run.stderr)
        self.assertTrue(self.metrics(run)["dual_phase_one"])

    def test_eta_updates_in_both_phases(self):
        model = ("NAME BOTH\nROWS\n N COST\n E FIX\n L CAP\nCOLUMNS\n"
                 " X FIX 1\n Y CAP 1 COST -1\nRHS\n R FIX 2 CAP 3\nENDATA\n")
        result = self.run_file(model, "--benchmark-mps", "--basis=eta")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, self.run_file(model, "--solve-mps", "--basis=full").stdout)
        row = self.metrics(result)
        self.assertEqual(row["basis_mode"], "eta")
        self.assertEqual((row["eta_phase_one"], row["eta_phase_two"]), (1, 1))
        self.assertEqual(row["verification_lu"], 2)
        self.check_counts(row, (1, 2, 0))

    def test_artificial_cleanup_and_deferred_objective_exchange(self):
        from mps_solution import parse_solution

        # -X = 0 leaves a zero artificial after the Phase I price scan.
        # Y has a tiny negative reduced cost but permits a long step.
        model = ("NAME DEFER\nROWS\n N COST\n E FIX\n L CAP\nCOLUMNS\n"
                 " X FIX -1\n Y CAP 1 COST -5e-10\nRHS\n R FIX 0 CAP 1e9\nENDATA\n")
        for mode in ("full", "eta"):
            result = self.run_file(model, "--benchmark-mps", "--basis=" + mode)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("pivots=2", result.stdout)
            self.assertAlmostEqual(parse_solution(result.stdout)[1], -0.5, delta=1e-9)
            row = self.metrics(result)
            self.assertEqual(row["eta_phase_one"], int(mode == "eta"))
            self.assertEqual(row["eta_phase_two"], int(mode == "eta"))

    def test_unrecoverable_objective_overflow_reports_numerical_failure(self):
        model = ("NAME OVERFLOW\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                 " X CAP 1 COST -1e200\nRHS\n R CAP 1e200\nENDATA\n")
        for algorithm in ("primal", "dual"):
            result = self.run_file(model, "--benchmark-mps", "--basis=eta", "--algorithm=" + algorithm)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            if algorithm == "primal":
                self.assertEqual(self.metrics(result)["solve_lu"], 1)
            self.assertIn("numerical failure: nonfinite objective", result.stderr)

    def test_eta_counts_reconcile_with_pivots_and_recoveries(self):
        from run_mps_benchmark import check_counts

        sample = dict(basis_mode="eta", initial_lu=1, refactor_lu=5, auxiliary_lu=0,
                      eta_phase_one=7, eta_phase_two=2, limit_lu=1, replacement_lu=1,
                      solve_lu=1, verification_lu=2)
        check_counts("eta", 11, sample)
        for key in ("eta_phase_one", "limit_lu", "replacement_lu", "solve_lu", "verification_lu"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_counts("eta", 11, {**sample, key: sample[key] - 1})

    def test_auxiliary_lu_for_unbounded_ray_is_separate(self):
        # The rounded point (1/3, 0) needs an alternate basis to verify (1, 2).
        result = self.run_file("NAME RAY\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                               " X FIX 3\n Y FIX -1 COST -1\nRHS\n R FIX 1\nENDATA\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(": unbounded", result.stderr)
        row = self.metrics(result)
        self.check_counts(row, (1, 2, 1))

    def test_all_fixed_model_needs_no_lu(self):
        result = self.run_file("NAME FIXED\nROWS\n N COST\n E SUM\nCOLUMNS\n"
                               " X SUM 1 COST 1\nRHS\n R SUM 2\nBOUNDS\n FX B X 2\nENDATA\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = self.metrics(result)
        self.check_counts(row, (0, 0, 0))

    def test_report_retains_unsolved_model_and_continues(self):
        from run_mps_benchmark import build_binary, record_cohort

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            bad = output / "ray.mps"
            bad.write_text("NAME RAY\nROWS\n N COST\n E FIX\nCOLUMNS\n"
                           " X FIX 3\n Y FIX -1 COST -1\nRHS\n R FIX 1\nENDATA\n")
            good = output / "bound.mps"
            good.write_text("NAME BOUND\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                            " X CAP 1 COST -1\nRHS\n R CAP 2\nENDATA\n")
            # Exercise the real CLI with the same dev profile as the other tests.
            binary = build_binary(["cargo", "build", "--locked", "--message-format=json-render-diagnostics"])
            cohort = [(bad, 0), (good, -2)]
            with self.assertRaisesRegex(ValueError, "RAY"):
                record_cohort(output, binary, {}, cohort)
            rows = json.loads((output / "report.json").read_text())["models"]
            self.assertEqual(rows["RAY"]["outcome"], "unsolved")
            self.assertIn("unbounded", rows["RAY"]["failure"])
            self.assertEqual(rows["BOUND"]["outcome"], "optimal")

    def test_replay_rejects_changed_lu_count(self):
        import shutil
        from run_mps_benchmark import ARCHIVE, verify

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "copy"
            shutil.copytree(ARCHIVE / "mps-baseline-v1", output)
            path = output / "report.json"
            report = json.loads(path.read_text())
            report["models"]["AFIRO"]["samples"][1]["refactor_lu"] -= 1
            path.write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, "LU"):
                verify(output)

    def test_warmup_excluded_from_all_timing_summaries(self):
        from run_mps_benchmark import summarize

        samples = [dict(load_ns=x, parse_import_ns=2*x, solve_ns=3*x, end_to_end_ns=7*x)
                   for x in (100, 8, 3, 5)]
        stats = summarize(samples, warmups=1)
        for key, factor in (("load_ns", 1), ("parse_import_ns", 2),
                            ("solve_ns", 3), ("end_to_end_ns", 7)):
            self.assertEqual(stats[key], dict(min=3*factor, median=5*factor, max=8*factor))

    def test_validate_recorded_solution_against_original_model(self):
        from documented_application import import_mps
        from mps_solution import parse_solution, validate_solution

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bound.mps"
            path.write_text("NAME BOUND\nROWS\n N COST\n L CAP\nCOLUMNS\n"
                            " X CAP 1 COST -1\n Y CAP 1\nRHS\n R CAP 2\nENDATA\n")
            original = import_mps(path)
        header = "BOUND  rows=1  variables=2  pivots=1\nobjective=-2  max_primal_violation=0\n"
        valid = header + "Y 0\nX 2\n"
        checks = validate_solution(original, *parse_solution(valid), -2)
        self.assertAlmostEqual(checks["objective"], -2, delta=1e-7)
        self.assertAlmostEqual(checks["max_violation"], 0, delta=1e-7)
        for text in (header + "X 2\n", valid + "Y 0\n", header + "X 2\nZ 0\n",
                     header + "X 2\nY nan\n", header + "X 2\nY 1\n",
                     header + "X 2\nY -1\n", header + "X 1\nY 0\n",
                     valid.replace("objective=-2", "objective=0")):
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_solution(original, *parse_solution(text), -2)
        with self.assertRaises(ValueError):
            validate_solution(original, *parse_solution(valid), -1)


if __name__ == "__main__":
    unittest.main()
