"""Measure the five archived LPs, or independently recheck a saved run."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import time

from documented_application import import_mps, require, sha
from mps_solution import TOL, parse_solution, validate_solution

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs/benchmarks"
# Same input bytes and reference objectives as the MPS regression suite.
CASES = {
    "AFIRO": ("mathematical-benchmark-v1", -464.7531428571428,
              "04992b87e57e57c1c417c96b846833bfa12e055eeaa623f043c45fc773b5be41"),
    "SC50B": ("application-evidence-v1", -70.0,
              "bfc47ffcf8f037552130a75142a203dc768d82d15c3b7b9f718c444ffa472f15"),
    "ADLITTLE": ("application-evidence-v1", 225494.9631623805,
                 "db211f7bf735518a246a2a0e385ec51abc09cd601da7ae50d6c3fe083cb6f94b"),
    "STANDATA": ("documented-application-v1", 1257.6995,
                 "a513e8587cb8d72ac1f6fb07b33642a212f55646fb2c04521cdfd04b959c6fb1"),
    "STANDMPS": ("documented-application-v1", 1406.0175,
                 "93bd6bc6251b7fee0f943e1c69a7b7e836b4b34e4c011c1a871be66a1cb7e00d"),
}
WARMUPS, REPEATS = 1, 3
TIMES = ("load_ns", "parse_import_ns", "solve_ns", "end_to_end_ns")
COUNTS = ("initial_lu", "refactor_lu", "auxiliary_lu")
ETA_COUNTS = ("eta_phase_one", "eta_phase_two", "limit_lu", "replacement_lu",
              "solve_lu", "verification_lu")


def summarize(samples, warmups):
    summary = {}
    for key in TIMES:
        values = [sample[key] for sample in samples[warmups:]]
        summary[key] = dict(min=min(values), median=median(values), max=max(values))
    return summary


def pinned_cases():
    for name, (directory, optimum, digest) in CASES.items():
        path = ARCHIVE / directory / (name.lower() + ".mps")
        require(sha(path) == digest, f"{name}: input changed")
        yield path, optimum


def build_binary(command):
    # Cargo may use a target triple subdirectory even for native builds.
    messages = subprocess.check_output(command, cwd=ROOT, text=True)
    artifacts = (json.loads(line) for line in messages.splitlines())
    binary, = (Path(msg["executable"]) for msg in artifacts
               if msg["reason"] == "compiler-artifact" and msg["target"]["name"] == "skm-solver"
               and msg["executable"])
    return binary


def build(machine):
    def output(*args):
        return subprocess.check_output(args, cwd=ROOT, text=True).strip()

    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "src", "Cargo.toml", "Cargo.lock",
                    "scripts/run_mps_benchmark.py", "scripts/mps_solution.py",
                    "scripts/documented_application.py"], cwd=ROOT, check=True)
    command = ["cargo", "build", "--release", "--locked", "--target-dir", "target",
               "--message-format=json-render-diagnostics"]
    binary = build_binary(command)
    return binary, dict(revision=output("git", "rev-parse", "HEAD"), machine=machine,
                        platform=platform.platform(), rustc=output("rustc", "-Vv"),
                        cargo=output("cargo", "-V"), python=platform.python_version(),
                        build=command, target=os.environ.get("CARGO_BUILD_TARGET"),
                        binary_sha256=sha(binary), lock_sha256=sha(ROOT / "Cargo.lock"),
                        overrides={key: val for key, val in os.environ.items()
                                   if key.startswith(("CARGO_PROFILE_RELEASE_", "RUSTFLAGS",
                                                      "CARGO_ENCODED_RUSTFLAGS"))})


def measure(binary, path, basis):
    command = [binary, "--benchmark-mps", f"--basis={basis}", path]
    start = time.perf_counter_ns()
    run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    elapsed = time.perf_counter_ns() - start
    return run, elapsed


def check_run(original, optimum, stdout, sample):
    for key in TIMES + COUNTS:
        require(type(sample[key]) is int and sample[key] >= 0, f"invalid {key}")
    require(sum(sample[key] for key in TIMES[:3]) <= sample["end_to_end_ns"], "invalid timing")
    header, reported, named = parse_solution(stdout)
    checks = validate_solution(original, header, reported, named, optimum)
    key, value = header[3].split("=")
    require(key == "pivots" and int(value) >= 0, "missing pivot count")
    return dict(outcome="optimal", pivots=int(value), reported=reported, **checks)


def check_counts(basis, pivots, sample):
    """Reconcile completed factorizations with the two-phase solver's work."""
    if basis is None:  # Ticket 126 predates selectable modes.
        require("basis_mode" not in sample, "missing LU mode")
        basis = "full"
    else:
        require(basis in ("full", "eta") and sample.get("basis_mode") == basis, "wrong LU mode")
        for key in ETA_COUNTS:
            require(type(sample.get(key)) is int and sample[key] >= 0, f"invalid LU count {key}")
        if basis == "full":
            require(not any(sample[k] for k in ETA_COUNTS), "eta work in full LU control")
    if basis == "full":
        expected = pivots + 1  # Includes the Phase II restart.
    else:
        exchanges = sample["limit_lu"] + sample["replacement_lu"]
        require(sample["eta_phase_one"] + sample["eta_phase_two"] + exchanges == pivots,
                "inconsistent eta and LU pivot counts")
        expected = exchanges + sample["solve_lu"] + sample["verification_lu"]
    require(sample["initial_lu"] == 1 and sample["refactor_lu"] == expected,
            "inconsistent LU counts")


def record_cohort(output, binary, metadata, cohort, basis="full"):
    report = dict(metadata=metadata, basis_mode=basis, started_utc=datetime.now(timezone.utc).isoformat(),
                  warmups=WARMUPS, repeats=REPEATS, tolerance=TOL, models={})
    failed = []
    for path, optimum in cohort:
        original = import_mps(path)
        name = original["model_name"]
        samples = []
        solution = output / (name + ".txt")
        row = dict(input_sha256=sha(path), reference=optimum, samples=samples)
        report["models"][name] = row
        for i in range(WARMUPS + REPEATS):
            run, elapsed = measure(binary, path, basis)
            # All checks and file writes happen after the child has exited.
            try:
                require(run.returncode == 0, f"exit {run.returncode}: {run.stderr.strip()}")
                sample = dict(json.loads(run.stderr), end_to_end_ns=elapsed)
                result = check_run(original, optimum, run.stdout, sample)
                check_counts(basis, result["pivots"], sample)
                if i == 0:
                    solution.write_text(run.stdout)
                else:
                    require(run.stdout == solution.read_text(), "solution changed between runs")
            except (ValueError, KeyError, IndexError, TypeError) as error:
                failed.append(name)
                row.update(outcome="unsolved", failure=str(error), failed_end_to_end_ns=elapsed)
                break
            samples.append(sample)
            print(name, i + 1, sample["solve_ns"], "ns", flush=True)
        else:
            row.update(**result, solution_sha256=sha(solution), timings=summarize(samples, WARMUPS))
    (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    require(not failed, f"unsolved models: {', '.join(failed)}")


def benchmark(output, machine, basis):
    cohort = list(pinned_cases())
    binary, metadata = build(machine)
    output.mkdir(parents=True, exist_ok=False)
    record_cohort(output, binary, metadata, cohort, basis)


def verify(output):
    report = json.loads((output / "report.json").read_text())
    require(report["models"].keys() == CASES.keys(), "wrong cohort")
    require((report["warmups"], report["repeats"], report["tolerance"]) ==
            (WARMUPS, REPEATS, TOL), "wrong protocol")
    for path, optimum in pinned_cases():
        original = import_mps(path)
        name = original["model_name"]
        row = report["models"][name]
        require(row["outcome"] == "optimal", f"{name}: {row.get('failure')}")
        solution = output / (name + ".txt")
        require(sha(path) == row["input_sha256"], f"{name}: input mismatch")
        require(sha(solution) == row["solution_sha256"], f"{name}: solution mismatch")
        samples = row["samples"]
        require(len(samples) == WARMUPS + REPEATS, f"{name}: wrong sample count")
        require(row["timings"] == summarize(samples, WARMUPS), f"{name}: wrong summary")
        require(row["reference"] == optimum, f"{name}: wrong reference")
        stdout = solution.read_text()
        for sample in samples:
            result = check_run(original, optimum, stdout, sample)
            require(all(row[k] == v for k, v in result.items()), f"{name}: wrong solution metrics")
            check_counts(report.get("basis_mode"), result["pivots"], sample)
            require(all(sample.get(k) == samples[0].get(k) for k in COUNTS + ETA_COUNTS),
                    f"{name}: LU counts changed between runs")
        print(name, "verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--basis", choices=("full", "eta"), help="mode to measure (default full)")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--machine", help="hardware description for a new measurement")
    mode.add_argument("--verify", action="store_true", help="check saved solutions and summaries")
    args = parser.parse_args()
    if args.verify:
        if args.basis:
            parser.error("--verify reads the basis mode from the saved report")
        verify(args.output)
    else:
        benchmark(args.output, args.machine, args.basis or "full")
