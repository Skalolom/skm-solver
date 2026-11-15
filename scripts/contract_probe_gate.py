"""Bounded offline binary64 point gate for ticket 59's rejected v1 proposal.

No rational arithmetic, basis certification, numerical search or production API.
All intervals refer to the supplied original model, never scaled coordinates.
"""
import math
import sys

VERSION = 'candidate-original-model-gate-v1'


class Limit(Exception):
    pass


class Inconclusive(Exception):
    pass


class Ledger:
    def __init__(self, size, cap=None):
        self.limit = 64*size if cap is None else min(64*size, max(0, cap))
        self.terms = 0
        self.slots = 16*size  # conservative reservation, not measured Python bytes

    def charge(self, count):
        if self.terms+count > self.limit:
            raise Limit('shared gate terms')
        self.terms += count


def endpoint_add(a, b):
    """TwoSum exact error with gradual underflow; overflow refuses.

    See Knuth's error-free addition: s+e is the exact real sum. No fast math.
    """
    s = a+b
    if not math.isfinite(s):
        raise Inconclusive('addition range')
    v = s-a
    e = (a-(s-v))+(b-v)
    if not math.isfinite(e):
        raise Inconclusive('addition intermediate range')
    return (math.nextafter(s, -math.inf) if e < 0 else s,
            math.nextafter(s, math.inf) if e > 0 else s)


def product(a, b):
    p = a*b
    if not math.isfinite(p):
        raise Inconclusive('product range')
    if a == 0 or b == 0 or abs(a) == 1 or abs(b) == 1:
        return p, p
    # Above this threshold any nonzero exact product error is representable:
    # two 53-bit significands have at most 106 bits, so FMA cannot hide error.
    if abs(p) >= 2.**-968:
        e = math.fma(a, b, -p)
        return (math.nextafter(p, -math.inf) if e < 0 else p,
                math.nextafter(p, math.inf) if e > 0 else p)
    # Includes underflow-to-zero. Never use an underflowed FMA error as exactness.
    return math.nextafter(p, -math.inf), math.nextafter(p, math.inf)


def accumulate(total, a, b, ledger):
    # Reserve before all branch arithmetic, comparisons and payload accesses.
    # 96 covers product/FMA/nextafter and two endpoint TwoSum evaluations.
    ledger.charge(12)
    if a == 0 or b == 0 or abs(a) == 1 or abs(b) == 1:
        ledger.charge(12)
        p = a*b
        if total == (0., 0.):
            return p, p
        if p == 0:
            return total
        if total[0] == total[1] == -p:
            return 0., 0.
    ledger.charge(84)
    lo, hi = product(a, b)
    result = endpoint_add(total[0], lo)[0], endpoint_add(total[1], hi)[1]
    if not all(map(math.isfinite, result)):
        raise Inconclusive('enclosure range')
    return result


def gate(model, packet, *, term_limit=None):
    """One immutable point packet; exhaustion never replenishes its ledger."""
    n, rows, z = model['n'], model['r'], model['z']
    if (type(n) is not int or type(rows) is not int or type(z) is not int
            or not 0 < n <= 2048 or not 0 <= rows <= 8192 or not 0 <= z <= 262144):
        return dict(status='ResourceLimit', reason='header limit', terms=0, limit=0,
                    slots_reserved=0, canonical_entries=0)
    ledger = Ledger(n+rows+z+1, term_limit)
    result = dict(status='Inconclusive', reason='unproved condition')
    try:
        ledger.charge(24+4*n+4*rows+4*z)
        assert len(model['c']) == n and len(model['rows']) == rows
        assert sum(len(row['a']) for row in model['rows']) == z
        assert packet['revision'] == model['revision'], 'stale revision'
        assert packet['confidence'] in ('Unknown', 'Fixed', 'Box'), 'invalid declaration'
        assert packet['claim'] in ('Optimal', 'Infeasible', 'Unbounded')
        assert len(packet['x']) == len(packet['d']) == n and len(packet['y']) == rows
        assert all(math.isfinite(v) for v in [*model['c'], model['offset'],
                   *packet['x'], *packet['d'], *packet['y']])
        for row in model['rows']:
            assert row['sense'] in ('eq', 'le') and math.isfinite(row['b'])
            previous = -1
            for j, a in row['a']:
                assert type(j) is int and previous < j < n and math.isfinite(a)
                previous = j
        # Shape and declaration validation precede the unsupported-Box outcome.
        if packet['confidence'] == 'Box':
            result.update(status='UnsupportedConfidence', reason='no source-box theorem')
        else:
            claim = packet['claim']
            station = [(0., 0.) if claim == 'Infeasible' else (v, v) for v in model['c']]
            feasible = recession = signs = True
            value = (model['offset'], model['offset'])
            lower = (model['offset'], model['offset'])
            margin = (0., 0.)
            trace = []
            for i, row in enumerate(model['rows']):
                ledger.charge(12)
                y = packet['y'][i]
                signs &= row['sense'] == 'eq' or y >= 0
                primal, ray = (-row['b'], -row['b']), (0., 0.)
                for j, a in row['a']:
                    if claim != 'Infeasible':
                        primal = accumulate(primal, a, packet['x'][j], ledger)
                    if claim == 'Unbounded':
                        ray = accumulate(ray, a, packet['d'][j], ledger)
                    else:
                        station[j] = accumulate(station[j], a, y, ledger)
                ledger.charge(12)
                feasible &= primal == (0., 0.) if row['sense'] == 'eq' else primal[1] <= 0
                recession &= ray == (0., 0.) if row['sense'] == 'eq' else ray[1] <= 0
                if claim == 'Infeasible':
                    margin = accumulate(margin, row['b'], y, ledger)
                elif claim == 'Optimal':
                    lower = accumulate(lower, -row['b'], y, ledger)
                trace.append(dict(primal=list(primal), ray=list(ray)))
            for j, c in enumerate(model['c']):
                if claim == 'Optimal':
                    value = accumulate(value, c, packet['x'][j], ledger)
                elif claim == 'Unbounded':
                    margin = accumulate(margin, c, packet['d'][j], ledger)
            ledger.charge(12*n+12*rows+24)
            stationary = all(v == (0., 0.) for v in station)
            valid = ((feasible and signs and stationary and value[1] <= lower[0]) if claim == 'Optimal'
                     else (signs and stationary and margin[1] < 0) if claim == 'Infeasible'
                     else (feasible and recession and margin[1] < 0))
            result.update(status=claim if valid else 'Inconclusive',
                          reason='proved' if valid else 'unproved condition',
                          primal=feasible, stationarity=stationary, signs=signs,
                          rows=trace, station=[list(v) for v in station],
                          objective=list(value), lower=list(lower), margin=list(margin))
    except Limit as error:
        result.update(status='ResourceLimit', reason=str(error))
    except Inconclusive as error:
        result.update(status='Inconclusive', reason=str(error))
    except (AssertionError, KeyError, TypeError, ValueError) as error:
        result.update(status='Invalid', reason=str(error))
    result.update(terms=ledger.terms, limit=ledger.limit, slots_reserved=ledger.slots,
                  canonical_entries=z)
    return result


def make_model(c, rows, *, offset=0.):
    return dict(n=len(c), r=len(rows), z=sum(len(row['a']) for row in rows),
                c=c, rows=rows, offset=offset, revision='immutable-v1')


def row(a, b, sense='eq'):
    return dict(a=[[j, v] for j, v in enumerate(a) if v], b=b, sense=sense)


def packet(n, r, *, x=None, y=None, d=None, claim='Optimal'):
    return dict(x=x if x is not None else [0.]*n, y=y if y is not None else [0.]*r,
                d=d if d is not None else [0.]*n, claim=claim,
                confidence='Unknown', revision='immutable-v1')


def controls():
    """The twelve frozen controls from ticket 59; no numerical search."""
    t, eps = math.ulp(0.), 2.**-40
    p = make_model([1.], [row([-1.], -1., 'le')])
    return {
        'P': (p, packet(1, 1, x=[1.], y=[1.])),
        'I': (make_model([0.], [row([-1.], -1., 'le'), row([1.], 0., 'le')]),
              packet(1, 2, y=[1., 1.], claim='Infeasible')),
        'U': (make_model([-1.], [row([-1.], 0., 'le')]),
              packet(1, 1, d=[1.], claim='Unbounded')),
        'N': (make_model([1.], [row([3.], 1.)]), packet(1, 1, x=[1/3], y=[-1/3])),
        'F': (make_model([0.], [row([0.], -eps, 'le')]),
              packet(1, 1, y=[1.], claim='Infeasible')),
        'D': (make_model([eps], []), packet(1, 0, d=[-1.], claim='Unbounded')),
        'degenerate': (make_model([1.], [row([-1.], -1., 'le')]*2),
                       packet(1, 2, x=[1.], y=[1., 0.])),
        'fixed': (make_model([1., 0.], [row([-1., 0.], -1., 'le'), row([0., 1.], 2.)]),
                  packet(2, 2, x=[1., 2.], y=[1., 0.])),
        'zero-equality': (make_model([0.], [row([0.], eps)]),
                          packet(1, 1, y=[-1.], claim='Infeasible')),
        'near-singular': (make_model([1., 1.], [row([1., 1.], 2.), row([1., 1.+eps], 2.+eps)]),
                          packet(2, 2, x=[1., 1.], y=[-1., 0.])),
        'graded-permuted': (make_model([0., 2.**40], [row([2.**-40, 0.], 2.**-39),
                            row([0., -2.**40], -2.**40, 'le')]),
                            packet(2, 2, x=[2., 1.], y=[0., 1.])),
        'subnormal-N': (make_model([1.], [row([3*t], t)]),
                        packet(1, 1, x=[1/3], y=[-sys.float_info.max])),
    }
