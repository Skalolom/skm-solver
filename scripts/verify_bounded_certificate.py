#!/usr/bin/env python3
"""Independent original-model checker for ticket 68, including max restoration.

Imports no constructor or producer. Ticket-67 independent original-side maths
and IEEE decoder are reused; integer/Fraction arithmetic is a shared dependency.
"""
import argparse
import copy
import json
import pathlib
from fractions import Fraction as Q

from verify_certified_gap import binary, digest, need, verify as verify_min


def verify(record, *, steps=2_000_000):
    model, request, result = record['model'], record['request'], record['result']
    need(type(steps) is int and 0 <= steps <= 2_000_000, 'verification allowance')
    raw_size = len(json.dumps(record).encode())
    need(raw_size <= 2*1024**2, 'verification input bytes')
    overhead = 32+(raw_size+31)//32
    need(overhead <= steps, 'verification binding allowance')
    need(result['version'] == 'bounded-active-set-v1', 'proposal')
    need(result['model_sha256'] == digest(model) and result['request_sha256'] == digest(request), 'original binding')
    if 'certificate' not in result:
        need(result['status'] in ('Invalid', 'ResourceLimit', 'Inconclusive'), 'missing certificate')
        need(all(result[k] is None for k in ('lower', 'upper', 'gap')), 'uncertified bound')
        need(result['source_confidence'] == 'Unavailable', 'uncertified confidence')
        return dict(status=result['status'], authority='None', reserved_steps=overhead)
    need(request['mapping'] == 'Original' and request['claim'] in ('Optimal', 'Gap'), 'unsupported request')
    need(model['sense'] in ('min', 'max'), 'original sense')
    certificate = result['certificate']
    packet, normalized_result = certificate['packet'], certificate['normalized_result']
    normalized = copy.deepcopy(model)
    # Validate and independently decode the original objective before deriving
    # the min representation. Unary sign change is exact, including subnormals.
    objective = [binary(v) for v in model['c']]
    offset = binary(model['offset'])
    if model['sense'] == 'max':
        normalized['c'] = [(-float.fromhex(v)).hex() for v in model['c']]
        normalized['offset'] = (-float.fromhex(model['offset'])).hex()
        need([binary(v) for v in normalized['c']] == [-v for v in objective] and
             binary(normalized['offset']) == -offset, 'inexact objective restoration')
    normalized['sense'] = 'min'
    need(packet['claim'] == request['claim'] and packet['confidence'] == request['confidence'], 'declaration binding')
    need(packet.get('box') == request.get('box'), 'box binding')
    if request['claim'] == 'Gap':
        need(packet['gap_limit'] == request['gap_limit'], 'gap declaration')
        need(packet['x'] == [str(binary(v)) for v in request['primal_candidate']], 'candidate bits')
    checked = verify_min(dict(model=normalized, packet=packet, result=normalized_result), steps=steps-overhead)
    need(result['status'] == normalized_result['status'], 'status restoration')
    need(result['source_confidence'] == normalized_result['source_confidence'], 'confidence restoration')
    lower, upper = checked['lower'], checked['upper']
    if model['sense'] == 'max':
        lower, upper = (str(-Q(upper)) if upper is not None else None,
                        str(-Q(lower)) if lower is not None else None)
    need(result['lower'] == lower and result['upper'] == upper and result['gap'] == checked['gap'], 'original objective bounds')
    return dict(status=result['status'], lower=lower, upper=upper, gap=checked['gap'],
                source_confidence=result['source_confidence'],
                reserved_steps=overhead+checked['verification_budget']['reserved_steps'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=2_000_000)
    args = parser.parse_args()
    with args.path.open('rb') as stream:
        raw = stream.read(2*1024**2+1)
    need(len(raw) <= 2*1024**2, 'input bytes')
    def unique(pairs):
        value = {}
        for k, v in pairs:
            need(k not in value, 'duplicate key')
            value[k] = v
        return value
    print(json.dumps(verify(json.loads(raw, object_pairs_hook=unique), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
