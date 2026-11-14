#!/usr/bin/env python3
"""Ticket 56: independent supplied-bit challenge of frozen retained readiness.

Exact references are offline. New inputs run through the unchanged frozen
executable; research diagnostics remain separate from operational availability.
"""
import argparse
import collections
import hashlib
import json
import lzma
import math
import pathlib
import platform
import subprocess
import sys
from fractions import Fraction as Q

from challenge_selected_policy import ROOT, POLICY, read_lines, sha
from evaluate_connected_signed import directed, residual, sparse
from evaluate_declined_references import exact_elimination
from evaluate_basis_reliability import vector
from evaluate_adopted_lifecycle import checking_bounds, mapping_audit
from evaluate_dependency_controlled import check_baseline, check_certificate
from evaluate_revised_lifecycle import ProofAudit
from evaluate_sparse_safeguards import fields
from evaluate_tiny_rhs import check_trace
from freeze_retained_readiness import FROZEN, DIFFERENCE_FIELDS, verify_frozen
from run_dependency_controlled import bits

VERSION = 'retained-policy-independent-challenge-v1'
EXTRA = ROOT/'docs/benchmarks/retained-policy-challenge-extra-v1.txt.xz'
REFERENCE = ROOT/'docs/benchmarks/retained-policy-challenge-references-v1.jsonl.xz'
INVENTORY = ROOT/'docs/benchmarks/retained-policy-challenge-inventory-v1.json'


def norm(values):
    return max(map(abs, values), default=Q(0))


def check_point(a, b, direction, x, limits, *, supported=False, cache=None):
    """Exact elimination and substitution, independent of operational factors.

    A singular reference is a checked nonzero null vector. OutsideF64 alone
    does not prove that every finite approximation violates the caller's limit.
    """
    c = directed([{j: Q(v) for j, v in row.items()} for row in a], direction)
    b = list(map(Q, b))
    key = tuple(tuple(sorted(row.items())) for row in c), tuple(b)
    if cache is None:
        cache = {}
    if key not in cache:
        singular, point = exact_elimination([[row.get(j, Q(0)) for j in range(len(c))] for row in c], b)
        assert residual(c, [Q(0)]*len(b) if singular else b, point) == 0
        assert not singular or norm(point) > 0
        cache[key] = singular, point
    singular, point = cache[key]
    maximum = Q(sys.float_info.max)
    reference = 'Singular' if singular else 'OutsideF64' if norm(point) > maximum else 'ExactRational'
    approximate = 'NotApplicable' if singular else 'PointInRange'
    if reference == 'OutsideF64':
        separation = (norm(point)-maximum)/max(Q(1), norm(point))
        approximate = 'ImpossibleByForwardSeparation' if separation > Q(limits[0]) else 'Unresolved'
    forward = backward = None
    accuracy = 'NoCandidate'
    if x is not None:
        x = list(map(Q, x))
        assert len(x) == len(b)
        rho = residual(c, b, x)
        denominator = max(sum(map(abs, row.values())) for row in c)*norm(x)+norm(b)
        backward = rho/denominator if denominator else rho
        if singular:
            accuracy = 'NoUniquePoint'
        else:
            forward = norm([v-w for v, w in zip(x, point)])/max(Q(1), norm(point))
            accuracy = 'Accurate' if forward <= Q(limits[0]) and backward <= Q(limits[1]) else 'Inaccurate'
    if supported:
        assert 0 < limits[0] <= 1e-10 and 0 <= limits[1] <= 1e-12
        assert accuracy == 'Accurate', 'inaccurate operational support'
    return dict(reference=reference, point=list(map(str, point)), null_vector=singular,
                approximate_representability=approximate, accuracy=accuracy,
                forward_error=None if forward is None else str(forward),
                backward_error=None if backward is None else str(backward))


def systems():
    """Independent asymmetric arrow graph, permutations and adverse controls."""
    n = 73
    arrow = [{0: 6., **{j: (-1. if j % 2 else 1.)/128 for j in range(1, n)}}]
    arrow += [{i: 2.+(i % 5)/8, 0: 0.125} for i in range(1, n)]
    rows, columns = [(5*i+2) % n for i in range(n)], [(9*i+4) % n for i in range(n)]
    yield 'asymmetric-arrow-n73', arrow
    yield 'independently-permuted-arrow-n73', [
        {columns[j]: v for j, v in arrow[rows[i]].items()} for i in range(n)]
    n = 71
    yield 'signed-nonnormal-path-n71', [
        {i: 0.375, **({i+1: 1.5} if i+1 < n else {}), **({i-1: -0.75} if i else {})}
        for i in range(n)]
    yield 'near-singular', [{0: 1., 1: 1.}, {0: 1., 1: 1.+2.**-40}]
    yield 'singular', [{0: 1., 1: -1.}, {0: -2., 1: 2.}]
    yield 'subnormal-coefficient', [{0: math.ulp(0.)}, {1: 1.}]
    yield 'range-separation', [{0: sys.float_info.min}, {1: 1.}]


def protocol():
    for label, a in systems():
        n = len(a)
        entries = ','.join(f'{i}:{j}:{bits([v])}' for i, row in enumerate(a) for j, v in sorted(row.items()))
        for budget in (0, 3):
            for tag, forward, backward in (('nominal', '1e-10', '1e-12'), ('tight', '1e-14', '1e-14'),
                                           ('zero-backward', '1e-10', '0'), ('zero-forward', '0', '1e-12')):
                name = f't56/{label}:b{budget}:{tag}/Revised/chain'
                yield f'M {name} {n} {entries} {bits([1.]*n)} {bits([1.]*n)} {budget} {forward} {backward}\n'
                for direction in ('Normal', 'Transpose'):
                    for rhs in ([((17*i+3) % 29-14)/16 for i in range(n)],
                                [math.ulp(0.)]+[1.]*(n-1), [sys.float_info.max]+[0.]*(n-1)):
                        yield f'R {direction} {bits(rhs)} none\n'


def capture_metadata(frozen):
    supplied = ''.join(protocol())
    return dict(version=VERSION, frozen_sha256=sha(FROZEN),
                    binary_sha256=frozen['binary_sha256'], checker_sha256=sha(pathlib.Path(__file__)),
                    input_sha256=hashlib.sha256(supplied.encode()).hexdigest(),
                    platform=platform.platform(), python=sys.version,
                    dependency_packages=frozen['metadata']['ordering']['dependency_packages'],
                    command=['target/release/skm-solver', '--basis-dependency-controlled-probe'],
                    schedule='one explicit independent protocol, not the recorder static rounds annotation',
                    research='D_RESULT/K_* are separate offline diagnostics, never operational support')


def capture(path):
    frozen = json.loads(FROZEN.read_text())
    verify_frozen(frozen)
    assert platform.platform() == frozen['metadata']['ordering']['platform'], 'changed capture platform'
    supplied = ''.join(protocol())
    metadata = capture_metadata(frozen)
    result = subprocess.run([str(ROOT/metadata['command'][0]), metadata['command'][1]],
                            input=supplied, capture_output=True, text=True, cwd=ROOT, timeout=60)
    assert sha(ROOT/metadata['command'][0]) == metadata['binary_sha256']
    lines = ['T56_METADATA '+json.dumps(metadata, sort_keys=True)+'\n',
             *result.stdout.splitlines(keepends=True),
             'T56_PROCESS '+json.dumps(dict(exit_code=result.returncode, stderr=result.stderr), sort_keys=True)+'\n']
    with lzma.open(path, 'wt') as target:
        target.writelines(lines)
    assert result.returncode == 0, ('challenge child failed; complete failure retained', path)
    return lines


def audit_extra(lines):
    """Mathematical corruption seam: raw capture hashes are checked separately."""
    data = collections.defaultdict(dict)
    singles = {'T56_METADATA', 'T56_PROCESS', 'D_STUDY', 'D_END'}
    case_only = {'S_SESSION', 'S_MATRIX', 'S_END'}
    indexed = {'S_DETAIL': 'index', 'S_STEP': 'step', 'K_DETAIL': 'index',
               'K_STEP': 'index', 'K_ATTEMPT': 'index'}
    allowed = singles | case_only | set(indexed) | {'S_EVENT', 'S_REQUEST', 'P_STORAGE', 'K_WORK', 'D_RESULT'}
    for line in lines:
        prefix = line.split(' ', 1)[0]
        assert prefix in allowed, ('unknown evidence', prefix)
        row = json.loads(line.split(' ', 1)[1]) if prefix.startswith('T56_') else fields(line)
        if prefix == 'S_DETAIL':
            row['message'] = json.loads(line.split(' error=', 1)[1])
        key = '' if prefix in singles else row['case'] if prefix in case_only else (
            (row['case'], int(row['op']), int(row[indexed[prefix]])) if prefix in indexed else
            (row['case'], int(row['op'])))
        assert key not in data[prefix], ('duplicate evidence', prefix, key)
        data[prefix][key] = row
    assert all(data[p].keys() == {''} for p in singles)
    metadata = data['T56_METADATA']['']
    frozen = json.loads(FROZEN.read_text())
    assert metadata == capture_metadata(frozen), 'changed challenge identity/build/platform/input authority'
    assert metadata['binary_sha256'] == sha(ROOT/'target/release/skm-solver')
    assert data['T56_PROCESS'][''] == dict(exit_code=0, stderr='')
    assert data['D_STUDY']['']['baseline'] == POLICY and data['D_STUDY']['']['operational'] == 'false'
    sessions, requests, events = set(), set(), set()
    for line in protocol():
        f = line.split()
        if f[0] == 'M':
            name, op = f[1], 0
            sessions.add(name)
            events.add((name, op))
            s, a = data['S_SESSION'][name], data['S_MATRIX'][name]
            assert s['n'] == a['n'] == f[2] and a['entries'] == f[3]
            assert [s[k] for k in ('rows', 'columns', 'budget')] == f[4:7]
            assert float(s['forward_limit']) == float(f[7]) and float(s['backward_limit']) == float(f[8])
            assert s['broad'] == s['zero'] == s['rounded_rhs'] == 'true' and s['cap'] == '8'
            assert data['S_END'][name]['ops'] == '7'
        else:
            op += 1
            key = name, op
            requests.add(key)
            events.add(key)
            assert [data['S_REQUEST'][key][k] for k in ('direction', 'rhs', 'known')] == f[1:]
    for prefix in case_only:
        assert data[prefix].keys() == sessions
    assert data['S_EVENT'].keys() == data['P_STORAGE'].keys() == events
    assert data['S_REQUEST'].keys() == data['D_RESULT'].keys() == requests
    assert data['D_END'][''] == dict(version='dependency-controlled-v1', sessions=str(len(sessions)), requests=str(len(requests)))
    unavailable = {key for key in requests if data['S_EVENT'][key]['outcome'] == 'Unavailable'}
    assert data['K_WORK'].keys() == unavailable
    for prefix, index in indexed.items():
        parents = data['S_EVENT' if prefix.startswith('S_') else 'K_WORK']
        counter = {'S_DETAIL': 'details', 'S_STEP': 'steps', 'K_DETAIL': 'details',
                   'K_STEP': 'steps', 'K_ATTEMPT': 'attempts'}[prefix]
        assert all(key[:2] in parents for key in data[prefix])
        for key, parent in parents.items():
            assert sorted(k[2] for k in data[prefix] if k[:2] == key) == list(range(int(parent[counter])))
    from freeze_retained_readiness import audit_reuse
    reuse = audit_reuse(lines)
    from evaluate_signed_challenge import audit_retained_operation
    operation = audit_retained_operation(data)
    for key, e in data['S_EVENT'].items():
        s = data['S_SESSION'][key[0]]
        for field in ('raw', 'corrections', 'lu', 'refactors', 'checks', 'passes', 'orderings', 'mapping_checks'):
            assert int(e[field]) >= 0
        assert int(e['mapping_checks']) <= int(e['raw'])
        assert int(e['refactors']) <= (0 if key[1] == 0 else 1)
        if key[1] == 0 and float(s['forward_limit']) == 0:
            assert e['outcome'] == 'NumericalFailure' and e['lu'] == '0'
    for key, work in data['K_WORK'].items():
        initial = data['S_EVENT'][key[0], 0]
        budget = int(data['S_SESSION'][key[0]]['budget'])
        assert initial['raw'] == initial['lu'] == '0', 'diagnostic resets operational allowance'
        assert work['exhaustive'] == '0' and 0 <= int(work['raw']) <= budget+2
        assert 0 <= int(work['corrections']) <= budget
        assert all(0 <= int(work[f]) <= 1 for f in ('refactors', 'lu', 'initial_lu'))
        assert 0 <= int(work['mapping_checks']) <= int(work['raw'])
        assert sum(k[:2] == key for k in data['K_STEP']) <= int(work['raw']), 'hidden discarded diagnostic solves'
    cache, proofs, records = {}, {}, []
    counts = collections.Counter()
    for key in sorted(requests):
        name, op = key
        s, r, e, diagnostic = (data[p][name if p == 'S_SESSION' else key]
                               for p in ('S_SESSION', 'S_REQUEST', 'S_EVENT', 'D_RESULT'))
        matrix = data['S_MATRIX'][name]
        a, b, x = sparse(matrix), vector(r['rhs']), vector(diagnostic['candidate'])
        limits = float(s['forward_limit']), float(s['backward_limit'])
        accepted = e['outcome'] == 'Accepted'
        checked = check_point(a, b, r['direction'], x, limits, supported=accepted, cache=cache)
        assert diagnostic['direction'] == r['direction']
        assert diagnostic['baseline'] == str(accepted).lower()
        assert diagnostic['forward_limit'] == s['forward_limit'] and diagnostic['backward_limit'] == s['backward_limit']
        if accepted:
            assert diagnostic['candidate'] == r['values']
            check_baseline(r, list(map(Q, checked['point'])), Q(checked['backward_error']), limits)
        elif x is not None:
            candidates = [row for k, row in data['K_STEP'].items() if k[:2] == key and float(row['backward']) <= 1e-12]
            assert key in data['K_WORK'] and candidates
            assert diagnostic['candidate'] == min(candidates, key=lambda row: float(row['residual']))['values']
        check_certificate(directed(a, r['direction']), b, diagnostic,
                          None if checked['null_vector'] else list(map(Q, checked['point'])))
        m, n = sum(map(len, a)), len(a)
        for field, ceiling, limit in (('fill', m, 'fill_limit'),
                                      ('terms', m*(m.bit_length()+16)+24*n+64, 'term_limit'),
                                      ('heap_peak', 24*m+48*n, 'heap_limit')):
            assert int(diagnostic[limit]) == (ceiling if x is not None else 0)
            assert 0 <= int(diagnostic[field]) <= int(diagnostic[limit])
        assert diagnostic['combined'] == ('Supported' if accepted or diagnostic['signed'] == 'Supported' else diagnostic['signed'])
        assert r['model'] == r['declaration'] == 'Unknown' and r['confidence'] == 'Unavailable'
        assert math.isnan(float(r['beta']))
        assert all(r[f] == 'none' for f in ('radii', 'delta', 'variation', 'combined'))
        assert all(r[f] == '0' for f in ('visits', 'comparisons', 'inverse_bounds'))
        messages = [data['S_DETAIL'][name, op, i]['message'] for i in range(int(e['details']))]
        assert sum(msg in ('primary succeeded', 'witness succeeded') or msg.startswith(('primary failed:', 'witness failed:')) for msg in messages) == int(e['raw'])
        assert messages.count('fresh attempt') == int(e['lu'])
        checking_bounds(messages, e, int(s['budget']), True)
        mapping_audit(messages, r, e, s)
        initial = data['S_EVENT'][name, 0]
        if initial['outcome'] == 'Accepted':
            proofkey = matrix['entries'], e['order'], e['proof_rows'], e['proof_columns']
            if proofkey not in proofs:
                proofs[proofkey] = ProofAudit(matrix, e, s)
            proofs[proofkey].nominal(r, e, s)
            check_trace(proofs[proofkey], messages, r['direction'], e, dict(s, rhs=r['rhs']))
        counts['|'.join((name.split('/')[1].split(':')[0], r['direction'], e['outcome'], checked['accuracy'], checked['reference'], checked['approximate_representability']))] += 1
        records.append(dict(case=name, op=op, direction=r['direction'], outcome=e['outcome'],
                            checked=checked, diagnostic_policy_only=diagnostic['signed'],
                            supplied=dict(matrix=matrix, session=s, request=r, event=e,
                                          diagnostic=diagnostic, diagnostic_work=data['K_WORK'].get(key))))
    return dict(sessions=len(sessions), requests=len(requests), counts=dict(sorted(counts.items())),
                reuse=reuse, operation=operation, exact_systems=len(cache)), records


def verify_lifecycle_handoff(handoff, frozen):
    assert handoff['selected_policy'] == POLICY
    assert handoff['frozen_readiness_sha256'] == sha(FROZEN)
    assert handoff['binary_sha256'] == frozen['binary_sha256']
    assert handoff['source_sha256'] == frozen['source_sha256']
    assert handoff['operational_contract'] == frozen['operational_contract']
    assert handoff['operational_additions'] == handoff['operational_losses'] == 0
    assert not handoff['lp_engine_planning']
    assert handoff['ticket56_original_challenge_preserved'] is True
    assert handoff['differences_from_ticket54'] == {field: [] for field in DIFFERENCE_FIELDS}
    assert handoff['numerical_corrections'] == handoff['affected_original_cases'] == []


def run(output, *, new_capture=False, verify=False):
    from freeze_retained_readiness import replay
    frozen = json.loads(FROZEN.read_text())
    verify_frozen(frozen)
    lifecycle_path = ROOT/'docs/benchmarks/retained-changing-basis-replay-v1.json'
    lifecycle = json.loads(lifecycle_path.read_text())
    verify_lifecycle_handoff(lifecycle, frozen)
    # Repeats every archived proposal/refusal and all original-system operational
    # and research mathematics under unchanged historical integrity guards.
    print('replaying complete retained independent counterexamples and lifecycle', file=sys.stderr, flush=True)
    retained = replay()
    assert retained == json.loads((ROOT/'docs/benchmarks/retained-readiness-replay-v1.json').read_text())
    if new_capture:
        assert not verify and not EXTRA.exists(), 'published challenge exists; use replay'
        lines = capture(EXTRA)
    else:
        lines = read_lines(EXTRA)
    extra, records = audit_extra(lines)
    references = REFERENCE if output == INVENTORY else output.with_suffix('.references.jsonl.xz')
    if verify:
        with lzma.open(references, 'rt') as source:
            for record in records:
                assert json.loads(next(source)) == record, 'changed exact reference or actual-input outcome'
            assert not source.read(), 'trailing reference evidence'
    else:
        with lzma.open(references, 'wt') as target:
            for record in records:
                target.write(json.dumps(record, sort_keys=True)+'\n')
    captures = {}
    for name, path in (('extra', EXTRA), ('references', references)):
        captures[name] = dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                              sha256=sha(path), decoded_sha256=hashlib.sha256(''.join(read_lines(path)).encode()).hexdigest())
    result = dict(version=VERSION, review_base='1b753230854bc050cffc3a9ce5a5b9ac222c1264', selected_policy=POLICY,
                  verdict='PassConditionalAccuracyRejectGeneralReadiness',
                  frozen_sha256=sha(FROZEN), lifecycle_handoff_sha256=sha(lifecycle_path),
                  source_sha256=frozen['source_sha256'], binary_sha256=frozen['binary_sha256'],
                  metadata=frozen['metadata'], operational_contract=frozen['operational_contract'],
                  checker_sha256={path: sha(ROOT/path) for path in ('scripts/challenge_retained_policy.py',
                                                                   'scripts/test_retained_policy_challenge.py')},
                  captures=captures, extra=extra, retained=retained,
                  operational_additions=0, operational_losses=0, numerical_corrections=[], affected_original_cases=[],
                  lp_engine_planning=False,
                  evidence_boundary='Independent exact references are offline; new frozen-executable inputs plus full archived actual-input replay, no equivalent full/eta cost comparison',
                  handoff='Preserve this original ticket-54 challenge. Ticket 55 changes no operational behavior. Later corrections require a distinct identity and every affected independent actual case replayed in both directions before ticket 57; this challenge grants no different-policy or LP-engine planning permission.')
    if verify:
        assert json.loads(output.read_text()) == result, 'changed complete challenge inventory'
    else:
        output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print('RETAINED_POLICY_CHALLENGE_PASS', result['verdict'], extra['reuse'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=pathlib.Path)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    assert __debug__, 'run without -O; exact audit checks require assertions'
    run(args.output.resolve(), new_capture=args.capture, verify=args.verify)


if __name__ == '__main__':
    main()
