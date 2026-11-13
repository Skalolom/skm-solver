#!/usr/bin/env python3
"""Offline exact proof and point checks, independent of the binary64 proposal.

No exact reference feeds candidate generation, contraction or acceptance.
The checker uses rational dot products/triangular inequalities and separately
solves the original supplied system, rather than treating proposed LU as truth.
"""
import collections
import json
import lzma
import math
import pathlib
import sys
import time
from fractions import Fraction as Q

from evaluate_basis_reliability import norm
from evaluate_connected_signed import directed, residual, apply_factors
from evaluate_dependency_controlled import reference_factors, ResourceLimit
from run_signed_lu_defect import ROOT, ARCHIVE, VERSION, UNION, sha, digest, load, requests

if not __debug__:
    raise RuntimeError('exact evidence checks require assertions; run without -O')


def rational(value):
    assert type(value) in (int, float) and math.isfinite(value), 'nonfinite proof field'
    return Q(value)


def values(row):
    return list(map(rational, row))


def rows(items, n):
    assert len(items) == n
    result = []
    for row in items:
        decoded = {int(j): rational(v) for j, v in row.items()}
        assert len(decoded) == len(row) and all(0 <= j < n for j in decoded)
        result.append(decoded)
    return result


def majorant(lu, rhs, direction):
    """Exact positive triangular recurrence, independently expressed."""
    n = len(lu)
    x = rhs[:]
    if direction == 'Normal':
        for i in range(n):
            x[i] += sum((abs(v)*x[j] for j, v in lu[i].items() if j < i), Q(0))
        for i in reversed(range(n)):
            x[i] = (x[i]+sum((abs(v)*x[j] for j, v in lu[i].items() if j > i), Q(0)))/abs(lu[i][i])
    else:
        assert direction == 'Transpose'
        for i in range(n):
            x[i] /= abs(lu[i][i])
            for j, v in lu[i].items():
                if j > i:
                    x[j] += abs(v)*x[i]
        for i in reversed(range(n)):
            for j, v in lu[i].items():
                if j < i:
                    x[j] += abs(v)*x[i]
    return x


def dominates(upper, exact):
    assert len(upper) == len(exact) and all(u >= v >= 0 for u, v in zip(upper, exact)), 'false componentwise inequality'


def proof(a, b, x, direction, limits, result, cache):
    """Validate the full factor-defect theorem, including declined certificates."""
    n = len(a)
    if 'factors' not in result:
        assert result['status'] == 'Unsupported' and result.get('reason')
        return
    lu = rows(result['factors'], n)
    error = rows(result['defect'], n)
    order = result['order']
    assert sorted(order) == list(range(n)) and all(row.get(i) for i, row in enumerate(lu))
    factor_key = digest([a_float(a), result['factors'], result['defect'], order])
    if factor_key not in cache:
        for i in range(n):
            exact = a[order[i]].copy()
            for k, l in [(i, Q(1))]+[(k, v) for k, v in lu[i].items() if k < i]:
                for j, u in lu[k].items():
                    if j >= k:
                        exact[j] = exact.get(j, Q(0))-l*u
            assert all(j in error[i] or not v for j, v in exact.items()), 'missing defect entry'
            assert all(v >= abs(exact.get(j, Q(0))) for j, v in error[i].items()), 'false signed LU defect'
        cache[factor_key] = True
    w, h, t = (values(result[k]) for k in ('weights', 'image', 'action'))
    assert len(w) == n and all(v >= 1 for v in w)
    matrix_key = factor_key, direction, tuple(w), tuple(h), result['contraction']
    if matrix_key not in cache:
        dominates(w, majorant(lu, [Q(1)]*n, direction))
        z = [Q(0)]*n
        for i, row in enumerate(error):
            for j, v in row.items():
                p, q = (i, j) if direction == 'Normal' else (j, i)
                z[p] += v*w[q]
        dominates(h, majorant(lu, z, direction))
        q = rational(result['contraction'])
        assert q >= max(v/s for v, s in zip(h, w)) >= 0, 'false contraction'
        cache[matrix_key] = True
    original = directed(a, direction)
    r = [abs(v-sum((u*x[j] for j, u in row.items()), Q(0))) for v, row in zip(b, original)]
    action_key = matrix_key, tuple(b), tuple(x), tuple(t)
    if action_key not in cache:
        dominates(t, majorant(lu, [r[i] for i in order] if direction == 'Normal' else r, direction))
        cache[action_key] = True
    q = rational(result['contraction'])
    if q >= 1:
        assert result['status'] == 'Unsupported' and result['reason'] == 'defect contraction not below one'
        return
    assert result['status'] in ('Supported', 'Rejected')
    beta = max(v/s for v, s in zip(t, w))
    exact_bounds = [v+g*beta/(1-q) for v, g in zip(t, h)]
    if direction == 'Transpose':
        mapped = [Q(0)]*n
        for i, j in enumerate(order):
            mapped[j] = exact_bounds[i]
        exact_bounds = mapped
    bounds = values(result['bounds'])
    dominates(bounds, exact_bounds)
    relative = rational(result['relative'])
    backward = rational(result['backward'])
    assert relative >= norm(bounds)/max(Q(1), norm(x)-norm(bounds)), 'false relative bound'
    denominator = max(sum(map(abs, row.values())) for row in original)*norm(x)+norm(b)
    assert backward >= (norm(r)/denominator if denominator else norm(r)) >= 0, 'false backward bound'
    assert result['status'] == ('Supported' if relative <= limits[0] and backward <= limits[1] else 'Rejected'), 'false acceptance'


def a_float(a):
    return [{j: float(v) for j, v in row.items()} for row in a]


def work_bounds(n, m, result):
    w = result['work']
    f, d = min(n*n, 12*m+4*n), min(n*n, 16*m+8*n)
    assert w['limit'] == min(20_000_000, 64*(n+1)*(m+n))
    assert w['factor_limit'] == f and w['defect_limit'] == d
    assert 0 <= w['terms'] <= w['limit']
    assert 0 <= w['factor_entries'] <= f and 0 <= w['defect_entries'] <= d
    assert w['slot_limit'] == 4*m+8*f+4*d+64*n+64
    if 'factors' in result:
        assert sum(map(len, result['factors'])) == w['factor_entries']
        assert sum(map(len, result['defect'])) == w['defect_entries']


def evaluate(path):
    # Proposal replay checks evidence/counter reproducibility only. Rational
    # proof inequalities and original-system points below remain independent.
    from signed_lu_defect import certify
    start = time.perf_counter_ns()
    data = load()
    expected = {key: (a, b, x, prior, identity) for key, a, b, x, prior, identity in requests(data)}
    seen, cache, factors, points = set(), {}, {}, {}
    counts, families, failures, maxima = (collections.Counter() for _ in range(4))
    checked, additions, previous_additions, standalone_losses = 0, 0, 0, 0
    with lzma.open(path, 'rt') as source:
        meta = json.loads(next(source))['metadata']
        assert meta['version'] == VERSION and meta['union'] == UNION
        assert meta['policy'] == 'sparse-lu-defect-componentwise-v1' and not meta['operational']
        assert meta['archive_sha256'] == sha(ARCHIVE)
        assert meta['operational_policy'] == 'combined-comparison-rounded-v1'
        assert meta['numerical_solves_added'] == 0 and meta['proof_proposals_per_request'] == 1
        assert meta['rounds'] == ['r1'] and meta['warmups'] == 0
        required = {str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('*.py')}
        required |= {str(p.relative_to(ROOT)) for p in (ROOT/'src').rglob('*.rs')}
        required |= {'Cargo.toml', 'Cargo.lock'}
        assert meta['source_sha256'].keys() == required, 'incomplete source identity'
        for name, wanted in meta['source_sha256'].items():
            assert sha(ROOT/name) == wanted, ('changed source', name)
        assert meta['executable_sha256'] == sha(pathlib.Path(sys.executable)), 'changed Python executable'
        for line in source:
            row = json.loads(line)
            key = row['case'], row['op']
            assert key not in seen and key in expected, 'duplicate or unexpected result'
            seen.add(key)
            a, b, x, prior, identity = expected[key]
            assert row['input_sha256'] == identity, 'changed actual input identity'
            assert row['prior_union'] == (data['O_RESULT'][key]['union'] == 'true')
            assert row['baseline'] == (prior['baseline'] == 'true')
            replay = certify(a, b, x, prior['direction'],
                             (float(prior['forward_limit']), float(prior['backward_limit'])))
            assert row['result'] == json.loads(json.dumps(replay)), 'nonreproducible proof or work record'
            a = [{j: Q(v) for j, v in entries.items()} for entries in a]
            b = values(b)
            x = None if x is None else values(x)
            direction = prior['direction']
            limits = Q(float(prior['forward_limit'])), Q(float(prior['backward_limit']))
            result = row['result']
            assert result['policy'] == meta['policy']
            assert result['nominal_only'] and result['confidence'] == 'Unavailable'
            work_bounds(len(a), sum(map(len, a)), result)
            proof(a, b, x, direction, limits, result, cache)
            actual = directed(a, direction)
            ak = tuple(tuple(sorted(r.items())) for r in actual)
            rk = ak, tuple(b)
            if ak not in factors:
                try:
                    factors[ak] = reference_factors(actual)
                except ResourceLimit:
                    factors[ak] = 'IndeterminateReference'
            if rk not in points:
                lu = factors[ak]
                if lu == 'IndeterminateReference':
                    points[rk] = 'IndeterminateReference', None
                elif lu is None:
                    points[rk] = 'Singular', None
                else:
                    point = apply_factors(*lu, b)
                    assert residual(actual, b, point) == 0, 'invalid independent point'
                    points[rk] = ('OutsideF64' if norm(point) > Q(sys.float_info.max) else 'Point'), point
            kind, point = points[rk]
            accuracy = 'UnavailableAnswer' if x is None else 'Indeterminate'
            if x is not None and point is not None:
                forward = norm([v-u for v, u in zip(x, point)])/max(Q(1), norm(point))
                denominator = max(sum(map(abs, r.values())) for r in actual)*norm(x)+norm(b)
                rho = residual(actual, b, x)
                backward = rho/denominator if denominator else rho
                accuracy = 'Accurate' if forward <= limits[0] and backward <= limits[1] else 'Inaccurate'
                if 'bounds' in result:
                    dominates(values(result['bounds']), [abs(v-u) for v, u in zip(x, point)])
                    checked += 1
            supported = result['status'] == 'Supported'
            assert row['union'] == (row['prior_union'] or supported), 'changed union selection'
            if supported or row['union']:
                assert accuracy == 'Accurate', ('inaccurate supported answer', key)
            additions += row['union'] and not row['baseline']
            previous_additions += supported and not row['prior_union']
            standalone_losses += row['prior_union'] and not supported
            counts[result['status'], accuracy, kind] += 1
            family = key[0].split(':b', 1)[0]
            families[family, result['status'], accuracy] += 1
            if 'reason' in result:
                failures[result['reason']] += 1
            for field in ('terms', 'factor_entries', 'defect_entries', 'slot_limit'):
                maxima[field] = max(maxima[field], result['work'][field])
            maxima['proof_elapsed_ns'] = max(maxima['proof_elapsed_ns'], row['elapsed_ns'])
    assert seen == expected.keys(), 'missing/truncated evidence'
    summary = dict(version=VERSION, records=len(seen), sessions=len(data['S_SESSION']), controls=2,
                   reproduced_complete_proposals=len(seen),
                   counts={'|'.join(k): v for k, v in sorted(counts.items())},
                   families={'|'.join(k): v for k, v in sorted(families.items())}, failures=dict(failures),
                   research_union_additions_vs_baseline=additions, research_union_losses=0,
                   additions_vs_energy_ordered=previous_additions, standalone_losses_vs_energy_ordered=standalone_losses,
                   operational_additions=0, operational_losses=0, independently_checked_bound_vectors=checked,
                   inaccurate_support=0, invalid_bounds=0, maxima=dict(maxima), evaluator_ns=time.perf_counter_ns()-start)
    print(json.dumps(summary, sort_keys=True, indent=2))
    return summary


def check_controls(path):
    """Bounded validation probes at the research certificate boundary."""
    import copy
    from signed_lu_defect import certify
    data = load()
    supplied = {key: (a, b, x, prior) for key, a, b, x, prior, _ in requests(data)}
    selected = []
    with lzma.open(path, 'rt') as source:
        next(source)
        for line in source:
            row = json.loads(line)
            if 'connected-n128-w3-independent:b0/' in row['case'] and row['op'] in (1, 5):
                selected.append(row)
    assert len(selected) == 2
    checks = 0
    for row in selected:
        a, b, x, prior = supplied[row['case'], row['op']]
        exact_a = [{j: Q(v) for j, v in entries.items()} for entries in a]
        limits = Q(float(prior['forward_limit'])), Q(float(prior['backward_limit']))
        direction, result = prior['direction'], row['result']
        proof(exact_a, values(b), values(x), direction, limits, result, {})
        for field in ('bounds', 'defect', 'factors', 'order', 'weights', 'image', 'action',
                      'contraction', 'relative', 'backward'):
            changed = copy.deepcopy(result)
            if field in ('bounds', 'weights', 'image', 'action'):
                changed[field] = [0.]*len(a)
            elif field == 'defect':
                changed[field] = [{} for _ in a]
            elif field == 'factors':
                changed[field][0]['0'] *= 2
            elif field == 'order':
                changed[field][0], changed[field][1] = changed[field][1], changed[field][0]
            else:
                changed[field] = 0.
            try:
                proof(exact_a, values(b), values(x), direction, limits, changed, {})
            except AssertionError:
                checks += 1
            else:
                raise AssertionError(('undetected proof corruption', direction, field))
        for field in ('limit', 'factor_limit', 'defect_limit', 'slot_limit'):
            changed = copy.deepcopy(result)
            changed['work'][field] += 1
            try:
                work_bounds(len(a), sum(map(len, a)), changed)
            except AssertionError:
                checks += 1
            else:
                raise AssertionError(('undetected work corruption', field))
        for budget in (0, 100, 10_000):
            refused = certify(a, b, x, direction, term_limit=budget)
            assert refused['status'] == 'Unsupported' and refused['reason'] == 'complete-operation term limit'
            assert refused['work']['terms'] <= budget
            checks += 1
        for limits in ((1e-30, 1e-12), (1e-10, 0.)):
            assert certify(a, b, x, direction, limits)['status'] == 'Rejected'
            checks += 1
        assert certify(a, b, x, direction, (0., 1e-12))['status'] == 'Unsupported'
        checks += 1
    print(json.dumps(dict(validation_probes=checks, directions=2, undetected_corruption=0), sort_keys=True))


if __name__ == '__main__':
    assert len(sys.argv) in (2, 3), 'usage: evaluate_signed_lu_defect.py CAPTURE.xz [--controls]'
    if sys.argv[2:] == ['--controls']:
        check_controls(sys.argv[1])
    else:
        assert len(sys.argv) == 2
        evaluate(sys.argv[1])
