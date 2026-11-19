#!/usr/bin/env python3
"""Independent public evaluation verifier; imports no constructor or evaluator."""
import argparse
import json
import pathlib

from verify_certified_gap import digest, need
from verify_bounded_certificate import verify as bounded
from verify_status_certificate import verify as status


def verify(record, *, steps=1_000_000):
    need(type(steps) is int and 0 <= steps <= 1_000_000, 'verification allowance')
    reserved = 262144
    need(reserved <= steps, 'shared envelope reservation')
    need(len(json.dumps(record).encode()) <= 8*1024**2, 'verification envelope')
    value, result = record['input'], record['result']
    need(result['version'] == 'construction-evaluation-v1' and result['scope'] == 'LP', 'evaluation identity')
    ledger = result['ledger']
    need(type(ledger['limit']) is int and 0 <= ledger['limit'] <= 2_000_000, 'core allowance')
    need(ledger['control_reserved_steps'] == 64, 'report control reservation')
    attempts = result['attempts']
    if 'input_sha256' not in result:
        need(result['status'] == 'ResourceLimit' and not attempts and ledger['steps'] == 0 and
             ledger['limit'] < 327680 and ledger['encoding_reserved_steps'] == 0, 'unbound refusal')
        need(all(result[k] is None for k in ('lower', 'upper', 'gap')) and
             result['source_confidence'] == 'Unavailable', 'unbound authority')
        return dict(status='ResourceLimit', authority='None', reserved_steps=reserved)
    need(result['input_sha256'] == digest(value), 'full model/request-plan binding')
    if attempts:
        need(set(value) == {'model', 'requests'} and set(value['model']) ==
             {'revision', 'sense', 'offset', 'c', 'rows', 'bounds'}, 'unsupported LP fields')
        need(1 <= len(value['requests']) <= 3 and all(r['claim'] in
             ('Optimal', 'Gap', 'Infeasible', 'Unbounded') for r in value['requests']), 'request plan')
    need(ledger['encoding_reserved_steps'] == 327680, 'encoding reservation')
    used, references = 327680, []
    need(used <= ledger['limit'] and len(attempts) <= 3, 'attempt domain')
    for index, attempt in enumerate(attempts):
        request = value['requests'][index]
        target = '68' if request['claim'] in ('Optimal', 'Gap') else '69'
        control = 64 if target == '69' else 0
        need(attempt['index'] == index and attempt['target'] == target, 'attempt association')
        need(attempt['before_steps'] == used and attempt['control_steps'] == control, 'shared pre-debit')
        used += control
        need(attempt['allowance'] == ledger['limit']-used >= 0, 'replenished allowance')
        answer = attempt['result']
        need(answer['ledger']['limit'] == attempt['allowance'], 'delegated limit')
        spent = answer['ledger']['steps']
        need(type(spent) is int and 0 <= spent <= attempt['allowance'], 'delegated debit')
        used += spent
        need(attempt['after_steps'] == used, 'shared post-debit')
        original = dict(model=value['model'], request=request, result=answer)
        # Old ticket-68 zero/tiny work can refuse before it hashes. Preserve
        # its unchanged diagnostic without inventing model/certificate authority.
        if target == '68' and 'model_sha256' not in answer:
            need(answer['status'] == 'ResourceLimit' and 'certificate' not in answer and
                 all(answer[k] is None for k in ('lower', 'upper', 'gap')) and
                 answer['source_confidence'] == 'Unavailable', 'unbound predecessor diagnostic')
            reference = dict(status='ResourceLimit', authority='None', reserved_steps=64)
        else:
            reference = (bounded if target == '68' else status)(original, steps=steps-reserved)
        reserved += reference['reserved_steps']
        need(reserved <= steps, 'shared independent checking')
        references.append(reference)
        if answer['status'] in ('Optimal', 'Gap', 'Infeasible', 'Unbounded'):
            need(answer['status'] == request['claim'] and index == len(attempts)-1, 'certified stopping')
    need(ledger['steps'] == used <= ledger['limit'], 'core conservation')
    if attempts and result['status'] == attempts[-1]['result']['status']:
        final = attempts[-1]['result']
        need(all(result[k] == final[k] for k in ('lower', 'upper', 'gap', 'source_confidence')), 'final publication')
        certified = result['status'] in ('Optimal', 'Gap', 'Infeasible', 'Unbounded')
        need(certified or len(attempts) == len(value['requests']), 'silently skipped request')
    else:
        need(result['status'] in ('Invalid', 'ResourceLimit') and
             all(result[k] is None for k in ('lower', 'upper', 'gap')) and
             result['source_confidence'] == 'Unavailable', 'unverified final claim')
    return dict(status=result['status'], authority='NominalLP' if result['status'] in
                ('Optimal', 'Gap', 'Infeasible', 'Unbounded') else 'None',
                lower=result['lower'], upper=result['upper'], gap=result['gap'],
                attempts=references, reserved_steps=reserved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=1_000_000)
    args = parser.parse_args()
    with args.path.open('rb') as stream:
        raw = stream.read(8*1024**2+1)
    need(len(raw) <= 8*1024**2, 'verification bytes')
    def unique(pairs):
        value = {}
        for key, item in pairs:
            need(key not in value, 'duplicate key')
            value[key] = item
        return value
    print(json.dumps(verify(json.loads(raw, object_pairs_hook=unique), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
