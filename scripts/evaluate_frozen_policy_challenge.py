#!/usr/bin/env python3
"""Ticket-44 offline challenge of ticket 42's retained policy, without adoption.

The frozen evaluator checks every supplied-bit point and bound. This evaluator
adds a separate exact continuant reference for the decisive graded paths and
checks the ticket-42 handoff rather than regenerating any historical fixture.
No reference computation participates in operational acceptance.
"""
import collections
import gzip
import hashlib
import json
import lzma
import pathlib
import sys
import time
from fractions import Fraction as Q

import evaluate_ordering_equilibration as frozen
from historical_evidence import ORDERING_REVISION, source_snapshot, verified_inventory, verify_files
from evaluate_basis_reliability import norm, vector
from evaluate_connected_challenge import check_coercive_request
from evaluate_connected_signed import directed, residual, sparse
from evaluate_signed_challenge import audit_retained_operation

ROOT = frozen.ROOT
VERSION = 'frozen-policy-challenge-non-adoption-v1'
POLICY = 'combined-comparison-rounded-v1'
HANDOFF = ROOT / 'docs/benchmarks/reusable-readiness-inventory-v1.json'
# Recorded in the ticket-44 challenge inventory.
HANDOFF_SHA256 = '4d88e875efc79f77afb3835953246d16452bb4ae7706457a42d2793ec2931170'
MANIFEST = ROOT / 'docs/benchmarks/frozen-policy-challenge-inventory-v1.json'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def actual_inputs(data):
    """Reconstruct all three actual-input inventories before collapsing rounds."""
    rounds = collections.defaultdict(dict)
    for name, session in sorted(data['S_SESSION'].items()):
        round_name, name_key = name.split('/', 1)
        matrix = data['S_MATRIX'][name]
        requests = {str(op): {field: row[field] for field in ('direction', 'rhs', 'known')}
                    for (case, op), row in sorted(data['S_REQUEST'].items()) if case == name}
        rounds[round_name][name_key] = dict(
            session_sha256=digest({k: v for k, v in session.items() if k != 'case'}),
            matrix_sha256=digest({k: v for k, v in matrix.items() if k != 'case'}),
            requests_sha256=digest(requests), request_count=len(requests),
            n=int(matrix['n']), nnz=sum(map(len, sparse(matrix))))
    assert set(rounds) == {'r0', 'r1', 'r2'}, 'missing replay round'
    assert rounds['r0'] == rounds['r1'] == rounds['r2'], 'changed actual inputs between rounds'
    return rounds['r1']


def audit_handoff(data, lines):
    handoff = verified_inventory(HANDOFF, HANDOFF_SHA256)
    assert handoff['version'] == 'reusable-readiness-retained-v1'
    assert handoff['selected_policy'] == POLICY
    assert handoff['operational_additions'] == handoff['operational_losses'] == 0
    assert actual_inputs(data) == handoff['actual_inputs'], 'changed ticket-42 actual input'
    meta = json.loads(next(line.split(' ', 1)[1] for line in lines if line.startswith('METADATA ')))
    assert meta['binary_sha256'] == handoff['binary_sha256'], 'changed frozen executable'
    assert frozen.prior.transcript(lines) == handoff['ordering_transcript_sha256']
    assert handoff['review_base'] == ORDERING_REVISION, 'changed ticket-42 review base'
    source_snapshot(ROOT, ORDERING_REVISION, handoff['source_sha256'])
    verify_files(ROOT, handoff['history_sha256'])
    for row in handoff['captures'].values():
        verify_files(ROOT, {row['path']: row['sha256']})
    return handoff


def path_point(a, b):
    """Exact tridiagonal continuants: no numerical LU or proposed certificate.

    Positive diagonal and opposite-sign adjacent pairs imply positive leading
    continuants D[k]=a[k,k]D[k-1]-a[k,k-1]a[k-1,k]D[k-2]. Thus every leading
    minor is positive and the supplied path is nonsingular, even after grading.
    Fraction-free forward elimination and back substitution solve its RHS.
    """
    n = len(a)
    assert n >= 2 and len(b) == n
    for i, row in enumerate(a):
        assert set(row) == set(range(max(0, i-1), min(n, i+2))), 'not a connected path'
        assert row[i] > 0, 'nonpositive diagonal'
        if i:
            assert row[i-1] * a[i-1][i] < 0, 'not opposite-sign adjacent pairs'
    determinants = [Q(1), a[0][0]]
    reduced = [b[0]]
    for i in range(1, n):
        determinants.append(a[i][i]*determinants[-1] - a[i][i-1]*a[i-1][i]*determinants[-2])
        assert determinants[-1] > 0, 'invalid positive-minor proof'
        reduced.append(b[i]*determinants[i] - a[i][i-1]*reduced[-1])
    x = [Q(0)] * n
    x[-1] = reduced[-1] / determinants[-1]
    for i in reversed(range(n-1)):
        x[i] = (reduced[i] - a[i][i+1]*determinants[i]*x[i+1]) / determinants[i+1]
    assert residual(a, b, x) == 0, 'continuant reference violates supplied equations'
    return x


def graded_path_point(a, b, direction):
    """Verify the supplied grading, recover a path graph, and map an exact point.

    The retained grading is R[i]=2^(20*(i mod 3)), D[j]=1/R[j].
    After removing it exactly, each row must contain one positive 1/8 edge;
    these edges give a column bijection. The other edges must be skew pairs
    of magnitude one forming one connected path. No family-generated matrix,
    generating vector, operational ordering or numerical factors are trusted.
    """
    n = len(a)
    assert direction in ('Normal', 'Transpose') and n >= 2 and len(b) == n
    scales = [Q(2)**(20*(i % 3)) for i in range(n)]
    c = [{j: v*scales[j]/scales[i] for j, v in row.items()} for i, row in enumerate(a)]
    columns = []
    for row in c:
        diagonal = [j for j, v in row.items() if v == Q(1, 8)]
        assert len(diagonal) == 1, 'invalid graded diagonal'
        columns.append(diagonal[0])
    assert sorted(columns) == list(range(n)), 'invalid diagonal bijection'
    inverse = {j: i for i, j in enumerate(columns)}
    matched = [{inverse[j]: v for j, v in row.items()} for row in c]
    neighbors = [{j for j in row if j != i} for i, row in enumerate(matched)]
    assert sum(len(row) for row in neighbors) == 2*(n-1), 'not a path edge count'
    endpoints = [i for i, row in enumerate(neighbors) if len(row) == 1]
    assert len(endpoints) == 2 and all(1 <= len(row) <= 2 for row in neighbors), 'not path degrees'
    order, visited = [], set()
    node = endpoints[0]
    while node not in visited:
        order.append(node)
        visited.add(node)
        next_nodes = neighbors[node] - visited
        if not next_nodes:
            break
        assert len(next_nodes) == 1
        node = next(iter(next_nodes))
    assert len(order) == n, 'disconnected path'
    positions = {i: k for k, i in enumerate(order)}
    path = [{positions[j]: v for j, v in matched[i].items()} for i in order]
    for i, row in enumerate(path):
        for j, v in row.items():
            assert i == j or (abs(v) == 1 and path[j].get(i) == -v), 'invalid signed path'
    if direction == 'Normal':
        rhs = [b[i]/scales[i] for i in order]
    else:
        rhs = [b[columns[i]]*scales[columns[i]] for i in order]
    y = path_point(directed(path, direction), rhs)
    x = [Q(0)] * n
    for k, i in enumerate(order):
        if direction == 'Normal':
            x[columns[i]] = y[k]*scales[columns[i]]
        else:
            x[i] = y[k]/scales[i]
    assert residual(directed(a, direction), b, x) == 0, 'invalid original-coordinate path point'
    return x


def challenge_blockers(data, results):
    """Independently retain all directions, patterns, budgets and rounds."""
    sources = ('connected-n256-w1-graded', 'connected-n512-w1-graded',
               'connected-n128-w3-natural')
    names = {f'r{r}/extension:{source}:b{budget}/Revised/chain'
             for r in range(3) for source in sources for budget in (0, 3)}
    observed = {name for name in data['S_MATRIX'] if any(f'extension:{s}:' in name for s in sources)}
    assert observed == names, 'missing decisive original matrices'
    expected = {(name, op) for name in names for op in range(1, 9)}
    assert {key for key in data['D_RESULT'] if key[0] in names} == expected
    answers, points = [], {}
    for key in sorted(expected):
        name, op = key
        request, result = data['S_REQUEST'][key], data['D_RESULT'][key]
        initial, event = data['S_EVENT'][name, 0], data['S_EVENT'][key]
        assert initial['outcome'] == 'NumericalFailure' and initial['raw'] == initial['lu'] == '0'
        assert event['outcome'] == 'Unavailable' and result['baseline'] == 'false'
        if 'w3-natural:' in name:
            answer = check_coercive_request(data['S_MATRIX'][name], request, result)
            assert answer['accuracy'] == 'AccurateEnclosure'
            assert result['combined'] == 'Supported' and results[key]['union'] == 'true'
        else:
            original = sparse(data['S_MATRIX'][name])
            a = directed(original, request['direction'])
            b, x = vector(request['rhs']), vector(result['candidate'])
            identity = data['S_MATRIX'][name]['entries'], request['direction'], request['rhs']
            if identity not in points:
                points[identity] = graded_path_point(original, b, request['direction'])
            point = points[identity]
            answer = dict(accuracy='UnavailableAnswer', forward_error=None, backward_error=None)
            if x is not None:
                error = norm([v-w for v, w in zip(point, x)]) / max(Q(1), norm(point))
                denominator = max(sum(map(abs, row.values())) for row in a)*norm(x)+norm(b)
                rho = residual(a, b, x)
                backward = rho/denominator if denominator else rho
                accurate = error <= Q.from_float(float(result['forward_limit'])) and backward <= Q.from_float(float(result['backward_limit']))
                answer.update(accuracy='Accurate' if accurate else 'Inaccurate',
                              forward_error=str(error), backward_error=str(backward))
            assert results[key]['union'] == 'false', 'changed graded-path negative verdict'
        answer.update(case=name, op=op, direction=request['direction'],
                      operational=event['outcome'], research_union=results[key]['union'])
        answers.append(answer)
    return answers


def inventory(data, handoff):
    return dict(version=VERSION, selected_policy=POLICY, adoption='retained baseline after non-adoption',
                handoff_sha256=frozen.prior.sha(HANDOFF),
                operational_contract=handoff['operational_contract'],
                actual_inputs=actual_inputs(data), binary_sha256=handoff['binary_sha256'],
                replay_sha256=handoff['replay_sha256'],
                transcript_sha256=handoff['ordering_transcript_sha256'],
                integration_replay='All indexed cases after any operational, mapping, confidence or resource change; new identity required for numerical corrections')


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    data, _, results = frozen.audit(lines)
    handoff = audit_handoff(data, lines)
    assert inventory(data, handoff) == json.loads(MANIFEST.read_text()), 'changed challenge inventory'
    readiness = audit_retained_operation(data)
    by_answers = collections.Counter()
    for name in data['S_SESSION']:
        any_answer = any(r['outcome'] == 'Accepted' for (case, op), r in data['S_EVENT'].items() if case == name and op)
        by_answers[name[:2], data['S_EVENT'][name, 0]['outcome'], str(any_answer)] += 1
    reference_start = time.perf_counter_ns()
    blockers = challenge_blockers(data, results)
    blocker_ns = time.perf_counter_ns()-reference_start
    # Reuse the frozen full-corpus rational checker, including every successful
    # certificate (even rejected answers), original mapping and absent answer.
    complete = frozen.evaluate(lines, emit=emit)
    answer = dict(version=VERSION, selected_policy=POLICY, operational_additions=0,
                  operational_losses=0, lp_engine_planning=False, readiness=readiness,
                  initializations_by_any_answer={'|'.join(k): v for k, v in sorted(by_answers.items())},
                  blockers=len(blockers), blocker_reference_ns=blocker_ns,
                  blocker_counts=dict(collections.Counter(r['accuracy'] for r in blockers)),
                  frozen=complete, evaluator_ns=time.perf_counter_ns()-start)
    if emit:
        for row in blockers:
            print('BLOCKER '+json.dumps(row, sort_keys=True))
        print('CHALLENGE_VERIFIED '+json.dumps(answer, sort_keys=True))
    return answer


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    path = pathlib.Path(sys.argv[1])
    opener = lzma.open if path.suffix == '.xz' else gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as source:
        lines = list(source)
    if sys.argv[2:] == ['--inventory']:
        # Explicit offline publication; evaluation never updates its authority.
        data, _, _ = frozen.audit(lines)
        handoff = audit_handoff(data, lines)
        MANIFEST.write_text(json.dumps(inventory(data, handoff), sort_keys=True, indent=2)+'\n')
    else:
        assert len(sys.argv) == 2, 'usage: evaluate_frozen_policy_challenge.py CAPTURE [--inventory]'
        print('CHALLENGE_PROVENANCE '+json.dumps(dict(
            capture_sha256=frozen.prior.sha(path), handoff_sha256=frozen.prior.sha(HANDOFF),
            source_sha256={str(p.relative_to(ROOT)): frozen.prior.sha(p) for p in sorted((ROOT/'scripts').glob('*.py'))}), sort_keys=True))
        evaluate(lines, emit=True)
