#!/usr/bin/env python3
"""Independent offline original-side mathematics for qualified LP claims.

Does not import the candidate checker, canonicalizer, interval primitives,
factors, generators or retained mathematical verifiers. Fraction/JSON/binary64
and admission accounting remain shared trusted infrastructure.
"""
import hashlib
import json
from fractions import Fraction

from qualified_budget import invocation


class ReferenceLimit(Exception):
    pass


class Arithmetic:
    def __init__(self):
        self.operations, self.peak_bits = 0, 0

    def q(self, value):
        self.operations += 1
        result = Fraction(value)
        bits = max(result.numerator.bit_length(), result.denominator.bit_length())
        self.peak_bits = max(self.peak_bits, bits)
        if bits > 16384 or self.operations > 2_000_000:
            raise ReferenceLimit('offline checker arithmetic allowance')
        return result

    def dot(self, entries, vector):
        total = self.q(0)
        for j, a in entries:
            total = self.q(total+self.q(self.q(a)*vector[j]))
        return total


def inspect(model, packet, arithmetic):
    """Traverse original rows and variable sides directly; no producer adapter."""
    q = arithmetic.q
    x, ray = [[q(v) for v in packet[key]] for key in ('x', 'ray')]
    n = len(model['c'])
    assert len(x) == len(ray) == len(model['bounds']) == n
    assert packet['revision'] == model['revision'] and packet['mapping'] == 'Original'
    sign = 1 if model['sense'] == 'min' else -1
    assert model['sense'] in ('min', 'max')
    station = [q(0) if packet['claim'] == 'Infeasible' else q(sign*q(v)) for v in model['c']]
    residuals, ray_values, coefficient_sides = {}, {}, {}
    inequality_keys = set()
    lower = q(sign*q(model['offset']))
    margin, complementarity = q(0), q(0)

    def visit(label, entries, rhs, equality):
        nonlocal lower, margin, complementarity
        multiplier = q(packet['multipliers'][label])
        if not equality:
            assert multiplier >= 0
            inequality_keys.add(label)
        residuals[label] = q(arithmetic.dot(entries, x)-rhs)
        ray_values[label] = arithmetic.dot(entries, ray)
        coefficient_sides[label] = (entries, rhs)
        for j, coefficient in entries:
            station[j] = q(station[j]+q(q(coefficient)*multiplier))
        lower = q(lower-q(rhs*multiplier))
        margin = q(margin+q(rhs*multiplier))
        if not equality:
            complementarity = q(complementarity+abs(q(multiplier*residuals[label])))

    def bounds(label, entries, lo, hi):
        if lo == float('-inf'):
            lo = None
        if hi == float('inf'):
            hi = None
        if lo is not None and lo == hi:
            visit(label+':equal', entries, q(lo), True)
        else:
            if lo is not None:
                visit(label+':lower', [(j, -q(v)) for j, v in entries], -q(lo), False)
            if hi is not None:
                visit(label+':upper', entries, q(hi), False)

    for i, row in enumerate(model['rows']):
        previous = -1
        for j, value in row['a']:
            assert type(j) is int and previous < j < n
            q(value)
            previous = j
        bounds(f'row:{i}', row['a'], row['lower'], row['upper'])
    for j, pair in enumerate(model['bounds']):
        assert len(pair) == 2
        bounds(f'variable:{j}', [(j, 1)], *pair)
    assert set(packet['multipliers']) == set(residuals)
    feasible = all(value <= 0 if key in inequality_keys else value == 0
                   for key, value in residuals.items())
    recession = all(value <= 0 if key in inequality_keys else value == 0
                    for key, value in ray_values.items())
    primal = max([q(0)]+[max(q(0), v) if k in inequality_keys else abs(v)
                          for k, v in residuals.items()])
    objective = q(q(model['offset'])+arithmetic.dot(list(enumerate(model['c'])), x))
    slope = q(sign*arithmetic.dot(list(enumerate(model['c'])), ray))
    return dict(primal=primal, dual=max(map(abs, station), default=q(0)),
                complementarity=complementarity, station=station, residuals=residuals,
                ray_values=ray_values, feasible=feasible, recession=recession,
                stationary=all(v == 0 for v in station), objective=objective,
                normalized_lower=lower, slope=slope, margin=margin)


def verify(record, result):
    invocation('independent-lp-check')
    arithmetic = Arithmetic()
    model, packet = record['model'], record['packet']
    assert result['forward_guarantee'] == 'Unavailable'
    assert 0 <= result['steps'] <= result['step_limit'] <= 2_000_000
    if result['status'] in ('Invalid', 'ResourceLimit', 'NoConclusion'):
        assert all(result[k] is None for k in ('upper', 'lower', 'gap', 'objective', 'rows', 'station'))
        if 'expected_status' in record:
            assert result['status'] == record['expected_status']
        return dict(verified=True, scope='no mathematical conclusion', operations=arithmetic.operations)
    settings = record.get('settings', {})
    tolerances = settings.get('tolerances', [1e-7]*3)
    binding = dict(model=model, packet=packet, tolerances=tolerances,
                   steps=settings.get('steps', 2_000_000), seconds=settings.get('seconds', 30.))
    expected_hash = hashlib.sha256(json.dumps(binding, sort_keys=True, separators=(',', ':'),
                                            allow_nan=False).encode()).hexdigest()
    assert result['input_sha256'] == expected_hash
    math = inspect(model, packet, arithmetic)
    for key in ('primal', 'dual', 'complementarity'):
        assert arithmetic.q(result[key]) >= math[key], ('understated diagnostic', key)
    assert len(result['station']) == len(math['station'])
    for interval, value in zip(result['station'], math['station']):
        assert arithmetic.q(interval[0]) <= value <= arithmetic.q(interval[1]), 'station enclosure'
    assert {r['side'] for r in result['rows']} == set(math['residuals'])
    assert len(result['rows']) == len(math['residuals'])
    for row in result['rows']:
        value = math['residuals'][row['side']]
        assert arithmetic.q(row['residual'][0]) <= value <= arithmetic.q(row['residual'][1])
        if packet['claim'] == 'Unbounded':
            value = math['ray_values'][row['side']]
            assert arithmetic.q(row['ray'][0]) <= value <= arithmetic.q(row['ray'][1])
    status = result['status']
    declaration = packet.get('declaration')
    if declaration is None:
        declaration = {'kind': 'Unknown'}
    expected_confidence = 'Unavailable'
    if declaration == {'kind': 'Fixed'}:
        expected_confidence = 'FixedConditional'
    elif declaration != {'kind': 'Unknown'}:
        try:
            assert declaration['kind'] == 'Box'
            n, m = len(model['c']), len(model['rows'])
            for key, count in [('row_lower_radii', m), ('row_upper_radii', m),
                               ('variable_lower_radii', n), ('variable_upper_radii', n)]:
                assert len(declaration[key]) == count
                assert all(arithmetic.q(v) >= 0 for v in declaration[key])
            previous = (-1, -1)
            for i, j, radius in declaration['coefficient_radii']:
                assert type(i) is int and type(j) is int and 0 <= i < m and 0 <= j < n
                assert (i, j) > previous and arithmetic.q(radius) >= 0
                previous = i, j
            expected_confidence = 'Unsupported'
        except (AssertionError, KeyError, ValueError, TypeError):
            expected_confidence = 'Invalid'
    if status == 'NumericalFailure' and expected_confidence != 'Invalid':
        expected_confidence = 'Unavailable'
    assert result['source_confidence'] == expected_confidence
    if status == 'OptimalWithinTolerances':
        assert packet['claim'] == 'Qualified'
        assert all(math[key] <= arithmetic.q(tol) for key, tol in
                   zip(('primal', 'dual', 'complementarity'), tolerances))
    elif status == 'InfeasibleValidated':
        assert packet['claim'] == 'Infeasible' and math['stationary'] and math['margin'] < 0
    elif status == 'UnboundedValidated':
        assert packet['claim'] == 'Unbounded' and math['feasible'] and math['recession'] and math['slope'] < 0
    else:
        assert status == 'NumericalFailure'
        assert result['upper'] is result['lower'] is result['gap'] is None
    if result.get('exact_feasible'):
        assert math['feasible']
    if result.get('exact_stationary'):
        assert math['stationary']
    assert arithmetic.q(result['margin'][0]) <= math['margin'] <= arithmetic.q(result['margin'][1])
    if packet['claim'] == 'Unbounded':
        assert arithmetic.q(result['slope'][0]) <= math['slope'] <= arithmetic.q(result['slope'][1])
    if result['objective'] is not None:
        assert arithmetic.q(result['objective'][0]) <= math['objective'] <= arithmetic.q(result['objective'][1])
    normalized_upper = result['upper'] if model['sense'] == 'min' else (
        -result['lower'] if result['lower'] is not None else None)
    normalized_lower = result['lower'] if model['sense'] == 'min' else (
        -result['upper'] if result['upper'] is not None else None)
    if normalized_upper is not None:
        assert math['feasible']
        objective = math['objective'] if model['sense'] == 'min' else -math['objective']
        assert arithmetic.q(normalized_upper) >= objective
    if normalized_lower is not None:
        assert math['stationary'] and arithmetic.q(normalized_lower) <= math['normalized_lower']
    if result['gap'] is not None:
        assert normalized_upper is not None and normalized_lower is not None
        assert arithmetic.q(result['gap']) >= arithmetic.q(normalized_upper)-arithmetic.q(normalized_lower) >= 0
    if 'expected_status' in record:
        assert status == record['expected_status'], (record.get('name'), status, record['expected_status'])
    return dict(verified=True, scope='original-model predicates/enclosures/endpoints',
                operations=arithmetic.operations, peak_bits=arithmetic.peak_bits,
                exact_feasible=math['feasible'], exact_stationary=math['stationary'])
