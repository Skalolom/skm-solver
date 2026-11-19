#!/usr/bin/env python3
"""Public ticket-64 evidence validator. Exact substitution precedes trace checks.

Offline checking is independent of constructor arithmetic/canonicalization.
Python integer/Fraction is a shared trusted dependency, not a second library.
"""
import argparse
import json
import pathlib
from fractions import Fraction as Q

from rational_witness import LIMITS, check, digest

REFERENCE_LIMITS = dict(dimension=512, updates=8_000_000, bits=262144, live_entries=262144)


class ReferenceLimit(Exception):
    pass


class Reference:
    def __init__(self):
        self.updates = self.peak_bits = 0

    def value(self, v):
        self.updates += 1
        self.peak_bits = max(self.peak_bits, v.numerator.bit_length(), v.denominator.bit_length())
        if self.updates > REFERENCE_LIMITS['updates'] or self.peak_bits > REFERENCE_LIMITS['bits']:
            raise ReferenceLimit('offline substitution update/bit limit')
        return v

    def scalar(self, text):
        if not isinstance(text, str) or len(text) > 160000:
            raise ReferenceLimit('offline scalar text limit')
        return self.value(Q(text))

    def dot(self, a, x):
        total = Q(0)
        for j, coefficient in a:
            total = self.value(total+self.value(coefficient*x[j]))
        return total

    def report(self):
        return dict(updates=self.updates, peak_bits=self.peak_bits)


def mathematical_reference(record):
    """Independently expand original row/bound sides and substitute witnesses."""
    model, p = record['model'], record['packet']
    w = Reference()
    n = len(model['c'])
    z = sum(len(row['a']) for row in model['rows'])
    if n > REFERENCE_LIMITS['dimension'] or 2*z+8*n > REFERENCE_LIMITS['live_entries']:
        raise ReferenceLimit('offline dimension/live-entry limit')
    scalar = lambda v: w.value(Q(float.fromhex(v)))
    c = [scalar(v) for v in model['c']]
    x, y, d = [[w.scalar(v) for v in p[k]] for k in ('x', 'y', 'd')]
    assert len(x) == len(d) == n, 'incomplete primal/ray'
    constraints = []
    for row in model['rows']:
        a = [(j, scalar(text)) for j, text in row['a']]
        lo, hi = row['lower'], row['upper']
        if lo is not None and hi is not None and scalar(lo) == scalar(hi):
            constraints.append((a, scalar(hi), True))
        else:
            if hi is not None:
                constraints.append((a, scalar(hi), False))
            if lo is not None:
                constraints.append(([(j, w.value(-v)) for j, v in a], w.value(-scalar(lo)), False))
    for j, (lo, hi) in enumerate(model['bounds']):
        if lo is not None and hi is not None and scalar(lo) == scalar(hi):
            constraints.append(([(j, Q(1))], scalar(lo), True))
        else:
            if hi is not None:
                constraints.append(([(j, Q(1))], scalar(hi), False))
            if lo is not None:
                constraints.append(([(j, Q(-1))], w.value(-scalar(lo)), False))
    assert len(y) == len(constraints), 'incomplete dual'
    weighted, margin = [Q(0)]*n, Q(0)
    feasible = signs = recession = True
    for (a, b, eq), multiplier in zip(constraints, y):
        activity = w.dot(a, x)
        feasible &= activity == b if eq else activity <= b
        signs &= eq or multiplier >= 0
        movement = w.dot(a, d)
        recession &= movement == 0 if eq else movement <= 0
        margin = w.value(margin+w.value(multiplier*b))
        for j, coefficient in a:
            weighted[j] = w.value(weighted[j]+w.value(multiplier*coefficient))
    station = [w.value(v+u) for v, u in zip(c, weighted)]
    upper = w.value(scalar(model['offset'])+w.dot(list(enumerate(c)), x))
    lower = w.value(scalar(model['offset'])-margin)
    gap = w.value(upper-lower)
    slope = w.dot(list(enumerate(c)), d)
    optimal = feasible and signs and not any(station) and upper == lower
    claims = dict(Optimal=bool(optimal),
                  Gap=bool(feasible and signs and not any(station) and
                           0 <= gap <= w.scalar(p.get('gap_limit', '0'))),
                  Infeasible=bool(signs and not any(weighted) and margin < 0),
                  Unbounded=bool(feasible and recession and slope < 0))
    return dict(claims=claims, upper=str(upper), lower=str(lower), gap=str(gap),
                feasible=bool(feasible), stationary=not any(station), signs=bool(signs),
                recession=bool(recession), margin=str(margin), slope=str(slope), work=w.report())


def validate_packet(record, *, steps=LIMITS['steps']):
    result = record['result']
    # Even non-concluding packets can publish bounds: check those independently.
    reference = mathematical_reference(record)
    if result['status'] in reference['claims']:
        assert reference['claims'][result['status']], 'false mathematical conclusion'
    for key in ('upper', 'lower', 'gap'):
        if result.get(key) is not None:
            assert result[key] == reference[key], 'false original-coordinate bound'
            if key == 'upper':
                assert reference['feasible'], 'bound without primal feasibility'
            else:
                assert reference['stationary'] and reference['signs'], 'bound without dual feasibility'
    replay = check(record, steps=steps)
    assert result == replay, 'changed binding/confidence/budget/checking trace'
    reference['offline_trace_checking_steps'] = replay['ledger']['steps']
    return reference


def validate_attempt(record):
    from replacement_witness import construct
    steps = record['construction']['limit']
    assert type(steps) is int and 0 <= steps <= LIMITS['steps'], 'invalid allowance'
    reference = None
    if record['packet'] is not None:
        reference = validate_packet(record, steps=steps-record['construction']['steps'])
    expected = construct(record['model'], steps=steps)
    assert record == expected, 'changed construction, fill, failed work or complete allowance'
    return reference


def validate_inventory(value):
    root = pathlib.Path(__file__).resolve().parents[1]
    plan = json.loads((root/'docs/benchmarks/alternative-certification-contract-v1.json').read_text())
    demo = json.loads((root/'docs/benchmarks/rational-witness-demonstration-v1.json').read_text())
    expected = dict(planned=plan['probe_requests'], additional=demo['additional_request_identities'],
                    declines=plan['original_declines'])
    assert value == expected, 'missing/duplicate/changed original request, declaration, limit or decline'
    return dict(planned=110, additional=30, declines=206)


def validate_association(current, archived):
    # Archive JSON object keys are strings, decoded sparse matrix keys are
    # integers. Compare complete values in their common JSON representation;
    # sorting integer keys before converting to strings changes hash order.
    assert digest(json.loads(json.dumps(current))) == digest(archived), 'changed full supplied input/context'
    return dict(associated=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['packet', 'attempt', 'inventory', 'association', 'evidence'])
    parser.add_argument('path', type=pathlib.Path)
    args = parser.parse_args()
    assert __debug__, 'validation requires assertions; do not use -O'
    if args.action == 'association':
        value = json.loads(args.path.read_text())
        current = value['current']
        current['matrix'] = [{int(j): v for j, v in row.items()} for row in current['matrix']]
        result = validate_association(current, value['archived'])
    elif args.action in ('packet', 'attempt', 'inventory'):
        value = json.loads(args.path.read_text())
        result = dict(packet=validate_packet, attempt=validate_attempt, inventory=validate_inventory)[args.action](value)
    else:
        from run_replacement_experiment import verify
        result = verify(args.path)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
