"""Check dual cold starts on the original LPs or both algorithms on signed variants."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
from random import Random
import tempfile

from mps_cli import ROOT, build_binary, invoke, require
from mps_solution import TOL, parse_solution

EXPECTED = {"infeasible": 305, "optimal": 125, "unbounded": 70}
# Concatenated ASCII MPS records in generation order from ticket 129.
COHORT_SHA256 = "2cd46f81e5394f2f2ea673cd7ba508eff6bbf3e4cd5274c65292ebd3db9f651b"
SIGNED_EXPECTED = {"infeasible": 620, "optimal": 169, "unbounded": 88}
SIGNED_SHA256 = "da1b9570b0756d4dc521d1b0db4a0fb52067e9d0be97faf4ebedfec03963d361"


def render_mps(costs, rows):
    lines = ["NAME RANDOM", "ROWS", " N COST"]
    lines.extend(f" {sense} R{i}" for i, (_, _, _, sense) in enumerate(rows))
    lines.extend(["COLUMNS", f" X COST {costs[0]}", f" Y COST {costs[1]}"])
    for i, (a, b, _, _) in enumerate(rows):
        lines.extend([f" X R{i} {a}", f" Y R{i} {b}"])
    lines.append("RHS")
    lines.extend(f" RHS R{i} {rhs}" for i, (_, _, rhs, _) in enumerate(rows))
    return "\n".join(lines) + "\nENDATA\n"


def cases():
    """Preserve the Python 3.14 draw order and MPS records from ticket 129."""
    rng = Random(129)
    for _ in range(500):
        costs = rng.randint(-3, 3), rng.randint(-3, 3)
        rows = [(rng.randint(-4, 4), rng.randint(-4, 4), rng.randint(0, 6),
                 rng.choice("LGE")) for _ in range(rng.randint(1, 5))]
        yield costs, rows, render_mps(costs, rows)


def signed_cases():
    """Reverse one positive-RHS inequality at a time in input order."""
    for costs, rows, _ in cases():
        for i, (a, b, rhs, sense) in enumerate(rows):
            if sense != "E" and rhs > 0:
                signed = rows.copy()
                signed[i] = (-a, -b, -rhs, "G" if sense == "L" else "L")
                yield costs, signed, render_mps(costs, signed)


def vertices(rows):
    # Nonnegativity excludes lines, so every nonempty polyhedron here
    # has a vertex at the intersection of two independent boundaries.
    rows = rows + [(1, 0, 0, "G"), (0, 1, 0, "G")]
    for (a, b, r, _), (c, d, s, _) in combinations(rows, 2):
        det = a*d - b*c
        if not det:
            continue
        x, y = Fraction(r*d - b*s, det), Fraction(a*s - r*c, det)
        if all((sense == "L" or u*x + v*y >= rhs) and
               (sense == "G" or u*x + v*y <= rhs)
               for u, v, rhs, sense in rows):
            yield x, y


def reference(costs, rows):
    """Classify feasibility before searching for a strictly improving ray."""
    c, d = costs
    optimum = min((c*x + d*y for x, y in vertices(rows)), default=None)
    if optimum is None:
        return "infeasible", None
    # Any nonzero nonnegative ray can be scaled to x + y = 1.
    directions = [(a, b, 0, sense) for a, b, _, sense in rows] + [(1, 1, 1, "E")]
    if any(c*x + d*y < 0 for x, y in vertices(directions)):
        return "unbounded", None
    return "optimal", optimum


def check(costs, rows, expected, optimum, status, metrics, solution, *, algorithm="dual"):
    require(metrics["algorithm"] == algorithm and metrics["basis_mode"] == "eta",
            f"expected {algorithm} cold start with eta updates")
    require(status == expected, f"expected {expected}, got {status}")
    if status != "optimal":
        require(not solution, "unexpected solution")
        return {}

    header, reported, named = parse_solution(solution)
    require(header[:3] == ["RANDOM", f"rows={len(rows)}", "variables=2"], "wrong model")
    require(named.keys() == {"X", "Y"}, "wrong variables")
    x, y = Fraction(named["X"]), Fraction(named["Y"])
    primal = costs[0]*x + costs[1]*y
    violation = max(0, -x, -y)
    for a, b, rhs, sense in rows:
        residual = a*x + b*y - rhs
        if sense != "G":
            violation = max(violation, residual)
        if sense != "L":
            violation = max(violation, -residual)
    require(violation <= TOL, "primal violation")
    reported = Fraction(reported)
    require(max(abs(primal - reported), abs(primal - optimum),
                abs(reported - optimum)) <= TOL, "objective mismatch")
    checks = dict(objective=float(primal), max_violation=float(violation),
                  error_vs_reported=float(abs(primal - reported)),
                  error_vs_reference=float(abs(primal - optimum)))
    if algorithm == "primal":
        return checks

    dual = Fraction(0)
    rx, ry = costs
    for (a, b, rhs, sense), price in zip(rows, metrics["prices"], strict=True):
        price = Fraction(price)
        require(not (sense == "L" and price > 0 or sense == "G" and price < 0),
                "wrong row price sign")
        dual += price*rhs
        rx -= price*a
        ry -= price*b

    dual_violation = max(0, -rx, -ry)
    require(dual_violation <= TOL, "dual violation")
    # Charge even a sub-tolerance negative reduced cost against an exact
    # upper bound. An uncapped variable cannot support that correction.
    bound = dual
    for reduced, direction in [(rx, (-1, 0)), (ry, (0, -1))]:
        if reduced < 0:
            _, negative_cap = reference(direction, rows)
            require(negative_cap is not None, "unbounded dual residual")
            bound -= reduced*negative_cap
    gap = max(abs(primal - dual), abs(primal - bound))
    require(max(gap, abs(reported - dual), abs(reported - bound),
                abs(dual - optimum), abs(bound - optimum)) <= TOL, "duality gap")
    return dict(checks, max_dual_violation=float(dual_violation), gap=float(gap))


def run(binary, output, *, cohort=cases, algorithm="dual"):
    verified = Counter()
    failures = []
    results = []
    digest = hashlib.sha256()
    for index, (costs, rows, text) in enumerate(cohort()):
        digest.update(text.encode("ascii"))
        path = output / f"case-{index:03d}.mps"
        with path.open("x", encoding="ascii", newline="\n") as model:
            model.write(text)
        expected, optimum = reference(costs, rows)
        result = dict(index=index, expected=expected)
        if optimum is not None:
            result["reference"] = str(optimum)
        results.append(result)
        try:
            status, metrics, solution = invoke(
                binary, "--benchmark-mps", "--algorithm=" + algorithm, "--basis=eta", path)
            result.update(status=status, algorithm=metrics["algorithm"], basis_mode=metrics["basis_mode"])
            result.update(check(costs, rows, expected, optimum, status, metrics, solution,
                                algorithm=algorithm))
        except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as error:
            result.update(error=str(error), input=path.name)
            failures.append(index)
        else:
            verified[status] += 1
            path.unlink()
    report = dict(seed=129, cohort=cohort.__name__, algorithm=algorithm,
                  input_sha256=digest.hexdigest(), tolerance=TOL,
                  verified=verified, failures=failures, cases=results)
    (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signed-rhs", action="store_true", help="run both algorithms on signed variants")
    if parser.parse_args().signed_rhs:
        cohort, expected, digest = signed_cases, SIGNED_EXPECTED, SIGNED_SHA256
        algorithms = ("primal", "dual")
    else:
        cohort, expected, digest = cases, EXPECTED, COHORT_SHA256
        algorithms = ("dual",)
    binary = build_binary(["cargo", "build", "--release", "--locked", "--target-dir", "target",
                           "--message-format=json-render-diagnostics"])
    failed = False
    for algorithm in algorithms:
        output = Path(tempfile.mkdtemp(prefix=f"{algorithm}-regression-", dir=ROOT / "target"))
        print("Report and failing inputs in", output, flush=True)
        report = run(binary, output, cohort=cohort, algorithm=algorithm)
        print(algorithm.title(), "cold starts with eta updates.", dict(report["verified"]))
        if report["input_sha256"] != digest:
            raise SystemExit("Generated inputs differ from the pinned cohort")
        if report["failures"] or report["verified"] != expected:
            print("Unresolved cases", report["failures"])
            failed = True
    if failed:
        raise SystemExit("Regression failed")


if __name__ == "__main__":
    main()
