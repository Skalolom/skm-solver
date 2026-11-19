#!/usr/bin/env python3
"""Immutable ticket-68 end-to-end capture; no automatic retries or overwrite."""
import argparse
import collections
import copy
import json
import pathlib
import resource
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as Q

from construct_bounded_certificate import LIMITS
from replay_certified_gap import ROOT, dependencies, digest, need, read, sha

STEM = 'bounded-certificate-construction-v2'
DIRECTORY = ROOT/'docs/benchmarks'
FREEZE = DIRECTORY/(STEM+'-frozen.json')
CAPTURE = DIRECTORY/(STEM+'.json')
JOURNAL = DIRECTORY/(STEM+'-journal.jsonl')
RUN_LIMITS = dict(construction_calls=64, construction_steps=128_000_000,
                  independent_reserved_steps=64_000_000, cli_calls=128,
                  seconds=120, observed_rss_bytes=512*1024**2, retries=0)
SOURCES = ['scripts/construct_bounded_certificate.py', 'scripts/verify_bounded_certificate.py',
           'scripts/demonstrate_bounded_certificate.py', 'scripts/test_bounded_certificate.py',
           'scripts/certified_gap.py', 'scripts/verify_certified_gap.py', 'scripts/replay_certified_gap.py',
           'docs/bounded-certificate-construction.md']


def h(v):
    return float(v).hex()


def cases():
    base = dict(model=dict(revision='bounded-demo-1', sense='min', c=list(map(h, [1, 1, 0, -1])),
        offset=h(5), rows=[dict(a=[[0, h(3)], [1, h(1)], [2, h(1)]], lower=h(1), upper=h(6))],
        bounds=[[None, None], [h(0), None], [h(2), h(2)], [None, h(4)]]),
        request=dict(claim='Optimal', confidence='Unknown', mapping='Original'))
    rows = []
    def add(name, value, status, lower=None, upper=None, gap=None, reference='', steps=2_000_000):
        rows.append(dict(name=name, input=copy.deepcopy(value), expected=dict(status=status, lower=lower,
            upper=upper, gap=gap), reference=reference, steps=steps))
    argument = 'Eliminate lower row and fixed f: objective >=2/3+(2/3)z+(4-w); attained at z=0,f=2,w=4,x=-1/3.'
    add('mixed-optimal', base, 'Optimal', '2/3', '2/3', '0', argument)
    value = copy.deepcopy(base)
    value['request'].update(claim='Gap', primal_candidate=list(map(h, [0, 0, 2, 4])), gap_limit='1/3')
    add('mixed-gap', value, 'Gap', '2/3', '1', '1/3', argument+' Supplied feasible x=0 gives objective 1.')
    value['request']['gap_limit'] = '0'
    add('gap-above-limit', value, 'Inconclusive', '2/3', '1', '1/3', 'Valid bounds still exist, but declared limit is zero.')
    value['request']['primal_candidate'][0] = h(-.5)
    add('infeasible-primal-hint', value, 'Inconclusive', '2/3', reference='3x+f=1/2<1; no feasible primal upper bound.')
    for claim in ('Optimal', 'Gap'):
        value = copy.deepcopy(base)
        value['model'].update(sense='max', c=list(map(h, [-1, -1, 0, 1])), offset=h(-5))
        if claim == 'Gap':
            value['request'].update(claim=claim, primal_candidate=list(map(h, [0, 0, 2, 4])), gap_limit='1/3')
        add('max-'+claim, value, claim, '-2/3' if claim == 'Optimal' else '-1', '-2/3',
            '0' if claim == 'Optimal' else '1/3', 'Negation of the worked min objective and offset: '+argument)
    value = copy.deepcopy(base)
    value['model']['rows'] *= 2
    add('degenerate-duplicate-row', value, 'Optimal', '2/3', '2/3', '0', argument+' Duplicate row changes no feasible point.')
    value = copy.deepcopy(base)
    # Permute the ORIGINAL model, rather than supplying an unproved adapter.
    order = [3, 2, 1, 0]
    value['model']['c'] = [base['model']['c'][i] for i in order]
    value['model']['bounds'] = [base['model']['bounds'][i] for i in order]
    value['model']['rows'][0]['a'] = sorted([[order.index(i), v] for i, v in base['model']['rows'][0]['a']])
    add('original-column-permutation', value, 'Optimal', '2/3', '2/3', '0', argument+' Original columns reversed exactly.')
    for name, coefficient, lower, upper, cost, expected in [
        ('third', 3., 1., 2., 1., '1/3'),
        ('subnormal', 3*2.**-1074, 2.**-1074, 2*2.**-1074, 2.**-1074, str(Q(1, 3*2**1074))),
        ('decimal-input-bits', .3, .1, .2, 1., '3602879701896397/10808639105689190')]:
        value = copy.deepcopy(base)
        value['model'].update(c=[h(cost)], offset=h(0), bounds=[[None, None]],
            rows=[dict(a=[[0, h(coefficient)]], lower=h(lower), upper=h(upper))])
        add(name, value, 'Optimal', expected, expected, '0',
            'Positive cost and coefficient: lower side forces x>=exact supplied lower/coefficient; equality attains the bound.')
        if name == 'third':
            value['request'].update(claim='Gap', gap_limit='1', primal_candidate=[h(1/3)])
            add('misleading-rounded-third', value, 'Inconclusive', '1/3', reference='IEEE rounded 1/3 has 3x-1=-2^-54; no primal bound/gap.')
    value = copy.deepcopy(base)
    value['model'].update(c=[h(-2)], offset=h(7), bounds=[[h(0), None]],
        rows=[dict(a=[[0, h(1)]], lower=h(-1), upper=h(3))])
    add('upper-row-active', value, 'Optimal', '1', '1', '0', 'x<=3 implies 7-2x>=1, attained at x=3; upper multiplier 2.')
    value['model'].update(c=[h(1)], offset=h(0), bounds=[[h(1+2**-40), None]],
        rows=[dict(a=[[0, h(1)]], lower=h(1), upper=h(2))])
    close = '1099511627777/1099511627776'
    add('discarded-exact-candidate', value, 'Optimal', close, close, '0',
        'The row-lower numerical candidate x=1 violates the stronger variable lower bound by 2^-40; exact checking discards it before the bound-active candidate succeeds.')
    value = copy.deepcopy(base)
    value['model'].update(c=[h(1), h(0)], offset=h(0), bounds=[[None, None]]*2,
        rows=[dict(a=[[0, h(1)], [1, h(1)]], lower=h(1), upper=h(1)),
              dict(a=[[0, h(1)], [1, h(1+2**-45)]], lower=h(1), upper=h(1))])
    add('near-singular-refusal', value, 'Inconclusive', reference='Subtract equations: y=0,x=1, optimum 1; numerical pivot filter refuses. This is availability loss.')
    value['model'].update(c=[h(1), h(0)], rows=[dict(a=[[0, h(1)]], lower=h(1), upper=h(2))])
    add('lineality-no-vertex', value, 'Inconclusive', reference='x=1,y arbitrary has optimum 1, but no full-rank active vertex; unsupported.')
    value = copy.deepcopy(base)
    value['model'].update(c=[h(2**-40)], offset=h(0), rows=[], bounds=[[None, None]])
    add('tiny-free-cost', value, 'Inconclusive', reference='Free x and nonzero positive cost is unbounded below; small stationarity residual supplies no finite bound.')
    for mapping in ('Scaled', 'Permuted', 'FixedEliminated'):
        value = copy.deepcopy(base)
        value['request']['mapping'] = mapping
        add('unsupported-'+mapping, value, 'Invalid', reference='No transformation proof adapter is implemented.')
    value = copy.deepcopy(base)
    value['request']['confidence'] = 'Fixed'
    add('fixed-confidence', value, 'Optimal', '2/3', '2/3', '0', argument+' Source confidence is conditional.')
    for radius in (0., .125):
        value = copy.deepcopy(base)
        value['request'].update(confidence='Box', box=dict(c=[h(radius)]*4, offset=[h(radius)],
            row_lower=[h(radius)], row_upper=[h(radius)], lower=[h(radius)]*4,
            upper=[h(radius)]*4, coefficients=[]))
        add('box-'+str(radius), value, 'Optimal', '2/3', '2/3', '0', argument+' Nominal only: no whole-box theorem.')
    value = copy.deepcopy(base)
    value['request']['confidence'] = 'Box'
    add('missing-box', value, 'Invalid', reference='Malformed declaration refuses.')
    value = copy.deepcopy(base)
    value['model'].update(c=[h(0)]*8, offset=h(0), bounds=[[h(0), h(0)]]*8,
        rows=[dict(a=[], lower=None, upper=None) for _ in range(24)])
    value['request'].update(confidence='Box', box=dict(c=[h(0)]*8, offset=[h(0)],
        row_lower=[h(0)]*24, row_upper=[h(0)]*24, lower=[h(0)]*8, upper=[h(0)]*8,
        coefficients=[]))
    add('composed-box-empty-control', value, 'Optimal', '0', '0', '0',
        reference='All variables fixed zero. Empty Box coefficient declaration fits the composed payload cap; nominal only.')
    value['request']['box']['coefficients'] = [[i, j, h(0)] for i in range(24) for j in range(8)]
    add('composed-box-payload-refusal', value, 'ResourceLimit',
        reference='Zero optimum exists; Box-inclusive composed reservation exceeds 32 MiB. This is storage availability loss, not a false LP claim.')
    add('shared-work-refusal', base, 'ResourceLimit', reference='1000 shared steps cannot finish preparation; no retry.', steps=1000)
    value = copy.deepcopy(base)
    value['model'].update(c=[h(1)]*8, offset=h(0), rows=[], bounds=[[h(0), h(1)]]*8)
    add('search-prefix-exhausted', value, 'Inconclusive', reference='Box optimum 0 exists, but first 256 lexicographic active sets are singular. No exhaustive availability claim.')
    value['model'].update(c=[h(1)]*65, bounds=[[h(0), None]]*65)
    add('beyond-64-refusal', value, 'ResourceLimit', reference='Dimension exceeds declared experimental cap; independent optimum 0.')
    return rows


def identity():
    historical = {str(p.relative_to(ROOT)): sha(p) for p in DIRECTORY.iterdir()
                  if p.is_file() and not p.name.startswith(STEM)}
    operational = {str(p.relative_to(ROOT)): sha(p) for p in sorted(ROOT.glob('src/**/*.rs'))}
    operational.update({p: sha(ROOT/p) for p in ('Cargo.toml', 'Cargo.lock', '.scratch/sparse-milp-solver/spec.md')})
    operational.update({str(p.relative_to(ROOT)): sha(p) for p in ROOT.glob('docs/adr/*.md')})
    return dict(version=STEM, review_base='8af6c5c', source_sha256={p: sha(ROOT/p) for p in SOURCES},
        operational_sha256=operational, historical_sha256=historical, dependencies=dependencies(),
        python=sys.version, executable=sys.executable, executable_sha256=sha(pathlib.Path(sys.executable)),
        construction_limits=LIMITS, run_limits=RUN_LIMITS, cohort_sha256=digest(cases()),
        inherited='All historical captures pinned unchanged; original request/decline/control identities remain in replacement-disposition-v1.json',
        changes=dict(acceptance='Bounded numerical active-set search plus exact reconstruction, then unchanged corrected v2 checking',
            confidence='Unknown nominal; Fixed conditional; Box nominal only/source Unsupported',
            arithmetic='binary64 candidate search and original-bit rational reconstruction, 16384 bits',
            representations='Original binary64 LP plus hex numerical candidates, rational certificate and bound result',
            mappings='Original only; exact max objective sign restoration; unsupported scaling/preprocessing refuses',
            declarations='Full model/request binding; finite request/run budgets',
            domain='Small vertex LPs only; no general sparse breadth or basis-answer adoption',
            source_build='Separate stdlib research CLIs; no Rust source/dependency change'))


def summary(records, corruptions, events):
    return dict(cases=len(records), statuses=dict(collections.Counter(r['result']['status'] for r in records)),
        nonzero_optimal=sum(r['result']['status'] == 'Optimal' and r['result']['lower'] != '0' for r in records),
        positive_gap=sum(r['result']['status'] == 'Gap' and Q(r['result']['gap']) > 0 for r in records),
        corruptions_rejected=len(corruptions),
        construction_steps=sum(r['result']['ledger']['steps'] for r in records),
        independent_reserved_steps=sum(e['allowance'] for e in events if e['script'].startswith('verify')),
        cli_calls=len(events), supported_basis_answers=0, original_declines_resolved=[], planning=False, adoption=False)


def run():
    need(read(FREEZE) == identity(), 'freeze mismatch')
    need(not CAPTURE.exists() and not JOURNAL.exists(), 'immutable run already attempted')
    start = time.monotonic_ns()
    events = []
    construction_steps = independent_reserved = calls = 0
    def journal(event):
        with JOURNAL.open('a') as stream:
            stream.write(json.dumps(event, sort_keys=True)+'\n')
    # Exclusive creation is the cross-process single-attempt guard. A second
    # process cannot acquire a new cohort allowance or interleave this journal.
    with JOURNAL.open('x') as stream:
        stream.write(json.dumps(dict(phase='Begin', frozen_sha256=sha(FREEZE)), sort_keys=True)+'\n')
    def invoke(script, value, steps=2_000_000, reject=False):
        nonlocal calls, independent_reserved
        calls += 1
        need(calls <= RUN_LIMITS['cli_calls'], 'shared invocation limit')
        if script.startswith('verify'):
            independent_reserved += steps
            need(independent_reserved <= RUN_LIMITS['independent_reserved_steps'], 'shared independent reservation')
        before = time.monotonic_ns()
        with tempfile.TemporaryDirectory(prefix='bounded-certificate-') as folder:
            path = pathlib.Path(folder)/'input.json'
            path.write_text(json.dumps(value))
            try:
                process = subprocess.run([sys.executable, str(ROOT/'scripts'/script), str(path), '--steps', str(steps)],
                                         capture_output=True, text=True, timeout=min(20, max(.01, 120-(time.monotonic_ns()-start)/1e9)))
            except subprocess.TimeoutExpired as error:
                journal(dict(phase='InvocationTimeout', script=script, input=value,
                    elapsed_ns=time.monotonic_ns()-before, stdout=str(error.stdout), stderr=str(error.stderr),
                    consumed_work='Unavailable; full allowance reserved', reserved_steps=steps))
                raise
        event = dict(script=script, input=value, allowance=steps, returncode=process.returncode,
                     stdout=process.stdout, stderr=process.stderr, elapsed_ns=time.monotonic_ns()-before)
        journal(dict(phase='Invocation', **event))
        events.append(event)
        need((process.returncode != 0) == reject, 'unexpected public CLI outcome')
        need(time.monotonic_ns()-start <= RUN_LIMITS['seconds']*10**9, 'shared wall limit')
        rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*(1 if sys.platform == 'darwin' else 1024)
        need(rss <= RUN_LIMITS['observed_rss_bytes'], 'observed child high-water limit')
        return None if reject else json.loads(process.stdout)
    try:
        completed = []
        for row in cases():
            need(len(completed) < RUN_LIMITS['construction_calls'], 'construction call cap')
            result = invoke('construct_bounded_certificate.py', row['input'], row['steps'])
            construction_steps += result['ledger']['steps']
            need(construction_steps <= RUN_LIMITS['construction_steps'], 'shared construction work')
            need(all(result[k] == v for k, v in row['expected'].items()), 'wrong independently worked conclusion: '+row['name'])
            record = dict(**row['input'], result=result)
            checked = invoke('verify_bounded_certificate.py', record, steps=1_000_000)
            completed.append(dict(**row, result=result, verification=checked))
            journal(dict(phase='Complete', name=row['name']))
        good = dict(**completed[0]['input'], result=completed[0]['result'])
        corruptions = []
        for section, key, replacement in [
            ('model', 'revision', 'stale'), ('model', 'offset', h(6)),
            ('model', 'sense', 'max'), ('request', 'mapping', 'Scaled'),
            ('request', 'confidence', 'Fixed'), ('result', 'lower', '1'),
            ('result', 'gap', '-1'), ('result', 'upper', None),
            ('result', 'source_confidence', 'WholeBox')]:
            value = copy.deepcopy(good)
            value[section][key] = replacement
            invoke('verify_bounded_certificate.py', value, steps=1_000_000, reject=True)
            corruptions.append(section+'.'+key)
        # Rebind all hashes to a changed free-variable objective; exact
        # stationarity, rather than hash checking, must defeat this forgery.
        value = copy.deepcopy(good)
        value['model']['c'][0] = h(1+2**-52)
        r = value['result']
        r['model_sha256'] = digest(value['model'])
        p = r['certificate']['packet']
        p['model_sha256'] = digest(value['model'])
        r['certificate']['normalized_result'].update(model_sha256=digest(value['model']), packet_sha256=digest(p))
        invoke('verify_bounded_certificate.py', value, steps=1_000_000, reject=True)
        corruptions.append('rebound-free-stationarity-residual')
        need(independent_reserved <= RUN_LIMITS['independent_reserved_steps'], 'shared rejected verification work')
        capture = dict(frozen_sha256=sha(FREEZE), records=completed, corruptions=corruptions,
            events=events, summary=summary(completed, corruptions, events), enclosing_ns=time.monotonic_ns()-start,
            child_peak_rss_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*(1 if sys.platform == 'darwin' else 1024),
            worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform == 'darwin' else 1024),
            costs=dict(construction_cli_ns=sum(e['elapsed_ns'] for e in events if e['script'].startswith('construct')),
                independent_cli_ns=sum(e['elapsed_ns'] for e in events if e['script'].startswith('verify')),
                backend_fill='Unavailable; no backend invoked', hard_memory='Unavailable; high-water is not a hard memory bound',
                inherited='Pinned existing ledgers, including all failed/unavailable attempts; no inherited solve is rerun',
                development='Unavailable aggregate: manual development, failing/passing tests and setup are separate from this frozen run',
                boundary='Imports before start and freeze dependency hashing excluded; all calls including discarded search/reconstructions and rejected verification included; serialization tail excluded'))
        CAPTURE.write_text(json.dumps(capture, sort_keys=True, indent=2)+'\n')
        journal(dict(phase='Finished', capture_sha256=sha(CAPTURE)))
        print(json.dumps(capture['summary'], sort_keys=True))
    except BaseException as error:
        journal(dict(phase='Failed', reason=repr(error), elapsed_ns=time.monotonic_ns()-start,
                     calls=calls, construction_steps=construction_steps, independent_reserved_steps=independent_reserved))
        raise


def verify_capture():
    need(read(FREEZE) == identity(), 'changed frozen target/history')
    capture = read(CAPTURE)
    need(capture['frozen_sha256'] == sha(FREEZE), 'capture freeze binding')
    journal = [json.loads(v) for v in JOURNAL.read_text().splitlines()]
    need(journal[-1] == dict(phase='Finished', capture_sha256=sha(CAPTURE)), 'unfinished capture')
    need([e for e in journal if e['phase'] == 'Invocation'] == [dict(phase='Invocation', **e) for e in capture['events']], 'missing invocation')
    need(len(capture['records']) == len(cases()), 'incomplete cohort')
    from verify_bounded_certificate import verify
    for index, (expected, row) in enumerate(zip(cases(), capture['records'])):
        need(all(row[k] == v for k, v in expected.items()), 'changed case/reference')
        need(all(row['result'][k] == v for k, v in expected['expected'].items()), 'wrong conclusion')
        need(verify(dict(**row['input'], result=row['result'])) == row['verification'], 'independent original replay')
        producer, checker = capture['events'][2*index:2*index+2]
        need(producer['script'] == 'construct_bounded_certificate.py' and producer['input'] == row['input'] and
             producer['allowance'] == row['steps'] and producer['returncode'] == 0 and
             json.loads(producer['stdout']) == row['result'], 'producer association')
        need(checker['script'] == 'verify_bounded_certificate.py' and checker['returncode'] == 0 and
             checker['input'] == dict(**row['input'], result=row['result']) and
             json.loads(checker['stdout']) == row['verification'], 'verifier association')
    need(capture['summary'] == summary(capture['records'], capture['corruptions'], capture['events']), 'summary conservation')
    need(capture['summary']['construction_steps'] == sum(r['result']['ledger']['steps'] for r in capture['records']), 'work conservation')
    verifiers = [e for e in capture['events'] if e['script'].startswith('verify')]
    need(capture['summary']['independent_reserved_steps'] == sum(e['allowance'] for e in verifiers) <= RUN_LIMITS['independent_reserved_steps'], 'verification conservation')
    for event in verifiers:
        if event['returncode']:
            try:
                verify(event['input'])
            except (ValueError, KeyError, TypeError):
                continue
            raise ValueError('accepted corruption')
    rejected = capture['events'][2*len(capture['records']):]
    need(len(rejected) == len(capture['corruptions']) == 10 and all(e['returncode'] != 0 for e in rejected), 'corruption inventory')
    need(capture['costs']['construction_cli_ns'] == sum(e['elapsed_ns'] for e in capture['events'] if e['script'].startswith('construct')) and
         capture['costs']['independent_cli_ns'] == sum(e['elapsed_ns'] for e in verifiers), 'phase time conservation')
    need(capture['summary']['cli_calls'] <= RUN_LIMITS['cli_calls'] and
         capture['summary']['construction_steps'] <= RUN_LIMITS['construction_steps'] and
         capture['child_peak_rss_bytes'] <= RUN_LIMITS['observed_rss_bytes'], 'shared capture limits')
    need(capture['enclosing_ns'] <= RUN_LIMITS['seconds']*10**9, 'duration')
    return capture['summary']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'run', 'verify'])
    action = parser.parse_args().action
    if action == 'freeze':
        with FREEZE.open('x') as stream:
            json.dump(identity(), stream, sort_keys=True, indent=2)
        print(sha(FREEZE))
    elif action == 'run':
        run()
    else:
        print(json.dumps(verify_capture(), sort_keys=True))


if __name__ == '__main__':
    main()
