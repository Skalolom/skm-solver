#!/usr/bin/env python3
"""Ticket-47 offline challenge; never installed into operational acceptance."""
import collections
import json
import lzma
import math
import pathlib
import platform
import sys
import time
from fractions import Fraction as Q

from evaluate_signed_lu_defect import proof, work_bounds, values, dominates
from evaluate_connected_signed import directed, residual, apply_factors
from evaluate_dependency_controlled import reference_factors, ResourceLimit
from evaluate_basis_reliability import norm
from run_signed_lu_defect import ROOT, sha, digest, load, requests
from signed_lu_defect import certify

FROZEN = ROOT/'docs/benchmarks/signed-lu-defect-challenge-frozen-v1.json'
CAPTURE = ROOT/'docs/benchmarks/signed-lu-defect-v1-2026-11-13.jsonl.xz'
VERSION = 'signed-lu-defect-independent-challenge-v1'

if not __debug__:
    raise RuntimeError('exact evidence checks require assertions; run without -O')


def complete_records(records, expected):
    """Require the complete supplied-input index, not a favorable subset."""
    seen = {}
    for row in records:
        key = row['case'], row['op']
        assert key not in seen and key in expected, 'duplicate or unexpected record'
        assert row['input_sha256'] == expected[key], 'changed supplied bits'
        seen[key] = row
    assert seen.keys() == expected.keys(), 'missing challenge record'
    return seen


def check_answer(a, b, x, direction, limits, result, cache):
    """Original supplied-bit reference, independent of candidate LU and theorem.

    Cache only offline references and exact proof inequalities, never acceptance.
    Every completed bound is checked, including declined answers.
    """
    a = [{j: Q(v) for j, v in row.items()} for row in a]
    b = values(b)
    x = None if x is None else values(x)
    limits = tuple(map(Q, limits))
    # The frozen candidate rejects dimensions before coefficient metadata scans.
    work_bounds(len(a), sum(map(len, a)) if 0 < len(a) <= 512 else 0, result)
    assert result['policy'] == 'sparse-lu-defect-componentwise-v1'
    assert result['nominal_only'] and result['confidence'] == 'Unavailable'
    proof(a, b, x, direction, limits, result, cache)
    actual = directed(a, direction)
    key = tuple(tuple(sorted(row.items())) for row in actual)
    factor_key = 'reference', key
    if factor_key not in cache:
        try:
            cache[factor_key] = reference_factors(actual)
        except ResourceLimit:
            cache[factor_key] = 'IndeterminateReference'
    factors = cache[factor_key]
    point_key = 'point', key, tuple(b)
    if point_key not in cache:
        if factors == 'IndeterminateReference':
            cache[point_key] = 'IndeterminateReference', None
        elif factors is None:
            cache[point_key] = 'Singular', None
        else:
            point = apply_factors(*factors, b)
            assert residual(actual, b, point) == 0, 'invalid original-system reference'
            cache[point_key] = ('OutsideF64' if norm(point) > Q(sys.float_info.max) else 'Point'), point
    kind, point = cache[point_key]
    checked = dict(reference=kind, accuracy='UnavailableAnswer' if x is None else 'Indeterminate',
                   bound_checked=False)
    if x is not None and point is not None:
        error = [abs(v-u) for v, u in zip(x, point)]
        forward = norm(error)/max(Q(1), norm(point))
        rho = residual(actual, b, x)
        denominator = max(sum(map(abs, row.values())) for row in actual)*norm(x)+norm(b)
        backward = rho/denominator if denominator else rho
        checked.update(accuracy='Accurate' if forward <= limits[0] and backward <= limits[1] else 'Inaccurate',
                       forward=float(forward), backward=float(backward))
        if 'bounds' in result:
            dominates(values(result['bounds']), error)
            checked['bound_checked'] = True
    if result['status'] == 'Supported':
        assert checked['accuracy'] == 'Accurate', 'inaccurate or unverified support'
    return checked


def frozen_identity():
    frozen = json.loads(FROZEN.read_text())
    for group in ('source_sha256', 'artifact_sha256'):
        for name, expected in frozen[group].items():
            assert sha(ROOT/name) == expected, ('changed frozen authority', name)
    history = json.loads((ROOT/'docs/benchmarks/planning-permission-inventory-v1.json').read_text())
    for name, expected in history['pinned_artifact_sha256'].items():
        assert sha(ROOT/name) == expected, ('changed historical evidence', name)
    return frozen


def permuted(a):
    """Independent affine row/column permutations for odd dimensions."""
    n = len(a)
    assert n % 2
    columns = {j: (4*j+5) % n for j in range(n)}
    return [{columns[j]: v for j, v in a[(2*i+3) % n].items()} for i in range(n)]


def independent_matrices():
    """Bounded explicit supplied systems; no generating solution is used."""
    for n in (65, 97, 129):
        a = [{i: 1.} for i in range(n)]
        for i in range(n):
            for offset, value in ((1, 2.), (2, -0.5)):
                if i+offset < n:
                    a[i][i+offset] = value
                    a[i+offset][i] = -value
        yield f'band-n{n}-natural', a
        yield f'band-n{n}-independent', permuted(a)
    n = 73
    a = [{i: 1.} for i in range(n)]
    for i in range(n-1):
        a[i][i+1], a[i+1][i] = 3., -0.25
        if i+3 < n:
            a[i][i+3] = 0.125
    yield 'nonnormal-n73', a
    n = 70
    a = [{i: (-1. if i % 2 else 1.)} for i in range(n)]
    for i in range(n-1):
        a[i][i+1] = a[i+1][i] = 0.25
    yield 'connected-saddle-n70', a
    n = 66
    a = [{i: 0.6} for i in range(n)]
    for i in range(0, n, 2):
        a[i][i+1], a[i+1][i] = -0.8, 0.8
        if i+2 < n:
            a[i+1][i+2], a[i+2][i+1] = 0.0625, -0.03125
    yield 'connected-rotations-n66', a
    n = 65
    a = [{j: math.ldexp(v, 40*((i % 9)-(j % 9)))
          for j, v in row.items()} for i, row in enumerate(
              [{j: (1. if j == i else 2. if j > i else -2.)
                for j in range(max(0, i-1), min(n, i+2))} for i in range(n)])]
    yield 'graded-path-n65', a
    for width in (9, 12):
        n = width*width
        a = [{i: 4.} for i in range(n)]
        for i in range(n):
            for j in (i+1 if i % width != width-1 else n, i+width):
                if j < n:
                    a[i][j] = a[j][i] = -1.
        yield f'grid-n{n}', a
    yield 'subnormal-n3', [{0: 2.**-1070}, {1: 2.**-1060}, {2: 2.**-1050}]
    yield 'singular-n3', [{0: 1., 1: -1.}, {0: -1., 1: 1.}, {2: 1.}]
    yield 'outside-domain-n513', [{i: 1.} for i in range(513)]


def numerical_candidate(a, b, direction):
    """One bounded binary64 elimination and solve, never an exact reference.

    A conservative complete reservation precedes all dense allocation/work.
    This is an offline challenge driver, not a proposed operational fallback.
    """
    n = len(a)
    if n > 144:
        return [1.]*n, dict(kind='literal adversarial candidate', factor_attempts=0,
                           raw_solves=0, terms_reserved=n, slots_reserved=n)
    work = dict(kind='offline numerical proposal', factor_attempts=1, raw_solves=1,
                terms_reserved=8*n**3+32*n*n+32*n+64, slots_reserved=3*n*n+16*n+64)
    matrix = directed(a, direction)
    dense = [[row.get(j, 0.) for j in range(n)]+[b[i]] for i, row in enumerate(matrix)]
    try:
        for k in range(n):
            pivot = max(range(k, n), key=lambda i: abs(dense[i][k]))
            dense[k], dense[pivot] = dense[pivot], dense[k]
            if not dense[k][k]:
                return None, work
            for i in range(k+1, n):
                ratio = dense[i][k]/dense[k][k]
                for j in range(k+1, n+1):
                    dense[i][j] -= ratio*dense[k][j]
        x = [0.]*n
        for i in reversed(range(n)):
            x[i] = (dense[i][-1]-sum(dense[i][j]*x[j] for j in range(i+1, n)))/dense[i][i]
        return (x if all(map(math.isfinite, x)) else None), work
    except (OverflowError, ZeroDivisionError):
        return None, work


def independent_requests():
    for name, a in independent_matrices():
        n = len(a)
        # Arbitrary RHS bits, not A times a desired solution.
        b = [((7*i+3) % 17-8)/8 for i in range(n)]
        if name == 'subnormal-n3':
            b = [2.**-1070, -2.**-1061, 2.**-1052]
        for direction in ('Normal', 'Transpose'):
            x, numerical_work = numerical_candidate(a, b, direction)
            for limits in ((1e-10, 1e-12), (1e-14, 1e-14), (1e-10, 0.)):
                yield dict(case=name, direction=direction, matrix=a, rhs=b, candidate=x,
                           limits=limits, numerical_work=numerical_work, source='Unknown')


def combined_work(old, proposals, result):
    """Conservative additive ceilings; no reset after failed proof proposals.

    Ordering records have cumulative counters: take the last, not their sum.
    Operational raw solves are separately checked in the retained transcript.
    """
    w = result['work']
    ordering = proposals[-1] if proposals else {}
    terms = int(old['terms'])+int(ordering.get('terms', 0))+w['terms']
    limit = int(old['term_limit'])+int(ordering.get('term_limit', 0))+w['limit']
    assert terms <= limit
    payload = int(old['heap_limit'])+int(ordering.get('heap_limit', 0))
    return dict(proof_terms=terms, proof_term_limit=limit,
                predecessor_proof_payload_bytes=payload,
                lu_proof_logical_slots=w['slot_limit'],
                combined_proof_8byte_payload_ceiling=payload+8*w['slot_limit'],
                proof_factor_entry_limit=w['factor_limit'],
                proof_defect_entry_limit=w['defect_limit'],
                numerical_solves_added=0, proof_proposals_added=1)


def challenge_records():
    """Replay authority first, then independent bounded additions, retaining all outcomes."""
    from evaluate_ordering_equilibration import audit, check_mapping
    from evaluate_dependency_controlled import check_baseline, check_certificate
    from evaluate_signed_challenge import audit_retained_operation
    frozen = frozen_identity()
    with lzma.open(ROOT/'docs/benchmarks/ordering-equilibration-v1-2026-11-13.txt.xz', 'rt') as source:
        all_data, proposals, _ = audit(list(source))
    operation = audit_retained_operation(dict(all_data, K_RESULT=all_data['D_RESULT']))
    yield dict(operation_audit=operation)
    data = load()
    expected = {key: identity for key, *_, identity in requests(data)}
    with lzma.open(CAPTURE, 'rt') as source:
        assert json.loads(next(source))['metadata'] == json.loads(
            (ROOT/'docs/benchmarks/signed-lu-defect-inventory-v1.json').read_text())['provenance']
        records = complete_records(map(json.loads, source), expected)
    cache = {}
    for key, a, b, x, old, identity in requests(data):
        row = records[key]
        direction = old['direction']
        limits = float(old['forward_limit']), float(old['backward_limit'])
        replay = json.loads(json.dumps(certify(a, b, x, direction, limits)))
        assert replay == row['result'], 'changed complete proposal/failure/work'
        checked = check_answer(a, b, x, direction, limits, row['result'], cache)
        qa = [{j: Q(v) for j, v in entries.items()} for entries in a]
        actual = directed(qa, direction)
        ak = tuple(tuple(sorted(r.items())) for r in actual)
        _, point = cache['point', ak, tuple(values(b))]
        ordering = [proposals[key+(i,)] for i in (0, 1) if key+(i,) in proposals]
        if x is not None:
            qb, qx = values(b), values(x)
            rho = residual(actual, qb, qx)
            denominator = max(sum(map(abs, r.values())) for r in actual)*norm(qx)+norm(qb)
            if old['baseline'] == 'true':
                check_baseline(data['S_REQUEST'][key], point, rho/denominator if denominator else rho, limits)
            check_certificate(actual, qb, old, point)
            for i, proposal in enumerate(ordering):
                if proposal['status'] != 'Unsupported':
                    check_mapping(qa, qb, qx, point, direction, proposal, limits, i)
        previous = data['O_RESULT'][key]['union'] == 'true'
        baseline = old['baseline'] == 'true'
        assert row['baseline'] == baseline and row['prior_union'] == previous
        assert row['union'] == (previous or row['result']['status'] == 'Supported')
        if row['union']:
            assert checked['accuracy'] == 'Accurate', 'inaccurate union answer'
        if key in data['S_REQUEST']:
            request = data['S_REQUEST'][key]
            assert request['model'] == request['declaration'] == 'Unknown'
            assert request['confidence'] == 'Unavailable'
        numerical = all_data['S_EVENT'].get(key, {})
        diagnostic = all_data['K_WORK'].get(key, {})
        raw = int(numerical.get('raw', 0))+int(diagnostic.get('raw', 0))
        corrections = int(numerical.get('corrections', 0))+int(diagnostic.get('corrections', 0))
        fresh = int(numerical.get('refactors', 0))+int(diagnostic.get('refactors', 0))
        assert raw <= 7 and corrections <= 3 and fresh <= 1, 'reset numerical budget'
        work = combined_work(old, ordering, row['result'])
        work.update(numerical_raw_solves=raw, numerical_corrections=corrections,
                    numerical_fresh_attempts=fresh)
        yield dict(cohort='retained', case=key[0], op=key[1], input_sha256=identity,
                   direction=direction, status=row['result']['status'],
                   reason=row['result'].get('reason'), proof_sha256=digest(row['result']),
                   baseline=baseline, previous=previous, union=row['union'], checked=checked,
                   source='Unknown', confidence='Unavailable',
                   work=work)
    for op, supplied in enumerate(independent_requests(), 1):
        a, b, x = (supplied[k] for k in ('matrix', 'rhs', 'candidate'))
        direction, limits = supplied['direction'], supplied['limits']
        result = certify(a, b, x, direction, limits)
        checked = check_answer(a, b, x, direction, limits, result, cache)
        work = result['work']
        numerical = supplied['numerical_work']
        yield dict(cohort='independent', case=supplied['case'], op=op, direction=direction,
                   input_sha256=digest(supplied), supplied=supplied, result=result,
                   status=result['status'], reason=result.get('reason'), checked=checked,
                   confidence='Unavailable',
                   work=dict(complete_term_limit=numerical['terms_reserved']+work['limit'],
                             complete_slot_limit=numerical['slots_reserved']+work['slot_limit'],
                             numerical_factor_attempts=numerical['factor_attempts'],
                             numerical_raw_solves=numerical['raw_solves'],
                             proof_proposals=1, retries=0))


def summarize(records):
    counts, families, failures, maxima = (collections.Counter() for _ in range(4))
    additions, retained, independent, bounds = 0, 0, 0, 0
    blockers = []
    for row in records:
        if 'operation_audit' in row:
            continue
        cohort = row['cohort']
        checked = row['checked']
        counts[cohort, row['status'], checked['accuracy'], checked['reference']] += 1
        families[cohort, row['case'].split(':b', 1)[0], row['direction'], row['status'], checked['accuracy']] += 1
        bounds += checked['bound_checked']
        if row['reason']:
            failures[cohort, row['reason']] += 1
        for field, value in row['work'].items():
            maxima[cohort, field] = max(maxima[cohort, field], value)
        if cohort == 'retained':
            retained += 1
            additions += row['union'] and not row['baseline']
            if not row['union'] and checked['accuracy'] == 'Accurate':
                blockers.append(dict(case=row['case'], op=row['op'], input_sha256=row['input_sha256'],
                                     direction=row['direction'], status=row['status'], reason=row['reason']))
        else:
            independent += 1
    assert retained == 2908 and independent == 90, 'incomplete challenge corpus'
    assert any('connected-n512-w1-graded:' in row['case'] for row in blockers), 'missing ordinary grading obstruction'
    return dict(version=VERSION, retained=retained, independent=independent,
                counts={'|'.join(k): v for k, v in sorted(counts.items())},
                families={'|'.join(k): v for k, v in sorted(families.items())},
                failures={'|'.join(k): v for k, v in sorted(failures.items())},
                maxima={'|'.join(k): v for k, v in sorted(maxima.items())},
                independently_checked_bound_vectors=bounds, inaccurate_support=0, invalid_bounds=0,
                accurate_retained_union_declines=blockers,
                research_union_additions=additions, operational_additions=0, operational_losses=0,
                selected_policy='combined-comparison-rounded-v1',
                verdict='RejectGeneralAdoptionRetainBaseline', lp_engine_planning=False)


def run(path, verify=False):
    start = time.perf_counter()
    frozen_identity()
    identity = dict(version=VERSION, frozen_sha256=sha(FROZEN),
                    source_sha256={str(p.relative_to(ROOT)): sha(p) for p in
                                   (pathlib.Path(__file__), ROOT/'scripts/test_signed_lu_defect_challenge.py')},
                    python=sys.version, executable_sha256=sha(pathlib.Path(sys.executable)),
                    platform=platform.platform())
    records = list(challenge_records())
    summary = summarize(records)
    if verify:
        with lzma.open(path, 'rt') as source:
            assert json.loads(next(source)) == dict(metadata=identity), 'changed challenge identity'
            for row in records:
                assert json.loads(next(source)) == json.loads(json.dumps(row)), 'changed challenge record'
            assert json.loads(next(source)) == dict(summary=summary), 'changed challenge summary'
            assert not source.read(), 'unexpected trailing evidence'
    else:
        with lzma.open(path, 'wt') as target:
            for row in [dict(metadata=identity), *records, dict(summary=summary)]:
                target.write(json.dumps(row, sort_keys=True, allow_nan=False)+'\n')
    print(json.dumps(dict(summary=summary, elapsed_seconds=time.perf_counter()-start), sort_keys=True, indent=2))
    return summary


if __name__ == '__main__':
    assert len(sys.argv) in (2, 3) and (len(sys.argv) == 2 or sys.argv[2] == '--verify'), \
        'usage: challenge_signed_lu_defect.py CAPTURE.xz [--verify]'
    run(sys.argv[1], verify=len(sys.argv) == 3)
