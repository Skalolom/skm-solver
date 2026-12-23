"""Measure and replay dual RHS reoptimization on the pinned Netlib cohort."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import tempfile

from documented_application import import_mps, require, sha
from mps_solution import TOL, parse_solution, validate_solution
from run_mps_benchmark import ROOT, build, pinned_cases


def validate_pair(original, warm, cold, prices):
    """Check both optima against the same dual vector in original coordinates."""
    model = original["model"]
    require(len(prices) == len(model["rows"]) and all(map(math.isfinite, prices)), "invalid prices")
    number = lambda value: Fraction(float.fromhex(value))
    reduced = list(map(number, model["c"]))
    dual = worst = Fraction(0)
    for row, y in zip(model["rows"], map(Fraction, prices), strict=True):
        side = row["lower" if y > 0 else "upper"]
        require(side is not None or not y, "wrong row price sign")
        if y:
            dual += y * number(side)
            for j, a in row["a"]:
                reduced[j] -= y * number(a)
    for r, bounds in zip(reduced, model["bounds"], strict=True):
        side = bounds[0 if r > 0 else 1]
        if side is None:
            worst = max(worst, abs(r))
        else:
            dual += r * number(side)
    require(worst <= TOL, "dual violation")
    checks = {"max_dual_violation": float(worst), "dual_objective": float(dual)}
    for label, output in (("warm", warm), ("cold", cold)):
        checks[label] = validate_solution(original, *parse_solution(output), dual)
    require(abs(checks["warm"]["objective"] - checks["cold"]["objective"]) <= TOL,
            "objectives disagree")
    return checks


# Pin the first RHS change explicitly. The two extra reductions contradict
# the fixed KIN1..T1 lower bound and test classification separately.
CHANGES = {
    "AFIRO": ("X50", "279"),
    "SC50B": ("ROW00001", "270"),
    "ADLITTLE": ("....02", "47.34"),
    "STANDATA": ("LY....T1", "1.1"),
    "STANDMPS": ("LY....T1", "1.1"),
}
REPEATS = 3


def scenarios(directory):
    for path, _ in pinned_cases():
        name = path.stem.upper()
        row, value = CHANGES[name]
        lines = path.read_text().splitlines()
        i = lines.index("RHS") + 1
        cells = lines[i].split()
        require(cells[1] == row, "unexpected RHS ordering")
        for rhs in ([value, "0.9"] if row == "LY....T1" else [value]):
            key = name if rhs == value else name + "-infeasible"
            cells[2] = rhs
            lines[i] = " " + " ".join(cells)
            changed = directory / (key + ".mps")
            changed.write_text("\n".join(lines) + "\n", newline="\n")
            yield key, path, changed


def infeasible_by_bounds(original):
    """Independently prove an upper row impossible from original variable bounds."""
    model = original["model"]
    for row in model["rows"]:
        if row["upper"] is None:
            continue
        minimum = Fraction(0)
        for j, text in row["a"]:
            a = Fraction(float.fromhex(text))
            bound = model["bounds"][j][int(a < 0)]
            if bound is None:
                break
            minimum += a * Fraction(float.fromhex(bound))
        else:
            if minimum > Fraction(float.fromhex(row["upper"])):
                return True
    return False


def invoke(binary, *args):
    run = subprocess.run([binary, *args], cwd=ROOT, capture_output=True, text=True)
    metrics, *errors = run.stderr.splitlines()
    data = json.loads(metrics)
    if run.returncode == 0:
        require(not errors and run.stdout, "invalid optimal output")
        return "optimal", data, run.stdout
    require(run.returncode == 1 and not run.stdout and len(errors) == 1, run.stderr)
    return errors[0].removeprefix(str(args[-1]) + ": "), data, ""


def measure_pair(binary, source, changed):
    warm, stats, solution = invoke(binary, "--reoptimize-mps", "--basis=eta", source, changed)
    cold, control, reference = invoke(binary, "--benchmark-mps", "--basis=eta", changed)
    control["lu"] = sum(control[k] for k in ("initial_lu", "refactor_lu", "auxiliary_lu"))
    return dict(initial=stats["initial"], warm=stats["warm"], cold=control,
                warm_status=warm, cold_status=cold, prices=stats["prices"],
                solution=solution, reference=reference)


def check(original, sample):
    for stage in ("initial", "warm", "cold"):
        for key in ("pivots", "lu", "solve_ns"):
            v = sample[stage][key]
            require(type(v) is int and v >= 0, f"invalid {stage} {key}")
    infeasible = infeasible_by_bounds(original)
    for stage, key in (("warm", "solution"), ("cold", "reference")):
        status = sample[stage + "_status"]
        if status == "optimal":
            require(not infeasible, "optimum on a contradictory row")
            pivots = parse_solution(sample[key])[0][3]
            require(pivots == f"pivots={sample[stage]['pivots']}", "wrong pivot count")
        else:
            require(not sample[key], "unexpected solution on failure")
            require((status == "infeasible" and infeasible) or status.startswith("numerical failure"),
                    f"unverified {stage} outcome: {status}")
    if sample["warm_status"] == sample["cold_status"] == "optimal":
        return validate_pair(original, sample["solution"], sample["reference"], sample["prices"])
    return {"infeasible_by_bounds": infeasible}


def run(output, machine):
    if machine:
        subprocess.run(["git", "diff", "--quiet", "HEAD", "--", __file__], check=True)
        binary, metadata = build(machine)
        output.mkdir(parents=True, exist_ok=False)
        report = dict(metadata=metadata, started=datetime.now(timezone.utc).isoformat(),
                      repeats=REPEATS, tolerance=TOL, cases={})
    else:
        report = json.loads((output / "report.json").read_text())
        require(report["repeats"] == REPEATS and report["tolerance"] == TOL, "wrong protocol")
    with tempfile.TemporaryDirectory() as directory:
        cases = list(scenarios(Path(directory)))
        if not machine:
            require(set(report["cases"]) == {k for k, _, _ in cases}, "wrong cohort")
        for name, source, changed in cases:
            original = import_mps(changed)
            if machine:
                row = dict(input_sha256=sha(source), changed_sha256=sha(changed), samples=[])
                report["cases"][name] = row
                for index in range(REPEATS):
                    sample = measure_pair(binary, source, changed)
                    row["samples"].append(sample)
                    print(name, index + 1, sample["warm_status"], sample["cold_status"], flush=True)
                # Retain the actual outputs before validation, including failures.
                (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
            row = report["cases"][name]
            require(row["input_sha256"] == sha(source) and row["changed_sha256"] == sha(changed),
                    "input changed")
            require(len(row["samples"]) == REPEATS, "wrong sample count")
            for sample in row["samples"]:
                checks = check(original, sample)
                if machine:
                    sample["checks"] = checks
                else:
                    require(sample["checks"] == checks, "changed validation metrics")
            print(name, "verified", flush=True)
    if machine:
        (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--machine")
    action.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    run(args.output, args.machine)
