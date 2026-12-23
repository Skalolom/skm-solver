"""Measure and replay paired primal and dual cold starts on pinned MPS files."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

from documented_application import import_mps, require, sha
from mps_solution import TOL
from run_mps_benchmark import COUNTS, ROOT, build, check_counts, check_run, pinned_cases
from run_reoptimization_benchmark import invoke, validate_pair

ALGORITHMS = ("primal", "dual")
REPEATS = 3


def measure(binary, path):
    sample = {}
    for algorithm in ALGORITHMS:
        status, metrics, solution = invoke(
            binary, "--benchmark-mps", "--basis=eta", "--algorithm=" + algorithm, path)
        sample[algorithm] = dict(metrics, status=status, solution=solution)
    return sample


def check(original, reference, sample):
    checks = {}
    for algorithm in ALGORITHMS:
        run = sample[algorithm]
        require(run["algorithm"] == algorithm, "wrong cold start algorithm")
        require(run["basis_mode"] == "eta", "wrong basis mode")
        pivots = run["pivots"]
        phase_one = run["phase_one_pivots"]
        require(type(pivots) is int and type(phase_one) is int
                and run["eta_phase_one"] <= phase_one <= pivots - run["eta_phase_two"],
                "inconsistent phase pivot counts")
        require(run["solve_ns"] <= run["checked_solve_ns"] <= run["end_to_end_ns"],
                "invalid checked solve time")
        if algorithm == "primal":
            require(not run["dual_phase_one"] and not run["prices"], "unexpected dual result")
        else:
            needs_phase_one = any(float.fromhex(c) < 0 for c in original["model"]["c"])
            require(run["dual_phase_one"] == needs_phase_one, "wrong dual initialization")
            require(needs_phase_one or not run["phase_one_pivots"], "unexpected Phase I pivots")
        if run["status"] == "optimal":
            checks[algorithm] = check_run(original, reference, run["solution"], run, "eta")
            require(checks[algorithm]["pivots"] == pivots, "wrong reported pivots")
        else:
            require(run["status"].startswith("numerical failure") and not run["solution"],
                    f"unexpected {algorithm} outcome: {run['status']}")
            check_counts("eta", pivots, run)
        checks[algorithm + "_lu"] = sum(run[key] for key in COUNTS)

    if "dual" in checks:
        # Either optimum can use a different point. Reprice both against
        # the dual cold start's multipliers on the unmodified input.
        pair = validate_pair(original, sample["dual"]["solution"], sample["primal"]["solution"],
                             sample["dual"]["prices"])
        checks["max_dual_violation"] = pair["max_dual_violation"]
        checks["dual_objective"] = pair["dual_objective"]
        for algorithm, key in (("dual", "warm"), ("primal", "cold")):
            if key in pair:
                checks[algorithm]["gap"] = pair[key]["error_vs_reference"]
    return checks


def record(output, machine):
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", __file__,
                    "scripts/run_reoptimization_benchmark.py"], cwd=ROOT, check=True)
    binary, metadata = build(machine)
    output.mkdir(parents=True, exist_ok=False)
    report = dict(metadata=metadata, started=datetime.now(timezone.utc).isoformat(),
                  repeats=REPEATS, tolerance=TOL, cases={})
    for path, reference in pinned_cases():
        original = import_mps(path)
        row = dict(input_sha256=sha(path), reference=reference, samples=[])
        report["cases"][path.stem.upper()] = row
        for index in range(REPEATS):
            sample = measure(binary, path)
            row["samples"].append(sample)
            print(path.stem, index + 1, *(sample[a]["status"] for a in ALGORITHMS), flush=True)
            try:
                sample["checks"] = check(original, reference, sample)
            finally:
                # Preserve raw outputs even if verification rejects a result.
                (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


def verify(output):
    report = json.loads((output / "report.json").read_text())
    require(report["repeats"] == REPEATS and report["tolerance"] == TOL, "wrong protocol")
    cohort = list(pinned_cases())
    require(set(report["cases"]) == {p.stem.upper() for p, _ in cohort}, "wrong cohort")
    for path, reference in cohort:
        row = report["cases"][path.stem.upper()]
        require(row["input_sha256"] == sha(path) and row["reference"] == reference, "input changed")
        require(len(row["samples"]) == REPEATS, "wrong sample count")
        original = import_mps(path)
        for sample in row["samples"]:
            require(sample["checks"] == check(original, reference, sample), "changed checks")
        print(path.stem, "verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--machine")
    action.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        verify(args.output)
    else:
        record(args.output, args.machine)
