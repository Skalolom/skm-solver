"""Offline rational verification, separate from the binary64 certifier.

Signed matrix products and original-system elimination are independent proof
and accuracy authorities. This module is never imported by the certifier.
"""
import sys
from fractions import Fraction as Q

from evaluate_basis_reliability import norm
from evaluate_connected_signed import directed, residual, apply_factors
from evaluate_dependency_controlled import reference_factors, ResourceLimit
from evaluate_signed_lu_defect import values, rows, dominates
from run_signed_lu_defect import digest
from signed_sparse_action import POLICY, WIDTH, STEPS, MAX_DIMENSION

if not __debug__:
    raise RuntimeError('run evidence verification without -O')


def check_answer(a, b, x, direction, limits, result, cache, *, term_limit=None):
    n, m = len(a), sum(map(len, a)) if 0 < len(a) <= MAX_DIMENSION else 0
    work = result['work']
    ceiling = min(20_000_000, 128*(n+1)*(m+n))
    if term_limit is not None:
        ceiling = min(ceiling, max(0, term_limit))
    assert work['limit'] == ceiling and 0 <= work['terms'] <= ceiling
    assert work['row_limit'] == min(n, WIDTH)
    assert work['matrix_entry_limit'] == n*min(n, WIDTH)
    assert work['slot_limit'] == 4*m+12*n*min(n, WIDTH)+64*n+64
    assert 0 <= work['products'] <= 2*STEPS
    assert 0 <= work['peak_matrix_entries'] <= work['matrix_entry_limit']
    assert 0 <= work['peak_row_entries'] <= n and work['dropped_entries'] >= 0
    assert result['policy'] == POLICY and result['nominal_only']
    assert result['confidence'] == 'Unavailable' and result['numerical_solves_added'] == 0
    a = [{j: Q(v) for j, v in row.items()} for row in a]
    actual = directed(a, direction)
    b, x = values(b), None if x is None else values(x)
    limits = tuple(map(Q, limits))
    if 'inverse' in result:
        r = rows(result['inverse'], n)
        assert all(len(row) <= WIDTH for row in r)
        assert work['products'] == 2*STEPS
        d, t = values(result['defect_rows']), values(result['action'])
        assert len(d) == len(t) == n
        matrix_key = digest([[[str(j), str(v)] for j, v in sorted(row.items())] for row in actual]), digest(result['inverse']), tuple(d), Q(result['contraction'])
        if matrix_key not in cache:
            for i, row in enumerate(r):
                defect = {i: Q(1)}
                for k, v in row.items():
                    for j, u in actual[k].items():
                        defect[j] = defect.get(j, Q(0))-v*u
                assert d[i] >= sum(map(abs, defect.values())), 'false signed defect'
            assert Q(result['contraction']) >= max(d) >= 0, 'false contraction'
            cache[matrix_key] = True
        rho = [v-sum((u*x[j] for j, u in row.items()), Q(0)) for v, row in zip(b, actual)]
        action = [abs(sum((v*rho[j] for j, v in row.items()), Q(0))) for row in r]
        dominates(t, action)
        q = Q(result['contraction'])
        if q >= 1:
            assert result['status'] == 'Unsupported' and result['reason'] == 'signed defect contraction not below one'
        else:
            bounds = values(result['bounds'])
            dominates(bounds, [v+g*max(t)/(1-q) for v, g in zip(t, d)])
            relative, backward = Q(result['relative']), Q(result['backward'])
            assert relative >= norm(bounds)/max(Q(1), norm(x)-norm(bounds))
            denominator = max(sum(map(abs, row.values())) for row in actual)*norm(x)+norm(b)
            assert backward >= (norm(rho)/denominator if denominator else norm(rho)) >= 0
            assert result['status'] == ('Supported' if relative <= limits[0] and backward <= limits[1] else 'Rejected')
    else:
        assert result['status'] == 'Unsupported' and result.get('reason')
    # Separate original-system factorization: never treat proposed inverse,
    # residual size, or a generating vector as the reference solution.
    key = tuple(tuple(sorted(row.items())) for row in actual)
    factor_key = 'original_factors', key
    if factor_key not in cache:
        try:
            cache[factor_key] = reference_factors(actual)
        except ResourceLimit:
            cache[factor_key] = 'IndeterminateReference'
    factors = cache[factor_key]
    point_key = 'original_point', key, tuple(b)
    if point_key not in cache:
        if factors == 'IndeterminateReference':
            cache[point_key] = 'IndeterminateReference', None
        elif factors is None:
            cache[point_key] = 'Singular', None
        else:
            point = apply_factors(*factors, b)
            assert residual(actual, b, point) == 0
            cache[point_key] = ('OutsideF64' if norm(point) > Q(sys.float_info.max) else 'Point'), point
    kind, point = cache[point_key]
    checked = dict(reference=kind, accuracy='UnavailableAnswer' if x is None else 'Indeterminate', bound_checked=False)
    if x is not None and point is not None:
        error = [abs(v-u) for v, u in zip(x, point)]
        forward = norm(error)/max(Q(1), norm(point))
        denominator = max(sum(map(abs, row.values())) for row in actual)*norm(x)+norm(b)
        rho = residual(actual, b, x)
        backward = rho/denominator if denominator else rho
        checked.update(accuracy='Accurate' if forward <= limits[0] and backward <= limits[1] else 'Inaccurate',
                       forward=float(forward), backward=float(backward))
        if 'bounds' in result:
            dominates(values(result['bounds']), error)
            checked['bound_checked'] = True
    if result['status'] == 'Supported':
        assert checked['accuracy'] == 'Accurate', 'inaccurate support'
    return checked
