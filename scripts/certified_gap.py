#!/usr/bin/env python3
"""Ticket-67 corrected research result producer; no numerical solver or production API.

check FILE verifies one rational packet against the complete original model.
Numbers in models are canonical binary64 hex; witnesses are canonical rationals.
All work is new exact checking work, never a free offline reference.

This versioned snapshot intentionally retains the v1 arithmetic implementation:
changing that frozen module would invalidate historical evidence. Only result
bindings and the certified-gap publication condition differ. No candidate
objective difference is published. Inconclusive diagnostics authorize no LP or
node decision; nominal certificates do not prove input-box confidence.
"""
import argparse
import hashlib
import json
import math
import pathlib
import re
import sys
from fractions import Fraction as Q

VERSION = 'rational-original-model-witness-v2'
LIMITS = dict(input_bytes=20*1024**2, n=2048, rows=8192, nonzeros=262144,
              bits=16384, steps=2_000_000, payload_bytes=256*1024**2)
# Permit all declared 16,384-bit values on Python builds with a decimal guard.
sys.set_int_max_str_digits(10000)


class Limit(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
                                   separators=(',', ':')).encode()).hexdigest()


class Ledger:
    """Steps are logical operations, not CPU instructions or elapsed-time units.

    A rational operation has <=2*bits+2-bit pre-reduction temporaries. Charge
    before arithmetic, including comparisons; exhausted work is not retried.
    """
    def __init__(self, steps):
        self.limit = min(steps, LIMITS['steps'])
        self.steps = 0
        self.peak_bits = 0
        self.scalar_slots = 0

    def charge(self, count=1):
        if self.steps + count > self.limit:
            raise Limit('shared exact step limit')
        self.steps += count

    def bounded(self, value):
        bits = max(value.numerator.bit_length(), value.denominator.bit_length())
        self.peak_bits = max(self.peak_bits, bits)
        if bits > LIMITS['bits']:
            raise Limit('rational representation limit')
        return value

    def op(self, kind, a, b):
        self.charge()
        if kind == '+':
            return self.bounded(a+b)
        if kind == '*':
            return self.bounded(a*b)
        if kind == '/':
            return self.bounded(a/b)
        if kind == '<=':
            return a <= b
        if kind == '<':
            return a < b
        if kind == '==':
            return a == b
        raise ValueError('unknown arithmetic operation')

    def dot(self, row, vector):
        value = Q(0)
        for j, coefficient in row:
            value = self.op('+', value, self.op('*', coefficient, vector[j]))
        return value

    def rational(self, value):
        self.charge()
        require(isinstance(value, str), 'rational string required')
        # Decimal length bounded before int parsing or gcd construction.
        if len(value) > 10000:
            raise Limit('rational text limit')
        require(re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', value),
                'invalid rational syntax')
        if any(len(part.lstrip('-')) > 4933 for part in value.split('/')):
            raise Limit('rational decimal length')
        result = self.bounded(Q(value))
        require(str(result) == value, 'noncanonical rational')
        return result

    def binary64(self, value):
        self.charge()
        require(isinstance(value, str) and len(value) <= 32, 'binary64 hex required')
        number = float.fromhex(value)
        require(math.isfinite(number) and number.hex() == value, 'noncanonical binary64')
        return self.bounded(Q(number))


def decode(model, packet, ledger):
    n, rows = len(model['c']), model['rows']
    require(0 < n and len(model['bounds']) == n, 'model dimensions')
    z = sum(len(row['a']) for row in rows)
    if n > LIMITS['n'] or len(rows) > LIMITS['rows'] or z > LIMITS['nonzeros']:
        raise Limit('model dimensions')
    require(model['sense'] == 'min' and isinstance(model['revision'], str), 'model identity')
    require(packet['version'] == VERSION, 'proposal identity')
    require(packet['model_sha256'] == digest(model), 'model binding')
    require(packet['revision'] == model['revision'], 'revision binding')
    require(packet['confidence'] in ('Unknown', 'Fixed', 'Box'), 'confidence declaration')
    require(packet.get('mapping', 'Original') == 'Original', 'unsupported mapping')
    require(packet['claim'] in ('Optimal', 'Gap', 'Infeasible', 'Unbounded'), 'claim')
    # Worst-case live scalar reservation, including canonical expansion and
    # vector temporaries. This is logical payload, not a Python heap/RSS bound.
    box_entries = len(packet['box']['coefficients']) if packet['confidence'] == 'Box' else 0
    if box_entries > LIMITS['nonzeros']:
        raise Limit('box sparsity')
    ledger.scalar_slots = 16*(n+len(rows)+z+box_entries+1)
    if ledger.scalar_slots*(2*LIMITS['bits']//8+16) > LIMITS['payload_bytes']:
        raise Limit('logical rational payload reservation')
    ledger.charge(ledger.scalar_slots)
    c = [ledger.binary64(v) for v in model['c']]
    offset = ledger.binary64(model['offset'])
    if packet['confidence'] == 'Box':
        box = packet['box']
        for key, size in [('c', n), ('row_lower', len(rows)), ('row_upper', len(rows)),
                          ('lower', n), ('upper', n), ('offset', 1)]:
            require(len(box[key]) == size, 'box dimensions')
            for text in box[key]:
                radius = ledger.binary64(text)
                require(ledger.op('<=', Q(0), radius), 'negative box radius')
        previous = (-1, -1)
        for i, j, text in box['coefficients']:
            require(type(i) is int and type(j) is int and 0 <= i < len(rows)
                    and 0 <= j < n and previous < (i, j), 'box coefficient order')
            require(ledger.op('<=', Q(0), ledger.binary64(text)), 'negative box radius')
            previous = i, j
    constraints = []

    def sides(a, lower, upper):
        lo = None if lower is None else ledger.binary64(lower)
        hi = None if upper is None else ledger.binary64(upper)
        if lo is not None and hi is not None and ledger.op('==', lo, hi):
            constraints.append((a, hi, True))
        else:
            if hi is not None:
                constraints.append((a, hi, False))
            if lo is not None:
                ledger.charge(len(a)+1)
                constraints.append(([(j, -v) for j, v in a], -lo, False))

    for row in rows:
        a, previous = [], -1
        for j, text in row['a']:
            ledger.charge()
            require(type(j) is int and previous < j < n, 'sparse column order')
            value = ledger.binary64(text)
            require(value != 0, 'explicit sparse zero')
            a.append((j, value))
            previous = j
        sides(a, row['lower'], row['upper'])
    for j, (lower, upper) in enumerate(model['bounds']):
        sides([(j, Q(1))], lower, upper)
    vectors = {}
    for name, size in [('x', n), ('y', len(constraints)), ('d', n)]:
        require(len(packet[name]) == size, 'witness dimensions')
        vectors[name] = [ledger.rational(v) for v in packet[name]]
    return c, offset, constraints, vectors


def check(evidence, *, steps=LIMITS['steps']):
    ledger = Ledger(steps)
    require(type(steps) is int and 0 <= steps <= LIMITS['steps'], 'invalid step limit')
    result = dict(status='Invalid', source_confidence='Unavailable', version=VERSION)
    try:
        # Hashing/serialization is charged in 64-byte logical blocks. The CLI
        # byte cap includes the complete input; these are not CPU instructions.
        binding_bytes = len(json.dumps(evidence['model'], sort_keys=True)) + len(
            json.dumps(evidence['packet'], sort_keys=True))
        ledger.charge(2+(binding_bytes+63)//64)
        result.update(model_sha256=digest(evidence['model']),
                      packet_sha256=digest(evidence['packet']))
    except (KeyError, TypeError, Limit) as error:
        result.update(status='ResourceLimit' if isinstance(error, Limit) else 'Invalid',
                      reason=str(error))
        result['ledger'] = dict(steps=ledger.steps, limit=ledger.limit)
        return result
    try:
        c, offset, constraints, v = decode(evidence['model'], evidence['packet'], ledger)
        packet = evidence['packet']
        claim = packet['claim']
        station = [Q(0)]*len(c) if claim == 'Infeasible' else c[:]
        lower = offset
        margin = Q(0)
        feasible = recession = signs = True
        for (a, b, equality), y in zip(constraints, v['y']):
            activity = ledger.dot(a, v['x'])
            feasible &= ledger.op('==' if equality else '<=', activity, b)
            signs &= equality or ledger.op('<=', Q(0), y)
            for j, coefficient in a:
                station[j] = ledger.op('+', station[j], ledger.op('*', coefficient, y))
            lower = ledger.op('+', lower, -ledger.op('*', b, y))
            margin = ledger.op('+', margin, ledger.op('*', b, y))
            if claim == 'Unbounded':
                ray_activity = ledger.dot(a, v['d'])
                recession &= ledger.op('==' if equality else '<=', ray_activity, Q(0))
        stationary = all([ledger.op('==', s, Q(0)) for s in station])
        upper = ledger.op('+', offset, ledger.dot(list(enumerate(c)), v['x']))
        slope = ledger.dot(list(enumerate(c)), v['d']) if claim == 'Unbounded' else Q(0)
        gap = ledger.op('+', upper, -lower)
        if claim == 'Infeasible':
            valid = signs and stationary and ledger.op('<', margin, Q(0))
        elif claim == 'Unbounded':
            valid = feasible and recession and ledger.op('<', slope, Q(0))
        elif claim == 'Gap':
            tolerance = ledger.rational(packet['gap_limit'])
            require(ledger.op('<=', Q(0), tolerance), 'negative gap limit')
            valid = feasible and signs and stationary and ledger.op('<=', gap, tolerance)
        else:
            valid = feasible and signs and stationary and ledger.op('==', lower, upper)
        result.update(status=claim if valid else 'Inconclusive',
                      primal_feasible=feasible, stationary=stationary,
                      multiplier_signs=signs,
                      upper=str(upper) if feasible and claim != 'Infeasible' else None,
                      lower=str(lower) if claim in ('Optimal', 'Gap') and signs and stationary else None,
                      gap=str(gap) if claim in ('Optimal', 'Gap') and feasible and signs and stationary else None,
                      farkas_margin=str(margin), ray_slope=str(slope), recession=recession)
        if valid and packet['confidence'] == 'Fixed':
            result['source_confidence'] = 'FixedConditional'
        elif valid and packet['confidence'] == 'Box':
            result['source_confidence'] = 'Unsupported'
    except Limit as error:
        result.update(status='ResourceLimit', reason=str(error))
    except (ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as error:
        result.update(status='Invalid', reason=str(error))
    result['ledger'] = dict(steps=ledger.steps, limit=ledger.limit,
                            peak_bits=ledger.peak_bits, scalar_slots=ledger.scalar_slots,
                            numerical_solves=0, construction_steps=0,
                            backend_fill='Unavailable', hard_memory='Unavailable')
    return result


def load(path):
    with path.open('rb') as source:
        raw = source.read(LIMITS['input_bytes']+1)
    if len(raw) > LIMITS['input_bytes']:
        raise Limit('input bytes')
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda _: require(False, 'nonfinite JSON'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check'])
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=LIMITS['steps'])
    args = parser.parse_args()
    require(0 <= args.steps <= LIMITS['steps'], 'invalid step limit')
    try:
        result = check(load(args.path), steps=args.steps)
    except Limit as error:
        result = dict(status='ResourceLimit', reason=str(error))
    except (ValueError, TypeError, RecursionError) as error:
        result = dict(status='Invalid', reason=str(error))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
