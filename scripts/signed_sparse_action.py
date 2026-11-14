"""Bounded binary64 research proof; disconnected from operational acceptance.

Sparse matrix-polynomial proposals preserve signed cancellation without basis
probes. Only the final outward original-system certificate is authority.
"""
import math

from signed_lu_defect import (Refusal, finite, up, down, add, product,
                              positive_add, positive_mul, positive_div)

POLICY = 'sparse-polynomial-signed-action-v1'
MAX_DIMENSION = 512
WIDTH = 32
STEPS = 8


class Work:
    def __init__(self, n, m, term_limit):
        self.limit = min(20_000_000, 128*(n+1)*(m+n))
        if term_limit is not None:
            self.limit = min(self.limit, max(0, term_limit))
        self.terms = 0
        self.row_limit = min(n, WIDTH)
        self.matrix_entry_limit = n*self.row_limit
        self.peak_matrix_entries = 0
        self.peak_row_entries = 0
        self.dropped_entries = 0
        self.products = 0
        # Directed input, three sparse matrices, row accumulator/sort, vectors.
        # Scalar/index slots, not Python allocator bytes or process RSS.
        self.slot_limit = 4*m+12*self.matrix_entry_limit+64*n+64

    def charge(self, count=1):
        if count > self.limit-self.terms:
            raise Refusal('complete-operation term limit')
        self.terms += count

    def prune(self, row):
        self.charge(len(row)*(len(row).bit_length()+3)+1)
        self.peak_row_entries = max(self.peak_row_entries, len(row))
        # Ties use original coordinate index; there is no ordering search.
        entries = sorted(row.items(), key=lambda item: (-abs(item[1]), item[0]))
        kept = dict((j, v) for j, v in entries[:self.row_limit] if v)
        self.dropped_entries += max(0, len(entries)-self.row_limit)
        return kept


def multiply(a, b, work):
    work.products += 1
    out = []
    for row in a:
        work.charge(len(row)+1)
        accum = {}
        for k, v in row.items():
            for j, u in b[k].items():
                work.charge(8)
                accum[j] = finite(accum.get(j, 0.)+finite(v*u))
        out.append(work.prune(accum))
    work.charge(len(a))
    work.peak_matrix_entries = max(work.peak_matrix_entries, sum(map(len, out)))
    return out


def proposal(a, work):
    n = len(a)
    work.charge(4*n)
    columns = [0.]*n
    row_norm = 0.
    for row in a:
        size = 0.
        for j, v in row.items():
            work.charge(8)
            size = finite(size+abs(v))
            columns[j] = finite(columns[j]+abs(v))
        row_norm = max(row_norm, size)
    column_norm = max(columns)
    if not row_norm or not column_norm:
        raise Refusal('zero matrix')
    r = [{} for _ in a]
    for i, row in enumerate(a):
        for j, v in row.items():
            work.charge(8)
            r[j][i] = finite(finite(v/row_norm)/column_norm)
    r = [work.prune(row) for row in r]
    work.peak_matrix_entries = max(work.peak_matrix_entries, sum(map(len, r)))
    for _ in range(STEPS):
        ar = multiply(a, r, work)
        for i, row in enumerate(ar):
            work.charge(3*len(row)+4)
            for j in row:
                row[j] = -row[j]
            row[i] = finite(row.get(i, 0.)+2.)
        # The intermediate has at most WIDTH+1 entries per row.
        r = multiply(r, ar, work)
    return r


def magnitude(interval):
    return max(abs(interval[0]), abs(interval[1]))


def scale(v, interval):
    if not v:
        return (0., 0.)
    lo, hi = interval if v > 0. else interval[::-1]
    return product(v, lo)[0], product(v, hi)[1]


def certify(a, b, x, direction, limits=(1e-10, 1e-12), *, term_limit=None):
    """One fresh proof, no numerical solve, refinement, fallback or probe.

    At most 16 sparse products construct an untrusted approximate inverse.
    Failed/partial proposals spend the same complete-operation counter.
    """
    n = len(a)
    m = sum(map(len, a)) if 0 < n <= MAX_DIMENSION else 0
    work = Work(n, m, term_limit)
    result = dict(policy=POLICY, status='Unsupported', nominal_only=True,
                  confidence='Unavailable', numerical_solves_added=0)
    try:
        work.charge(n+m+2*len(b)+(0 if x is None else 2*len(x))+16)
        if not 0 < n <= MAX_DIMENSION or len(b) != n or x is None or len(x) != n:
            raise Refusal('dimension or candidate unavailable')
        if direction not in ('Normal', 'Transpose'):
            raise Refusal('invalid direction')
        if len(limits) != 2 or not (math.isfinite(limits[0]) and 0 < limits[0] <= 1e-10
                                   and math.isfinite(limits[1]) and 0 <= limits[1] <= 1e-12):
            raise Refusal('invalid caller limits')
        if any(not math.isfinite(v) for vector in (b, x) for v in vector):
            raise Refusal('nonfinite vector')
        if any(type(j) is not int or not 0 <= j < n or not math.isfinite(v)
               for row in a for j, v in row.items()):
            raise Refusal('invalid sparse coefficient')
        work.charge(n+m)
        directed = [row.copy() for row in a] if direction == 'Normal' else [{} for _ in a]
        if direction == 'Transpose':
            for i, row in enumerate(a):
                for j, v in row.items():
                    directed[j][i] = v
        inverse = proposal(directed, work)
        work.charge(6*n)
        residual = [(v, v) for v in b]
        row_norms = [0.]*n
        for i, row in enumerate(directed):
            for j, v in row.items():
                work.charge(12)
                lo, hi = product(v, x[j])
                residual[i] = add(residual[i], (-hi, -lo))
                row_norms[i] = max(0., down(row_norms[i]+abs(v)))
        action, defect_rows = [], []
        for i, row in enumerate(inverse):
            total = (0., 0.)
            defect = {i: (1., 1.)}
            for k, v in row.items():
                work.charge(12)
                total = add(total, scale(v, residual[k]))
                for j, u in directed[k].items():
                    work.charge(16)
                    lo, hi = product(v, u)
                    defect[j] = add(defect.get(j, (0., 0.)), (-hi, -lo))
            work.charge(len(defect)*4+2)
            work.peak_row_entries = max(work.peak_row_entries, len(defect))
            bound = 0.
            for interval in defect.values():
                bound = positive_add(bound, magnitude(interval))
            defect_rows.append(bound)
            action.append(magnitude(total))
        work.charge(20*n+32)
        q = max(defect_rows)
        result.update(inverse=inverse, contraction=q, defect_rows=defect_rows, action=action)
        if q >= 1.:
            raise Refusal('signed defect contraction not below one')
        beta = positive_div(max(action), down(1.-q))
        bounds = [positive_add(t, positive_mul(d, beta)) for t, d in zip(action, defect_rows)]
        absolute = max(bounds)
        xnorm, bnorm = max(map(abs, x)), max(map(abs, b))
        relative = positive_div(absolute, max(1., down(xnorm-absolute)))
        denominator = max(0., down(max(0., down(max(row_norms)*xnorm))+bnorm))
        rho = max(map(magnitude, residual))
        backward = positive_div(rho, denominator) if rho else 0.
        result.update(bounds=bounds, relative=relative, backward=backward,
                      status='Supported' if relative <= limits[0] and backward <= limits[1] else 'Rejected')
    except Refusal as error:
        result['reason'] = str(error)
    result['work'] = dict(vars(work))
    return result
