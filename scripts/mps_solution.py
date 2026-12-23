"""Independent checks for the named solution printed by the MPS commands."""
from fractions import Fraction
import math

TOL = 1e-7  # Absolute, for original row activities, variables and objectives.


def parse_solution(stdout):
    header, summary, *records = stdout.splitlines()
    key, value = summary.split()[0].split("=")
    reported = float(value)
    if key != "objective" or not math.isfinite(reported):
        raise ValueError(f"invalid objective: {summary}")
    named = {}
    for record in records:
        name, number = record.split()
        if name in named or not math.isfinite(float(number)):
            raise ValueError(f"duplicate or nonfinite variable: {record}")
        named[name] = float(number)
    return header.split(), reported, named


def validate_solution(original, header, reported, named, optimum, *, objective_tol=TOL):
    """Compare exact products of the imported binary64 data and printed values."""
    rows, columns = original["row_names"], original["column_names"]
    if header[:3] != [original["model_name"], f"rows={len(rows)}", f"variables={len(columns)}"]:
        raise ValueError(f"unexpected model or dimensions: {header}")
    if named.keys() != set(columns):
        raise ValueError(f"missing or extra variables: {named.keys() ^ set(columns)}")
    values = [Fraction(named[name]) for name in columns]
    model = original["model"]

    def violation(label, value, lower, upper):
        error = max(0, Fraction(float.fromhex(lower)) - value if lower is not None else 0,
                    value - Fraction(float.fromhex(upper)) if upper is not None else 0)
        if error > TOL:
            raise ValueError(f"{label} violates bounds by {float(error)}")
        return error

    worst = 0
    for name, value, bounds in zip(columns, values, model["bounds"], strict=True):
        worst = max(worst, violation(name, value, *bounds))
    for name, row in zip(rows, model["rows"], strict=True):
        activity = sum(Fraction(float.fromhex(a)) * values[j] for j, a in row["a"])
        worst = max(worst, violation(name, activity, row["lower"], row["upper"]))

    objective = sum(Fraction(float.fromhex(c)) * x
                    for c, x in zip(model["c"], values, strict=True))
    for actual, expected in [(objective, reported), (objective, optimum), (reported, optimum)]:
        if abs(Fraction(actual) - Fraction(expected)) > objective_tol:
            raise ValueError(f"objective mismatch: {float(actual)} vs {float(expected)}")
    return dict(objective=float(objective), max_violation=float(worst),
                error_vs_reported=float(abs(objective - Fraction(reported))),
                error_vs_reference=float(abs(objective - Fraction(optimum))))
