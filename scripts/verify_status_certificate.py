#!/usr/bin/env python3
"""Independent original-side ticket-69 status verification; imports no producer."""
import argparse
import copy
import json
import pathlib

from verify_certified_gap import binary, digest, need, verify as verify_min


def verify(record, *, steps=2_000_000):
    need(type(steps) is int and 0 <= steps <= 2_000_000, 'verification allowance')
    size = len(json.dumps(record).encode())
    need(size <= 2*1024**2, 'verification input bytes')
    overhead = 64+(size+31)//32
    need(overhead <= steps, 'binding reservation')
    model, request, result = record['model'], record['request'], record['result']
    need(result['version'] == 'bounded-status-construction-v1' and result['scope'] == 'LP', 'proposal/scope')
    need(all(result[k] is None for k in ('lower', 'upper', 'gap')), 'status is not a gap bound')
    bound = 'model_sha256' in result and 'request_sha256' in result
    if bound:
        need(result['model_sha256'] == digest(model) and result['request_sha256'] == digest(request), 'original binding')
    else:
        # A zero/tiny allowance can refuse before input hashing. This is an
        # unbound resource diagnostic only, never a verified model conclusion.
        need(result['status'] == 'ResourceLimit' and 'certificate' not in result, 'missing identity')
    if 'certificate' not in result:
        need(result['status'] in ('Invalid', 'ResourceLimit', 'Inconclusive'), 'missing certificate')
        need(result['source_confidence'] == 'Unavailable', 'refusal confidence')
        return dict(status=result['status'], authority='None',
                    input_binding='Verified' if bound else 'Unavailable', reserved_steps=overhead)
    need(set(model) == {'revision', 'sense', 'c', 'offset', 'rows', 'bounds'}, 'LP fields')
    need(set(request) == ({'claim', 'confidence', 'mapping', 'box'} if
         request['confidence'] == 'Box' else {'claim', 'confidence', 'mapping'}), 'request fields')
    need(request['mapping'] == 'Original' and request['claim'] in ('Infeasible', 'Unbounded'), 'unsupported request')
    need(model['sense'] in ('min', 'max'), 'objective sense')
    need(isinstance(model['revision'], str), 'revision')
    n, rows = len(model['c']), model['rows']
    need(0 < n <= 6 and len(rows) <= 12 and sum(len(r['a']) for r in rows) <= 72, 'construction domain')
    normalized = copy.deepcopy(model)
    objective = [binary(v) for v in model['c']]
    offset = binary(model['offset'])
    if model['sense'] == 'max':
        normalized['c'] = [(-float.fromhex(v)).hex() for v in model['c']]
        normalized['offset'] = (-float.fromhex(model['offset'])).hex()
        need([binary(v) for v in normalized['c']] == [-v for v in objective] and
             binary(normalized['offset']) == -offset, 'objective normalization')
    normalized['sense'] = 'min'
    packet, checked = result['certificate']['packet'], result['certificate']['normalized_result']
    need(len(packet['y']) <= 24, 'side domain')
    for key in ('x', 'y', 'd'):
        for text in packet[key]:
            need(isinstance(text, str) and all(len(p.lstrip('-')) <= 4933 for p in text.split('/')),
                 'rational text before conversion')
    need(packet['claim'] == request['claim'] and packet['confidence'] == request['confidence'], 'declaration binding')
    need(packet.get('box') == request.get('box'), 'box binding')
    reference = verify_min(dict(model=normalized, packet=packet, result=checked), steps=steps-overhead)
    need(result['status'] == checked['status'] == request['claim'], 'status restoration')
    need(result['source_confidence'] == checked['source_confidence'], 'confidence restoration')
    return dict(status=result['status'], authority='NominalLP', source_confidence=result['source_confidence'],
                margin=reference['margin'], slope=reference['slope'], feasible=reference['feasible'],
                recession=reference['recession'],
                reserved_steps=overhead+reference['verification_budget']['reserved_steps'])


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
        for key, item in pairs:
            need(key not in value, 'duplicate key')
            value[key] = item
        return value
    print(json.dumps(verify(json.loads(raw, object_pairs_hook=unique), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
