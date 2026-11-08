#!/usr/bin/env python3
"""Independently validate versioned foundation trials and repeated samples.

Warm-ups, partial failures and complete workloads remain separate. The ticket-08
validator supplies equation/reference/retry checks for every retained trial.
"""

import collections
import contextlib
import gzip
import hashlib
import io
import json
import math
import pathlib
import re
import statistics
import sys
import tempfile

sys.dont_write_bytecode = True
from evaluate_sparse_safeguards import main as validate_trial
from evaluate_subnormal import main as validate_augmented
from evaluate_basis_reliability import backward, error, solve, vector

ROOT = pathlib.Path(__file__).resolve().parents[1]


def fields(line):
    return dict(word.split("=", 1) for word in line.split(" error=", 1)[0].split()[1:])


def key(row):
    return row["case"], row["op"], row["mode"]


def spread(values):
    return f"{statistics.median(values):.6f}[{min(values):.6f},{max(values):.6f}]"


def foundation_v3_manifest():
    """Fixed corpus contract, independent of whatever records survived a run."""
    expected = {"permuted-3": 15}
    for n, width, steps, power in [(16, 3, 8, 0), (64, 3, 32, 0), (128, 3, 64, 0),
                                  (64, 9, 32, 0), (64, 3, 32, 1), (64, 3, 32, 2)]:
        case = f"cyclic-{n}-width{width}-steps{steps}-scale-power{power}"
        expected[case] = 3 + 3 * steps
        if power:
            expected.update({f"{case}-snapshot{checkpoint}": 3 for checkpoint in [1, 4, 32]})
    for n, width, steps, pattern in [(64, 2, 40, "Cyclic"), (256, 2, 24, "Cyclic"),
                                    (1024, 2, 16, "Blocks8"), (1024, 2, 16, "Cyclic"),
                                    (256, 2, 128, "Blocks8"), (512, 7, 64, "Blocks16"),
                                    (2048, 2, 16, "Blocks8")]:
        expected[f"sparse-{n}-width{width}-steps{steps}-{pattern}"] = 3 + 3 * steps
    expected.update({"refinement-stagnation": 11, "candidate-rollback": 10, "pivot-recovery": 4,
                     "normal-eta-overflow": 6, "transpose-eta-overflow": 6,
                     "nonfinite-continuation": 7, "singular-rounded": 3, "nearly-singular": 3,
                     "rounded-rhs": 3, "zero-backward-limit": 1, "estimator-blind-spot": 3,
                     "condition-replacement": 12, "answer-quantization": 10,
                     "coefficient-underflow-rollback": 4, "zero-mapping-allowance": 4,
                     "rounded-correction": 4})
    for level in range(4):
        for row in range(5):
            for col in range(5):
                for transpose in ["false", "true"]:
                    expected[f"condition-level{level}-row{row}-col{col}-transpose{transpose}"] = 3
    return {(case, mode): count for case, count in expected.items()
            for mode in ["Operational", "Exhaustive"]}


def analyze_trial(header, end, lines, temp, samples, signatures, expected_study="foundation-v2"):
    temp.write_text("".join(lines))
    check = io.StringIO()
    with contextlib.redirect_stdout(check):
        if expected_study == "foundation-v3":
            validate_augmented(str(temp), int(header["cap"]))
        else:
            validate_trial(str(temp))
    verification = next(line for line in check.getvalue().splitlines() if line.startswith("VERIFIED "))
    print(f"TRIAL_VERIFIED id={header['id']} phase={header['phase']} repeat={header['repeat']} cap={header['cap']} " + verification)
    if expected_study == "foundation-v3":
        for line in check.getvalue().splitlines():
            if line.startswith(("SUBNORMAL_VERIFIED ", "FAMILY_ACCURACY ")):
                print(f"TRIAL_AUGMENTED id={header['id']} phase={header['phase']} cap={header['cap']} " + line)
    events = {}; observations = {}; mappings = {}; setups = {}; answers = {}; summary = None
    for line in lines:
        if line.startswith("EVENT "):
            row = fields(line); events[key(row)] = row
        elif line.startswith("BENCH "):
            row = fields(line)
            assert key(row) not in observations, "duplicate benchmark observation"
            observations[key(row)] = row
        elif line.startswith("MAPPING "):
            row = fields(line)
            assert key(row) not in mappings, "duplicate mapping observation"
            mappings[key(row)] = row
        elif line.startswith("SETUP "):
            row = fields(line); setups[row["case"]] = row
        elif line.startswith("ANSWER "):
            row = fields(line)
            assert key(row) not in answers, "duplicate answer observation"
            answers[key(row)] = row
        elif line.startswith("SUMMARY "):
            summary = fields(line)
    assert observations.keys() == events.keys(), "missing benchmark observations"
    if expected_study in {"foundation-v2-subnormal-v1", "foundation-v3"}:
        assert mappings.keys() == events.keys(), "missing mapping observations"
    assert summary is not None and summary["study"] == expected_study
    first = next(iter(events.values()))
    assert first["mode"] == ("Exhaustive" if header["reverse_modes"] == "true" else "Operational")
    grouped = collections.defaultdict(list)
    for identity, row in events.items():
        observation = observations[identity]
        assert int(observation["transform_ns"]) + int(observation["unscaling_ns"]) == int(row["scaling_ns"])
        assert int(observation["wall_ns"]) >= int(row["total_ns"])
        if row["mode"] == "Operational":
            assert int(row["exhaustive_solves"]) == 0
        grouped[row["case"], row["mode"]].append((row, observation))
    if expected_study == "foundation-v3":
        assert {identity: len(entries) for identity, entries in grouped.items()} == foundation_v3_manifest(), "incomplete foundation-v3 corpus"
        returned = {identity for identity, row in events.items()
                    if row['kind'] == 'solve' and row['outcome'] == 'Accepted'}
        assert answers.keys() == returned, "missing answer accuracy observation"
        for identity, answer in answers.items():
            assert events[identity]['oracle'] == 'Some(true)', "unvalidated returned answer"
            assert all(math.isfinite(float(answer[name])) for name in ['residual', 'backward', 'forward', 'known_error'])
            assert float(answer['backward']) <= 1e-12 and float(answer['known_error']) <= 1e-10
        print(f"ANSWER_ACCURACY id={header['id']} phase={header['phase']} cap={header['cap']} answers={len(answers)} " +
              " ".join(f"max_{name}={max(float(row[name]) for row in answers.values()):.9e}"
                       for name in ['residual', 'backward', 'forward', 'known_error']))
    phase_fields = ["lu_ns", "lu_solve_ns", "eta_ns", "eta_build_ns", "scaled_check_ns", "original_check_ns",
                    "condition_ns", "basis_check_ns", "exhaustive_ns", "refinement_ns", "recovery_ns", "total_ns", "oracle_ns"]
    for (case, mode), entries in sorted(grouped.items()):
        entries.sort(key=lambda pair: int(pair[0]["op"]))
        assert [int(row["op"]) for row, _ in entries] == list(range(len(entries))), "operation gap"
        complete = all(row["outcome"] == "Accepted" and row["oracle"] != "Some(false)" for row, _ in entries)
        signature = tuple((row["kind"], row["direction"], obs["model_hash"], obs["request_hash"]) for row, obs in entries)
        if complete:
            previous = signatures.setdefault((case, mode), signature)
            assert signature == previous, "completed cap paths do not have equivalent actual equations/RHSs"
        sample = {"case": case, "mode": mode, "cap": int(header["cap"]), "phase": header["phase"],
                  "repeat": int(header["repeat"]), "trial": int(header["id"]), "complete": complete,
                  "events": len(entries), "accepted": sum(row["outcome"] == "Accepted" for row, _ in entries),
                  "failed": sum(row["outcome"] == "NumericalFailure" for row, _ in entries),
                  "unavailable": sum(row["outcome"] == "Unavailable" for row, _ in entries),
                  "refactors": sum(int(row["refactor_attempts"]) for row, _ in entries),
                  "corrections": sum(int(row["refinements"]) for row, _ in entries)}
        sample.update({name: sum(int(row[name]) for row, _ in entries) for name in phase_fields})
        for field in ["wall_ns", "input_import_ns", "lu_import_ns", "transform_ns", "unscaling_ns"]:
            sample[field] = sum(int(obs[field]) for _, obs in entries)
        sample["mapping_ns"] = sum(int(mappings[key(row)]["check_ns"]) for row, _ in entries) if mappings else 0
        sample["import_ns"] = sample["input_import_ns"] + sample["lu_import_ns"]
        sample["kernel_ns"] = sum(sample[name] for name in ["lu_ns", "lu_solve_ns", "eta_ns", "eta_build_ns"])
        sample["basis_bytes"] = max(int(obs["original_bytes"])+int(obs["scaled_bytes"]) for _, obs in entries)
        sample["eta_bytes"] = 8*max(int(obs["eta_entries"]) for _, obs in entries)
        sample["max_nnz"] = max(int(obs["nnz"]) for _, obs in entries)
        samples.append(sample)
        print("CASE_SAMPLE " + " ".join(f"{k}={v}" for k, v in sample.items()))
    for case, setup in sorted(setups.items()):
        print(f"SETUP_SAMPLE trial={header['id']} phase={header['phase']} cap={header['cap']} case={case} "
              f"selection_input_ns={setup['selection_input_ns']} factor_selection_ns={setup['factor_selection_ns']} total_ns={setup['setup_total_ns']}")
    print(f"TRIAL_WALL id={header['id']} phase={header['phase']} cap={header['cap']} elapsed_ns={end['elapsed_ns']}")
    return summary


def strong_references(rows):
    assert len(rows) == 16
    expected = {(mode, str(checkpoint), direction) for mode in ["None", "RowsAndColumns"]
                for checkpoint in [0, 1, 4, 32] for direction in ["Normal", "Transpose"]}
    assert {(r["scaling"], r["checkpoint"], r["direction"]) for r in rows} == expected
    cache = {}; outcomes = collections.Counter()
    for row in rows:
        flat, rhs, known, values = [vector(row[k]) for k in ["matrix", "rhs", "known", "values"]]
        n = int(row["n"])
        assert len(flat) == n*n and len(rhs) == len(known) == n
        matrix = [flat[i*n:(i+1)*n] for i in range(n)]
        if row["direction"] == "Transpose": matrix = list(map(list, zip(*matrix)))
        identity = tuple(map(tuple, matrix)), tuple(rhs)
        if identity not in cache: cache[identity] = solve(matrix, rhs)
        reference = cache[identity]
        supplied = error(values, reference); generating = error(values, known)
        rhs_error = error(reference, known); back = backward(matrix, rhs, values)
        if values is None:
            assert row["outcome"] == "NumericalFailure"
        else:
            assert len(values) == n and back <= 1e-12
            assert (generating <= 1e-10) == (row["outcome"] == "Accepted")
        outcomes[row["outcome"]] += 1
        print(f"STRONG_REFERENCE scaling={row['scaling']} checkpoint={row['checkpoint']} direction={row['direction']} "
              f"outcome={row['outcome']} supplied_error={supplied:.9e} generating_error={generating:.9e} "
              f"rhs_generation_error={rhs_error:.9e} exact_backward={back:.9e}")
    return outcomes


def analyze_recovery(header, end, lines, temp, samples, signatures):
    # The strong-study evaluator reuses strong_references from this module.
    from evaluate_strong_recovery import main as validate_recovery
    temp.write_text("".join(lines))
    check=io.StringIO()
    with contextlib.redirect_stdout(check): validate_recovery(str(temp))
    verified=fields(check.getvalue().splitlines()[-1])
    print(f"RECOVERY_VERIFIED phase={header['phase']} repeat={header['repeat']} " + check.getvalue().splitlines()[-1])
    for line in check.getvalue().splitlines():
        if line.startswith(("CANDIDATE_REFERENCE ", "SYSTEM_REFERENCE ")):
            print(f"RECOVERY_REFERENCE phase={header['phase']} repeat={header['repeat']} " + line)
    for line in lines:
        if line.startswith("SYSTEM "):
            row=fields(line)
            identity=(row['case'],row['checkpoint'],row['direction'])
            signature=(row['matrix'],row['rhs'],row['known'])
            assert signatures.setdefault(identity,signature)==signature,"recovery supplied equations/RHS changed across replays"
        if line.startswith(("GATE ", "OPERATIONAL ", "DIAGNOSTIC ")):
            row=fields(line)
            section=line.split()[0]
            identity=(section,row['case'],row['checkpoint'],row['scaling'],row['direction'],row.get('mode','none'),row.get('budget','none'))
            outcome=row.get('outcome',row.get('stop'))
            sample={"phase":header['phase'],"repeat":int(header['repeat']),"identity":identity,"outcome":outcome}
            sample.update({k:int(v) for k,v in row.items() if k.endswith('_ns')})
            samples.append(sample)
            print("RECOVERY_SAMPLE " + " ".join(f"{k}={v}" for k,v in zip(['section','case','checkpoint','scaling','direction','mode','budget'],identity)) +
                  f" phase={header['phase']} repeat={header['repeat']} outcome={outcome} " + " ".join(f"{k}={v}" for k,v in sample.items() if k.endswith('_ns')))
    print(f"RECOVERY_WALL phase={header['phase']} repeat={header['repeat']} elapsed_ns={end['elapsed_ns']}")
    return verified


def main(path):
    opener = gzip.open if path.endswith(".gz") else open
    metadata = study = study_end = resource = None
    headers = []; summaries = []; controls = []; samples = []; signatures = {}
    current = None; trial_lines = []
    recovery=None; recovery_lines=[]; recovery_headers=[]; recovery_summaries=[]; recovery_samples=[]; recovery_signatures={}
    with tempfile.TemporaryDirectory(prefix="skm-foundation-analysis-") as directory:
        temp = pathlib.Path(directory) / "trial.txt"
        with opener(path, "rt") as source:
            for line in source:
                if line.startswith("RECOVERY_BEGIN "):
                    assert recovery is None and current is None
                    recovery=fields(line); recovery_headers.append(recovery); recovery_lines=[]
                    continue
                if recovery is not None:
                    if line.startswith("RECOVERY_END "):
                        end=fields(line)
                        assert (end['phase'],end['repeat'])==(recovery['phase'],recovery['repeat'])
                        recovery_summaries.append(analyze_recovery(recovery,end,recovery_lines,temp,recovery_samples,recovery_signatures))
                        recovery=None
                    else: recovery_lines.append(line)
                    continue
                if line.startswith("METADATA "): metadata = json.loads(line[len("METADATA "):])
                elif line.startswith("STUDY "): study = fields(line.replace(" f64 ", " precision=f64 "))
                elif line.startswith("TRIAL_BEGIN "):
                    assert current is None, "nested trial"
                    current = fields(line); trial_lines = []; headers.append(current)
                elif line.startswith("TRIAL_END "):
                    end = fields(line)
                    assert current is not None and current["id"] == end["id"], "trial boundary mismatch"
                    summaries.append(analyze_trial(current, end, trial_lines, temp, samples, signatures, study["version"]))
                    current = None
                elif line.startswith("STRONG_CONTROL "): controls.append(fields(line))
                elif line.startswith("STUDY_END "): study_end = fields(line)
                elif line.startswith("PROCESS_RESOURCE "): resource = json.loads(line[len("PROCESS_RESOURCE "):])
                elif line.startswith("HOST_MEMORY_"): print(line.strip())
                elif current is not None: trial_lines.append(line)
    assert current is None and recovery is None and metadata is not None and study is not None and study_end is not None
    assert metadata["study"] == study["version"] == study_end["version"] in {"foundation-v2", "foundation-v2-conditioning-v1", "foundation-v2-subnormal-v1", "foundation-v3"}
    caps = list(map(int, study["caps"].split(","))); warmups = int(study["warmups"]); repeats = int(study["repeats"])
    assert caps == [1, 4, 8, 16] and warmups == 2 and repeats == 5
    assert len(headers) == int(study_end["trials"]) == (warmups+repeats)*len(caps)
    assert [int(h["id"]) for h in headers] == list(range(len(headers)))
    for phase, count in [("warmup", warmups), ("measured", repeats)]:
        assert {(int(h["cap"]), int(h["repeat"])) for h in headers if h["phase"] == phase} == {(c, i) for c in caps for i in range(count)}
        assert sum(h["phase"] == phase for h in headers) == count*len(caps)
    for cap in caps:
        assert {h["reverse_modes"] for h in headers if h["phase"] == "measured" and int(h["cap"]) == cap} == {"true", "false"}, "mode order not counterbalanced"
    if study['version']=='foundation-v3':
        assert int(study['recovery_warmups']) == warmups and int(study['recovery_repeats']) == repeats
        assert len(recovery_headers)==int(study_end['recovery_trials'])==warmups+repeats
        assert [(h['phase'],int(h['repeat'])) for h in recovery_headers]==[('warmup',i) for i in range(warmups)]+[('measured',i) for i in range(repeats)]
    assert resource is not None and resource["exit_code"] == 1
    print("PROCESS_RESOURCE " + json.dumps(resource, sort_keys=True))
    for relative, digest in metadata["source_sha256"].items():
        current_digest = hashlib.sha256(ROOT.joinpath(relative).read_bytes()).hexdigest()
        if relative == "scripts/evaluate_foundation_benchmark.py":
            if current_digest != digest:
                version = "foundation-v3" if study['version'] == 'foundation-v3' else "foundation-v2"
                snapshot = ROOT / f"docs/benchmarks/{version}-measured-analyzer-2026-11-08.py.gz"
                assert hashlib.sha256(gzip.decompress(snapshot.read_bytes())).hexdigest() == digest, "measured analyzer snapshot mismatch"
            print(f"ANALYZER_VERSION source={relative} measured_snapshot_sha256={digest} current_sha256={current_digest}")
        else:
            assert current_digest == digest, f"measurement source hash mismatch: {relative}"
    outcomes = strong_references(controls)
    phase_fields = ["wall_ns", "import_ns", "transform_ns", "unscaling_ns", "lu_ns", "lu_solve_ns", "eta_ns", "eta_build_ns", "kernel_ns",
                    "scaled_check_ns", "original_check_ns", "condition_ns", "basis_check_ns", "exhaustive_ns", "refinement_ns", "recovery_ns", "mapping_ns", "oracle_ns"]
    groups = collections.defaultdict(list)
    for sample in samples:
        if sample["phase"] == "measured": groups[sample["case"], sample["mode"], sample["cap"], sample["complete"]].append(sample)
    for (case, mode, cap, complete), group in sorted(groups.items()):
        print(f"CASE_SUMMARY case={case} mode={mode} cap={cap} complete={complete} samples={len(group)} " +
              " ".join(name[:-3]+"_ms="+spread([s[name]/1e6 for s in group]) for name in phase_fields) +
              f" max_basis_bytes={max(s['basis_bytes'] for s in group)} max_eta_bytes={max(s['eta_bytes'] for s in group)} max_nnz={max(s['max_nnz'] for s in group)}")
    for case, mode in sorted({(s["case"], s["mode"]) for s in samples}):
        comparable = all(len(groups.get((case, mode, cap, True), [])) == repeats for cap in caps)
        if comparable:
            for cap in caps:
                group = groups[case, mode, cap, True]
                print(f"CAP_COMPARISON case={case} mode={mode} cap={cap} complete_samples={repeats} "
                      f"wall_ms={statistics.median(s['wall_ns']/1e6 for s in group):.6f} "
                      f"kernel_ms={statistics.median(s['kernel_ns']/1e6 for s in group):.6f} "
                      f"oracle_ms={statistics.median(s['oracle_ns']/1e6 for s in group):.6f}")
    recovery_groups=collections.defaultdict(list)
    for row in recovery_samples:
        if row['phase']=='measured': recovery_groups[row['identity'],row['outcome']].append(row)
    recovery_counts=collections.Counter(row['identity'] for row in recovery_samples if row['phase']=='measured')
    assert all(count==repeats for count in recovery_counts.values())
    for (identity,outcome), group in sorted(recovery_groups.items()):
        print("RECOVERY_SUMMARY " + " ".join(f"{k}={v}" for k,v in zip(['section','case','checkpoint','scaling','direction','mode','budget'],identity)) +
              f" outcome={outcome} samples={len(group)} " + " ".join(k[:-3]+"_ms="+spread([r[k]/1e6 for r in group]) for k in group[0] if k.endswith('_ns')))
    if recovery_summaries:
        print("RECOVERY_TOTALS " + " ".join(f"{k}={sum(int(r[k]) for r in recovery_summaries)}" for k in recovery_summaries[0]))
    totals = {field: sum(int(s[field]) for s in summaries) for field in ["events", "accepted", "numerical_failures", "unavailable", "accepted_solves", "oracle_failures"]}
    print("VERIFIED " + " ".join(f"{k}={v}" for k, v in totals.items()) +
          f" trials={len(headers)} warmup_trials={warmups*len(caps)} measured_trials={repeats*len(caps)} "
          f"strong_controls={len(controls)} strong_accepted={outcomes['Accepted']} strong_accuracy_failures={outcomes['AccuracyFailure']}")


if __name__ == "__main__":
    main(sys.argv[1])
