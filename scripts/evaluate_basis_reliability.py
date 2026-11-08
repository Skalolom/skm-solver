#!/usr/bin/env python3
"""Independent exact-rational evaluation of basis-reliability-v1 output.

Only Python's standard library is used. Gaussian elimination operates on
Fraction.from_float of emitted IEEE-754 bits, so its reference solves the actual
supplied rounded system exactly. This is an offline prototype oracle, not
operational arithmetic, a performance baseline, or an exact solver product.
"""

import gzip
import math
import statistics
import struct
import sys
from fractions import Fraction as Q


def vector(encoded):
    if encoded == "none":
        return None
    values = [struct.unpack(">d", bytes.fromhex(x))[0] for x in encoded.split(",")]
    if not all(math.isfinite(x) for x in values):
        raise ValueError("nonfinite supplied input")
    return list(map(Q.from_float, values))


def solve(matrix, rhs):
    """Exact elimination; first nonzero pivot is sufficient in rational arithmetic."""
    n = len(rhs)
    a = [row[:] + [b] for row, b in zip(matrix, rhs)]
    for j in range(n):
        pivot = next(i for i in range(j, n) if a[i][j])
        a[j], a[pivot] = a[pivot], a[j]
        for i in range(j + 1, n):
            if not a[i][j]:
                continue
            ratio = a[i][j] / a[j][j]
            a[i][j] = Q(0)
            for k in range(j + 1, n + 1):
                a[i][k] -= ratio * a[j][k]
    result = [Q(0)] * n
    for i in reversed(range(n)):
        result[i] = (a[i][-1] - sum(a[i][j] * result[j] for j in range(i + 1, n))) / a[i][i]
    return result


def norm(v):
    return max(map(abs, v), default=Q(0))


def error(values, reference):
    if values is None or reference is None:
        return math.nan
    return float(norm([a - b for a, b in zip(values, reference)]) / max(Q(1), norm(reference)))


def backward(matrix, rhs, values):
    if values is None:
        return math.nan
    residual = norm([b - sum(a * x for a, x in zip(row, values)) for row, b in zip(matrix, rhs)])
    denominator = max(sum(map(abs, row)) for row in matrix) * norm(values) + norm(rhs)
    return float(residual / denominator if denominator else residual)


def main(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as source:
        lines = list(source)
    requests = []
    references = {}
    summaries = []
    cache = {}
    checked = accepted = skipped = 0
    for line in lines:
        if line.startswith("SUMMARY "):
            summaries.append(dict(word.split("=", 1) for word in line.split()[1:]))
        if line.startswith("REQUEST "):
            # Error text comes last and can contain spaces.
            row = dict(word.split("=", 1) for word in line.split(" error=", 1)[0].split()[1:])
            requests.append(row)
            assert (row["status"] == "ACCEPTED") == (row["expected_accepted"] == "true"), row
        if not line.startswith("REFERENCE "):
            continue
        row = dict(word.split("=", 1) for word in line.split()[1:])
        reference_key = (row["case"], row["direction"])
        assert reference_key not in references, "duplicate reference"
        references[reference_key] = row["status"]
        try:
            flat, rhs, known, legacy, reliable = [vector(row[k]) for k in ["matrix", "rhs", "known", "legacy", "reliable"]]
        except ValueError:
            skipped += 1
            print(f"NONFINITE case={row['case']} direction={row['direction']} reference=not-defined")
            continue
        n = int(row["n"])
        matrix = [flat[i * n:(i + 1) * n] for i in range(n)]
        if row["direction"] == "Transpose":
            matrix = list(map(list, zip(*matrix)))
        key = (tuple(tuple(r) for r in matrix), tuple(rhs))
        if key not in cache:
            cache[key] = solve(matrix, rhs)
        reference = cache[key]
        supplied_error = error(reliable, reference)
        known_error = error(reliable, known)
        exact_backward = backward(matrix, rhs, reliable)
        if row["status"] == "ACCEPTED":
            assert reliable is not None, row
            accepted += 1
            assert supplied_error <= 1e-10 and exact_backward <= 1e-12, row
            if known is not None:
                assert known_error <= 1e-10, row
        else:
            assert reliable is None, row
        checked += 1
        print(f"EVALUATION case={row['case']} direction={row['direction']} status={row['status']} "
              f"reliable_supplied_error={supplied_error:.9e} legacy_supplied_error={error(legacy, reference):.9e} "
              f"rhs_generation_error={error(reference, known):.9e} legacy_known_error={error(legacy, known):.9e} "
              f"reliable_known_error={known_error:.9e} legacy_exact_backward={backward(matrix, rhs, legacy):.9e} exact_backward={exact_backward:.9e}")
    groups = {}
    for row in requests:
        groups.setdefault((row["case"], row["direction"]), []).append(row)
    for (case, direction), samples in groups.items():
        fields = []
        for field in ["condition_ns", "residual_ns", "numerical_ns", "refactor_ns", "total_ns"]:
            values = [int(row[field]) / 1000 for row in samples]
            fields.append(f"{field[:-3]}_us={statistics.median(values):.3f}[{min(values):.3f},{max(values):.3f}]")
        print(f"COST case={case} direction={direction} samples={len(samples)} " + " ".join(fields))
    first_trial = {(row["case"], row["direction"]): row["status"] for row in requests if row["trial"] == "0"}
    assert first_trial and len(first_trial) == sum(row["trial"] == "0" for row in requests), "missing or duplicate trial-zero requests"
    assert references == first_trial, "references must cover every trial-zero request with matching status"
    assert len(summaries) == 1 and summaries[0]["scenario_expectations"] == "true", "missing or invalid summary"
    summary = summaries[0]
    assert int(summary["accepted"]) == sum(r["status"] == "ACCEPTED" for r in requests)
    assert int(summary["numerical_failures"]) == sum(r["status"] == "NUMERICAL_FAILURE" for r in requests)
    assert int(summary["accepted"]) + int(summary["numerical_failures"]) == len(requests)
    print(f"VERIFIED references={checked} accepted_references={accepted} nonfinite_references={skipped} "
          f"requests={len(requests)} accepted_requests={sum(r['status'] == 'ACCEPTED' for r in requests)} "
          f"numerical_failures={sum(r['status'] == 'NUMERICAL_FAILURE' for r in requests)}")


if __name__ == "__main__":
    main(sys.argv[1])
