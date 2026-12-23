"""Check dual revised simplex against ticket 129's 500 two-variable LPs."""
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
from random import Random
import tempfile

from documented_application import import_mps, require
from mps_solution import TOL, parse_solution, validate_solution
from run_mps_benchmark import ROOT, build_binary
from run_reoptimization_benchmark import invoke, validate_pair

EXPECTED = {"infeasible": 305, "optimal": 125, "unbounded": 70}
# Concatenated ASCII MPS records in generation order from ticket 129.
COHORT_SHA256 = "2cd46f81e5394f2f2ea673cd7ba508eff6bbf3e4cd5274c65292ebd3db9f651b"


def cases():
    """Preserve the Python 3.14 draw order and MPS records from ticket 129."""
    rng = Random(129)
    for _ in range(500):
        costs = rng.randint(-3, 3), rng.randint(-3, 3)
        rows = [(rng.randint(-4, 4), rng.randint(-4, 4), rng.randint(0, 6),
                 rng.choice("LGE")) for _ in range(rng.randint(1, 5))]
        lines = ["NAME RANDOM", "ROWS", " N COST"]
        lines.extend(f" {sense} R{i}" for i, (_, _, _, sense) in enumerate(rows))
        lines.extend(["COLUMNS", f" X COST {costs[0]}", f" Y COST {costs[1]}"])
        for i, (a, b, _, _) in enumerate(rows):
            lines.extend([f" X R{i} {a}", f" Y R{i} {b}"])
        lines.append("RHS")
        lines.extend(f" RHS R{i} {rhs}" for i, (_, _, rhs, _) in enumerate(rows))
        yield costs, rows, "\n".join(lines) + "\nENDATA\n"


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


def check(path, expected, optimum, status, metrics, solution):
    require(metrics["algorithm"] == "dual" and metrics["basis_mode"] == "eta",
            "expected dual cold start with eta updates")
    require(status == expected, f"expected {expected}, got {status}")
    if status != "optimal":
        require(not solution, "unexpected solution")
        return {}
    original = import_mps(path)
    # Check the emitted point against the exact optimum, then independently
    # reprice every column and check the gap against the reported multipliers.
    primal = validate_solution(original, *parse_solution(solution), optimum)
    dual = validate_pair(original, solution, "", metrics["prices"])
    return dict(primal, max_dual_violation=dual["max_dual_violation"],
                gap=dual["warm"]["error_vs_reference"])


def run(binary, output):
    verified = Counter()
    failures = []
    results = []
    digest = hashlib.sha256()
    for index, (costs, rows, text) in enumerate(cases()):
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
                binary, "--benchmark-mps", "--algorithm=dual", "--basis=eta", path)
            result.update(status=status, algorithm=metrics["algorithm"], basis_mode=metrics["basis_mode"])
            result.update(check(path, expected, optimum, status, metrics, solution))
        except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as error:
            result.update(error=str(error), input=path.name)
            failures.append(index)
        else:
            verified[status] += 1
            path.unlink()
    report = dict(seed=129, input_sha256=digest.hexdigest(), tolerance=TOL,
                  verified=verified, failures=failures, cases=results)
    (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report


def main():
    binary = build_binary(["cargo", "build", "--release", "--locked", "--target-dir", "target",
                           "--message-format=json-render-diagnostics"])
    output = Path(tempfile.mkdtemp(prefix="dual-regression-", dir=ROOT / "target"))
    report = run(binary, output)
    print("Dual cold starts with eta updates.", dict(report["verified"]))
    print("Report and failing inputs in", output)
    if report["input_sha256"] != COHORT_SHA256:
        raise SystemExit("Generated inputs differ from ticket 129")
    if report["failures"] or report["verified"] != EXPECTED:
        raise SystemExit(f"Regression failed. Unresolved cases {report['failures']}")


if __name__ == "__main__":
    main()
