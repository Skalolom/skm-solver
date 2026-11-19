#!/usr/bin/env python3
"""Ticket-70 shared-budget evaluation of two unchanged research constructors."""
import argparse
import json
import pathlib
import time

import certified_gap as gap
from construct_bounded_certificate import construct as bounded
from construct_status_certificate import construct as status

VERSION = 'construction-evaluation-v1'
LIMITS = dict(input_bytes=1024**2, result_bytes=4*1024**2, attempts=3,
              steps=2_000_000, encoding_steps=327680, control_steps=64)
CERTIFIED = ('Optimal', 'Gap', 'Infeasible', 'Unbounded')


def evaluate(value, *, steps=LIMITS['steps']):
    gap.require(type(steps) is int and 0 <= steps <= LIMITS['steps'], 'evaluation allowance')
    start, used = time.monotonic_ns(), 0
    result = dict(version=VERSION, scope='LP', status='Invalid', lower=None, upper=None,
                  gap=None, source_confidence='Unavailable', attempts=[])
    try:
        if steps < LIMITS['encoding_steps']:
            raise gap.Limit('shared encoding reservation')
        used = LIMITS['encoding_steps']
        if len(json.dumps(value).encode()) > LIMITS['input_bytes']:
            raise gap.Limit('evaluation input bytes')
        result['input_sha256'] = gap.digest(value)
        gap.require(set(value) == {'model', 'requests'}, 'model/request-plan fields')
        gap.require(set(value['model']) == {'revision', 'sense', 'offset', 'c', 'rows', 'bounds'}, 'LP fields')
        gap.require(1 <= len(value['requests']) <= LIMITS['attempts'], 'request count')
        gap.require(all(r['claim'] in CERTIFIED for r in value['requests']), 'construction claim')
        for index, request in enumerate(value['requests']):
            target = '68' if request['claim'] in ('Optimal', 'Gap') else '69'
            control = 64 if target == '69' else 0
            if used+control > steps:
                raise gap.Limit('shared attempt control reservation')
            before, used = used, used+control
            allowance = steps-used
            answer = (bounded if target == '68' else status)(
                dict(model=value['model'], request=request), steps=allowance)
            spent = answer['ledger']['steps']
            gap.require(type(spent) is int and 0 <= spent <= allowance, 'delegated work debit')
            used += spent
            result['attempts'].append(dict(index=index, target=target, before_steps=before,
                control_steps=control, allowance=allowance, after_steps=used, result=answer))
            for key in ('status', 'lower', 'upper', 'gap', 'source_confidence'):
                result[key] = answer[key]
            if answer['status'] in CERTIFIED:
                gap.require(answer['status'] == request['claim'], 'unexpected certified claim')
                break
        if len(json.dumps(result).encode())+4096 > LIMITS['result_bytes']:
            raise gap.Limit('result envelope')
    except (gap.Limit, ValueError, KeyError, TypeError, OverflowError) as error:
        result.update(status='ResourceLimit' if isinstance(error, gap.Limit) else 'Invalid',
                      lower=None, upper=None, gap=None, source_confidence='Unavailable', reason=str(error))
    result['ledger'] = dict(steps=used, limit=steps, encoding_reserved_steps=LIMITS['encoding_steps'] if used else 0,
                            control_reserved_steps=LIMITS['control_steps'])
    result['elapsed_ns'] = time.monotonic_ns()-start
    return result


def load(path):
    with path.open('rb') as stream:
        raw = stream.read(LIMITS['input_bytes']+1)
    gap.require(len(raw) <= LIMITS['input_bytes'], 'input bytes')
    def unique(pairs):
        value = {}
        for key, item in pairs:
            gap.require(key not in value, 'duplicate key')
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=LIMITS['steps'])
    args = parser.parse_args()
    print(json.dumps(evaluate(load(args.path), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
