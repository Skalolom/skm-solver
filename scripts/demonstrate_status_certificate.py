#!/usr/bin/env python3
"""Freeze, capture and independently replay ticket-69 research evidence."""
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

from construct_status_certificate import LIMITS
from replay_certified_gap import ROOT, dependencies, digest, need, read, sha

STEM = 'status-certificate-construction-v1'
DIRECTORY = ROOT/'docs/benchmarks'
FREEZE = DIRECTORY/(STEM+'-frozen.json')
CAPTURE = DIRECTORY/(STEM+'.json')
JOURNAL = DIRECTORY/(STEM+'-journal.jsonl')
RUN_LIMITS = dict(construction_calls=64, construction_steps=128_000_000,
                  control_reserved_steps=4096,
                  independent_reserved_steps=64_000_000, cli_calls=128,
                  seconds=120, observed_rss_bytes=512*1024**2, retries=0)
SOURCES = ['scripts/construct_status_certificate.py', 'scripts/verify_status_certificate.py',
           'scripts/demonstrate_status_certificate.py', 'scripts/test_status_certificate.py',
           'scripts/certified_gap.py', 'scripts/verify_certified_gap.py', 'scripts/replay_certified_gap.py',
           'docs/status-certificate-construction.md']


def h(v):
    return float(v).hex()


def cases():
    base = dict(model=dict(revision='status-demo-1', sense='min', offset=h(5),
        c=list(map(h, [1, 1, 0, -1])),
        rows=[dict(a=[[0, h(3)], [1, h(1)], [2, h(1)]], lower=h(1), upper=h(6))],
        bounds=[[None, h(-1)], [None, h(0)], [h(2), h(2)], [None, None]]),
        request=dict(claim='Infeasible', confidence='Unknown', mapping='Original'))
    output = []
    def add(name, value, status, reference, steps=2_000_000):
        output.append(dict(name=name, input=copy.deepcopy(value), expected=status,
                           reference=reference, steps=steps))
    add('mixed-farkas', base, 'Infeasible',
        'Lower row requires activity>=1; x<=-1,z<=0,f=2 imply activity<=-1. Free w cannot repair this. Half the lower row plus 3/2 x-upper, 1/2 z-upper and 1/2 f-equality cancels to 0<=-1.')
    ray = copy.deepcopy(base)
    ray['model'].update(c=list(map(h, [0, -1, 0, 0])),
        bounds=[[None, None], [h(0), None], [h(2), h(2)], [h(-1), h(4)]])
    ray['request']['claim'] = 'Unbounded'
    add('mixed-ray', ray, 'Unbounded',
        'Start x=0,z=0,f=2,w=0 gives row activity 2 in [1,6]. Direction (-1/3,1,0,0) preserves row activity, respects every bound and has min slope -1.')
    value = copy.deepcopy(base)
    value['model'].update(c=[h(0)], offset=h(0), bounds=[[None, None]], rows=[
        dict(a=[[0, h(1)]], lower=h(1), upper=h(1)),
        dict(a=[[0, h(1)]], lower=h(2), upper=h(2))])
    add('inconsistent-equalities', value, 'Infeasible', 'Subtract x=2 from x=1: 0=-1; free equality multipliers (1,-1).')
    value['model'].update(rows=[], bounds=[[h(2), h(1)]])
    add('crossed-variable-bound', value, 'Infeasible', 'x>=2 and x<=1 imply 0<=-1.')
    value['model'].update(bounds=[[None, None]], rows=[dict(a=[[0, h(1)]], lower=h(2), upper=h(1))])
    add('crossed-row-bound', value, 'Infeasible', 'Row lower 2 exceeds row upper 1.')
    value['model']['rows'] = [dict(a=[], lower=h(1), upper=None)]
    add('empty-row-contradiction', value, 'Infeasible', 'Empty row requires 0>=1.')
    for name, bound, cost, sense, reference in [
        ('free-ray', [None, None], 1, 'min', 'Start 0, ray -1: free coordinate, min slope -1.'),
        ('lower-only-ray', [h(2), None], -1, 'min', 'Start 2, ray +1 preserves lower bound and improves objective.'),
        ('upper-only-max-ray', [None, h(4)], -1, 'max', 'Start 0, ray -1 preserves upper bound and increases original max objective.'),
        ('fixed-no-ray', [h(2), h(2)], -1, 'min', 'Only x=2 is feasible; recession d=0 cannot improve.'),
        ('two-sided-no-ray', [h(-1), h(4)], -1, 'min', 'Finite bounds force recession d=0; optimum exists but is outside this status constructor.')]:
        value = copy.deepcopy(base)
        value['model'].update(c=[h(cost)], offset=h(7), sense=sense, rows=[], bounds=[bound])
        value['request']['claim'] = 'Unbounded'
        add(name, value, 'Inconclusive' if 'no-ray' in name else 'Unbounded', reference)
    value = copy.deepcopy(base)
    value['request']['claim'] = 'Unbounded'
    add('descent-without-start', value, 'Inconclusive',
        'Free w can descend forever but no original feasible point exists (same mixed contradiction). A ray alone is insufficient.')
    value = copy.deepcopy(ray)
    value['request']['claim'] = 'Infeasible'
    add('feasible-not-farkas', value, 'Inconclusive', 'Explicit feasible point (0,0,2,0) rules out any Farkas contradiction.')
    for name, coefficient, lower, upper, cost in [
        ('third', 3., 1., 2., 1.), ('subnormal', 3*2.**-1074, 2.**-1074, 2*2.**-1074, 2.**-1074),
        ('decimal-bits', .3, .1, .2, 1.)]:
        value = copy.deepcopy(base)
        value['model'].update(c=[h(0)], offset=h(0), bounds=[[None, h(0)]],
            rows=[dict(a=[[0, h(coefficient)]], lower=h(lower), upper=h(upper))])
        add(name+'-farkas', value, 'Infeasible', 'Positive original coefficient and lower RHS force x>0, contradicting x<=0. Use exact supplied binary64 values, not decimal ideals.')
        value['model'].update(c=[h(0), h(-cost)], bounds=[[None, None], [None, None]])
        value['request']['claim'] = 'Unbounded'
        add(name+'-ray', value, 'Unbounded', 'Start (lower/coefficient,0), ray (0,1/cost); row activity is constant, min slope -1. Exact ratio is 1/3 for third/subnormal; decimal case uses supplied bits.')
    value = copy.deepcopy(ray)
    value['model'].update(sense='max', c=list(map(h, [0, 1, 0, 0])), offset=h(-5))
    add('mixed-max-ray', value, 'Unbounded', 'Same explicit start/ray as mixed-ray; original max slope +1, exact negation gives min slope -1.')
    value = copy.deepcopy(base)
    value['model']['rows'] *= 2
    add('duplicate-row-farkas', value, 'Infeasible', 'Duplicate rows change no feasible point; same mixed contradiction.')
    value = copy.deepcopy(base)
    order = [3, 2, 1, 0]
    value['model']['c'] = [base['model']['c'][i] for i in order]
    value['model']['bounds'] = [base['model']['bounds'][i] for i in order]
    value['model']['rows'][0]['a'] = sorted([[order.index(i), v] for i, v in base['model']['rows'][0]['a']])
    add('original-column-permutation', value, 'Infeasible', 'Exact original column reversal preserves the worked mixed contradiction; no adapter is used.')
    value = copy.deepcopy(base)
    value['model'].update(c=list(map(h, [0, 0, -1])), offset=h(0), bounds=[[None, None]]*3, rows=[
        dict(a=[[0, h(1)], [1, h(1)]], lower=h(1), upper=h(1)),
        dict(a=[[0, h(1)], [1, h(1+2**-45)]], lower=h(1), upper=h(1))])
    value['request']['claim'] = 'Unbounded'
    add('near-singular-exact-ray', value, 'Unbounded', 'Subtract equations: y=0,x=1. Free z has ray +1, objective -z. Exact elimination has no numerical small-pivot filter.')
    value = copy.deepcopy(ray)
    value['model']['c'].append(h(0))
    value['model']['bounds'].append([h(0), h(0)])
    add('existing-ray-beyond-prefix', value, 'Inconclusive', 'Append fixed v=0 to mixed-ray: explicit start/ray extended by zero still prove unboundedness, but finite lexicographic search cannot find them in the shared prefix.')
    for confidence in ('Fixed', 'Box'):
        value = copy.deepcopy(base)
        value['request']['confidence'] = confidence
        if confidence == 'Box':
            value['request']['box'] = dict(c=[h(.125)]*4, offset=[h(.125)], row_lower=[h(.125)],
                row_upper=[h(.125)], lower=[h(.125)]*4, upper=[h(.125)]*4, coefficients=[])
        add(confidence+'-confidence', value, 'Infeasible', 'Same nominal mixed contradiction; Fixed is conditional, Box is Unsupported as source authority, not a whole-box theorem.')
    for adapter in ('Scaled', 'Permuted', 'FixedEliminated'):
        value = copy.deepcopy(base)
        value['request']['mapping'] = adapter
        add('unsupported-'+adapter, value, 'Invalid', 'No transformation proof adapter is supported.')
    value = copy.deepcopy(base)
    value['request']['confidence'] = 'Box'
    add('missing-box', value, 'Invalid', 'Malformed Box declaration refuses without status authority.')
    add('shared-work-refusal', base, 'ResourceLimit', '100 steps cannot complete preparation; no retry or budget reset.', steps=100)
    add('zero-work-refusal', base, 'ResourceLimit', 'Zero steps refuse before hashing; independent boundary reports unbound resource diagnostic only, no model status authority.', steps=0)
    value = copy.deepcopy(base)
    value['model'].update(c=[h(-1)]*65, rows=[], bounds=[[None, None]]*65)
    add('beyond-64-refusal', value, 'ResourceLimit', 'A free coordinate gives an obvious ray, but dimension 65 exceeds the declared small construction domain.')
    return output


def corruptions(records):
    by_name = {row['name']: dict(**row['input'], result=row['result']) for row in records}
    output = []
    def add(name, source, mutate, rebind=False):
        value = copy.deepcopy(by_name[source])
        mutate(value)
        if rebind:
            result, model = value['result'], value['model']
            packet = result['certificate']['packet']
            need(model['sense'] == 'min', 'rebound corruption model sense')
            result.update(model_sha256=digest(model), request_sha256=digest(value['request']))
            packet['model_sha256'] = digest(model)
            result['certificate']['normalized_result'].update(model_sha256=digest(model), packet_sha256=digest(packet))
        output.append(dict(name=name, input=value))
    for name, section, key, replacement in [
        ('stale-revision', 'model', 'revision', 'stale'), ('stale-objective', 'model', 'offset', h(9)),
        ('stale-sense', 'model', 'sense', 'max'), ('stale-confidence', 'request', 'confidence', 'Fixed'),
        ('stale-mapping', 'request', 'mapping', 'Scaled'), ('false-scope', 'result', 'scope', 'MILP'),
        ('false-gap', 'result', 'gap', '-1'), ('false-status', 'result', 'status', 'Unbounded')]:
        add(name, 'mixed-farkas', lambda v, s=section, k=key, r=replacement: v[s].__setitem__(k, r))
    def packet(v):
        return v['result']['certificate']['packet']
    add('negative-inequality-multiplier', 'mixed-farkas', lambda v: packet(v)['y'].__setitem__(1, '-1/2'), True)
    add('tiny-nonzero-farkas-residual', 'mixed-farkas',
        lambda v: v['model']['rows'][0]['a'].append([3, h(2.**-1074)]), True)
    add('wrong-free-equality-sign', 'inconsistent-equalities', lambda v: packet(v)['y'].__setitem__(1, '1'), True)
    add('missing-feasible-start', 'mixed-ray', lambda v: packet(v).pop('x'), True)
    add('infeasible-start', 'mixed-ray', lambda v: packet(v)['x'].__setitem__(2, '0'), True)
    add('fixed-bound-ray', 'mixed-ray', lambda v: packet(v)['d'].__setitem__(2, '1'), True)
    add('two-sided-bound-ray', 'mixed-ray', lambda v: packet(v)['d'].__setitem__(3, '1'), True)
    add('row-violating-descent', 'mixed-ray', lambda v: packet(v)['d'].__setitem__(0, '0'), True)
    add('nonnegative-objective-slope', 'mixed-ray', lambda v: packet(v)['d'].__setitem__(1, '-1'), True)
    add('rebound-tiny-objective', 'mixed-ray', lambda v: v['model']['c'].__setitem__(1, h(2.**-1074)), True)
    add('rebound-finite-bound', 'mixed-ray', lambda v: v['model']['bounds'].__setitem__(1, [h(0), h(1)]), True)
    add('rebound-unsupported-adapter', 'mixed-ray', lambda v: v['request'].__setitem__('mapping', 'Scaled'), True)
    add('box-whole-source-authority', 'Box-confidence', lambda v: v['result'].__setitem__('source_confidence', 'WholeBox'))
    return output


def identity():
    historical = {str(p.relative_to(ROOT)): sha(p) for p in DIRECTORY.iterdir()
                  if p.is_file() and not p.name.startswith(STEM)}
    operational = {str(p.relative_to(ROOT)): sha(p) for p in ROOT.glob('src/**/*.rs')}
    operational.update({p: sha(ROOT/p) for p in ('Cargo.toml', 'Cargo.lock', '.scratch/sparse-milp-solver/spec.md')})
    operational.update({str(p.relative_to(ROOT)): sha(p) for p in ROOT.glob('docs/adr/*.md')})
    authorities = ['.scratch/sparse-milp-solver/issues/66-decide-whether-to-seek-architectural-adoption.md',
                   '.scratch/sparse-milp-solver/issues/67-correct-the-uncertified-gap-reporting-boundary.md']
    return dict(version=STEM, review_base='f598dda14ea47864f18c23bf69d50c7318120f5d',
        source_sha256={p: sha(ROOT/p) for p in SOURCES}, operational_sha256=operational,
        authority_sha256={p: sha(ROOT/p) for p in authorities}, historical_sha256=historical,
        dependencies=dependencies(), python=sys.version, executable=sys.executable,
        executable_sha256=sha(pathlib.Path(sys.executable)), construction_limits=LIMITS,
        run_limits=RUN_LIMITS, cohort_sha256=digest(cases()),
        changes=dict(acceptance='Construct Farkas or feasible-start/ray then unchanged ticket-67 exact status checking',
            arithmetic='Exact original-bit conic basic-column search and reconstruction; Python int/Fraction shared trust',
            confidence='Unknown nominal; Fixed conditional; Box source Unsupported',
            representations='Original binary64 model/request; rational packet and fully bound status result',
            transformations='Split variables/slacks/free multipliers reconstructed and independently checked on original sides; exact max sign negation',
            mappings='Original only; unsupported adapters refuse', declarations='Full model/request identity and finite shared limits',
            source_build='Separate stdlib research CLIs; no Rust/Cargo/spec/ADR/operational policy changes',
            domain='Small LP status witnesses; general sparse breadth, MILP status and basis-answer availability unproved'),
        retained='110+30 requests, 206 declines, both partners, configurations, declarations, controls and failures pinned through replacement-disposition-v1.json and all historical artifacts; planning blocked; no adoption')


def summary(records, probes, events):
    return dict(cases=len(records), statuses=dict(collections.Counter(r['result']['status'] for r in records)),
        construction_steps=sum(r['result']['ledger']['steps'] for r in records),
        control_reserved_steps=sum(r['result']['ledger']['control_reserved_steps'] for r in records),
        basis_attempts=sum(r['result']['ledger']['basis_attempts'] for r in records),
        singular_attempts=sum(r['result']['ledger']['singular_attempts'] for r in records),
        final_checks=sum(r['result']['ledger']['final_checks'] for r in records), corruptions_rejected=len(probes),
        independent_reserved_steps=sum(e['allowance'] for e in events if e['script'].startswith('verify')),
        cli_calls=len(events), supported_basis_answers=0, original_declines_resolved=[], planning=False, adoption=False)


def run():
    need(read(FREEZE) == identity(), 'freeze mismatch')
    need(not CAPTURE.exists(), 'immutable capture already exists')
    start = time.monotonic_ns()
    # Exclusive attempt acquisition: failed, discarded or concurrent attempts
    # cannot silently obtain a new cohort allowance.
    with JOURNAL.open('x') as stream:
        stream.write(json.dumps(dict(type='start', freeze_sha256=sha(FREEZE)))+'\n')
    events, records, launches = [], [], []
    def append(event):
        with JOURNAL.open('a') as stream:
            stream.write(json.dumps(event, sort_keys=True)+'\n')
    def call(script, value, allowance):
        need(len(events) < RUN_LIMITS['cli_calls'], 'shared calls')
        remaining = RUN_LIMITS['seconds']-(time.monotonic_ns()-start)/1e9
        need(remaining > 0, 'shared elapsed time')
        if script.startswith('verify'):
            used = sum(e['allowance'] for e in events if e['script'].startswith('verify'))
            need(used+allowance <= RUN_LIMITS['independent_reserved_steps'], 'shared independent allowance')
        else:
            need(sum(e['script'].startswith('construct') for e in events) < RUN_LIMITS['construction_calls'], 'construction calls')
            need(sum(r['result']['ledger']['steps'] for r in records)+allowance <= RUN_LIMITS['construction_steps'], 'shared construction allowance')
        launch = dict(script=script, input=value, allowance=allowance, index=len(launches))
        launches.append(launch)
        append(dict(type='launch', **launch))
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'input.json'
            path.write_text(json.dumps(value))
            before = time.monotonic_ns()
            try:
                process = subprocess.run([sys.executable, str(ROOT/'scripts'/script), str(path), '--steps', str(allowance)],
                    capture_output=True, text=True, timeout=min(20, remaining))
                event = dict(script=script, input=value, allowance=allowance, returncode=process.returncode,
                             stdout=process.stdout, stderr=process.stderr, elapsed_ns=time.monotonic_ns()-before)
            except subprocess.TimeoutExpired as error:
                event = dict(script=script, input=value, allowance=allowance, returncode='Timeout',
                    stdout=str(error.stdout), stderr=str(error.stderr), elapsed_ns=time.monotonic_ns()-before)
            except OSError as error:
                event = dict(script=script, input=value, allowance=allowance, returncode='LaunchError',
                             stdout='', stderr=str(error), elapsed_ns=time.monotonic_ns()-before)
            events.append(event)
            append(dict(type='invocation', **event))
            return event
    try:
        for fixture in cases():
            made = call('construct_status_certificate.py', fixture['input'], fixture['steps'])
            need(made['returncode'] == 0, 'constructor failed')
            result = json.loads(made['stdout'])
            checked = call('verify_status_certificate.py', dict(**fixture['input'], result=result), 1_000_000)
            need(checked['returncode'] == 0, 'independent verification failed')
            row = dict(**fixture, result=result, verification=json.loads(checked['stdout']))
            records.append(row)
            append(dict(type='record', row=row))
            need(result['status'] == fixture['expected'], 'unexpected fixture conclusion: '+fixture['name'])
        probes = corruptions(records)
        for probe in probes:
            event = call('verify_status_certificate.py', probe['input'], 1_000_000)
            need(type(event['returncode']) is int and event['returncode'] != 0, 'corruption accepted or timed out: '+probe['name'])
        # macOS ru_maxrss is bytes; no cross-platform memory claim is made.
        rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        need(sys.platform == 'darwin', 'RSS platform units')
        need(rss <= RUN_LIMITS['observed_rss_bytes'], 'observed child RSS limit')
        elapsed = time.monotonic_ns()-start
        need(elapsed <= RUN_LIMITS['seconds']*10**9, 'shared elapsed limit')
        capture = dict(version=STEM, freeze_sha256=sha(FREEZE), records=records, corruptions=probes, events=events,
            summary=summary(records, probes, events), enclosing_ns=elapsed, child_peak_rss_bytes=rss,
            costs=dict(construction_cli_ns=sum(e['elapsed_ns'] for e in events if e['script'].startswith('construct')),
                       independent_cli_ns=sum(e['elapsed_ns'] for e in events if e['script'].startswith('verify')),
                       offline_references='Worked original-model arguments in each fixture; no imported operational answers',
                       numerical_search='No numerical phase; all candidate search/reconstruction exact and charged',
                       backend_fill='Unavailable; no sparse backend used', hard_memory='Unavailable',
                       phase_wall_times='Unavailable; cumulative logical phase steps recorded',
                       historical_development_aggregate='Unavailable; not zero'))
        with CAPTURE.open('x') as stream:
            json.dump(capture, stream, sort_keys=True, indent=2)
        append(dict(type='complete', capture_sha256=sha(CAPTURE), enclosing_ns=elapsed))
        print(json.dumps(capture['summary'], sort_keys=True))
    except Exception as error:
        append(dict(type='failed', reason=str(error), elapsed_ns=time.monotonic_ns()-start,
                    calls=len(launches), terminal_invocations=len(events),
                    construction_reserved_steps=sum(e['allowance'] for e in launches if e['script'].startswith('construct')),
                    independent_reserved_steps=sum(e['allowance'] for e in launches if e['script'].startswith('verify')),
                    construction_steps_completed=sum(r['result']['ledger']['steps'] for r in records),
                    unparsed_failed_work='Unavailable; invocation allowance reserved, no retry'))
        raise


def verify_capture():
    from verify_status_certificate import verify
    need(read(FREEZE) == identity(), 'frozen identity mismatch')
    capture = read(CAPTURE)
    need(capture['freeze_sha256'] == sha(FREEZE) and capture['version'] == STEM, 'capture identity')
    journal = [json.loads(line) for line in JOURNAL.read_text().splitlines()]
    need(journal[0] == dict(type='start', freeze_sha256=sha(FREEZE)), 'attempt identity')
    need(journal[-1] == dict(type='complete', capture_sha256=sha(CAPTURE), enclosing_ns=capture['enclosing_ns']), 'terminal binding')
    need([e for e in journal if e['type'] == 'invocation'] == [dict(type='invocation', **e) for e in capture['events']], 'invocation journal')
    need([e for e in journal if e['type'] == 'launch'] == [
        dict(type='launch', script=e['script'], input=e['input'], allowance=e['allowance'], index=i)
        for i, e in enumerate(capture['events'])], 'durable launch reservations')
    fixtures = cases()
    need(len(fixtures) == len(capture['records']), 'cohort count')
    need([e['row'] for e in journal if e['type'] == 'record'] == capture['records'], 'record journal')
    for i, (fixture, row) in enumerate(zip(fixtures, capture['records'])):
        need(all(row[k] == v for k, v in fixture.items()), 'case/reference binding')
        result = row['result']
        need(result['status'] == fixture['expected'], 'wrong original-model conclusion')
        record = dict(**row['input'], result=result)
        need(verify(record) == row['verification'], 'independent original-side replay')
        made, checked = capture['events'][2*i:2*i+2]
        need(made['script'] == 'construct_status_certificate.py' and made['input'] == row['input'] and
             made['allowance'] == row['steps'] and made['returncode'] == 0 and json.loads(made['stdout']) == result, 'construction association')
        need(checked['script'] == 'verify_status_certificate.py' and checked['input'] == record and
             checked['allowance'] == 1_000_000 and checked['returncode'] == 0 and
             json.loads(checked['stdout']) == row['verification'], 'verification association')
        ledger = result['ledger']
        need(ledger['steps'] <= ledger['limit'] == row['steps'] and
             ledger['basis_attempts'] <= LIMITS['attempts'] and ledger['peak_bits'] <= LIMITS['bits'], 'request limits')
    probes = corruptions(capture['records'])
    need(capture['corruptions'] == probes, 'corruption inventory')
    rejected = capture['events'][2*len(fixtures):]
    need(len(probes) == len(rejected), 'corruption count')
    for probe, event in zip(probes, rejected):
        need(event['script'] == 'verify_status_certificate.py' and event['input'] == probe['input'] and
             event['allowance'] == 1_000_000 and type(event['returncode']) is int and event['returncode'] != 0, 'corruption association')
        try:
            verify(probe['input'])
        except (ValueError, KeyError, TypeError):
            continue
        raise ValueError('corruption accepted: '+probe['name'])
    expected = summary(capture['records'], probes, capture['events'])
    need(capture['summary'] == expected, 'summary conservation')
    need(expected['cases'] <= RUN_LIMITS['construction_calls'] and expected['cli_calls'] <= RUN_LIMITS['cli_calls'] and
         expected['construction_steps'] <= RUN_LIMITS['construction_steps'] and
         expected['control_reserved_steps'] <= RUN_LIMITS['control_reserved_steps'] and
         expected['independent_reserved_steps'] <= RUN_LIMITS['independent_reserved_steps'], 'shared run limits')
    for prefix, key in [('construct', 'construction_cli_ns'), ('verify', 'independent_cli_ns')]:
        need(capture['costs'][key] == sum(e['elapsed_ns'] for e in capture['events'] if e['script'].startswith(prefix)), 'time conservation')
    need(capture['enclosing_ns'] <= RUN_LIMITS['seconds']*10**9 and
         capture['child_peak_rss_bytes'] <= RUN_LIMITS['observed_rss_bytes'], 'elapsed/RSS limits')
    return expected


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
