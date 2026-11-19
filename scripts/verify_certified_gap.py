#!/usr/bin/env python3
"""Ticket 67 independent public result verifier.

Direct original-side Lagrangian mathematics and IEEE bit decoding are retained
from the historical independent audit, with corrected publication obligations.
No producer arithmetic/decoder/ledger is imported. Python integer/Fraction is
still a shared trusted dependency. CLI input is capped; a conservative finite
operation reservation bounds all direct substitution, including failures.
"""
import argparse
import hashlib
import json
import math
import pathlib
import re
import struct
import sys
from fractions import Fraction as Q

sys.set_int_max_str_digits(10000)


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def binary(text):
    """Decode the sign/exponent/significand bits, independently of Fraction(float)."""
    need(isinstance(text, str) and len(text) <= 32, 'binary64 hex')
    value = float.fromhex(text)
    need(math.isfinite(value) and value.hex() == text, 'noncanonical binary64')
    bits = struct.unpack('>Q', struct.pack('>d', value))[0]
    exponent = (bits >> 52) & 2047
    mantissa = (bits & ((1 << 52)-1)) | ((1 << 52) if exponent else 0)
    power = exponent-1075 if exponent else -1074
    numerator = -mantissa if bits >> 63 else mantissa
    return Q(numerator*(1 << max(0, power)), 1 << max(0, -power))


class Arithmetic:
    """Independent arithmetic guard; reserve work separately before traversal."""
    def value(self, value):
        need(max(value.numerator.bit_length(), value.denominator.bit_length()) <= 16384,
             'independent rational/intermediate limit')
        return value

    def dot(self, entries, point):
        total = Q(0)
        for j, coefficient in entries:
            total = self.value(total+self.value(coefficient*point[j]))
        return total


def packet_reference(record):
    """Direct original-side Lagrangian, feasibility and recession conditions.

    With g*x<=h and equality e*x=f, use nonnegative inequality and free
    equality multipliers. c+G^T*y=0 gives lower=offset-h^T*y. For Farkas use
    G^T*y=0, h^T*y<0. A feasible start and negative-cost recession ray prove
    unboundedness. Each condition is exact; no residual tolerance is used.
    """
    m, p, result = record['model'], record['packet'], record['result']
    work = Arithmetic()
    need(m['sense'] == 'min', 'sense')
    need(p['model_sha256'] == digest(m) and p['revision'] == m['revision'], 'stale model binding')
    need(p['version'] == 'rational-original-model-witness-v2', 'proposal')
    need(p.get('mapping', 'Original') == 'Original', 'mapping')
    need(p['confidence'] in ('Unknown', 'Fixed', 'Box'), 'confidence')
    n = len(m['c'])
    x, y, d = [[Q(v) for v in p[key]] for key in ('x', 'y', 'd')]
    need(len(x) == len(d) == n, 'vector dimensions')
    c = list(map(binary, m['c']))
    weighted = [Q(0)]*n
    margin, cursor = Q(0), 0
    feasible = recession = signs = True
    # Traverse original row and variable sides directly, without a transformed model.
    originals = [(row['a'], row['lower'], row['upper']) for row in m['rows']]
    originals += [([(j, (1.).hex())], lo, hi) for j, (lo, hi) in enumerate(m['bounds'])]
    visits = 0
    for entries, lo_text, hi_text in originals:
        a = [(j, binary(v)) for j, v in entries]
        lo = None if lo_text is None else binary(lo_text)
        hi = None if hi_text is None else binary(hi_text)
        activity = work.dot(a, x)
        movement = work.dot(a, d) if p['claim'] == 'Unbounded' else Q(0)
        feasible &= (lo is None or lo <= activity) and (hi is None or activity <= hi)
        sides = [(1, hi, True)] if lo is not None and lo == hi else (
            ([(1, hi, False)] if hi is not None else [])+
            ([(-1, lo, False)] if lo is not None else []))
        for sign, bound, equality in sides:
            need(cursor < len(y), 'missing multiplier')
            multiplier = y[cursor]
            cursor += 1
            signs &= equality or multiplier >= 0
            recession &= movement == 0 if equality else sign*movement <= 0
            margin = work.value(margin+work.value(sign*bound*multiplier))
            for j, v in a:
                weighted[j] = work.value(weighted[j]+work.value(sign*v*multiplier))
                visits += 1
    need(cursor == len(y), 'extra multiplier')
    upper = work.value(binary(m['offset'])+work.dot(list(enumerate(c)), x))
    lower = work.value(binary(m['offset'])-margin)
    stationary = all(v == -u for v, u in zip(c, weighted))
    gap = work.value(upper-lower)
    slope = work.dot(list(enumerate(c)), d) if p['claim'] == 'Unbounded' else Q(0)
    tolerance = Q(p['gap_limit']) if p['claim'] == 'Gap' else Q(0)
    claims = dict(Optimal=feasible and signs and stationary and gap == 0,
                  Gap=feasible and signs and stationary and 0 <= gap <= tolerance,
                  Infeasible=signs and not any(weighted) and margin < 0,
                  Unbounded=feasible and recession and slope < 0)
    need(p['claim'] in claims, 'claim')
    status = result['status']
    expected_status = p['claim'] if claims[p['claim']] else 'Inconclusive'
    need(status == expected_status, 'false status')
    need(result['version'] == p['version'], 'result version')
    need(result['model_sha256'] == digest(m), 'result model binding')
    need(result['packet_sha256'] == digest(p), 'result packet/confidence binding')
    expected_bounds = dict(
        upper=str(upper) if feasible and p['claim'] != 'Infeasible' else None,
        lower=str(lower) if p['claim'] in ('Optimal', 'Gap') and signs and stationary else None,
        gap=str(gap) if p['claim'] in ('Optimal', 'Gap') and feasible and signs and stationary else None)
    need(all(key in result and result[key] == value for key, value in expected_bounds.items()),
         'missing or uncertified bound/gap')
    expected_confidence = ('FixedConditional' if p['confidence'] == 'Fixed' else
                           'Unsupported' if p['confidence'] == 'Box' else 'Unavailable')
    need(result['source_confidence'] == (expected_confidence if status in claims else 'Unavailable'),
         'false source confidence')
    flags = dict(primal_feasible=bool(feasible), multiplier_signs=bool(signs),
                 stationary=not any(weighted) if p['claim'] == 'Infeasible' else stationary,
                 recession=bool(recession) if p['claim'] == 'Unbounded' else True)
    for name, expected in flags.items():
        need(name in result, 'missing diagnostic')
        need(type(result[name]) is bool and result[name] == expected, 'false '+name+' diagnostic')
    for name, expected in [('farkas_margin', margin), ('ray_slope', slope if p['claim'] == 'Unbounded' else Q(0))]:
        if name in result:
            need(Q(result[name]) == expected, 'false '+name+' diagnostic')
    # The public audit output obeys the same publication boundary; raw
    # candidate arithmetic above is not a certified bound or gap.
    return dict(claims=claims, **expected_bounds,
                feasible=bool(feasible), stationary=stationary, signs=bool(signs),
                margin=str(margin), slope=str(slope), recession=bool(recession), coefficient_visits=visits)

def verify(record, *, steps=2_000_000):
    need(type(steps) is int and 0 <= steps <= 2_000_000, 'step allowance')
    m, p = record['model'], record['packet']
    n, rows = len(m['c']), m['rows']
    z = sum(len(r['a']) for r in rows)
    need(0 < n <= 2048 and len(rows) <= 8192 and z <= 262144, 'dimensions')
    need(len(m['bounds']) == n, 'bounds dimensions')
    need(len(p['x']) == len(p['d']) == n and len(p['y']) <= 2*(len(rows)+n),
         'witness dimensions')
    # At most two sides per row/bound; direct arithmetic, comparisons, bit
    # decoding, canonical checks and serialization are reserved before work.
    box_entries = len(p['box']['coefficients']) if p['confidence'] == 'Box' else 0
    need(box_entries <= 262144, 'box sparsity')
    reservation = 64*(n+len(rows)+z+len(p['y'])+box_entries+1)
    need(reservation <= steps, 'independent shared work reservation')
    slots = 16*(n+len(rows)+z+box_entries+1)
    need(slots*4112 <= 256*1024**2, 'independent payload reservation')
    if p['confidence'] == 'Box':
        box = p['box']
        for key, size in [('c', n), ('row_lower', len(rows)), ('row_upper', len(rows)),
                          ('lower', n), ('upper', n), ('offset', 1)]:
            need(len(box[key]) == size, 'box dimensions')
            need(all(binary(text) >= 0 for text in box[key]), 'negative box radius')
        previous = (-1, -1)
        for i, j, text in box['coefficients']:
            need(type(i) is int and type(j) is int and 0 <= i < len(rows) and 0 <= j < n
                 and previous < (i, j) and binary(text) >= 0, 'box coefficient declaration')
            previous = i, j
    if p['claim'] == 'Gap':
        text = p['gap_limit']
        need(isinstance(text, str) and len(text) <= 10000, 'gap limit text')
        value = Q(text)
        need(str(value) == text and value >= 0, 'gap tolerance')
        Arithmetic().value(value)
    for row in rows:
        previous = -1
        for j, value in row['a']:
            need(type(j) is int and previous < j < n and binary(value) != 0, 'sparse mapping')
            previous = j
    for key in ('x', 'y', 'd'):
        for text in p[key]:
            need(isinstance(text, str) and len(text) <= 10000, 'rational text')
            need(re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', text), 'rational syntax')
            value = Q(text)
            need(str(value) == text and max(value.numerator.bit_length(),
                 value.denominator.bit_length()) <= 16384, 'rational representation')
    result = packet_reference(record)
    result['verification_budget'] = dict(reserved_steps=reservation, limit=steps,
                                        logical_payload_bytes=slots*4112)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check'])
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=2_000_000)
    args = parser.parse_args()
    with args.path.open('rb') as source:
        raw = source.read(20*1024**2+1)
    need(len(raw) <= 20*1024**2, 'input bytes')
    def unique(pairs):
        value = {}
        for key, item in pairs:
            need(key not in value, 'duplicate key')
            value[key] = item
        return value
    record = json.loads(raw, object_pairs_hook=unique)
    print(json.dumps(verify(record, steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
