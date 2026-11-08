#!/usr/bin/env python3
"""Independent supplied-bit references for strong-recovery-v1, not acceptance code."""

import collections
import gzip
import pathlib
import statistics
import sys
from fractions import Fraction

sys.dont_write_bytecode = True
from evaluate_basis_reliability import backward, error, solve, vector
from evaluate_foundation_benchmark import strong_references
from evaluate_sparse_safeguards import fields

STRONG = "cyclic-64-width3-steps32-scale-power2"
HEALTHY = "cyclic-64-width3-steps32-scale-power0"
ROOT = pathlib.Path(__file__).resolve().parents[1]


def system_key(row):
    return row["case"], row["checkpoint"], row["direction"]


def trial_key(row):
    return system_key(row) + (row["scaling"], row["budget"])


def main(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as source:
        lines = list(source)
    systems = {}; gates = {}; operational = {}; trials = {}; steps = collections.defaultdict(list)
    legacy = []; summaries = []; selections = set(); imports = set(); attempts = collections.defaultdict(list)
    for line in lines:
        if line.startswith("SYSTEM "):
            row = fields(line); identity = system_key(row)
            assert identity not in systems; systems[identity] = row
        elif line.startswith(("GATE ", "OPERATIONAL ")):
            row = fields(line); identity = system_key(row) + (row["scaling"], row["mode"])
            target = gates if line.startswith("GATE ") else operational
            assert identity not in target; target[identity] = row
        elif line.startswith("DIAGNOSTIC "):
            row = fields(line); identity = trial_key(row)
            assert identity not in trials; trials[identity] = row
        elif line.startswith("ITERATE "):
            row = fields(line); steps[trial_key(row)].append(row)
        elif line.startswith("ATTEMPT "):
            row=fields(line); attempts[trial_key(row)].append(row)
        elif line.startswith("STRONG_CONTROL "): legacy.append(fields(line))
        elif line.startswith("SUMMARY "): summaries.append(fields(line))
        elif line.startswith("SELECTION "):
            row = fields(line); identity = row["case"], row["scaling"]
            assert identity not in selections; selections.add(identity)
        elif line.startswith("IMPORT "):
            row = fields(line); assert row["case"] not in imports; imports.add(row["case"])
    assert len(summaries) == 1 and summaries[0]["study"] == "strong-recovery-v1"
    expected_systems = {(c, str(p), d) for c in [STRONG, HEALTHY] for p in [0, 1, 4, 32] for d in ["Normal", "Transpose"]}
    special = {"stagnation", "zero-residual", "unrepresentable", "singular"}
    expected_systems |= {(c, "0", d) for c in special for d in ["Normal", "Transpose"]}
    assert systems.keys() == expected_systems, "missing or extra original system"
    expected_gates = {k + (s, m) for k in expected_systems if k[0] not in special
                      for s in ["None", "MaxNorm", "Binary"] for m in ["Operational", "Exhaustive"]}
    assert gates.keys() == operational.keys() == expected_gates
    expected_trials = {k + (s, str(b)) for k in expected_systems
                       for s in (["Manual"] if k[0] in special else ["None", "MaxNorm", "Binary"]) for b in [0, 3]}
    assert trials.keys() == expected_trials, "missing or extra diagnostic trial"
    assert steps.keys() <= trials.keys() and attempts.keys() <= trials.keys()
    assert imports == {STRONG, HEALTHY}
    assert selections == {(c, s) for c in [STRONG, HEALTHY] for s in ["None", "MaxNorm", "Binary"]}

    outcomes = strong_references(legacy)
    assert outcomes["Accepted"] == 8 and outcomes["AccuracyFailure"] == 8
    historical = {}
    with gzip.open(ROOT / "docs/benchmarks/foundation-v2-2026-11-08.txt.gz", "rt") as source:
        for line in source:
            if line.startswith("STRONG_CONTROL "):
                row = fields(line); historical[row["scaling"], row["checkpoint"], row["direction"]] = row
    assert len(historical) == 16
    for row in legacy:
        old = historical[row["scaling"], row["checkpoint"], row["direction"]]
        assert all(row[k] == old[k] for k in ["matrix", "rhs", "known", "outcome"]), "historical strong control changed"
        assert all(row[k] == systems[STRONG, row["checkpoint"], row["direction"]][k] for k in ["matrix", "rhs", "known"])

    references = {}; missing_refs = outside = 0
    for identity, row in sorted(systems.items()):
        flat, rhs, known = [vector(row[k]) for k in ["matrix", "rhs", "known"]]
        n = int(row["n"])
        assert len(flat) == n*n and len(rhs) == n
        matrix = [flat[i*n:(i+1)*n] for i in range(n)]
        if row["direction"] == "Transpose": matrix = list(map(list, zip(*matrix)))
        try: reference = solve(matrix, rhs)
        except StopIteration:
            reference = None; missing_refs += 1
        if reference is not None and max(map(abs, reference)) > Fraction.from_float(sys.float_info.max): outside += 1
        references[identity] = matrix, rhs, known, reference
        print(f"SYSTEM_REFERENCE case={row['case']} checkpoint={row['checkpoint']} direction={row['direction']} "
              f"reference={'Singular' if reference is None else 'ExactRational'} rhs_generation_error={error(reference, known):.9e}")
    accepted_ops = failures = unavailable = 0
    for identity, gate in sorted(gates.items()):
        op = operational[identity]; matrix, rhs, known, reference = references[system_key(gate)]
        n = len(rhs); operational_mode = gate["mode"] == "Operational"
        assert int(gate["raw_solves"]) <= (70 if operational_mode else 2*n+4)
        assert gate["refactors"] == "0"
        assert int(op["raw_solves"]) <= (77 if operational_mode else 2*n+11)
        assert int(op["corrections"]) <= 3 and int(op["refactors"]) <= 1
        if operational_mode: assert gate["exhaustive_solves"] == "0"
        if gate["case"] == STRONG:
            assert gate["outcome"] == "NumericalFailure" and op["outcome"] == "Unavailable" and op["values"] == "none"
            assert any(float(gate[k])*sys.float_info.epsilon > 1e-10 for k in ["condition0", "condition1"])
            assert op["raw_solves"] == "0"; failures += 1; unavailable += 1
        else:
            assert gate["outcome"] == op["outcome"] == "Accepted"
            values = vector(op["values"])
            assert error(values, reference) <= 1e-10 and error(values, known) <= 1e-10 and backward(matrix, rhs, values) <= 1e-12
            assert float(op["forward"]) <= 1e-10; accepted_ops += 1

    counts = collections.Counter(); groups = collections.defaultdict(list)
    for identity, trial in sorted(trials.items()):
        matrix, rhs, known, reference = references[system_key(trial)]
        budget = int(trial["budget"]); records = steps[identity]
        attempt_rows=attempts[identity]
        assert len(attempt_rows)==(1+int(trial["refactors"]) if trial["initial_lu_count"]=="1" else 0), "missing attempt outcome"
        assert [int(r["attempt"]) for r in attempt_rows]==list(range(len(attempt_rows)))
        assert all(r["fresh"]==str(i==1).lower() for i,r in enumerate(attempt_rows))
        if attempt_rows: assert attempt_rows[-1]["stop"]==trial["stop"]
        assert trial["operational"] == "false" and int(trial["initial_lu_count"]) <= 1
        assert int(trial["refactors"]) <= 1 and int(trial["lu_count"]) <= int(trial["refactors"])
        assert int(trial["corrections"]) <= budget and int(trial["raw_solves"]) <= budget+2
        assert trial["exhaustive_solves"] == "0"
        assert len(records) == int(trial["steps"]) and [int(r["step"]) for r in records] == list(range(len(records)))
        assert [int(r["corrections"]) for r in records] == sorted(int(r["corrections"]) for r in records)
        for row in records:
            assert int(row["corrections"]) <= int(trial["corrections"])
            assert row["fresh"] == "false" or trial["refactors"] == "1"
            values = vector(row["values"])
            assert len(values) == len(rhs) and reference is not None
            print(f"ITERATE_REFERENCE case={row['case']} checkpoint={row['checkpoint']} scaling={row['scaling']} direction={row['direction']} "
                  f"budget={budget} step={row['step']} supplied_error={error(values, reference):.9e} generating_error={error(values, known):.9e} exact_backward={backward(matrix, rhs, values):.9e}")
        eligible = [r for r in records if float(r["backward"]) <= 1e-12]
        selected = min(eligible, key=lambda r: float(r["residual"])) if eligible else None
        assert trial["candidate"] == (selected["values"] if selected else "none"), "candidate was not selected by original residual"
        if trial["stop"] == "ComputedZero": assert records and float(records[-1]["residual"]) == 0
        values = vector(trial["candidate"])
        supplied = error(values, reference); generating = error(values, known); back = backward(matrix, rhs, values)
        status = "Missing" if values is None else "Accurate" if supplied <= 1e-10 and back <= 1e-12 else "AccuracyFailure"
        counts[status] += 1
        gen_status = "Unavailable" if known is None or values is None else "Accurate" if generating <= 1e-10 else "AccuracyFailure"
        print(f"CANDIDATE_REFERENCE case={trial['case']} checkpoint={trial['checkpoint']} scaling={trial['scaling']} direction={trial['direction']} "
              f"budget={budget} status={status} generating_status={gen_status} supplied_error={supplied:.9e} generating_error={generating:.9e} "
              f"rhs_generation_error={error(reference, known):.9e} exact_backward={back:.9e} stop={trial['stop']}")
        groups[trial["case"], trial["scaling"], trial["direction"], budget].append(trial)
    for (case, scaling, direction, budget), group in sorted(groups.items()):
        timing = []
        for name in ["initial_total_ns", "initial_lu_ns", "total_ns", "lu_solve_ns", "original_check_ns", "refinement_ns", "recovery_ns"]:
            samples = [int(row[name])/1000 for row in group]
            timing.append(f"{name[:-3]}_us={statistics.median(samples):.3f}[{min(samples):.3f},{max(samples):.3f}]")
        print(f"COST case={case} scaling={scaling} direction={direction} budget={budget} samples={len(group)} " + " ".join(timing))
    summary = summaries[0]
    expected = {"systems": len(systems), "gates": len(gates), "gate_failures": failures, "operational_answers": accepted_ops,
                "unavailable_requests": unavailable, "diagnostic_trials": len(trials), "diagnostic_candidates": len(trials)-counts["Missing"], "diagnostic_missing": counts["Missing"]}
    assert all(int(summary[k]) == v for k, v in expected.items()) and summary["scenario_expectations"] == "true"
    assert summary["legacy_accurate"] == "false"
    print("VERIFIED " + " ".join(f"{k}={v}" for k,v in expected.items()) +
          f" candidate_accurate={counts['Accurate']} candidate_accuracy_failures={counts['AccuracyFailure']} singular_references={missing_refs} "
          f"outside_f64_references={outside} legacy_accuracy_failures=8")


if __name__ == "__main__":
    main(sys.argv[1])
