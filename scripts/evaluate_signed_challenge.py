#!/usr/bin/env python3
"""Ticket-33 offline challenge of the retained, non-adopted signed experiment.

Reuse its frozen evidence audit, then independently check the concrete large
skew-path blocker using exact tridiagonal elimination and a coercivity bound.
No generating vector, numerical proposal or operational proof enters this
reference. This adds no operational acceptance path or new matrix corpus.
"""
import collections
import gzip
import hashlib
import json
import pathlib
import sys
import time
from fractions import Fraction as Q

from evaluate_basis_reliability import norm, vector
from evaluate_revised_lifecycle import ProofAudit
from evaluate_sparse_signed import directed, evaluate as evaluate_frozen, inventory, residual, sparse

VERSION = 'signed-challenge-non-adoption-v1'


def check_skew_request(matrix, request, result):
    """Prove the supplied path nonsingular and classify its actual candidate.

    A=alpha*I+K, K^T=-K, alpha>0 gives ||A^-1||2 <= 1/alpha.
    Using sqrt(n)<=n gives the rational sufficient infinity-condition bound
    ||A||inf*n/alpha. Positive exact Thomas pivots also prove uniqueness.
    """
    a = directed(sparse(matrix), request['direction'])
    n = len(a)
    assert n >= 2
    alpha = a[0].get(0, Q(0))
    assert alpha > 0, 'no positive symmetric part'
    for i, row in enumerate(a):
        assert row.get(i) == alpha
        assert set(row) == set(range(max(0, i-1), min(n, i+2))), 'not a connected path'
        if i+1 < n:
            assert row[i+1] != 0 and row[i+1] == -a[i+1][i], 'not skew off diagonal'
    b = vector(request['rhs'])
    assert b is not None and len(b) == n
    diagonal = [alpha] * n
    reduced = b[:]
    for i in range(1, n):
        assert diagonal[i-1] > 0
        multiplier = a[i][i-1] / diagonal[i-1]
        diagonal[i] -= multiplier*a[i-1][i]
        reduced[i] -= multiplier*reduced[i-1]
    assert diagonal[-1] > 0
    point = [Q(0)] * n
    point[-1] = reduced[-1]/diagonal[-1]
    for i in reversed(range(n-1)):
        point[i] = (reduced[i]-a[i][i+1]*point[i+1])/diagonal[i]
    assert residual(a, b, point) == 0, 'reference does not solve supplied bits'
    condition = max(sum(map(abs, row.values())) for row in a)*n/alpha
    forward_limit = Q.from_float(float(result['forward_limit']))
    backward_limit = Q.from_float(float(result['backward_limit']))
    assert 0 <= forward_limit <= Q.from_float(1e-10)
    assert 0 <= backward_limit <= Q.from_float(1e-12)
    x = vector(result['candidate'])
    answer = dict(n=n, nnz=sum(map(len, a)), condition_inf_upper=str(condition),
                  accuracy='UnavailableAnswer', forward_error=None, backward_error=None)
    if x is not None:
        assert len(x) == n
        forward = norm([v-w for v, w in zip(x, point)])/max(Q(1), norm(point))
        r = residual(a, b, x)
        denominator = max(sum(map(abs, row.values())) for row in a)*norm(x)+norm(b)
        backward = r/denominator if denominator else r
        answer.update(accuracy='Accurate' if forward <= forward_limit and backward <= backward_limit
                      else 'Inaccurate', forward_error=str(forward), backward_error=str(backward))
    return answer


def challenge_blockers(data):
    """Check every retained large skew-path request, including zero budgets."""
    names = {f'r{round}/extension:skew-path-n{n}:b{budget}/Revised/chain'
             for round in range(3) for n in (96, 128) for budget in (0, 3)}
    observed = {name for name in data['S_MATRIX'] if '/extension:skew-path-' in name}
    assert observed == names, 'missing or extra blocker matrices'
    expected = {(name, op) for name in names for op in range(1, 9)}
    assert {key for key in data['K_RESULT'] if key[0] in names} == expected
    answers = []
    for name, op in sorted(expected):
        key = name, op
        initial = data['S_EVENT'][name, 0]
        assert initial['outcome'] == 'NumericalFailure' and initial['raw'] == initial['lu'] == '0'
        assert data['S_EVENT'][key]['outcome'] == 'Unavailable'
        result = data['K_RESULT'][key]
        assert result['baseline'] == 'false' and result['signed'] == result['combined'] == 'Unsupported'
        answer = check_skew_request(data['S_MATRIX'][name], data['S_REQUEST'][key], result)
        assert answer['n'] == (96 if '-n96:' in name else 128)
        assert answer['accuracy'] == 'Accurate', ('blocker candidate is not verified accurate', key)
        answer.update(case=name, op=op, direction=data['S_REQUEST'][key]['direction'])
        answers.append(answer)
    return answers


def audit_retained_operation(data):
    """Check initialization claims even for sessions returning no answers."""
    counts = collections.Counter()
    rounds = collections.defaultdict(collections.Counter)
    assert data['P_STORAGE'].keys() == data['S_EVENT'].keys(), 'missing storage evidence'
    for (name, op), event in data['S_EVENT'].items():
        session = data['S_SESSION'][name]
        initial = data['S_EVENT'][name, 0]
        factor = event['kind'] == 'factor'
        assert factor == (op == 0)
        assert int(event['raw']) <= (0 if factor else int(session['budget'])+4)
        assert int(event['corrections']) <= (0 if factor else int(session['budget']))
        assert int(event['lu']) <= (1 if factor else int(event['refactors']))
        assert int(event['mapping_checks']) <= int(event['raw'])
        for field, cap in [('orderings', 2), ('checks', 132), ('passes', 128)]:
            assert int(event[field]) <= (cap if factor else 0)
        if factor:
            counts[name[:2]+'|'+initial['outcome']] += 1
            if initial['outcome'] == 'Accepted':
                proof = ProofAudit(data['S_MATRIX'][name], initial, session)
                assert all(proof.proofs.values()), 'invalid initialized readiness'
        elif initial['outcome'] != 'Accepted':
            assert event['outcome'] == 'Unavailable' and event['raw'] == event['lu'] == '0'
        row = data['P_STORAGE'][name, op]
        stored = initial['outcome'] == 'Accepted'
        assert row['stored'] == str(stored).lower()
        n = int(session['n'])
        nnz = sum(map(len, sparse(data['S_MATRIX'][name])))
        assert int(row['nnz']) == (nnz if stored else 0)
        # 64-bit Vec headers + geometrically grown (usize,f64) column payloads;
        # generous O(n+nnz) bound excludes LU, proof weights and allocator metadata.
        for field in ('original_bytes', 'scaled_bytes'):
            assert 0 <= int(row[field]) <= (88*n+32*nnz if stored else 0)
        assert row['eta_entries'] == row['eta_payload_bytes'] == row['updates'] == '0'
        for field in ('total_ns', 'proof_ns', 'check_ns', 'scaling_ns', 'lu_ns', 'solve_ns'):
            rounds[name[:2]]['baseline_'+field] += int(event[field])
    for (name, op), row in data['K_RESULT'].items():
        if name.startswith('r'):
            for field in ('generation_ns', 'construction_ns', 'checking_ns', 'import_ns', 'recorder_ns'):
                rounds[name[:2]][field] += int(row[field])
    return dict(initializations=dict(counts), round_totals_ns=dict(rounds))


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    # This checks every supplied-bit answer/certificate, complete provenance,
    # historical ticket-24/29 controls, failed work and dimension-specific caps.
    frozen = evaluate_frozen(lines)
    data = inventory(lines)
    operation = audit_retained_operation(data)
    reference_start = time.perf_counter_ns()
    blockers = challenge_blockers(data)
    blocker_ns = time.perf_counter_ns()-reference_start
    counts = collections.Counter()
    for key, count in frozen['counts'].items():
        parts = key.split('|')
        if len(parts) != 6:
            continue  # Separate outside-f64 representability annotations remain in frozen.
        phase, baseline, signed, combined, accuracy, reference = parts
        outcome = 'Supported' if baseline == 'true' else 'Declined'
        counts['|'.join((phase, outcome, accuracy, reference))] += count
    storage = {}
    for (name, op), row in data['P_STORAGE'].items():
        if not name.startswith('r1/') or row['stored'] != 'true':
            continue
        n = data['S_MATRIX'][name]['n']
        group = storage.setdefault(n, {})
        for field in ('nnz', 'original_bytes', 'scaled_bytes', 'eta_payload_bytes'):
            value = int(row[field])
            low, high = group.get(field, (value, value))
            group[field] = [min(low, value), max(high, value)]
    summary = dict(version=VERSION, selected_policy='combined-comparison-rounded-v1',
                   adoption='retained baseline after non-adoption', operational_additions=0,
                   operational_losses=0, baseline_counts=dict(sorted(counts.items())),
                   blockers=len(blockers), blocker_reference_ns=blocker_ns,
                   operation=operation,
                   owned_baseline_storage_by_n=storage, frozen=frozen,
                   evaluator_ns=time.perf_counter_ns()-start)
    if emit:
        for answer in blockers:
            print('BLOCKER '+json.dumps(answer, sort_keys=True))
        print('VERIFIED '+json.dumps(summary, sort_keys=True))
    return summary


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    path = pathlib.Path(sys.argv[1])
    scripts = pathlib.Path(__file__).resolve().parent
    print('CHALLENGE_PROVENANCE '+json.dumps(dict(
        capture_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        source_sha256={p: hashlib.sha256((scripts/p).read_bytes()).hexdigest()
                       for p in ('evaluate_signed_challenge.py', 'test_signed_challenge.py')}), sort_keys=True))
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt') as source:
        evaluate(list(source), emit=True)
