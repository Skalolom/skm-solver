"""Offline supplied-system reference audit, separate from LP candidate checks."""
from fractions import Fraction as Q

class Limit(Exception):
    pass


class Reference:
    def __init__(self):
        self.updates, self.bits = 0, 0

    def value(self, v):
        self.updates += 1
        v = Q(v)
        self.bits = max(self.bits, v.numerator.bit_length(), v.denominator.bit_length())
        if self.bits > 16384 or self.updates > 8_000_000:
            raise Limit('offline reference allowance')
        return v

    def dot(self, row, vector):
        total = Q(0)
        for j, coefficient in row.items():
            total = self.value(total+self.value(coefficient*vector[j]))
        return total


def full_rank(a, work):
    """Nonsingularity modulo an odd prime proves rational nonsingularity."""
    prime = 2147483647
    rows = [{j: (v.numerator % prime)*pow(v.denominator, -1, prime) % prime
             for j, v in row.items()} for row in a]
    n = len(rows)
    for j in range(n):
        pivot = next((i for i in range(j, n) if rows[i].get(j, 0)), None)
        if pivot is None:
            return False
        rows[j], rows[pivot] = rows[pivot], rows[j]
        inverse = pow(rows[j][j], -1, prime)
        for i in range(j+1, n):
            entry = rows[i].pop(j, 0)
            if not entry:
                continue
            ratio = entry*inverse % prime
            for k, v in rows[j].items():
                if k <= j:
                    continue
                work.value(0)
                value = (rows[i].get(k, 0)-ratio*v) % prime
                if value:
                    rows[i][k] = value
                else:
                    rows[i].pop(k, None)
    return True


def eliminate(a, b, work):
    rows, rhs = [row.copy() for row in a], b[:]
    n = len(rows)
    for j in range(n):
        pivot = next((i for i in range(j, n) if rows[i].get(j)), None)
        if pivot is None:
            raise Limit('singular or unavailable point reference')
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rhs[j], rhs[pivot] = rhs[pivot], rhs[j]
        for i in range(j+1, n):
            if not rows[i].get(j):
                continue
            ratio = work.value(rows[i].pop(j)/rows[j][j])
            for k, v in rows[j].items():
                if k > j:
                    value = work.value(rows[i].get(k, Q(0))-ratio*v)
                    if value:
                        rows[i][k] = value
                    else:
                        rows[i].pop(k, None)
            rhs[i] = work.value(rhs[i]-ratio*rhs[j])
    x = [Q(0)]*n
    for j in range(n-1, -1, -1):
        total = rhs[j]
        for k, value in rows[j].items():
            if k > j:
                total = work.value(total-value*x[k])
        x[j] = work.value(total/rows[j][j])
    return x


def audit(record):
    work = Reference()
    try:
        supplied = record['basis_input']
        a = [{int(j): work.value(v) for j, v in row.items()} for row in supplied['matrix']]
        if supplied['direction'] == 'Transpose':
            transpose = [{} for _ in a]
            for i, row in enumerate(a):
                for j, value in row.items():
                    transpose[j][i] = value
            a = transpose
        if len(a) > 512:
            raise Limit('offline reference dimension')
        b, candidate = [work.value(v) for v in supplied['rhs']], supplied['candidate']
        saved = record.get('saved_reference')
        if saved:
            point = [work.value(v) for v in saved['point']]
            assert full_rank(a, work), 'saved reference rank not independently established'
            method = 'saved exact point + fresh modular rank + original substitution'
        else:
            point = eliminate(a, b, work)
            method = 'fresh bounded offline rational elimination + substitution'
        assert len(point) == len(a) and [work.dot(row, point) for row in a] == b
        if candidate is None:
            return dict(accuracy='NoCandidate', method=method, updates=work.updates, peak_bits=work.bits)
        x = [work.value(v) for v in candidate]
        norm = lambda values: max(map(abs, values), default=Q(0))
        forward = work.value(norm([work.value(u-v) for u, v in zip(x, point)])/max(Q(1), norm(point)))
        residual = norm([work.value(v-work.dot(row, x)) for row, v in zip(a, b)])
        matrix_norm = max(sum(map(abs, row.values()), Q(0)) for row in a)
        denominator = work.value(matrix_norm*norm(x)+norm(b))
        backward = work.value(residual/denominator) if denominator else residual
        limits = supplied['limits']
        accuracy = 'Accurate' if forward <= Q(limits[0]) and backward <= Q(limits[1]) else 'Inaccurate'
        if saved:
            assert str(forward) == saved['forward'] and str(backward) == saved['backward']
            assert accuracy == saved['accuracy']
        return dict(accuracy=accuracy, forward=str(forward), backward=str(backward),
                    method=method, updates=work.updates, peak_bits=work.bits,
                    forward_limit=limits[0], backward_limit=limits[1],
                    candidate_origin=record['candidate_origin'])
    except Limit as error:
        return dict(accuracy='Unavailable', reason=str(error), updates=work.updates, peak_bits=work.bits)
