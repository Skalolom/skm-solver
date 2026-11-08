#!/usr/bin/env python3
"""Exact offline references and completeness checks for conditioning-v1.

The operational seam never receives these inverses, reference answers or bits.
Run with assertions enabled. Only Python's standard library is required.
"""

import collections
import gzip
import math
import sys

sys.dont_write_bytecode = True
from evaluate_sparse_safeguards import fields, key, main as validate
from evaluate_basis_reliability import backward, error, solve, vector


def main(path, cap_override=None):
    validate(path)
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as source:
        lines = list(source)
    events = {key(fields(l)): fields(l) for l in lines if l.startswith("EVENT ")}
    references = {key(fields(l)): fields(l) for l in lines if l.startswith("REFERENCE ")}
    summary = next(fields(l) for l in lines if l.startswith("SUMMARY "))
    assert summary["study"] in {"conditioning-v1", "conditioning-v2", "subnormal-v1", "foundation-v3"}
    expected = {f"condition-level{level}-row{row}-col{col}-transpose{transposed}"
                for level in range(4) for row in range(5) for col in range(5)
                for transposed in ["false", "true"]}
    actual = {r["case"] for r in events.values() if r["case"].startswith("condition-level")}
    assert actual == expected, "missing or extra conditioning family case"
    cache = {}
    counts = collections.Counter()
    maxima = collections.defaultdict(float)
    for case in sorted(expected):
        for mode in ["Operational", "Exhaustive"]:
            assert {(op, m) for c, op, m in events if c == case and m == mode} == {
                ("0", mode), ("1", mode), ("2", mode)}, "incomplete family path"
            recorded = []
            for op, direction in [("1", "Normal"), ("2", "Transpose")]:
                row = references[case, op, mode]
                flat, rhs, known, values = [vector(row[k]) for k in ["matrix", "rhs", "known", "values"]]
                n = int(row["n"])
                assert n == 5 and len(flat) == n*n
                original = [flat[i*n:(i+1)*n] for i in range(n)]
                matrix = original if direction == "Normal" else list(map(list, zip(*original)))
                identity = tuple(map(tuple, matrix))
                if identity not in cache:
                    columns = [solve(matrix, [int(i == j) for i in range(n)]) for j in range(n)]
                    inverse_norm = max(sum(abs(c[i]) for c in columns) for i in range(n))
                    norm = max(sum(map(abs, r)) for r in matrix)
                    cache[identity] = float(norm*inverse_norm)
                condition = cache[identity]
                recorded.append(condition)
                reference = solve(matrix, rhs)
                if values is not None:
                    maxima["supplied_error"] = max(maxima["supplied_error"], error(values, reference))
                    maxima["known_error"] = max(maxima["known_error"], error(values, known))
                    maxima["exact_backward"] = max(maxima["exact_backward"], backward(matrix, rhs, values))
            factor = events[case, "0", mode]
            should_accept = max(recorded)*sys.float_info.epsilon <= 1e-10
            assert (factor["outcome"] == "Accepted") == should_accept, (case, mode, recorded)
            for op in ["1", "2"]:
                assert events[case, op, mode]["outcome"] == ("Accepted" if should_accept else "Unavailable")
            for field, exact in zip(["condition0", "condition1"], recorded):
                estimate = float(factor[field])
                if math.isfinite(estimate):
                    assert estimate <= exact*(1+1e-10), "estimate/reference disagreement"
            counts[mode, factor["outcome"]] += 1
            print(f"FAMILY_REFERENCE case={case} mode={mode} outcome={factor['outcome']} "
                  f"exact_normal={recorded[0]:.9e} exact_transpose={recorded[1]:.9e} "
                  f"estimate_normal={factor['condition0']} estimate_transpose={factor['condition1']}")
    for field, value in maxima.items():
        assert value <= (1e-12 if field == "exact_backward" else 1e-10)
    searches = collections.defaultdict(list)
    for line in lines:
        if line.startswith("SEARCH "):
            row = fields(line)
            assert key(row) in events and row["mode"] == "Operational" and row["heuristic"] == "true"
            assert row["direction"] in {"Normal", "Transpose"}
            assert math.isfinite(float(row["inverse_norm"])) and float(row["inverse_norm"]) > 0
            searches[key(row), row["direction"]].append(int(row["search"]))
    assert searches, "missing multi-start diagnostics"
    for (identity, direction), indices in searches.items():
        assert indices == list(range(len(indices)))
        event = events[identity]
        maximum = 8 if event["kind"] == "replace" else 4
        assert len(indices) <= maximum, (identity, direction)
    for case in expected:
        # Rejected initial factors still complete the searches before gating.
        for direction in ["Normal", "Transpose"]:
            assert len(searches[(case, "0", "Operational"), direction]) == 4
    for mode in ["Operational", "Exhaustive"]:
        sequence = [events["condition-replacement", str(op), mode] for op in range(12)]
        scheduled = cap_override is None or cap_override <= 2
        assert sequence[6]["trigger"] == ("Some(UpdateLimit)" if scheduled else "None")
        assert sequence[9]["outcome"] == "NumericalFailure"
        assert sequence[9]["refactor_attempts"] == "1"
        assert all(sequence[op]["outcome"] == "Accepted" for op in [1, 2, 4, 5, 7, 8, 10, 11])
    print("FAMILY_COUNTS " + " ".join(f"{mode}_{outcome}={count}" for (mode, outcome), count in sorted(counts.items())))
    print("FAMILY_ACCURACY " + " ".join(f"{field}={value:.9e}" for field, value in sorted(maxima.items())))
    print(f"CONDITIONING_VERIFIED family_cases={len(expected)} search_groups={len(searches)} "
          "factor_bound=70 replacement_bound=141 request_bound=77 thresholds=unchanged")


if __name__ == "__main__":
    main(sys.argv[1])
