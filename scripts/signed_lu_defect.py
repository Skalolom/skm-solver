"""Bounded research checker: sparse-lu-defect-componentwise-v1.

Binary64 proposals only; no exact arithmetic, inverse or unit-RHS probes.
The accompanying report proves the sufficient contraction and both mappings.
This module is deliberately disconnected from operational Rust acceptance.
"""
import math

POLICY = 'sparse-lu-defect-componentwise-v1'
MAX_DIMENSION = 512


class Refusal(Exception):
    pass


def finite(value):
    if not math.isfinite(value):
        raise Refusal('nonfinite proof arithmetic')
    return value


def up(value):
    return finite(math.nextafter(finite(value), math.inf))


def down(value):
    return finite(math.nextafter(finite(value), -math.inf))


def add(a, b):
    if a == (0., 0.):
        return b
    if b == (0., 0.):
        return a
    if a[0] == a[1] == -b[0] == -b[1]:
        return (0., 0.)
    return down(a[0]+b[0]), up(a[1]+b[1])


def product(a, b):
    if not a or not b:
        return (0., 0.)
    if abs(a) == 1. or abs(b) == 1.:
        v = finite(a*b)
        return v, v
    return down(a*b), up(a*b)


def positive_add(a, b):
    return b if not a else a if not b else up(a+b)


def positive_mul(a, b):
    return up(a*b) if a and b else 0.


def positive_div(a, b):
    if b <= 0.:
        raise Refusal('nonpositive divisor')
    return up(a/b) if a else 0.


class Work:
    """Logical visits/arithmetic terms and live scalar/index slot ceilings.

    Checks precede work/insertion. Python allocator bytes are not claimed.
    Input decoding and evidence serialization belong to the recorder.
    """
    def __init__(self, n, m):
        self.limit = min(20_000_000, 64*(n+1)*(m+n))
        self.terms = 0
        self.factor_limit = min(n*n, 12*m+4*n)
        self.defect_limit = min(n*n, 16*m+8*n)
        self.factor_entries = 0
        self.defect_entries = 0
        # Input, factors, defect, triangular views, one row temporary and vectors.
        self.slot_limit = 4*m+8*self.factor_limit+4*self.defect_limit+64*n+64

    def charge(self, count=1):
        if count > self.limit-self.terms:
            raise Refusal('complete-operation term limit')
        self.terms += count

    def insert(self, row, j, value, kind):
        self.charge()
        if j not in row:
            field = kind+'_entries'
            if getattr(self, field) == getattr(self, kind+'_limit'):
                raise Refusal(kind+' fill limit')
            setattr(self, field, getattr(self, field)+1)
        row[j] = value

    def record(self):
        return dict(vars(self))


def factor(a, work):
    n = len(a)
    work.charge(n+sum(map(len, a)))
    if sum(map(len, a)) > work.factor_limit:
        raise Refusal('factor fill limit')
    lu = [row.copy() for row in a]
    work.factor_entries = sum(map(len, lu))
    order = list(range(n))
    for k in range(n):
        work.charge(n-k)
        pivot = max(range(k, n), key=lambda i: abs(lu[i].get(k, 0.)))
        if not lu[pivot].get(k):
            raise Refusal('zero point pivot')
        lu[k], lu[pivot] = lu[pivot], lu[k]
        order[k], order[pivot] = order[pivot], order[k]
        work.charge(len(lu[k])*(len(lu[k]).bit_length()+1))
        upper = sorted((j, v) for j, v in lu[k].items() if j > k and v)
        for i in range(k+1, n):
            work.charge()
            if not lu[i].get(k):
                continue
            ratio = finite(lu[i][k]/lu[k][k])
            lu[i][k] = ratio
            for j, v in upper:
                work.charge(3)
                value = finite(lu[i].get(j, 0.)-finite(ratio*v))
                work.insert(lu[i], j, value, 'factor')
    return lu, order


def views(lu, work):
    n = len(lu)
    work.charge(4*n+4*work.factor_entries)
    lower, upper, lower_t, upper_t = ([[] for _ in lu] for _ in range(4))
    for i, row in enumerate(lu):
        for j, v in row.items():
            if j < i and v:
                lower[i].append((j, abs(v)))
                lower_t[j].append((i, abs(v)))
            elif j > i and v:
                upper[i].append((j, abs(v)))
                upper_t[j].append((i, abs(v)))
    return lower, upper, lower_t, upper_t


def inverse_majorant(lu, triangles, rhs, direction, work):
    """H >= |(LU)^-1|, or Ht >= |(LU)^-T|, applied without forming H."""
    n = len(lu)
    work.charge(n)
    x = rhs[:]
    lower, upper, lower_t, upper_t = triangles
    passes = ((range(n), lower, False), (reversed(range(n)), upper, True))
    if direction == 'Transpose':
        passes = ((range(n), upper_t, True), (reversed(range(n)), lower_t, False))
    for indices, rows, divide in passes:
        for i in indices:
            work.charge(2)
            for j, v in rows[i]:
                work.charge(3)
                x[i] = positive_add(x[i], positive_mul(v, x[j]))
            if divide:
                x[i] = positive_div(x[i], abs(lu[i][i]))
    return x


def defect(a, lu, order, work):
    """Enclose E=P*A-L*U, retaining signs until each dot product is enclosed."""
    n = len(a)
    work.charge(n+work.factor_entries)
    upper = [[(j, v) for j, v in row.items() if j >= i and v]
             for i, row in enumerate(lu)]
    out = []
    for i in range(n):
        work.charge(len(a[order[i]])+len(lu[i])+1)
        row = {}
        for j, v in a[order[i]].items():
            work.insert(row, j, (v, v), 'defect')
        # The unit diagonal of L is implicit.
        for k, l in [(i, 1.)]+[(k, v) for k, v in lu[i].items() if k < i and v]:
            for j, u in upper[k]:
                work.charge(5)
                lo, hi = product(l, u)
                work.insert(row, j, add(row.get(j, (0., 0.)), (-hi, -lo)), 'defect')
        work.charge(len(row))
        out.append({j: max(abs(lo), abs(hi)) for j, (lo, hi) in row.items()})
    return out


def certify(a, b, x, direction, limits=(1e-10, 1e-12), *, term_limit=None):
    """Complete fresh proof; x is an untrusted candidate, never a reference.

    No numerical candidate generation/correction/fallback is added. This proof
    uses one bounded point factor construction; all failed work remains charged.
    """
    n = len(a)
    # Refuse out-of-domain dimensions before scanning column/row metadata.
    m = sum(map(len, a)) if 0 < n <= MAX_DIMENSION else 0
    work = Work(n, m)
    if term_limit is not None:
        work.limit = min(work.limit, term_limit)
    result = dict(policy=POLICY, status='Unsupported', nominal_only=True, confidence='Unavailable')
    try:
        work.charge(n+m+2*len(b)+(0 if x is None else 2*len(x))+8)
        if not 0 < n <= MAX_DIMENSION or len(b) != n or x is None or len(x) != n:
            raise Refusal('dimension or candidate unavailable')
        if direction not in ('Normal', 'Transpose'):
            raise Refusal('invalid direction')
        if not (math.isfinite(limits[0]) and 0 < limits[0] <= 1e-10
                and math.isfinite(limits[1]) and 0 <= limits[1] <= 1e-12):
            raise Refusal('invalid caller limits')
        if any(not math.isfinite(v) for v in b+x):
            raise Refusal('nonfinite vector')
        if any(not 0 <= j < n or not math.isfinite(v) for row in a for j, v in row.items()):
            raise Refusal('invalid sparse coefficient')
        lu, order = factor(a, work)
        triangles = views(lu, work)
        errors = defect(a, lu, order, work)
        # Enclose the residual and lower-bound the *original directed* row norm.
        work.charge(4*n)
        r = [(v, v) for v in b]
        row_norms = [0.]*n
        for i, row in enumerate(a):
            for j, v in row.items():
                work.charge(8)
                p, q = (i, j) if direction == 'Normal' else (j, i)
                lo, hi = product(v, x[q])
                r[p] = add(r[p], (-hi, -lo))
                row_norms[p] = max(0., down(row_norms[p]+abs(v)))
        work.charge(4*n)
        rho = [max(abs(lo), abs(hi)) for lo, hi in r]
        transformed_rho = [rho[i] for i in order] if direction == 'Normal' else rho
        t = inverse_majorant(lu, triangles, transformed_rho, direction, work)
        # One deterministic RHS-independent positive weight. No iterative probes.
        w = inverse_majorant(lu, triangles, [1.]*n, direction, work)
        work.charge(n)
        w = [max(1., v) for v in w]
        z = [0.]*n
        for i, row in enumerate(errors):
            for j, v in row.items():
                work.charge(3)
                p, q = (i, j) if direction == 'Normal' else (j, i)
                z[p] = positive_add(z[p], positive_mul(v, w[q]))
        h = inverse_majorant(lu, triangles, z, direction, work)
        work.charge(8*n+24)
        q = max(positive_div(v, s) for v, s in zip(h, w))
        result.update(contraction=q, order=order, factors=lu, defect=errors,
                      weights=w, image=h, action=t)
        if q >= 1.:
            raise Refusal('defect contraction not below one')
        beta = max(positive_div(v, s) for v, s in zip(t, w))
        amplification = positive_div(beta, down(1.-q))
        bounds = [positive_add(v, positive_mul(g, amplification)) for v, g in zip(t, h)]
        if direction == 'Transpose':
            mapped = [0.]*n
            for i, j in enumerate(order):
                mapped[j] = bounds[i]
            bounds = mapped
        absolute = max(bounds)
        xnorm, bnorm = max(map(abs, x)), max(map(abs, b))
        relative = positive_div(absolute, max(1., down(xnorm-absolute)))
        denominator = max(0., down(max(0., down(max(row_norms)*xnorm))+bnorm))
        backward = positive_div(max(rho), denominator) if max(rho) else 0.
        result.update(status='Supported' if relative <= limits[0] and backward <= limits[1] else 'Rejected',
                      bounds=bounds, relative=relative, backward=backward)
    except Refusal as error:
        result['reason'] = str(error)
    result['work'] = work.record()
    return result
