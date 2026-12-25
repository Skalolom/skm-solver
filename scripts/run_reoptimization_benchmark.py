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
from mps_cli import invoke
from mps_solution import TOL, parse_solution, validate_solution
from run_mps_benchmark import ROOT, build, pinned_cases


def number(value):
    return Fraction(float.fromhex(value))


def implied_caps(model):
    """Propagate upper bounds using exact arithmetic on the changed rows."""
    caps = [number(hi) if hi else None for _, hi in model["bounds"]]
    if any(not lo or number(lo) < 0 for lo, _ in model["bounds"]):
        return caps
    for _ in range(2):
        for row in model["rows"]:
            for key, sign in (("upper", 1), ("lower", -1)):
                if row[key] is None:
                    continue
                rhs = sign * number(row[key])
                entries = [(j, sign * number(v)) for j, v in row["a"]]
                if any(a < 0 and caps[j] is None for j, a in entries):
                    continue
                rhs -= sum(a * caps[j] for j, a in entries if a < 0)
                for j, a in entries:
                    if a > 0 and (caps[j] is None or caps[j] * a > rhs):
                        caps[j] = rhs / a
    return caps


def free_residual_bound(model, j, residual):
    """Bound residual * x from rows involving only x, using exact fractions."""
    candidates = []
    for row in model["rows"]:
        terms = [(k, number(v)) for k, v in row["a"] if number(v)]
        if len(terms) != 1 or terms[0][0] != j:
            continue
        factor = residual / terms[0][1]
        side = row["lower" if factor > 0 else "upper"]
        if side is not None:
            candidates.append(factor * number(side))
    return max(candidates, default=None)


def dual_terms(model, prices):
    reduced = list(map(number, model["c"]))
    dual = Fraction(0)
    for row, y in zip(model["rows"], prices, strict=True):
        side = row["lower" if y > 0 else "upper"]
        require(side is not None or not y, "wrong row price sign")
        if y:
            dual += y * number(side)
            for j, a in row["a"]:
                reduced[j] -= y * number(a)
    return dual, reduced


def minimizing_endpoint(bounds, reduced_cost):
    lower, upper = bounds
    return lower if reduced_cost > 0 else upper


def fractional_dual_bound(model, prices):
    """Reconstruct each price independently and verify the full bound exactly."""
    fractions = [Fraction(y).limit_denominator(128) for y in prices]
    require(all(float(p) == y for p, y in zip(fractions, prices)), "unbounded dual residual")
    dual, reduced = dual_terms(model, fractions)
    for r, bounds in zip(reduced, model["bounds"], strict=True):
        if r:
            side = minimizing_endpoint(bounds, r)
            require(side is not None, "unbounded dual residual")
            dual += r * number(side)
    return dual


def validate_pair(original, warm, cold, prices):
    """Check both optima against the same dual vector in original coordinates."""
    model = original["model"]
    require(len(prices) == len(model["rows"]) and all(map(math.isfinite, prices)), "invalid prices")
    dual, reduced = dual_terms(model, map(Fraction, prices))
    caps = implied_caps(model)
    worst = free_correction = Fraction(0)
    needs_fractional_bound = False
    for j, (r, bounds) in enumerate(zip(reduced, model["bounds"], strict=True)):
        if not r:
            continue
        if all(side is None for side in bounds):
            worst = max(worst, abs(r))
            require(abs(r) <= TOL, "nonzero reduced cost for free variable")
            correction = free_residual_bound(model, j, r)
            if correction is None:
                needs_fractional_bound = True
            else:
                free_correction += correction
            continue
        side = minimizing_endpoint(bounds, r)
        if side is None:
            worst = max(worst, abs(r))
            require(r < 0 and caps[j] is not None, "unbounded dual residual")
            dual += r * caps[j]
        else:
            dual += r * number(side)
    require(worst <= TOL, "dual violation")
    corrected = dual + free_correction if free_correction else None
    if needs_fractional_bound:
        corrected = fractional_dual_bound(model, prices)

    def check_point(solution):
        parsed = parse_solution(solution)
        result = validate_solution(original, *parsed, dual, corrected_bound=corrected)
        # A small gap alone cannot identify the correct end of a narrow
        # interval. A material reduced cost requires its minimizing bound
        # to be active, including at a different optimum from the other run.
        for name, r, bounds in zip(original["column_names"], reduced, model["bounds"], strict=True):
            if abs(r) <= TOL:
                continue
            side = minimizing_endpoint(bounds, r)
            require(side is not None and abs(Fraction(parsed[2][name]) - number(side)) <= TOL,
                    f"wrong reduced cost at {name}")
        return result

    checks = {"max_dual_violation": float(worst), "dual_objective": float(dual)}
    checks["warm"] = check_point(warm)
    if cold:
        checks["cold"] = check_point(cold)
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


def minimum_row_activity(row, bounds):
    """Exact minimum over the original variable bounds, or None if unbounded."""
    minimum = Fraction(0)
    for j, text in row["a"]:
        a = Fraction(float.fromhex(text))
        if not a:
            continue
        bound = bounds[j][int(a < 0)]
        if bound is None:
            return None
        minimum += a * Fraction(float.fromhex(bound))
    return minimum


def infeasible_by_bounds(original):
    """Independently prove an upper row impossible from original variable bounds."""
    model = original["model"]
    for row in model["rows"]:
        if row["upper"] is None:
            continue
        minimum = minimum_row_activity(row, model["bounds"])
        if minimum is not None and minimum > Fraction(float.fromhex(row["upper"])):
            return True
    return False


def measure_pair(binary, source, changed):
    warm, stats, solution = invoke(binary, "--reoptimize-mps", "--basis=eta", source, changed)
    require(not warm.startswith("initial solve: "), warm)
    cold, control, reference = invoke(binary, "--benchmark-mps", "--basis=eta", changed)
    control["lu"] = sum(control[k] for k in ("initial_lu", "refactor_lu", "auxiliary_lu"))
    return dict(initial=stats["initial"], warm=stats["warm"], cold=control,
                initial_and_warm_ns=stats["end_to_end_ns"],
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
    if sample["warm_status"] == "optimal":
        return validate_pair(original, sample["solution"], sample["reference"], sample["prices"])
    if sample["cold_status"] == "optimal":
        # No dual vector survived. Check every primal value and the printed
        # objective, making the missing optimality comparison explicit.
        parsed = parse_solution(sample["reference"])
        return dict(cold=validate_solution(original, *parsed, parsed[1]), dual_verified=False)
    return {"infeasible_by_bounds": infeasible}


def record(output, machine):
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", __file__], check=True)
    binary, metadata = build(machine)
    output.mkdir(parents=True, exist_ok=False)
    report = dict(metadata=metadata, started=datetime.now(timezone.utc).isoformat(),
                  repeats=REPEATS, tolerance=TOL, cases={})
    path = output / "report.json"
    with tempfile.TemporaryDirectory() as directory:
        for name, source, changed in scenarios(Path(directory)):
            original = import_mps(changed)
            row = dict(input_sha256=sha(source), changed_sha256=sha(changed), samples=[])
            report["cases"][name] = row
            for index in range(REPEATS):
                sample = measure_pair(binary, source, changed)
                row["samples"].append(sample)
                print(name, index + 1, sample["warm_status"], sample["cold_status"], flush=True)
                # Retain actual outputs even if a validation check fails.
                try:
                    sample["checks"] = check(original, sample)
                finally:
                    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


def verify(output):
    report = json.loads((output / "report.json").read_text())
    require(report["repeats"] == REPEATS and report["tolerance"] == TOL, "wrong protocol")
    with tempfile.TemporaryDirectory() as directory:
        cases = list(scenarios(Path(directory)))
        require(set(report["cases"]) == {k for k, _, _ in cases}, "wrong cohort")
        for name, source, changed in cases:
            original = import_mps(changed)
            row = report["cases"][name]
            require(row["input_sha256"] == sha(source) and row["changed_sha256"] == sha(changed),
                    "input changed")
            require(len(row["samples"]) == REPEATS, "wrong sample count")
            for sample in row["samples"]:
                require(sample["checks"] == check(original, sample), "changed validation metrics")
            print(name, "verified", flush=True)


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
