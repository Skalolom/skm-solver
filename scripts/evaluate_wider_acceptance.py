#!/usr/bin/env python3
"""Independent supplied-equation challenge of the retained ticket-24 policy."""

from fractions import Fraction as F
from evaluate_basis_reliability import norm


def validate_answer(matrix, rhs, candidate, reference, outcome):
    """An exact point reference must satisfy the original supplied equations."""
    if reference is not None:
        assert [sum(a*x for a, x in zip(line, reference)) for line in matrix] == rhs
    if candidate is None:
        assert outcome == 'Unavailable'
        return 'UnavailableAnswer', None, None
    residual = norm([b-sum(a*x for a, x in zip(line, candidate)) for line, b in zip(matrix, rhs)])
    scale = max(sum(map(abs, line)) for line in matrix)*norm(candidate)+norm(rhs)
    backward = residual/scale if scale else residual
    error = None if reference is None else norm([x-y for x, y in zip(candidate, reference)])/max(F(1), norm(reference))
    accuracy = ('Indeterminate' if reference is None else
                'Accurate' if error <= F.from_float(1e-10) and backward <= F.from_float(1e-12) else 'Inaccurate')
    if outcome == 'Supported':
        assert accuracy != 'Inaccurate', 'inaccurate supported answer fails candidate gate'
    return accuracy, error, backward

import collections
import gzip
import importlib.util
import json
import sys
import time
from frozen_wider_policy import ADDITIONS, COMMIT, FIXTURE, ROOT, VERSION, sha, snapshot
from evaluate_acceptance_challenge import digest, signature, transcript_record
from evaluate_conditioning_challenge import Reference
from evaluate_fresh_acceptance import evaluate as evaluate_fresh
from evaluate_sparse_safeguards import fields
from evaluate_basis_reliability import vector

PATTERNS = ('Known', 'Alternate', 'Cancellation', 'Zero')
WORK = ('raw', 'corrections', 'refactors', 'exhaustive', 'orderings', 'checks', 'passes')


def audit(lines):
    assert __debug__, 'evidence checks require assertions'
    assert lines, 'missing evidence'
    fixture = json.loads((ROOT/FIXTURE).read_text())
    assert fixture['version'] == VERSION and fixture['frozen_commit'] == COMMIT
    assert fixture['policy_identity'] == 'ticket24-retained-revised-at-875de41'
    for path, expected in fixture['reference_sha256'].items():
        assert sha((ROOT/path).read_bytes()) == expected, ('reference arithmetic changed', path)
    for path, expected in fixture['history_sha256'].items():
        assert sha((ROOT/path).read_bytes()) == expected, ('historical evidence changed', path)
    observed = {}
    for line in lines:
        if line.startswith(('F_RESULT ', 'F_STEP ', 'F_ATTEMPT ')):
            key, round_, value = transcript_record(line)
            assert (key, round_) not in observed, ('duplicate evidence', key)
            observed[key, round_] = value
    assert observed == {(key, r): value for key, value in fixture['transcript'].items()
                        for r in range(4)}, 'changed/missing intermediate or final evidence'
    invalid = [fields(line) for line in lines if line.startswith('F_INVALID ')]
    assert invalid == fixture['invalid']
    assert len(invalid) == 2 and all(r['rejected'] == 'true' and r['raw'] == r['exhaustive'] == '0' for r in invalid)
    metadata = [json.loads(line.split(' ', 1)[1]) for line in lines if line.startswith('METADATA ')]
    assert len(metadata) == 1 and metadata[0]['frozen_commit'] == COMMIT
    # The existing inventory/proof verifier runs against the exact archived
    # source tree, not later arithmetic on the current branch. It is isolated
    # in its own module so parallel callers never change another audit's ROOT.
    with snapshot() as root:
        for path, expected in fixture['policy_sha256'].items():
            assert sha((root/path).read_bytes()) == expected, ('frozen arithmetic changed', path)
        spec = importlib.util.spec_from_file_location('ticket28_frozen_inventory', root/'scripts/evaluate_fresh_acceptance.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        records = module.audit(lines, version=VERSION, case_count=len(fixture['cases']),
                               fixture=FIXTURE, patterns=PATTERNS, extra_sources=ADDITIONS)
    cases, systems, results, steps, attempts, summary, resource = records
    old = json.loads((ROOT/'docs/benchmarks/acceptance-challenge-fixtures-v1.json').read_text())
    assert set(old['cases']) <= cases.keys(), 'lost historical controls'
    for name, expected in old['cases'].items():
        assert digest(cases[name]) == expected, ('historical matrix changed', name)
    for key, expected in old['systems'].items():
        assert digest(systems[tuple(key.split('|'))]) == expected, ('historical RHS changed', key)
    for key, row in results.items():
        if key[0] in old['cases']:
            assert signature(row) == old['results']['|'.join(map(str, key[:4]))], 'historical outcome changed'
        n = int(cases[key[0]]['n'])
        for field in ('candidate', 'witness', 'bounds', 'weights'):
            value = vector(row[field])
            assert value is None or len(value) == n
        assert all(len(vector(r['values'])) == n for r in steps[key])
        assert all(int(row[f]) >= 0 for f in row if f.endswith('_ns'))
        assert all(int(row[f]) >= 0 for f in WORK)
        # Timing variation cannot hide a negative resource observation.
    assert resource['process_wall_ns'] > 0 and resource['peak_rss_bytes'] > 0
    return records


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    records = audit(lines)
    audit_ns = time.perf_counter_ns()-start
    cases, systems, results, steps, attempts, summary, resource = records
    conditions = {}
    reference_ns = 0
    for name, row in cases.items():
        n = int(row['n'])
        if n > 20:
            conditions[name] = None
            continue
        before = time.perf_counter_ns()
        encoded = row['matrix'].split(',')
        entries = ','.join(f'{i}:{j}:{encoded[i*n+j]}' for i in range(n) for j in range(n)
                           if vector(encoded[i*n+j])[0])
        ref = Reference(dict(n=str(n), family='wider', entries=entries))
        conditions[name] = ref
        reference_ns += time.perf_counter_ns()-before
        if emit:
            print('CONDITION '+json.dumps(dict(case=name, reference=ref.kind,
                  normal=str(ref.conditions[0]) if ref.conditions else None,
                  transpose=str(ref.conditions[1]) if ref.conditions else None), sort_keys=True))
    historical = json.loads((ROOT/'docs/benchmarks/independent-conditioning-fixtures-v1.json').read_text())
    for row in historical['fixtures']:
        name = row['case']
        assert name in cases
        if row.get('exact_conditions'):
            assert conditions[name].conditions == tuple(F(v) for v in row['exact_conditions'])
        if emit:
            print('HISTORICAL '+json.dumps(dict(case=name, finding=row['unresolved'],
                  events=[r for r in row['events'] if r['op'] == '0']), sort_keys=True))
    counts = collections.Counter()
    maxima = collections.Counter()
    timing = collections.Counter()
    point_cache = {}

    def observe(key, row, matrix, rhs, candidate, reference, category):
        nonlocal reference_ns
        before = time.perf_counter_ns()
        ref = conditions[key[0]]
        if ref is not None and ref.conditions is not None:
            if key[:3] not in point_cache:
                point_cache[key[:3]] = ref.answer(rhs, key[1])
            reference = point_cache[key[:3]]
        accuracy, error, backward = validate_answer(matrix, rhs, candidate, reference, row['outcome'])
        if row['outcome'] == 'Supported' and reference is None:
            # evaluate_fresh already checked the sufficient comparison theorem
            # against original rational equations for this precise request.
            accuracy = 'RigorousBoundAccurate'
        if candidate is not None and reference is None and row['outcome'] != 'Supported':
            accuracy = 'Indeterminate'
        phase = 'warmup' if key[4] == 0 else 'measured'
        group = 'independent' if key[0].startswith('new/') else 'historical-control'
        counts[phase, group, row['outcome'], accuracy, category] += 1
        for field in WORK:
            maxima[field] = max(maxima[field], int(row[field]))
        for field in ('proof_ns', 'checking_ns', 'initial_ns', 'request_ns', 'witness_ns', 'total_ns'):
            timing[phase, field] += int(row[field])
        reference_ns += time.perf_counter_ns()-before
        if emit and key[4] == 1:
            print('ANSWER '+json.dumps(dict(case=key[0], direction=key[1], pattern=key[2], budget=key[3],
                  outcome=row['outcome'], accuracy=accuracy, reference=category,
                  error=str(error) if error is not None else None,
                  backward=str(backward) if backward is not None else None), sort_keys=True))

    before = time.perf_counter_ns()
    # Independently reconstruct and check comparison certificates, absolute
    # error enclosures and all supported answers in original coordinates.
    evaluate_fresh(lines, auditor=lambda _: records, observe=observe)
    bound_and_reference_ns = time.perf_counter_ns()-before
    if emit:
        print('COUNTS '+json.dumps({'|'.join(k): v for k, v in sorted(counts.items())}, sort_keys=True))
        print('WORK_MAXIMA '+json.dumps(dict(maxima), sort_keys=True))
        print('COST '+json.dumps(dict(operational_ns={'|'.join(k): v for k, v in timing.items()},
              evidence_audit_ns=audit_ns, point_condition_and_metric_ns=reference_ns,
              bound_and_answer_audit_ns=bound_and_reference_ns,
              total_offline_ns=time.perf_counter_ns()-start, process=resource), sort_keys=True))
        print(f'VERIFIED trials={len(results)} false_acceptances=0 invalid_bounds=0 policy=ticket24-retained-revised-at-875de41 universal_guarantee=false')
    return counts


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    with (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1], 'rt') as source:
        evaluate(list(source), emit=True)
