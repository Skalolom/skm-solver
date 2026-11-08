#!/usr/bin/env python3
"""Check paired safeguard events and exact supplied-f64 small references.

Uses only the standard library and the retained ticket-06 rational oracle.
No backend factors, scaled matrices, or operational residual code are used.
"""

import collections
import gzip
import statistics
import sys

sys.dont_write_bytecode = True

from evaluate_basis_reliability import backward, error, solve, vector


def fields(line):
    return dict(word.split("=", 1) for word in line.split(" error=", 1)[0].split()[1:])


def key(row):
    return row["case"], row["op"], row["mode"]


def main(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as source:
        lines = list(source)
    study = next(fields(line)["study"] for line in lines if line.startswith("SUMMARY "))
    multi_start = study in {"sparse-safeguards-v2", "conditioning-v1", "foundation-v2-conditioning-v1", "sparse-safeguards-v3", "conditioning-v2", "subnormal-v1", "foundation-v2-subnormal-v1", "foundation-v3"}
    assert multi_start or study in {"sparse-safeguards-v1", "foundation-v2"}, "unknown study policy"
    events = {}
    references = {}
    summaries = []
    values = []
    setups = {}
    for line in lines:
        if line.startswith("SETUP "):
            row = fields(line)
            assert row["case"] not in setups, "duplicate shared setup"
            assert row["shared"] == "true"
            assert int(row["setup_total_ns"]) >= int(row["factor_selection_ns"]) + int(row["selection_input_ns"])
            setups[row["case"]] = row
        elif line.startswith("EVENT "):
            row = fields(line)
            assert key(row) not in events, "duplicate event"
            events[key(row)] = row
            expected = row["expected"]
            if expected != "None":
                assert (row["outcome"] == "Accepted") == (expected == "Some(true)"), row
            assert row["oracle"] != "Some(false)", row
            n = int(row["n"])
            operational = row["mode"] == "Operational"
            bound = {"factor": (70 if multi_start else 22) if operational else 2*n+4,
                     "replace": (141 if multi_start else 45) if operational else 4*n+9,
                     "solve": (77 if multi_start else 29) if operational else 2*n+11}[row["kind"]]
            assert int(row["raw_solves"]) <= bound, row
            assert int(row["refactor_attempts"]) <= 1 and int(row["refinements"]) <= 3, row
            if operational:
                assert int(row["exhaustive_solves"]) == 0, row
        elif line.startswith("REFERENCE "):
            row = fields(line)
            assert key(row) not in references, "duplicate reference"
            references[key(row)] = row
        elif line.startswith("SUMMARY "):
            summaries.append(fields(line))
        elif line.startswith("MODE_VALUES "):
            values.append(fields(line))
    assert len(summaries) == 1 and events, "missing or duplicate summary/events"
    summary = summaries[0]
    # The versioned corpus selects factors for controls/larger cases once;
    # named stress fixtures supply factors and snapshots reuse their control's.
    selected_cases = {row["case"] for row in events.values() if row["kind"] == "factor" and "-snapshot" not in row["case"] and (row["case"].startswith(("cyclic-", "sparse-")) or row["case"] == "permuted-3")}
    assert setups.keys() == selected_cases, "missing or extra shared factor selection"
    expected_refs = {k for k, row in events.items() if row["reference"] == "true"}
    assert expected_refs == references.keys(), "missing or extra reference records"
    pairs = collections.defaultdict(dict)
    for row in events.values():
        pairs[row["case"], row["op"]][row["mode"]] = row
    disagreements = 0
    for pair in pairs.values():
        assert set(pair) == {"Operational", "Exhaustive"}, "missing paired mode"
        a, b = pair["Operational"], pair["Exhaustive"]
        assert (a["kind"], a["direction"], a["n"]) == (b["kind"], b["direction"], b["n"])
        disagreements += a["outcome"] != b["outcome"]
    observed = collections.Counter(row["outcome"] for row in events.values())
    assert int(summary["events"]) == len(events)
    for label, outcome in [("accepted", "Accepted"), ("numerical_failures", "NumericalFailure"), ("unavailable", "Unavailable")]:
        assert int(summary[label]) == observed[outcome], label
    assert int(summary["accepted_solves"]) == sum(row["kind"] == "solve" and row["outcome"] == "Accepted" for row in events.values())
    assert int(summary["mode_disagreements"]) == disagreements
    assert summary["scenario_expectations"] == "true" and summary["oracle_failures"] == "0"
    assert int(summary["value_disagreements"]) == sum(float(row["disagreement"]) > 1e-10 for row in values)
    paired_solves = {k for k, pair in pairs.items() if all(row["kind"] == "solve" and row["outcome"] == "Accepted" for row in pair.values())}
    assert len(values) == len(paired_solves), "duplicate or missing paired solution comparison"
    assert {(row["case"], row["op"]) for row in values} == paired_solves, "missing paired solution comparison"

    accepted = singular = nonfinite = finite = 0
    blind_matrix = None
    for reference_key, row in references.items():
        event = events[reference_key]
        assert event["outcome"] == row["outcome"]
        assert event["direction"] == "Some(" + row["direction"] + ")"
        try:
            flat, rhs, known, answer = [vector(row[k]) for k in ["matrix", "rhs", "known", "values"]]
        except ValueError:
            assert row["outcome"] != "Accepted"
            nonfinite += 1
            continue
        n = int(row["n"])
        assert n == int(event["n"]) and len(flat) == n*n and len(rhs) == n
        assert known is None or len(known) == n
        assert answer is None or len(answer) == n
        original = [flat[i*n:(i+1)*n] for i in range(n)]
        if row["case"] == "estimator-blind-spot":
            blind_matrix = original
        matrix = list(map(list, zip(*original))) if row["direction"] == "Transpose" else original
        try:
            reference = solve(matrix, rhs)
        except StopIteration:
            assert row["outcome"] != "Accepted" and answer is None
            singular += 1
            continue
        finite += 1
        supplied_error = error(answer, reference)
        known_error = error(answer, known)
        exact_backward = backward(matrix, rhs, answer)
        if row["outcome"] == "Accepted":
            accepted += 1
            assert answer is not None and supplied_error <= 1e-10 and exact_backward <= 1e-12, row
            if known is not None:
                assert known_error <= 1e-10, row
        else:
            assert answer is None, row
        print(f"REFERENCE_CHECK case={row['case']} op={row['op']} mode={row['mode']} outcome={row['outcome']} "
              f"supplied_error={supplied_error:.9e} known_error={known_error:.9e} exact_backward={exact_backward:.9e} "
              f"rhs_generation_error={error(reference, known):.9e}")
    assert blind_matrix is not None, "missing estimator counterexample"
    n = len(blind_matrix)
    columns = [solve(blind_matrix, [int(i == j) for i in range(n)]) for j in range(n)]
    inverse_norm = max(sum(abs(columns[j][i]) for j in range(n)) for i in range(n))
    matrix_norm = max(sum(map(abs, row)) for row in blind_matrix)
    condition = float(matrix_norm * inverse_norm)
    op = events["estimator-blind-spot", "0", "Operational"]
    ex = events["estimator-blind-spot", "0", "Exhaustive"]
    assert ex["outcome"] == "NumericalFailure" and condition > 4.9e5
    if multi_start:
        assert op["outcome"] == "NumericalFailure" and float(op["condition0"]) > 4.9e5
    else:
        assert op["outcome"] == "Accepted" and float(op["condition0"]) < 4e5
    assert abs(float(ex["condition0"]) / condition - 1.) <= 1e-10
    prefix = f"CONDITION_GATE policy={study}" if multi_start else "MISSED_GATE"
    print(f"{prefix} case=estimator-blind-spot exact_supplied_condition={condition:.9e} "
          f"operational_estimate={float(op['condition0']):.9e} exhaustive_estimate={float(ex['condition0']):.9e}")

    counts = collections.Counter((r["mode"], r["kind"], r["outcome"]) for r in events.values())
    for (mode, kind, outcome), count in sorted(counts.items()):
        print(f"COUNT mode={mode} kind={kind} outcome={outcome} count={count}")
    for case, row in sorted(setups.items()):
        print(f"SETUP_COST case={case} shared=true selection_input_us={int(row['selection_input_ns'])/1000:.3f} "
              f"factor_selection_us={int(row['factor_selection_ns'])/1000:.3f} setup_total_us={int(row['setup_total_ns'])/1000:.3f}")
    groups = collections.defaultdict(list)
    for row in events.values():
        groups[row["case"], row["mode"], row["kind"], row["outcome"]].append(row)
    for (case, mode, kind, outcome), rows in sorted(groups.items()):
        timings = []
        for field in ["lu_ns", "lu_solve_ns", "eta_ns", "eta_build_ns", "scaling_ns", "original_check_ns", "condition_ns", "basis_check_ns", "exhaustive_ns", "refinement_ns", "recovery_ns", "total_ns", "oracle_ns"]:
            samples = [int(row[field])/1000 for row in rows]
            timings.append(f"{field[:-3]}_us={statistics.median(samples):.3f}[{min(samples):.3f},{max(samples):.3f}]")
        print(f"COST case={case} mode={mode} kind={kind} outcome={outcome} samples={len(rows)} " + " ".join(timings))
    print(f"VERIFIED events={len(events)} accepted={observed['Accepted']} numerical_failures={observed['NumericalFailure']} "
          f"unavailable={observed['Unavailable']} mode_disagreements={disagreements} references={len(references)} "
          f"finite_references={finite} accepted_references={accepted} singular_references={singular} nonfinite_references={nonfinite} shared_setups={len(setups)}")


if __name__ == "__main__":
    main(sys.argv[1])
