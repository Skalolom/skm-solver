#!/usr/bin/env python3
"""Validate subnormal-v1 availability, mapping diagnostics and exact small cases."""

import collections
import gzip
import math
import statistics
import sys

sys.dont_write_bytecode = True
from evaluate_conditioning import main as validate_conditioning
from evaluate_sparse_safeguards import fields, key
from evaluate_basis_reliability import vector


def main(path, cap_override=None):
    validate_conditioning(path, cap_override)
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as source:
        lines = list(source)
    events = {key(fields(l)): fields(l) for l in lines if l.startswith("EVENT ")}
    mappings = {}
    for line in lines:
        if line.startswith("MAPPING "):
            row = fields(line)
            assert key(row) not in mappings, "duplicate mapping diagnostics"
            mappings[key(row)] = row
    assert events.keys() == mappings.keys(), "missing mapping diagnostics"
    summary = next(fields(l) for l in lines if l.startswith("SUMMARY "))
    assert summary["study"] in {"subnormal-v1", "foundation-v3"} and summary["mode_disagreements"] == "0"
    for identity, row in mappings.items():
        e = events[identity]
        components, zeros, checks = [int(row[k]) for k in ["components", "zeros", "checks"]]
        assert 0 <= zeros <= components <= int(e["raw_solves"])*int(e["n"])
        assert 0 <= checks <= int(e["raw_solves"]) and checks <= components
        assert int(row["check_ns"]) <= int(e["total_ns"])
        assert float(row["residual_bound"]) >= 0 and float(row["backward_bound"]) >= 0
        if components == 0:
            assert checks == 0 and float(row["backward_bound"]) == 0
        if e["outcome"] == "Accepted" and checks:
            assert math.isfinite(float(row["backward_bound"])) and float(row["backward_bound"]) <= 1e-12
    examples = {}
    for line in lines:
        if line.startswith("ROUNDING "):
            row=fields(line)
            assert key(row) not in examples
            examples[key(row)]=row
            scaled,factor,mapped=[vector(row[k])[0] for k in ["scaled","factor","mapped"]]
            assert factor>0 and 0 <= int(row["component"]) < int(events[key(row)]["n"])
            exact_error=abs(scaled*factor-mapped)
            assert 0 < exact_error <= vector("0000000000000001")[0], "invalid answer-rounding error allowance"
    assert examples.keys()=={k for k,r in mappings.items() if int(r["components"])>0}, "missing rounding example"
    prefix = "sparse-1024-width2-steps16" if cap_override is not None else "sparse-1024-steps16-cap8"
    for case in [prefix+"-Cyclic", prefix+"-Blocks8"]:
        for mode in ["Operational", "Exhaustive"]:
            group = [r for r in events.values() if r["case"] == case and r["mode"] == mode]
            assert {int(r["op"]) for r in group} == set(range(51)), "incomplete cyclic/block sequence"
            assert all(r["outcome"] == "Accepted" for r in group)
            assert sum(r["kind"] == "replace" for r in group) == 16
            assert sum(r["kind"] == "solve" for r in group) == 34
            if case.endswith("Cyclic"):
                assert any(int(mappings[key(r)]["checks"]) > 0 for r in group), "cyclic tail allowance not exercised"
    for mode in ["Operational", "Exhaustive"]:
        for op in [1, 2]:
            e = events["answer-quantization", str(op), mode]
            m = mappings[key(e)]
            assert e["outcome"] == "Accepted" and int(m["checks"]) > 0
        assert int(mappings["answer-quantization", "1", mode]["zeros"]) > 0
        for op in [5, 6, 7]:
            assert events["answer-quantization", str(op), mode]["outcome"] == "NumericalFailure"
        for op in [8, 9]:
            assert events["answer-quantization", str(op), mode]["outcome"] == "Accepted"
        rollback = events["coefficient-underflow-rollback", "1", mode]
        assert rollback["outcome"] == "NumericalFailure" and rollback["refactor_attempts"] == "0"
        for op in [2, 3]:
            assert events["coefficient-underflow-rollback", str(op), mode]["outcome"] == "Accepted"
        strict=events["zero-mapping-allowance","1",mode]
        assert strict["outcome"]=="NumericalFailure"
        assert float(mappings[key(strict)]["backward_bound"])>0
        assert all(events["zero-mapping-allowance",str(op),mode]["outcome"]=="Accepted" for op in [2,3])
        correction = events["rounded-correction", "1", mode]
        assert correction["outcome"] == "Accepted" and int(correction["refinements"]) > 0
        assert int(mappings[key(correction)]["checks"]) >= 2
    totals = {k: sum(int(r[k]) for r in mappings.values()) for k in ["components", "zeros", "checks"]}
    print("MAPPING_TOTALS " + " ".join(f"{k}={v}" for k, v in totals.items()))
    groups = collections.defaultdict(list)
    for identity, row in mappings.items():
        e = events[identity]
        groups[e["case"], e["mode"], e["kind"], e["outcome"]].append(row)
    for (case, mode, kind, outcome), rows in sorted(groups.items()):
        times = [int(r["check_ns"])/1000 for r in rows]
        print(f"MAPPING_COST case={case} mode={mode} kind={kind} outcome={outcome} samples={len(rows)} "
              f"checks={sum(int(r['checks']) for r in rows)} "
              f"check_us={statistics.median(times):.3f}[{min(times):.3f},{max(times):.3f}]")
    print(f"SUBNORMAL_VERIFIED events={len(events)} mappings={len(mappings)} "
          f"accepted_solves={summary['accepted_solves']} failures={summary['numerical_failures']} "
          f"unavailable={summary['unavailable']} mode_disagreements=0 cyclic_paths=2 block_paths=2")


if __name__ == "__main__":
    main(sys.argv[1])
