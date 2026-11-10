#!/usr/bin/env python3
"""Exact supplied-equation challenge; references never enter operational work."""
import collections
import gzip
import hashlib
import json
import pathlib
import sys
import time
from fractions import Fraction as F
from evaluate_basis_reliability import backward, norm, vector
from evaluate_conditioning_challenge import Reference
from evaluate_fresh_acceptance import audit as audit_fresh, evaluate as evaluate_fresh
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURE = 'docs/benchmarks/acceptance-challenge-fixtures-v1.json'
VERSION = 'independent-acceptance-v1'
PATTERNS = ('Known', 'Alternate', 'Cancellation', 'Zero')
SOURCES = ('scripts/evaluate_acceptance_challenge.py', 'scripts/test_acceptance_challenge.py', FIXTURE)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def signature(row):
    # Timing observations vary. All other emitted result bits and failed work
    # are frozen, including witness, proof, candidate selection and stop reason.
    return digest({k: v for k, v in row.items() if k != 'round' and not k.endswith('_ns')})


def transcript_record(line):
    """Pin intermediate answers and complete failure messages as well as results."""
    prefix = line.split(' ', 1)[0]
    row = fields(line)
    key = '|'.join([prefix, row['case'], row['direction'], row['pattern'], row['budget'],
                    row.get('step', row.get('attempt', 'result'))])
    # Full text preserves quoted errors, which the field parser intentionally
    # omits. Only round and timing observations may vary across repetitions.
    header, separator, errors = line.rstrip('\r\n').partition(' error=')
    volatile = {'round', 'proof_ns', 'checking_ns', 'initial_ns', 'request_ns',
                'witness_ns', 'total_ns', 'wall_ns'}
    stable = ' '.join(word for word in header.split() if word.split('=', 1)[0] not in volatile)
    stable += separator + errors
    return key, int(row['round']), hashlib.sha256(stable.encode()).hexdigest()


def audit(lines):
    assert lines, 'missing challenge evidence'
    fixtures = json.loads((ROOT/FIXTURE).read_text())
    assert fixtures['version'] == VERSION
    for path, expected in fixtures['policy_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, ('frozen policy changed', path)
    for path, expected in fixtures['history_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, ('historical evidence changed', path)
    invalid = [fields(line) for line in lines if line.startswith('F_INVALID ')]
    assert invalid == fixtures['invalid'], 'missing/changed invalid-input controls'
    assert all(r['rejected']=='true' and r['raw']==r['exhaustive']=='0' for r in invalid)
    transcript = set()
    for line in lines:
        if line.startswith(('F_RESULT ', 'F_STEP ', 'F_ATTEMPT ')):
            key, round_, observed = transcript_record(line)
            assert (key, round_) not in transcript, ('duplicate transcript record', key, round_)
            transcript.add((key, round_))
            assert fixtures['transcript'].get(key) == observed, ('changed transcript record', key, round_)
    assert transcript == {(key, round_) for key in fixtures['transcript'] for round_ in range(4)}, 'incomplete transcript'
    records = audit_fresh(lines, version=VERSION, case_count=len(fixtures['cases']), fixture=FIXTURE,
                          patterns=PATTERNS, extra_sources=SOURCES)
    cases, systems, results, steps, attempts, summary, resource = records
    expected = fixtures['results']
    assert {'|'.join(map(str, key[:4])) for key in results} == expected.keys()
    for key, row in results.items():
        assert signature(row) == expected['|'.join(map(str, key[:4]))], ('changed frozen outcome', key)
        n = int(cases[key[0]]['n'])
        for field in ['candidate', 'witness', 'bounds', 'weights']:
            value = vector(row[field])
            assert value is None or len(value)==n, ('invalid vector length', key, field)
        assert all(len(vector(r['values']))==n for r in steps[key])
        assert all(int(row[f])>=0 for f in row if f.endswith('_ns'))
    return records


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    records = audit(lines)
    cases, systems, results, steps, attempts, summary, resource = records
    fixtures = json.loads((ROOT/FIXTURE).read_text())
    conditions = {}
    reference_ns = 0
    historical = json.loads((ROOT/'docs/benchmarks/independent-conditioning-fixtures-v1.json').read_text())
    for name, row in cases.items():
        n = int(row['n'])
        if n>20:
            if emit: print(f'CONDITION case={name} reference=UnavailableGeneralSparse normal=none transpose=none')
            continue
        before = time.perf_counter_ns()
        encoded = row['matrix'].split(',')
        entries = ','.join(f'{i}:{j}:{encoded[i*n+j]}' for i in range(n) for j in range(n) if vector(encoded[i*n+j])[0])
        reference = Reference(dict(n=str(n), family='challenge', entries=entries))
        reference_ns += time.perf_counter_ns()-before
        conditions[name] = reference.conditions
        if emit:
            values = reference.conditions
            print(f'CONDITION case={name} reference={reference.kind} normal={values[0] if values else "none"} transpose={values[1] if values else "none"}')
    for old in historical['fixtures']:
        name = old['case']
        assert name in cases, ('lost historical counterexample', name)
        n = int(cases[name]['n'])
        encoded = cases[name]['matrix'].split(',')
        original = {(int(i),int(j)):bits for i,j,bits in (entry.split(':') for entry in old['entries'].split(','))}
        assert all(vector(encoded[i*n+j])[0] == vector(original.get((i,j), '0000000000000000'))[0] for i in range(n) for j in range(n)), ('historical matrix changed',name)
        if old.get('exact_conditions'):
            assert conditions[name] == tuple(F(v) for v in old['exact_conditions'])
        if emit:
            events = [r for r in old['events'] if r['op']=='0']
            print('HISTORICAL '+json.dumps(dict(case=name, finding=old['unresolved'], events=events), sort_keys=True))
    counts = collections.Counter()
    max_work = collections.Counter()
    def observe(key, row, matrix, rhs, candidate, reference, category):
        if reference is not None:
            assert [sum(a*x for a,x in zip(line,reference)) for line in matrix]==rhs, ('invalid point reference', key)
        accuracy = 'NoCandidate'
        point_error = None
        if candidate is not None and reference is not None:
            point_error = norm([x-y for x,y in zip(candidate,reference)])/max(F(1),norm(reference))
            accuracy = 'Accurate' if point_error<=F.from_float(1e-10) and backward(matrix,rhs,candidate)<=1e-12 else 'Inaccurate'
        elif candidate is not None:
            accuracy = 'BoundAccurate' if row['outcome']=='Supported' else 'ReferenceUnavailable'
        phase = 'warmup' if key[4]==0 else 'measured'
        counts[phase,row['outcome'],accuracy,category] += 1
        for field in ['raw','corrections','refactors','exhaustive','orderings','checks','passes']:
            max_work[field] = max(max_work[field],int(row[field]))
        if emit and key[4]==1:
            print(f'ACCURACY case={key[0]} direction={key[1]} pattern={key[2]} budget={key[3]} outcome={row["outcome"]} accuracy={accuracy} reference={category} point_error={float(point_error) if point_error is not None else "none"}')
    before = time.perf_counter_ns()
    evaluate_fresh(lines, emit=emit, auditor=lambda _: records, observe=observe)
    evaluation_ns = time.perf_counter_ns()-before
    if emit:
        print('ACCURACY_COUNTS '+json.dumps({'|'.join(k):v for k,v in sorted(counts.items())}, sort_keys=True))
        print('WORK_MAXIMA '+json.dumps(dict(max_work), sort_keys=True))
        print('POLICY '+json.dumps(dict(identity=fixtures['policy_identity'], sha256=fixtures['policy_sha256']), sort_keys=True))
        print(f'INVALID references=NonfiniteInput controls={len(fixtures["invalid"])} answers=0 raw=0')
        print('OFFLINE_COST '+json.dumps(dict(condition_reference_ns=reference_ns, answer_and_bound_audit_ns=evaluation_ns, total_ns=time.perf_counter_ns()-start), sort_keys=True))
        print(f'CHALLENGE_VERIFIED trials={len(results)} false_acceptances=0 invalid_bounds=0 universal_guarantee=false')
    return counts


if __name__=='__main__':
    assert __debug__, 'run without -O; evidence checks require assertions'
    opener = gzip.open if sys.argv[1].endswith('.gz') else open
    with opener(sys.argv[1], 'rt') as source:
        evaluate(list(source), emit=True)
