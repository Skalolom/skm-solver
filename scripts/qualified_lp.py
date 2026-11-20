#!/usr/bin/env python3
"""Research-only qualified-original-lp-v1 original-model/result boundary.

No optimization, basis acceptance or exact arithmetic. Binary64 interval
ingredients are reused from the retained point-gate experiment; its acceptance
logic is not reused. An independent offline verifier lives in a separate file.
"""
import argparse
import hashlib
import json
import math
import time
from typing import Any

from contract_probe_gate import Inconclusive, endpoint_add, product
from qualified_budget import invocation

VERSION = 'qualified-original-lp-v1'
MAX_STEPS = 2_000_000
MAX_PAYLOAD = 256*1024**2


class Exhausted(Exception):
    pass


def supported_basis_request(forward_limit, backward_limit):
    """This research path cannot satisfy the retained supported-basis API."""
    invocation('basis-request-boundary-control')
    if (type(forward_limit) not in (int, float) or type(backward_limit) not in (int, float)
            or not 0 < forward_limit <= 1e-10 or not 0 <= backward_limit <= 1e-12):
        return dict(status='Invalid', forward_guarantee='Unavailable')
    return dict(status='UnsupportedRequest', forward_guarantee='Unavailable',
                reason='use retained supported basis interface; candidate path grants no such answer')


class Work:
    def __init__(self, limit):
        self.limit, self.steps = limit, 0

    def charge(self, amount=1):
        if self.steps+amount > self.limit:
            raise Exhausted('shared logical-step allowance')
        self.steps += amount

    def add(self, a, b):
        self.charge(32)
        return endpoint_add(a[0], b[0])[0], endpoint_add(a[1], b[1])[1]

    def mul(self, a, b):
        self.charge(32)
        return product(a, b)

    def dot(self, a, x, start=0.):
        total = (start, start)
        for j, value in a:
            total = self.add(total, self.mul(value, x[j]))
        return total


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


def finite(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError('finite binary64 scalar required')
    number = float(value)
    if number != value:
        raise ValueError('inexact integer conversion')
    return number


def canonical(model, work):
    """Original-side expansion; labels bind every supplied multiplier."""
    c, rows, bounds = model['c'], model['rows'], model['bounds']
    n = len(c)
    if not 0 < n <= 2048 or len(rows) > 8192 or len(bounds) != n:
        raise ValueError('model dimensions')
    cost = [finite(v) for v in c]
    offset = finite(model['offset'])
    if model['sense'] not in ('min', 'max'):
        raise ValueError('objective sense')
    sign = 1. if model['sense'] == 'min' else -1.
    cost, offset = [sign*v for v in cost], sign*offset
    inequalities, equalities = [], []
    nonzeros = 0

    def sides(label, a, lower, upper):
        work.charge(8+len(a))
        lower = None if lower == -math.inf else lower
        upper = None if upper == math.inf else upper
        for value in (lower, upper):
            if value is not None:
                finite(value)
        if lower is not None and lower == upper:
            equalities.append((label+':equal', a, float(lower)))
        else:
            if lower is not None:
                inequalities.append((label+':lower', [(j, -v) for j, v in a], -float(lower)))
            if upper is not None:
                inequalities.append((label+':upper', a, float(upper)))

    for i, row in enumerate(rows):
        a, previous = [], -1
        for j, value in row['a']:
            work.charge(4)
            if type(j) is not int or not previous < j < n:
                raise ValueError('sparse index/order')
            a.append((j, finite(value)))
            previous = j
        nonzeros += len(a)
        if nonzeros > 262144:
            raise Exhausted('supplied nonzero allowance')
        sides(f'row:{i}', a, row['lower'], row['upper'])
    for j, bound in enumerate(bounds):
        if len(bound) != 2:
            raise ValueError('variable bound dimensions')
        sides(f'variable:{j}', [(j, 1.)], *bound)
    slots = 32*(n+len(rows)+nonzeros+len(inequalities)+len(equalities)+1)
    if slots*8 > MAX_PAYLOAD:
        raise Exhausted('logical payload reservation')
    return cost, offset, inequalities, equalities, slots*8


def confidence(model, declaration):
    """No whole-LP source theorem is inferred from nominal checks."""
    if declaration is None or declaration == {'kind': 'Unknown'}:
        return 'Unavailable'
    if declaration == {'kind': 'Fixed'}:
        return 'FixedConditional'
    try:
        if declaration['kind'] != 'Box':
            return 'Invalid'
        n, m = len(model['c']), len(model['rows'])
        for key, size in [('row_lower_radii', m), ('row_upper_radii', m),
                          ('variable_lower_radii', n), ('variable_upper_radii', n)]:
            values = declaration[key]
            if len(values) != size or any(finite(v) < 0 for v in values):
                return 'Invalid'
        previous = (-1, -1)
        for i, j, radius in declaration['coefficient_radii']:
            if (type(i) is not int or type(j) is not int or not 0 <= i < m
                    or not 0 <= j < n or (i, j) <= previous or finite(radius) < 0):
                return 'Invalid'
            previous = (i, j)
        return 'Unsupported'
    except (KeyError, TypeError, ValueError):
        return 'Invalid'


def check(model, packet, *, tolerances=None, steps=MAX_STEPS, seconds=30.):
    """Return qualified predicates or sufficient exact-status checks, never solve."""
    invocation('candidate-check')
    start = time.monotonic()
    result: dict[str, Any] = dict(version=VERSION, status='Invalid', termination='Invalid',
                  lower=None, upper=None, gap=None, objective=None,
                  primal=None, dual=None, complementarity=None,
                  source_confidence='Unavailable', forward_guarantee='Unavailable')
    work = Work(steps)
    try:
        if type(steps) is not int or not 0 <= steps <= MAX_STEPS:
            raise ValueError('step limit')
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError('time limit')
        if seconds == 0:
            result.update(status='NoConclusion', termination='TimeLimit')
            return result
        tolerances = [1e-7]*3 if tolerances is None else tolerances
        if len(tolerances) != 3 or any(not 0 <= finite(v) <= 1e-7 for v in tolerances):
            raise ValueError('LP tolerances')
        work.charge(32)
        c, offset, inequalities, equalities, payload = canonical(model, work)
        result['logical_payload_bytes'] = payload
        n = len(c)
        if packet['revision'] != model['revision'] or packet['mapping'] != 'Original':
            raise ValueError('stale revision or unsupported mapping')
        claim = packet['claim']
        if claim not in ('Qualified', 'Infeasible', 'Unbounded'):
            raise ValueError('unsupported claim')
        if len(packet['x']) != n or len(packet['ray']) != n:
            raise ValueError('candidate dimensions')
        x, ray = [[finite(v) for v in packet[key]] for key in ('x', 'ray')]
        sides = inequalities+equalities
        multipliers = packet['multipliers']
        if set(multipliers) != {label for label, _, _ in sides}:
            raise ValueError('multiplier dimensions')
        y = {label: finite(v) for label, v in multipliers.items()}
        if any(y[label] < 0 for label, _, _ in inequalities):
            raise ValueError('negative inequality multiplier')
        work.charge(4*(n+len(y)+len(model['rows'])))
        result['source_confidence'] = confidence(model, packet.get('declaration'))
        binding = dict(model=model, packet=packet, tolerances=tolerances, steps=steps, seconds=seconds)
        result['input_sha256'] = digest(binding)
        station = [(0., 0.) if claim == 'Infeasible' else (v, v) for v in c]
        primal_max = 0.
        comp = (0., 0.)
        exact_feasible = exact_ray = True
        lower = (offset, offset)
        margin = (0., 0.)
        trace = []
        for index, (label, a, b) in enumerate(sides):
            if time.monotonic()-start >= seconds:
                result.update(status='NoConclusion', termination='TimeLimit')
                return result
            equality = index >= len(inequalities)
            residual = work.dot(a, x, -b)
            ray_value = work.dot(a, ray) if claim == 'Unbounded' else (0., 0.)
            exact_feasible &= residual == (0., 0.) if equality else residual[1] <= 0
            exact_ray &= ray_value == (0., 0.) if equality else ray_value[1] <= 0
            primal_max = max(primal_max, max(map(abs, residual)) if equality else residual[1])
            multiplier = y[label]
            if not equality:
                term = max(max(map(abs, work.mul(multiplier, endpoint))) for endpoint in residual)
                comp = work.add(comp, (term, term))
            for j, value in a:
                station[j] = work.add(station[j], work.mul(value, multiplier))
            lower = work.add(lower, work.mul(-b, multiplier))
            margin = work.add(margin, work.mul(b, multiplier))
            trace.append(dict(side=label, residual=list(residual), ray=list(ray_value)))
        objective = work.dot(list(enumerate(c)), x, offset)
        slope = work.dot(list(enumerate(c)), ray) if claim == 'Unbounded' else (0., 0.)
        dual = max((max(map(abs, v)) for v in station), default=0.)
        stationary = all(v == (0., 0.) for v in station)
        qualified = primal_max <= tolerances[0] and dual <= tolerances[1] and comp[1] <= tolerances[2]
        accepted = (qualified if claim == 'Qualified' else stationary and margin[1] < 0
                    if claim == 'Infeasible' else exact_feasible and exact_ray and slope[1] < 0)
        status = {'Qualified': 'OptimalWithinTolerances', 'Infeasible': 'InfeasibleValidated',
                  'Unbounded': 'UnboundedValidated'}[claim] if accepted else 'NumericalFailure'
        result.update(status=status, termination='Completed' if accepted else 'NumericalFailure',
                      primal=primal_max, dual=dual, complementarity=comp[1],
                      tolerances=tolerances, rows=trace, station=[list(v) for v in station],
                      exact_feasible=exact_feasible, exact_stationary=stationary,
                      margin=list(margin), slope=list(slope))
        if not accepted and result['source_confidence'] != 'Invalid':
            result['source_confidence'] = 'Unavailable'
        if accepted and claim != 'Infeasible':
            normalized_upper = objective[1] if exact_feasible else None
            normalized_lower = lower[0] if stationary else None
            if model['sense'] == 'min':
                result.update(objective=list(objective), upper=normalized_upper, lower=normalized_lower)
            else:
                result.update(objective=[-objective[1], -objective[0]],
                              lower=-normalized_upper if normalized_upper is not None else None,
                              upper=-normalized_lower if normalized_lower is not None else None)
            if result['upper'] is not None and result['lower'] is not None:
                result['gap'] = work.add((result['upper'],)*2, (-result['lower'],)*2)[1]
        return result
    except Exhausted as error:
        result.update(status='ResourceLimit', termination='ResourceLimit', reason=str(error))
    except Inconclusive as error:
        result.update(status='NumericalFailure', termination='NumericalFailure', reason=str(error))
    except (KeyError, TypeError, ValueError, IndexError, OverflowError) as error:
        result.update(status='Invalid', termination='Invalid', reason=str(error))
    finally:
        result.update(steps=work.steps, step_limit=work.limit)
        if result['termination'] in ('ResourceLimit', 'Invalid', 'TimeLimit'):
            for field in ('lower', 'upper', 'gap', 'objective', 'rows', 'station'):
                result[field] = None
            if result['source_confidence'] != 'Invalid':
                result['source_confidence'] = 'Unavailable'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path')
    args = parser.parse_args()
    with open(args.path, 'rb') as source:
        raw = source.read(20*1024**2+1)
    if len(raw) > 20*1024**2:
        parser.error('20 MiB public input cap')
    record = json.loads(raw)
    print(json.dumps(check(record['model'], record['packet'], **record.get('settings', {})),
                     sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
