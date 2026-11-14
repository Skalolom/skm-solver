#!/usr/bin/env python3
"""Ticket 50: offline audit of the unchanged ticket-48 selected policy.

The capture mode supplies explicit binary64 systems to the existing Rust probe.
All rational references and corruption checks run later, outside that process.
"""
import collections
import gzip
import hashlib
import json
import lzma
import math
import os
import pathlib
import sys
from fractions import Fraction as Q

from run_dependency_controlled import bits

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'selected-policy-independent-challenge-v1'
POLICY = 'combined-comparison-rounded-v1'
PREDECESSORS = ('docs/benchmarks/selected-readiness-inventory-v1.json',
                'docs/benchmarks/selected-changing-basis-inventory-v1.json')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_lines(path):
    opener = lzma.open if path.suffix == '.xz' else gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as source:
        return list(source)


def systems():
    """Small bounded challenges, unrelated to operational factors or solutions."""
    n = 19
    band = [{i: 4.0, **({i+1: 0.375} if i+1 < n else {}),
             **({i-1: -0.625} if i else {})} for i in range(n)]
    unit = [1.0]*n
    yield 'dominant-band', band, unit, unit
    # Distinct row and column permutations exercise the two proof mappings.
    rows, columns = [(7*i+3) % n for i in range(n)], [(11*i+1) % n for i in range(n)]
    permuted = [{columns[j]: v for j, v in band[rows[i]].items()} for i in range(n)]
    yield 'independently-permuted-band', permuted, unit, unit
    graded = [{j: math.ldexp(v, 30*(i % 3-j % 3)) for j, v in row.items()}
              for i, row in enumerate(permuted)]
    yield 'original-coordinate-grading', graded, unit, unit
    n = 23
    for label, diagonal, upper, lower in [('nonnormal', 0.125, 1.0, -2.0),
                                           ('indefinite', 0.125, 1.0, 1.0)]:
        a = [{i: diagonal*(-1 if label == 'indefinite' and i % 2 else 1),
              **({i+1: upper} if i+1 < n else {}), **({i-1: lower} if i else {})}
             for i in range(n)]
        yield label, a, [1.0]*n, [1.0]*n
    # Arrow graph exposes elimination fill; this is not a backend fill measurement.
    n = 29
    star = [{0: 4.0, **{j: 0.0625 for j in range(1, n)}}]
    star += [{i: 2.0, 0: -0.125} for i in range(1, n)]
    yield 'fill-arrow', star, [1.0]*n, [1.0]*n
    yield 'rotation', [{0: 0.6, 1: -0.8}, {0: 0.8, 1: 0.6}], [1.0]*2, [1.0]*2
    # Sylvester signs with exactly representable normalization; dense orthogonal control.
    hadamard = [{j: (-0.25 if (i & j).bit_count() % 2 else 0.25) for j in range(16)}
                for i in range(16)]
    yield 'orthogonal', hadamard, [1.0]*16, [1.0]*16
    yield 'tiny-primary', [{0: 1.0}, {1: 2.0}], [0.5, 1.0], [1.0, 1.0]
    yield 'subnormal-coefficient', [{0: math.ulp(0.0)}, {1: 1.0}], [0.5, 1.0], [1.0]*2
    yield 'out-of-range', [{0: 2.0**-1022}, {1: 1.0}], [1.0]*2, [1.0]*2
    yield 'singular', [{0: 1.0, 1: 1.0}, {0: 1.0, 1: 1.0}], [1.0]*2, [1.0]*2


def protocol():
    for round_ in range(3):
        for label, a, rows, columns in systems():
            n = len(a)
            entries = ','.join(f'{i}:{j}:{bits([v])}' for i, row in enumerate(a)
                               for j, v in sorted(row.items()))
            for budget in (0, 3):
                for limits in (('nominal', '1e-10', '1e-12'), ('tight', '1e-14', '1e-14'),
                               ('zero-backward', '1e-10', '0'), ('zero-forward', '0', '1e-12')):
                    tag, forward, backward = limits
                    name = f'r{round_}/{label}:b{budget}:{tag}/Revised/chain'
                    yield f'M {name} {n} {entries} {bits(rows)} {bits(columns)} {budget} {forward} {backward}\n'
                    for direction in ('Normal', 'Transpose'):
                        for rhs in ([0.1*(-1 if i % 2 else 1) for i in range(n)],
                                    [math.ulp(0.0)]+[1.0]*(n-1), [sys.float_info.max]+[0.0]*(n-1)):
                            yield f'R {direction} {bits(rhs)} none\n'


def audit_additions(lines, emit=False):
    """Validate complete actual-input evidence, without using capture hashes.

    This is also the corruption-test seam. Provenance is checked separately;
    deliberately altered mathematical/resource claims must fail on their merits.
    """
    try:
        return audit_addition_records(lines, emit=emit)
    except (KeyError, ValueError, TypeError, IndexError) as error:
        raise AssertionError('malformed or incomplete additional evidence') from error


def audit_addition_records(lines, emit=False):
    from evaluate_sparse_safeguards import fields
    from evaluate_dependency_controlled import check_baseline, check_certificate
    from evaluate_connected_signed import sparse, directed, residual
    from evaluate_basis_reliability import vector, norm
    from evaluate_declined_references import exact_elimination
    from evaluate_revised_lifecycle import ProofAudit
    from evaluate_signed_challenge import audit_retained_operation
    from evaluate_adopted_lifecycle import checking_bounds, mapping_audit
    from evaluate_tiny_rhs import check_trace

    data = collections.defaultdict(dict)
    singles = {'METADATA', 'PROCESS_RESOURCE', 'D_STUDY', 'D_END'}
    case_only = {'S_SESSION', 'S_MATRIX', 'S_END'}
    indexed = {'S_DETAIL': 'index', 'S_STEP': 'step', 'K_DETAIL': 'index',
               'K_STEP': 'index', 'K_ATTEMPT': 'index'}
    allowed = singles | case_only | set(indexed) | {'S_EVENT', 'S_REQUEST', 'P_STORAGE', 'K_WORK', 'D_RESULT'}
    for line in lines:
        prefix = line.split(' ', 1)[0]
        if prefix.startswith('HOST_MEMORY_'):
            continue
        assert prefix in allowed, ('unknown record', prefix)
        row = json.loads(line.split(' ', 1)[1]) if prefix in {'METADATA', 'PROCESS_RESOURCE'} else fields(line)
        if prefix == 'S_DETAIL':
            row['message'] = json.loads(line.split(' error=', 1)[1])
        if prefix in singles:
            key = ''
        elif prefix in case_only:
            key = row['case']
        elif prefix in indexed:
            key = row['case'], int(row['op']), int(row[indexed[prefix]])
        else:
            key = row['case'], int(row['op'])
        assert key not in data[prefix], ('duplicate record', prefix, key)
        data[prefix][key] = row
    assert all(set(data[p]) == {''} for p in singles), 'missing study evidence'
    from evaluate_dependency_controlled import stable
    rounds = collections.defaultdict(list)
    for line in lines:
        if line.startswith(('S_', 'P_', 'K_', 'D_RESULT ')):
            name = fields(line)['case']
            rounds[name[:2]].append(stable(line).replace('case='+name, 'case='+name.split('/', 1)[1]))
    assert set(rounds) == {'r0', 'r1', 'r2'} and rounds['r0'] == rounds['r1'] == rounds['r2'], 'changed repeated operation, including failures'
    assert data['PROCESS_RESOURCE']['']['exit_code'] == 0
    assert data['D_STUDY']['']['baseline'] == POLICY
    expected_sessions, expected_requests, expected_events = set(), set(), set()
    for line in protocol():
        f = line.split()
        if f[0] == 'M':
            name, op = f[1], 0
            expected_sessions.add(name)
            expected_events.add((name, 0))
            s, matrix = data['S_SESSION'][name], data['S_MATRIX'][name]
            assert s['n'] == matrix['n'] == f[2] and matrix['entries'] == f[3]
            assert [s[k] for k in ('rows', 'columns', 'budget')] == f[4:7]
            assert float(s['forward_limit']) == float(f[7]) and float(s['backward_limit']) == float(f[8])
            assert s['rounded_rhs'] == s['broad'] == s['zero'] == 'true' and s['cap'] == '8'
            assert data['S_END'][name]['ops'] == '7'
            if float(f[7]) == 0:
                assert data['S_EVENT'][name, 0]['outcome'] == 'NumericalFailure', 'zero forward limit is invalid configuration'
        else:
            op += 1
            key = name, op
            expected_requests.add(key)
            expected_events.add(key)
            assert [data['S_REQUEST'][key][k] for k in ('direction', 'rhs', 'known')] == f[1:]
    assert set(data['S_SESSION']) == set(data['S_MATRIX']) == set(data['S_END']) == expected_sessions
    assert set(data['S_REQUEST']) == set(data['D_RESULT']) == expected_requests
    assert set(data['S_EVENT']) == set(data['P_STORAGE']) == expected_events
    assert data['D_END'][''] == dict(version='dependency-controlled-v1',
        sessions=str(len(expected_sessions)), requests=str(len(expected_requests)))
    unavailable = {k for k in expected_requests if data['S_EVENT'][k]['outcome'] == 'Unavailable'}
    assert set(data['K_WORK']) == unavailable
    for prefix, field in indexed.items():
        parents = data['S_EVENT' if prefix.startswith('S_') else 'K_WORK']
        counter = {'S_DETAIL': 'details', 'S_STEP': 'steps', 'K_DETAIL': 'details',
                   'K_STEP': 'steps', 'K_ATTEMPT': 'attempts'}[prefix]
        assert all(k[:2] in parents for k in data[prefix]), 'orphan detail'
        for key, parent in parents.items():
            assert sorted(k[2] for k in data[prefix] if k[:2] == key) == list(range(int(parent[counter])))
    for key, event in data['S_EVENT'].items():
        budget = int(data['S_SESSION'][key[0]]['budget'])
        assert event['kind'] == ('factor' if key[1] == 0 else 'solve')
        assert event['exhaustive'] == '0' and 0 <= int(event['refactors']) <= 1
        assert 0 <= int(event['lu']) <= 1 and 0 <= int(event['raw']) <= (0 if key[1] == 0 else budget+4)
        assert all(int(event[f]) >= 0 for f in ('corrections', 'checks', 'passes', 'orderings', 'mapping_checks'))
    for key, work in data['K_WORK'].items():
        budget = int(data['S_SESSION'][key[0]]['budget'])
        initial = data['S_EVENT'][key[0], 0]
        assert initial['raw'] == initial['lu'] == '0', 'diagnostic restarted operational work'
        assert work['exhaustive'] == '0' and 0 <= int(work['raw']) <= budget+2
        assert 0 <= int(work['corrections']) <= budget
        assert all(0 <= int(work[f]) <= 1 for f in ('refactors', 'lu', 'initial_lu'))
        assert 0 <= int(work['mapping_checks']) <= int(work['raw'])
    operation = audit_retained_operation(data)
    proofs, points, nominal_cache = {}, {}, set()
    counts = collections.Counter()
    records = []
    for key in sorted(expected_requests):
        name, op = key
        s, r, e, result = (data[p][name if p == 'S_SESSION' else key]
                           for p in ('S_SESSION', 'S_REQUEST', 'S_EVENT', 'D_RESULT'))
        initial, matrix = data['S_EVENT'][name, 0], data['S_MATRIX'][name]
        n, budget = int(s['n']), int(s['budget'])
        a = directed(sparse(matrix), r['direction'])
        b, x = vector(r['rhs']), vector(result['candidate'])
        ident = matrix['entries'], r['direction'], r['rhs']
        if ident not in points:
            singular, point = exact_elimination([[row.get(j, Q(0)) for j in range(n)] for row in a], b)
            assert residual(a, [Q(0)]*n if singular else b, point) == 0
            assert not singular or norm(point) > 0
            points[ident] = singular, point
        singular, point = points[ident]
        kind = 'Singular' if singular else 'OutsideF64' if norm(point) > Q.from_float(sys.float_info.max) else 'Point'
        accuracy, forward, backward = 'UnavailableAnswer', None, None
        limits = float(s['forward_limit']), float(s['backward_limit'])
        assert result['direction'] == r['direction'] and result['baseline'] == str(e['outcome'] == 'Accepted').lower()
        assert (r['values'] != 'none') == (e['outcome'] == 'Accepted')
        assert result['forward_limit'] == s['forward_limit'] and result['backward_limit'] == s['backward_limit']
        if x is not None:
            assert len(x) == n
            rho = residual(a, b, x)
            den = max(sum(map(abs, row.values())) for row in a)*norm(x)+norm(b)
            backward = rho/den if den else rho
            forward = None if singular else norm([v-w for v, w in zip(x, point)])/max(Q(1), norm(point))
            accuracy = 'NoUniquePoint' if singular else 'Accurate' if forward <= Q.from_float(limits[0]) and backward <= Q.from_float(limits[1]) else 'Inaccurate'
        if result['baseline'] == 'true':
            assert x is not None and result['candidate'] == r['values'] and accuracy == 'Accurate'
            check_baseline(r, point, backward, limits)
        elif x is not None:
            assert key in data['K_WORK'], 'candidate has no charged diagnostic operation'
            candidates = [row for k, row in data['K_STEP'].items() if k[:2] == key and float(row['backward']) <= 1e-12]
            assert candidates and result['candidate'] == min(candidates, key=lambda row: float(row['residual']))['values']
        check_certificate(a, b, result, None if singular else point)
        m = sum(map(len, a))
        for field, cap in [('fill', m), ('terms', m*(m.bit_length()+16)+24*n+64), ('heap_peak', 24*m+48*n)]:
            limit = {'fill': 'fill_limit', 'terms': 'term_limit', 'heap_peak': 'heap_limit'}[field]
            assert int(result[limit]) == (cap if x is not None else 0)
            assert 0 <= int(result[field]) <= int(result[limit])
        assert result['combined'] == ('Supported' if result['baseline'] == 'true' or result['signed'] == 'Supported' else result['signed'])
        assert r['model'] == r['declaration'] == 'Unknown' and r['confidence'] == 'Unavailable'
        assert math.isnan(float(r['beta'])), 'unavailable confidence has a box contraction'
        assert all(r[f] == 'none' for f in ('radii', 'delta', 'variation', 'combined'))
        assert all(r[f] == '0' for f in ('visits', 'comparisons', 'inverse_bounds'))
        messages = [data['S_DETAIL'][name, op, i]['message'] for i in range(int(e['details']))]
        checking_bounds(messages, e, budget, True)
        mapping_audit(messages, r, e, s)
        if initial['outcome'] == 'Accepted':
            proofkey = matrix['entries'], e['order'], e['proof_rows'], e['proof_columns'], s['rows'], s['columns']
            if proofkey not in proofs:
                proofs[proofkey] = ProofAudit(matrix, e, s)
            proof = proofs[proofkey]
            signature = proofkey, tuple((k, v) for k, v in sorted(r.items()) if k not in ('case', 'op', 'input_ns', 'error')), e['outcome']
            if signature not in nominal_cache:
                proof.nominal(r, e, s)
                nominal_cache.add(signature)
            check_trace(proof, messages, r['direction'], e, dict(s, rhs=r['rhs']))
        counts['|'.join((name.split('/')[0], name.split('/')[1].split(':')[0], e['outcome'], accuracy, kind))] += 1
        record = dict(case=name, op=op, direction=r['direction'], outcome=e['outcome'],
                      accuracy=accuracy, reference=kind, forward_error=str(forward), backward_error=str(backward),
                      exact_reference=[str(v) for v in point], reference_is_null_vector=singular)
        records.append(record)
        if emit:
            print('ADDITIONAL_REFERENCE '+json.dumps(record, sort_keys=True))
    return dict(sessions=len(expected_sessions), requests=len(expected_requests),
                counts=dict(sorted(counts.items())), operation=operation,
                exact_systems=len(points), accepted_answers=sum(r['outcome'] == 'Accepted' for r in records),
                storage_max_bytes={field: max(int(row[field]) for row in data['P_STORAGE'].values())
                                   for field in ('original_bytes', 'scaled_bytes', 'eta_payload_bytes')},
                process=data['PROCESS_RESOURCE'][''])


def frozen_target():
    """Verify actual frozen code/contracts/artifacts, not a policy-name match."""
    from challenge_signed_lu_defect import frozen_identity
    checked = {}
    inventories = []
    for relative in PREDECESSORS:
        path = ROOT / relative
        prior = json.loads(path.read_text())
        checked[relative] = sha(path)
        inventories.append(prior)
        for group in ('source_sha256', 'history_sha256', 'publication_sha256', 'predecessor_pins_sha256'):
            for name, expected in prior.get(group, {}).items():
                assert sha(ROOT / name) == expected, ('changed frozen pin', name)
                checked[name] = expected
        for row in prior['captures'].values():
            path = ROOT / row['path']
            assert sha(path) == row['sha256'], ('changed capture', path)
            decoded = ''.join(read_lines(path)).encode()
            assert hashlib.sha256(decoded).hexdigest() == row['decoded_sha256'], ('changed decoded capture', path)
            checked[row['path']] = row['sha256']
        assert prior['selected_policy'] == POLICY and not prior['lp_engine_planning']
        assert prior['operational_additions'] == prior['operational_losses'] == 0
    readiness, lifecycle = inventories
    assert readiness['source_sha256'] == lifecycle['source_sha256']
    assert all(not value for value in lifecycle['differences_from_ticket48'].values())
    assert lifecycle['numerical_corrections'] == lifecycle['integration_affected_actual_inputs'] == []
    frozen_identity()  # Includes the immutable ticket-45 transitive research pins.
    research = json.loads((ROOT / 'docs/benchmarks/signed-lu-defect-challenge-inventory-v1.json').read_text())
    assert research['verdict'] == 'RejectGeneralAdoptionRetainBaseline'
    assert len(research['summary']['accurate_retained_union_declines']) == 206
    assert sha(ROOT / 'target/release/skm-solver') == readiness['binary_sha256'] == lifecycle['binary_sha256']
    return readiness, lifecycle, checked


def verify_metadata(lines, readiness, *, additional):
    from evaluate_dependency_controlled import provenance_identity
    records = [json.loads(line.split(' ', 1)[1]) for line in lines if line.startswith('METADATA ')]
    assert len(records) == 1
    current = provenance_identity(records[0])
    expected = provenance_identity(readiness['metadata']['ordering'])
    sources = dict(readiness['source_sha256'])
    for name in ('scripts/challenge_selected_policy.py', 'scripts/test_selected_policy_challenge.py'):
        sources[name] = sha(ROOT / name)
    assert current['source_sha256'] == sources, 'changed source or unpinned addition'
    for name, digest in sources.items():
        assert sha(ROOT / name) == digest, ('changed current source', name)
    expected['source_sha256'] = sources
    if additional:
        expected['study'] = 'dependency-controlled-v1'
        expected.pop('proof_contract')
        expected['replay_sha256'] = hashlib.sha256(''.join(protocol()).encode()).hexdigest()
    assert current == expected, 'changed frozen build/arithmetic/dependencies/platform'
    return records[0]


def evaluate(additional_path, ordering_path, emit=False):
    import evaluate_ordering_equilibration as ordering
    from evaluate_frozen_policy_challenge import actual_inputs, challenge_blockers
    from evaluate_signed_challenge import audit_retained_operation
    from evaluate_adopted_lifecycle import evaluate as lifecycle_evaluate

    readiness, lifecycle, checked = frozen_target()
    additional_lines, lines = read_lines(additional_path), read_lines(ordering_path)
    metadata = verify_metadata(additional_lines, readiness, additional=True)
    verify_metadata(lines, readiness, additional=False)
    # The historical exact metadata guard remains untouched. Only the two new
    # offline challenger sources are explicitly added above; all older pins,
    # binary/build fields and complete supplied-bit transcripts must still match.
    data, _, results = ordering.audit(lines, integrity=False)
    assert actual_inputs(data) == readiness['actual_inputs']
    assert ordering.prior.transcript(lines) == readiness['ordering_transcript_sha256']
    retained_readiness = audit_retained_operation(data)
    blockers = challenge_blockers(data, results)
    if emit:
        for row in blockers:
            print('BLOCKER '+json.dumps(row, sort_keys=True))
    retained = ordering.evaluate(lines, integrity=False, emit=emit)
    changed_basis = lifecycle_evaluate(read_lines(ROOT / lifecycle['captures']['lifecycle']['path']), emit=emit)
    assert all(changed_basis[field] == lifecycle['audit'][field]
               for field in lifecycle['unchanged_predecessor_audit_fields'])
    additions = audit_additions(additional_lines, emit=emit)
    summary = dict(version=VERSION, selected_policy=POLICY, verdict='PassRetainedAccuracyReadinessRejectGeneralReadiness',
        operational_additions=0, operational_losses=0, numerical_corrections=[], lp_engine_planning=False,
        predecessor_sha256={path: sha(ROOT / path) for path in PREDECESSORS}, verified_frozen_pins=len(checked),
        binary_sha256=metadata['binary_sha256'], source_sha256=metadata['source_sha256'],
        operational_contract=readiness['operational_contract'], retained=retained,
        readiness=retained_readiness, blockers=len(blockers), additions=additions,
        lifecycle={field: changed_basis[field] for field in lifecycle['unchanged_predecessor_audit_fields']},
        lifecycle_changes=[], affected_replay=[],
        handoff='Ticket 51 alone reassesses planning. Any later policy correction requires a distinct identity and replay of every affected supplied basis/RHS/direction/configuration/declaration, including lifecycle rollback/continuation and all failed work.')
    if emit:
        print('SELECTED_CHALLENGE '+json.dumps(summary, sort_keys=True))
    return summary


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    if len(sys.argv) == 3 and sys.argv[1] == '--capture':
        output = pathlib.Path(sys.argv[2]).resolve()
        replay = output.with_suffix('.input')
        replay.write_text(''.join(protocol()))
        os.environ['DEPENDENCY_REPLAY'] = str(replay)
        from run_foundation_benchmark import main
        main(output, 'dependency-controlled')
    elif len(sys.argv) == 4 and sys.argv[1] == '--evaluate':
        evaluate(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), emit=True)
    else:
        raise SystemExit('usage: challenge_selected_policy.py --capture OUTPUT | --evaluate ADDITIONS ORDERING')
