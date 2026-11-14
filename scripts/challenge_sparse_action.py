#!/usr/bin/env python3
"""Ticket-53 offline independent challenge of ticket 52's negative finding.

Exact arithmetic stays here, outside the unchanged binary64 certifier. Neither
ticket 52's checker nor its recorded accuracy/bound assertions is an authority.
"""
import collections
import json
import lzma
import pathlib
import platform
import sys
import time
from fractions import Fraction as Q

from evaluate_dependency_controlled import reference_factors, ResourceLimit
from evaluate_connected_signed import apply_factors
from run_signed_lu_defect import ROOT, sha, digest
from signed_sparse_action import certify

VERSION = 'sparse-action-independent-challenge-v1'
BASE = 'f1da87dcb9eb96daaac4c85098f65c149cfa8d73'
POLICY = 'combined-comparison-rounded-v1'
CAPTURE = ROOT/'docs/benchmarks/signed-sparse-action-v1-2026-11-14.jsonl.xz'
PARENT = ROOT/'docs/benchmarks/signed-sparse-action-inventory-v1.json'
FROZEN = ROOT/'docs/benchmarks/sparse-action-challenge-frozen-v1.json'
ADDITIONS = ROOT/'docs/benchmarks/selected-policy-challenge-additions-v1-2026-11-14.txt.xz'

if not __debug__:
    raise RuntimeError('run exact evidence verification without -O')


def norm(v):
    return max(map(abs, v), default=Q(0))


def orient(a, direction):
    assert direction in ('Normal', 'Transpose')
    if direction == 'Normal':
        return [{j: Q(v) for j, v in row.items()} for row in a]
    result = [{} for _ in a]
    for i, row in enumerate(a):
        for j, v in row.items():
            result[j][i] = Q(v)
    return result


def verify_result(a, b, x, direction, limits, result, cache, *, term_limit=None):
    """Verify exact signed products and a separate original-system reference.

    All supplied floats become exact rationals. This checker does not import
    the proposed interval arithmetic, inverse construction or ticket-52 checker.
    Failed proposals retain their work; rejected completed bounds are checked.
    """
    n = len(a)
    m = sum(map(len, a)) if 0 < n <= 512 else 0
    ceiling = min(20_000_000, 128*(n+1)*(m+n))
    if term_limit is not None:
        ceiling = min(ceiling, max(0, term_limit))
    w = result['work']
    assert w['limit'] == ceiling and 0 <= w['terms'] <= ceiling, 'proof budget'
    assert w['row_limit'] == min(n, 32) and w['matrix_entry_limit'] == n*min(n, 32)
    assert w['slot_limit'] == 4*m+12*n*min(n, 32)+64*n+64, 'storage ceiling'
    assert 0 <= w['products'] <= 16
    assert 0 <= w['peak_matrix_entries'] <= w['matrix_entry_limit']
    assert 0 <= w['peak_row_entries'] <= n and w['dropped_entries'] >= 0
    assert result['policy'] == 'sparse-polynomial-signed-action-v1'
    assert result['nominal_only'] is True and result['confidence'] == 'Unavailable'
    assert result['numerical_solves_added'] == 0, 'hidden numerical work'
    c = orient(a, direction)
    b, x = list(map(Q, b)), None if x is None else list(map(Q, x))
    rho = None if x is None else [v-sum((u*x[j] for j, u in row.items()), Q(0))
                                 for v, row in zip(b, c)]
    if 'inverse' in result:
        assert x is not None and len(x) == n and len(result['inverse']) == n
        r = [{int(j): Q(v) for j, v in row.items()} for row in result['inverse']]
        assert all(len(row) <= 32 and all(0 <= j < n for j in row) for row in r)
        assert w['products'] == 16
        d, t = list(map(Q, result['defect_rows'])), list(map(Q, result['action']))
        assert len(d) == len(t) == n
        key = 'signed_defect', digest(a), direction, digest(result['inverse']), tuple(d)
        if key not in cache:
            for i, row in enumerate(r):
                exact = {i: Q(1)}
                for k, v in row.items():
                    for j, u in c[k].items():
                        exact[j] = exact.get(j, Q(0))-v*u
                assert d[i] >= sum(map(abs, exact.values())), 'false defect row'
            cache[key] = True
        for i, row in enumerate(r):
            assert t[i] >= abs(sum((v*rho[j] for j, v in row.items()), Q(0))), 'false signed residual action'
        q = Q(result['contraction'])
        assert q >= max(d) >= 0, 'false contraction'
        if q >= 1:
            assert result['status'] == 'Unsupported'
            assert result['reason'] == 'signed defect contraction not below one'
            assert 'bounds' not in result
        else:
            bounds = list(map(Q, result['bounds']))
            assert len(bounds) == n
            beta = max(t)/(1-q)
            assert all(v >= u+g*beta for v, u, g in zip(bounds, t, d)), 'false theorem bound'
            relative, backward = Q(result['relative']), Q(result['backward'])
            assert relative >= norm(bounds)/max(Q(1), norm(x)-norm(bounds)), 'false normalization'
            denominator = max(sum(map(abs, row.values())) for row in c)*norm(x)+norm(b)
            assert backward >= (norm(rho)/denominator if denominator else norm(rho)), 'false backward bound'
            status = 'Supported' if relative <= Q(limits[0]) and backward <= Q(limits[1]) else 'Rejected'
            assert result['status'] == status, 'false acceptance'
    else:
        assert result['status'] == 'Unsupported' and result.get('reason')
        assert 'bounds' not in result
    matrix_key = tuple(tuple(sorted(row.items())) for row in c)
    factor_key = 'original_rational_elimination', matrix_key
    if factor_key not in cache:
        try:
            cache[factor_key] = reference_factors(c)
        except ResourceLimit:
            cache[factor_key] = 'IndeterminateReference'
    factors = cache[factor_key]
    point_key = 'original_point', matrix_key, tuple(b)
    if point_key not in cache:
        if factors is None:
            cache[point_key] = 'Singular', None
        elif factors == 'IndeterminateReference':
            cache[point_key] = 'IndeterminateReference', None
        else:
            point = apply_factors(*factors, b)
            # Exact substitution in every supplied original equation is an
            # independent check on the offline reference implementation too.
            assert all(sum((v*point[j] for j, v in row.items()), Q(0)) == u
                       for row, u in zip(c, b)), 'invalid original-system reference'
            cache[point_key] = ('OutsideF64' if norm(point) > Q(sys.float_info.max) else 'Point'), point
    kind, point = cache[point_key]
    answer = dict(reference=kind, accuracy='UnavailableAnswer' if x is None else 'Indeterminate', bound_checked=False)
    if point is not None and x is not None:
        error = [abs(v-u) for v, u in zip(x, point)]
        forward = norm(error)/max(Q(1), norm(point))
        denominator = max(sum(map(abs, row.values())) for row in c)*norm(x)+norm(b)
        backward = norm(rho)/denominator if denominator else norm(rho)
        answer.update(accuracy='Accurate' if forward <= Q(limits[0]) and backward <= Q(limits[1]) else 'Inaccurate',
                      forward=float(forward), backward=float(backward))
        if 'bounds' in result:
            assert all(v >= e for v, e in zip(map(Q, result['bounds']), error)), 'false original-coordinate bound'
            answer['bound_checked'] = True
    if result['status'] == 'Supported':
        assert answer['accuracy'] == 'Accurate', 'inaccurate or unverified support'
    return answer


def complete_index(records, expected):
    seen = {}
    for row in records:
        key = row['cohort'], row['case'], row['op']
        assert key in expected and key not in seen, 'unexpected or duplicate record'
        assert row['input_sha256'] == expected[key], 'changed supplied bits'
        seen[key] = row
    assert seen.keys() == expected.keys(), 'missing supplied input'
    return seen


def verify_ledger(s, result, work):
    old, w = s['prior']['work'], result['work']
    if s['cohort'] in ('retained', 'ticket50'):
        terms, limit, payload = old['proof_terms'], old['proof_term_limit'], old['combined_proof_8byte_payload_ceiling']
        raw, corrections, fresh = (old[k] for k in ('numerical_raw_solves', 'numerical_corrections', 'numerical_fresh_attempts'))
    else:
        terms = limit = old['complete_term_limit']
        payload = 8*old['complete_slot_limit']
        raw, corrections, fresh = old['numerical_raw_solves'], 0, old['numerical_factor_attempts']
    assert 0 <= raw <= s['raw_limit'] and 0 <= corrections <= s['correction_limit'] <= 3
    assert 0 <= fresh <= 1
    expected = dict(proof_terms_or_prior_reserved=terms+w['terms'],
                    proof_plus_driver_term_limit=limit+w['limit'],
                    complete_payload_ceiling_bytes=payload+8*w['slot_limit'],
                    new_terms=w['terms'], new_term_limit=w['limit'], new_slot_limit=w['slot_limit'],
                    numerical_raw_solves=raw, numerical_corrections=corrections, numerical_fresh_attempts=fresh,
                    numerical_solves_added=0, proof_proposals_added=1, applicable_raw_limit=s['raw_limit'],
                    prior_complete_work=old)
    assert work == expected, 'changed combined ledger / reset allowance'
    assert work['proof_terms_or_prior_reserved'] <= work['proof_plus_driver_term_limit']
    return expected


def freeze():
    """Publish identity before running any challenge; never rewrite old pins."""
    parent = json.loads(PARENT.read_text())
    selected = json.loads((ROOT/'docs/benchmarks/selected-policy-challenge-inventory-v1.json').read_text())
    pins = {str(PARENT.relative_to(ROOT)): sha(PARENT),
            'docs/benchmarks/selected-policy-challenge-inventory-v1.json': sha(ROOT/'docs/benchmarks/selected-policy-challenge-inventory-v1.json')}
    for group in (parent['artifact_sha256'], parent['provenance']['source_sha256'],
                  selected['source_sha256'], selected['predecessor_sha256'], selected['publication_sha256']):
        for name, value in group.items():
            assert sha(ROOT/name) == value, ('changed predecessor', name)
            assert name not in pins or pins[name] == value
            pins[name] = value
    for row in selected['captures'].values():
        assert sha(ROOT/row['path']) == row['sha256']
        pins[row['path']] = row['sha256']
    sources = {str(path.relative_to(ROOT)): sha(path) for path in sorted((ROOT/'scripts').glob('*.py'))}
    frozen = dict(version=VERSION, review_base=BASE, selected_policy=POLICY,
                  candidate=parent['provenance'], theorem='signed I-RC contraction, original-coordinate t+d*max(t)/(1-q)',
                  predecessor_sha256=pins, challenger_source_sha256=sources,
                  numerical_binary_sha256=selected['binary_sha256'],
                  arithmetic='binary64 nearest/gradual-underflow/nextafter, no fast-math',
                  mappings='C=A or exact sparse A^T, original coordinates, no answer transform',
                  dimensions=512, row_cap=32, proposal_products=16,
                  proof_terms='min(20000000,128*(n+1)*(nnz+n)); shared failed/final checking counter',
                  slots='4*nnz+12*n*min(n,32)+64*n+64 logical scalar/index slots; allocator/RSS excluded',
                  numerical='unchanged per-request raw limit, <=3 shared corrections, <=1 fresh attempt; zero added solves',
                  confidence='nominal exact supplied bits only; Unknown stays Unavailable',
                  acceptance='forward (0,1e-10], backward [0,1e-12], tighter valid limits binding',
                  operational_changes=[], lp_engine_planning=False)
    FROZEN.write_text(json.dumps(frozen, sort_keys=True, indent=2)+'\n')
    return frozen


def frozen_identity():
    frozen = json.loads(FROZEN.read_text())
    assert frozen['version'] == VERSION and frozen['review_base'] == BASE
    for group in ('predecessor_sha256', 'challenger_source_sha256'):
        for name, expected in frozen[group].items():
            assert sha(ROOT/name) == expected, ('changed frozen authority', name)
    assert sha(pathlib.Path(sys.executable)) == frozen['candidate']['executable_sha256']
    binary = ROOT/'target/release/skm-solver'
    assert sha(binary) == frozen['numerical_binary_sha256'], 'changed numerical build'
    return frozen


def ticket50_inputs():
    """Decode actual archived bits, all rounds/configurations/declarations."""
    from evaluate_sparse_safeguards import fields
    from evaluate_connected_signed import sparse
    from evaluate_basis_reliability import vector
    data = collections.defaultdict(dict)
    with lzma.open(ADDITIONS, 'rt') as source:
        for line in source:
            prefix = line.split(' ', 1)[0]
            if prefix in ('S_SESSION', 'S_MATRIX', 'S_REQUEST', 'S_EVENT', 'D_RESULT', 'K_WORK'):
                r = fields(line)
                key = r['case'] if prefix in ('S_SESSION', 'S_MATRIX') else (r['case'], int(r['op']))
                assert key not in data[prefix]
                data[prefix][key] = r
    assert len(data['S_SESSION']) == 288 and len(data['D_RESULT']) == 1728
    assert data['D_RESULT'].keys() == data['S_REQUEST'].keys()
    for key, old in sorted(data['D_RESULT'].items()):
        name, op = key
        session, request, event = data['S_SESSION'][name], data['S_REQUEST'][key], data['S_EVENT'][key]
        initial = data['S_EVENT'][name, 0]
        numerical = data['K_WORK'][key] if key in data['K_WORK'] else event
        a = [{j: float(v) for j, v in row.items()} for row in sparse(data['S_MATRIX'][name])]
        b, x = [float(v) for v in vector(request['rhs'])], vector(old['candidate'])
        x = None if x is None else list(map(float, x))
        supplied = dict(matrix=a, rhs=b, candidate=x, direction=request['direction'],
                        limits=(float(session['forward_limit']), float(session['backward_limit'])),
                        session=session, request=request, event=event, diagnostic=data['K_WORK'].get(key))
        prior_work = dict(proof_terms=int(old['terms']), proof_term_limit=int(old['term_limit']),
                          combined_proof_8byte_payload_ceiling=int(old['heap_limit']),
                          numerical_raw_solves=int(numerical['raw']), numerical_corrections=int(numerical['corrections']),
                          numerical_fresh_attempts=int(numerical['refactors']))
        yield dict(cohort='ticket50', case=name, op=op, input_sha256=digest(supplied),
                   matrix=a, rhs=b, candidate=x, direction=supplied['direction'], limits=supplied['limits'],
                   raw_limit=int(session['budget'])+(4 if initial['outcome'] == 'Accepted' else 2),
                   correction_limit=int(session['budget']), supplied=supplied,
                   prior=dict(work=prior_work, baseline=old['baseline'] == 'true', union=old['combined'] == 'Supported',
                              previous=old['combined'] == 'Supported'))


def extra_inputs():
    """Additional bounded supplied systems beyond the predecessor coverage."""
    from challenge_signed_lu_defect import numerical_candidate, permuted
    n = 67
    band = [{i: 0.75, **({i+1: 1.25} if i+1 < n else {}),
             **({i-1: -0.5} if i else {})} for i in range(n)]
    orthogonal = [{j: (-1. if (i & j).bit_count() % 2 else 1.)/16 for j in range(128)}
                  for i in range(128)]
    matrices = [('asymmetric-band-n67', band), ('permuted-asymmetric-band-n67', permuted(band)),
                ('orthogonal-n128', orthogonal)]
    for label, a in matrices:
        b = [((13*i+5) % 23-11)/16 for i in range(len(a))]
        for direction in ('Normal', 'Transpose'):
            x, numerical = numerical_candidate(a, b, direction)
            for k, limits in enumerate(((1e-10, 1e-12), (1e-14, 1e-14), (1e-10, 0.))):
                supplied = dict(matrix=a, rhs=b, candidate=x, direction=direction, limits=limits,
                                source='Unknown', numerical=numerical)
                yield dict(cohort='extra', case=label, op=3*(direction == 'Transpose')+k+1,
                           input_sha256=digest(supplied), matrix=a, rhs=b, candidate=x,
                           direction=direction, limits=limits, raw_limit=1, correction_limit=0, supplied=supplied,
                           prior=dict(work=dict(complete_term_limit=numerical['terms_reserved'],
                                                complete_slot_limit=numerical['slots_reserved'],
                                                numerical_raw_solves=numerical['raw_solves'],
                                                numerical_factor_attempts=numerical['factor_attempts']),
                                      baseline=False, union=False, previous=False))


def audit_baseline():
    """Full historical operational readiness/mapping/confidence/lifecycle audit."""
    from challenge_selected_policy import evaluate
    summary = evaluate(ADDITIONS, ROOT/'docs/benchmarks/selected-policy-challenge-ordering-v1-2026-11-14.txt.xz')
    expected = json.loads((ROOT/'docs/benchmarks/selected-policy-challenge-inventory-v1.json').read_text())['summary']
    # Only these two fields measure the new offline evaluator itself. Captured
    # operational timings/counters, process observations and all math still match.
    for observation in ('audit_ns', 'evaluator_ns'):
        assert summary['retained'].pop(observation) >= 0
        expected['retained'].pop(observation)
    assert summary == expected, 'changed operational challenge/lifecycle outcome'
    return summary


def run(path, verify=False):
    assert __debug__, 'run without -O'
    assert (sys.float_info.radix, sys.float_info.mant_dig) == (2, 53)
    frozen = frozen_identity()
    print('auditing complete operational baseline and lifecycle', file=sys.stderr, flush=True)
    baseline = audit_baseline()
    from run_signed_sparse_action import supplied_inputs, complete_work
    inputs, original_declines = supplied_inputs()
    inputs += list(ticket50_inputs())+list(extra_inputs())
    expected = {(s['cohort'], s['case'], s['op']): s['input_sha256'] for s in inputs}
    assert len(expected) == len(inputs) == 4744
    with lzma.open(CAPTURE, 'rt') as source:
        old_lines = list(map(json.loads, source))
    parent = json.loads(PARENT.read_text())
    assert old_lines[0] == dict(metadata=parent['provenance'])
    assert old_lines[-1] == dict(summary=parent['summary'])
    old_expected = {k: v for k, v in expected.items() if k[0] in ('retained', 'independent')}
    old_index = complete_index(old_lines[1:-1], old_expected)
    metadata = dict(version=VERSION, frozen_sha256=sha(FROZEN), python=sys.version,
                    executable_sha256=sha(pathlib.Path(sys.executable)), platform=platform.platform(),
                    baseline_summary_sha256=digest(baseline), exact_references='offline only')
    cache, records = {}, []
    start = time.perf_counter()
    for i, s in enumerate(inputs, 1):
        key = s['cohort'], s['case'], s['op']
        result = certify(s['matrix'], s['rhs'], s['candidate'], s['direction'], s['limits'])
        checked = verify_result(s['matrix'], s['rhs'], s['candidate'], s['direction'], s['limits'], result, cache)
        # The old helper builds the proposed ledger; independently reconstruct
        # it below, so resetting spent work or fallback cannot pass unnoticed.
        ledger_input = dict(s, cohort='retained') if s['cohort'] == 'ticket50' else s
        work = complete_work(ledger_input, result)
        verify_ledger(s, result, work)
        prior = s['prior']
        if key in old_index:
            old = old_index[key]
            assert json.loads(json.dumps(result)) == old['result'], ('changed proposal/refusal', key)
            assert checked == old['checked'], ('disagrees with predecessor mathematics', key)
            assert work == old['work'], ('changed inherited resources', key)
            assert old['matrix_sha256'] == digest(s['matrix'])
            assert old['rhs_sha256'] == digest(s['rhs']) and old['candidate_sha256'] == digest(s['candidate'])
            assert old['direction'] == s['direction'] and old['limits'] == list(s['limits'])
            previous = prior['union'] if s['cohort'] == 'retained' else prior['status'] == 'Supported'
            assert old['previous_union'] == previous
            assert old['union'] == (previous or result['status'] == 'Supported')
        else:
            previous = prior['union']
        assert not (previous or result['status'] == 'Supported') or checked['accuracy'] == 'Accurate', 'inaccurate union support'
        # The ticket-47 independent cohort evaluated LU only. Do not invent
        # operational or energy/ordering outcomes on those supplied systems.
        inherited_comparisons = s['cohort'] in ('retained', 'ticket50')
        row = dict(cohort=s['cohort'], case=s['case'], op=s['op'], input_sha256=s['input_sha256'],
                   direction=s['direction'], limits=s['limits'],
                   operational=prior['baseline'] if inherited_comparisons else None,
                   previous=previous if s['cohort'] != 'extra' else None,
                   historical_energy_ordering=prior['previous'] if inherited_comparisons else None,
                   union=previous or result['status'] == 'Supported', result=result, checked=checked, work=work)
        if 'supplied' in s:
            row['supplied'] = s['supplied']
        records.append(row)
        if i % 250 == 0:
            print(f'checked {i}/{len(inputs)}', file=sys.stderr, flush=True)
    complete_index(records, expected)
    summary = summarize(records, original_declines)
    assert summary['original_206_declines_remaining'] == parent['summary']['original_206_declines_remaining']
    assert not summary['original_206_declines_resolved']
    output = [dict(metadata=metadata), *records, dict(summary=summary)]
    if verify:
        with lzma.open(path, 'rt') as source:
            for row in output:
                assert json.loads(next(source)) == json.loads(json.dumps(row)), 'changed complete challenge evidence'
            assert not source.read(), 'trailing evidence'
    else:
        with lzma.open(path, 'wt') as target:
            for row in output:
                target.write(json.dumps(row, sort_keys=True, allow_nan=False)+'\n')
    print(json.dumps(dict(summary=summary, elapsed_seconds=time.perf_counter()-start), sort_keys=True, indent=2))
    return summary


def summarize(records, original_declines):
    counts, comparisons, reasons, families, maxima = (collections.Counter() for _ in range(5))
    original = {(r['case'], r['op']): r for r in original_declines}
    remaining, resolved = [], []
    for row in records:
        cohort, result, checked = row['cohort'], row['result'], row['checked']
        standalone = result['status'] == 'Supported'
        counts[cohort, result['status'], checked['accuracy'], checked['reference']] += 1
        families[cohort, row['case'].split(':b', 1)[0], row['direction'], result['status'], checked['accuracy']] += 1
        if 'reason' in result:
            reasons[cohort, result['reason']] += 1
        for label, before in [('operational', row['operational']), ('energy_ordering', row['historical_energy_ordering']),
                              ('previous_full_union', row['previous'])]:
            if before is None:
                continue
            for policy, after in [('standalone', standalone), ('proposed_union', row['union'])]:
                comparisons[cohort, label, policy, 'additions'] += bool(after and not before)
                comparisons[cohort, label, policy, 'losses'] += bool(before and not after)
        comparisons[cohort, 'completed_bounds'] += checked['bound_checked']
        comparisons[cohort, 'standalone_support'] += standalone
        comparisons[cohort, 'previous_support'] += bool(row['previous'])
        comparisons[cohort, 'union_support'] += row['union']
        for k, v in row['work'].items():
            if type(v) is int:
                maxima[k] = max(maxima[k], v)
        key = row['case'], row['op']
        if cohort == 'retained' and key in original:
            identity = original.pop(key)
            assert identity['input_sha256'] == row['input_sha256'] and checked['accuracy'] == 'Accurate'
            (resolved if row['union'] else remaining).append(identity)
    assert not original and len(remaining)+len(resolved) == 206
    return dict(version=VERSION, records=len(records), counts={'|'.join(k): v for k, v in sorted(counts.items())},
                comparisons={'|'.join(k): v for k, v in sorted(comparisons.items())},
                families={'|'.join(k): v for k, v in sorted(families.items())},
                reasons={'|'.join(k): v for k, v in sorted(reasons.items())}, maxima=dict(maxima),
                completed_bounds=sum(r['checked']['bound_checked'] for r in records),
                original_206_declines_remaining=remaining, original_206_declines_resolved=resolved,
                selected_policy=POLICY, operational_additions=0, operational_losses=0,
                inaccurate_support=0, invalid_bounds=0, verdict='RejectGeneralAdoptionRetainBaseline',
                lp_engine_planning=False)


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    if sys.argv[1:] == ['--freeze']:
        freeze()
    elif len(sys.argv) in (2, 3) and (len(sys.argv) == 2 or sys.argv[2] == '--verify'):
        run(pathlib.Path(sys.argv[1]), verify=len(sys.argv) == 3)
    else:
        raise SystemExit('usage: challenge_sparse_action.py --freeze | OUTPUT [--verify]')
