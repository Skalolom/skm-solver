#!/usr/bin/env python3
"""Ticket 67: immutable freeze, finite public-boundary replay and verification.

No construction, numerical solve or operational policy is changed. Failed and
packetless historical attempts are inventoried, never silently retried. Each
public invocation gets a separate declared checking allowance, not a refreshed
historical trial allowance. Independent reference work is charged separately.
"""
import argparse
import collections
import copy
import hashlib
import json
import lzma
import pathlib
import platform
import resource
import subprocess
import sys
import sysconfig
import tempfile
import time

sys.set_int_max_str_digits(10000)

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIRECTORY = ROOT/'docs/benchmarks'
STEM = 'certified-gap-correction-v3'
FROZEN = DIRECTORY/(STEM+'-frozen.json')
OUTPUT = DIRECTORY/(STEM+'.json.xz')
COST = DIRECTORY/(STEM+'-cost.json')
ATTEMPT = DIRECTORY/(STEM+'-attempt.json')
PROGRESS = DIRECTORY/(STEM+'-progress.jsonl')
STARTED = DIRECTORY/(STEM+'-started.json')
INVOCATIONS = DIRECTORY/(STEM+'-invocations.jsonl')
VERSION = 'rational-original-model-witness-v2'
MAX_CALLS = 512


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024*1024):
            h.update(block)
    return h.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def read(path):
    with (lzma.open(path, 'rb') if path.suffix == '.xz' else path.open('rb')) as stream:
        raw = stream.read(256*1024**2+1)
    need(len(raw) <= 256*1024**2, 'capture decode cap')
    return json.loads(raw)


def dependencies():
    """Pin pure stdlib plus the native runtime's actual linked-library closure."""
    stdlib = pathlib.Path(sysconfig.get_path('stdlib')).resolve()
    files = {p.resolve() for p in stdlib.rglob('*.py')
             if 'site-packages' not in p.parts and '__pycache__' not in p.parts}
    native = {p.resolve() for p in stdlib.rglob('*.so') if 'site-packages' not in p.parts}
    native.add(pathlib.Path(sys.executable).resolve())
    files.update(native)
    links = {}
    pending = list(native)
    while pending:
        binary = pending.pop()
        listing = subprocess.check_output(['/usr/bin/otool', '-L', str(binary)], text=True)
        declared = [line.strip().split(' (compatibility')[0] for line in listing.splitlines()[1:]]
        links[str(binary)] = declared
        for declared_path in declared:
            candidate = pathlib.Path(declared_path.replace('@loader_path', str(binary.parent)))
            if candidate.is_absolute() and candidate.is_file():
                candidate = candidate.resolve()
                if candidate not in files:
                    files.add(candidate)
                    pending.append(candidate)
            else:
                need(declared_path.startswith(('/usr/lib/', '/System/Library/')),
                     'unresolved non-system native dependency')
    return dict(file_sha256={str(p): sha(p) for p in sorted(files)}, native_links=links,
        system_shared_cache='System dylibs absent as files are bound by recorded native link names and macOS kernel/build identity',
        platform_uname=list(platform.uname()), otool_sha256=sha(pathlib.Path('/usr/bin/otool')))


def identity():
    sources = sorted(set(ROOT.glob('scripts/*.py')) | set(ROOT.glob('src/**/*.rs')) |
                     {ROOT/'Cargo.toml', ROOT/'Cargo.lock'})
    authorities = sorted(p for p in DIRECTORY.iterdir() if p.is_file() and
                         not p.name.startswith(STEM))
    # Pin every original successful/failed capture and prior freeze, including
    # the negative rounded-third output and unavailable failed-launch costs.
    return dict(version=STEM, review_base='ec30bfdef94bbdaef2d0f50fd7d4c344e9c5d408',
        source_sha256={str(p.relative_to(ROOT)): sha(p) for p in sources},
        historical_sha256={str(p.relative_to(ROOT)): sha(p) for p in authorities},
        python=sys.version, executable=sys.executable,
        executable_sha256=sha(pathlib.Path(sys.executable)), platform=platform.platform(),
        machine=platform.machine(), dependencies=dependencies(),
        dependency_trust='Python integer/Fraction shared trust; no new Rust dependencies',
        changes=dict(acceptance_status='Same exact status predicates; gap publication additionally requires primal feasibility; bind complete result to model/packet',
            confidence='Unchanged Unknown nominal/Fixed conditional/Box unsupported; bind entire declaration digest',
            arithmetic='Same exact rational operations and supplied binary64 bits; two hash operations plus serialized 64-byte blocks charged',
            representations='Distinct v2 packet/result version; canonical binary64 models and rational witnesses unchanged; omit candidate differences',
            transformations='None; no new transformed equations', mappings='Original only, unchanged',
            configuration_declarations='Same limits and declaration semantics; complete packet digest added',
            source_build='New versioned producer, independent verifier and replay CLI; historical source untouched',
            intended_supported_domain='General sparse LP intention unchanged; research min-only checker; no new construction; square equality constructor unchanged',
            complete_budgets='Fresh correction checking only; historical construction/proof/failed/offline allowances and unavailable costs retained'),
        limits=dict(calls=MAX_CALLS, per_checker_steps=2_000_000, per_independent_reserved_steps=2_000_000,
            shared_checker_steps=2*MAX_CALLS*2_000_000, shared_independent_reserved_steps=2*MAX_CALLS*2_000_000,
            combined_attempt_calls=2*MAX_CALLS,
            bits=16384, input_bytes=20*1024**2, capture_bytes=256*1024**2,
            logical_payload_bytes=256*1024**2, worker_seconds=600, enclosing_seconds=1800,
            sampled_rss_stop_bytes=1024**3, rss_interval_seconds=.05, workers=1, retries=0,
            prior_failed_replay=prior_failed_work()),
        operational_nonimpact=dict(changed_sources=[], affected_cases=[],
            proof='All Rust source/Cargo identities and historical operational policies unchanged. New v2 research CLIs have no call path from basis readiness/lifecycle/whole-box code. Both directions remain in the 140-case replay.',
            accuracy='forward (0,1e-10], backward [0,1e-12]; zero backward valid, zero forward invalid; original/intermediate coordinate bounds unchanged',
            confidence='Unknown nominal; Fixed conditional; Box unproved, no corner-sampling theorem',
            retained='combined-comparison-rounded-v1; faer 0.24.4 provisional; eta cap 8 experimental; LP planning blocked; no adoption'))


def cases():
    old = read(DIRECTORY/'replacement-experiment-v2.json.xz')
    audit = read(DIRECTORY/'replacement-independent-challenge-v2.json.xz')
    disposition = read(DIRECTORY/'replacement-disposition-v1.json')
    output = []
    for i, row in enumerate(old['records']):
        a = row['attempt']
        output.append(dict(name='request-'+row['identity'], source=f'replacement-experiment-v2:records[{i}]',
            identity=row['identity'], partner_identity=row['partner_identity'], request=row['request'],
            original_record_sha256=digest(row), original_status=a['status'],
            input=dict(model=a['model'], packet=a['packet']) if a['packet'] else None,
            original_result=a['result'], original_failed_work=a['construction'] if not a['packet'] else None))
    for name, row in old['controls'].items():
        output.append(dict(name='control-'+name, source='replacement-experiment-v2:controls.'+name,
            input=row['input'], original_result=row['result'], original_status=row['result']['status']))
    for i, row in enumerate(old['singular_constructions']):
        output.append(dict(name='singular-'+str(i), source=f'replacement-experiment-v2:singular_constructions[{i}]',
            input=None, original_result=None, original_status=row['status'], original_failed_work=row))
    for i, row in enumerate(audit['boundary_probes']):
        output.append(dict(name='probe-'+row['name'], source=f'replacement-independent-challenge-v2:boundary_probes[{i}]',
            input=row['input'], original_result=row['result'], original_status=row['result']['status'],
            original_steps=row['steps']))
    need(len(old['records']) == 140 and len(old['controls']) == 21 and
         len(old['singular_constructions']) == 2 and len(audit['boundary_probes']) == 52, 'historical cohort counts')
    for name, changes, status, gap, expectation in [
        ('zero-gap', dict(claim='Gap', x=['0'], y=['1'], gap_limit='0'), 'Gap', '0',
         'min x with x>=0: feasible x=0 and lower multiplier 1 give both bounds zero'),
        ('both-bounds-missing', dict(x=['1/4'], y=['1/3']), 'Inconclusive', None,
         '3*x=1 violated and c+3*y=2, so neither bound exists'),
        ('large-unused-ray', dict(d=[str(2**16383)]), 'Optimal', '0',
         '3*x=1, min x has optimum 1/3; d is irrelevant to an Optimal claim'),
        ('malformed-vector', dict(d=['0']*10000), 'Invalid', None,
         'one variable requires a one-entry direction vector')]:
        base = old['controls']['bounded-gap' if name == 'zero-gap' else 'rational-third']['input']
        value = copy.deepcopy(base)
        value['packet'].update(changes)
        output.append(dict(name='new-'+name, source='independently-worked-control',
            input=value, original_result=dict(gap=gap), original_status=status,
            independent_expectation=expectation))
    return output, dict(inventory=old['inventory'], request_associations=disposition['request_associations'],
        replay_authorities=disposition['replay_authorities'], controls=disposition['controls'],
        original_failures='All original freezes/captures pinned by historical_sha256; packetless cases retained without construction retry')


def migrated(value):
    result = copy.deepcopy(value)
    # Only the old witness protocol is migrated. Wrong-proposal corruption
    # remains wrong, rather than being silently repaired by the harness.
    if result['packet']['version'] == 'rational-original-model-witness-v1':
        result['packet']['version'] = VERSION
    return result


def summarize(complete, events, invocations):
    producers = [v for v in invocations if v['script'] == 'certified_gap.py']
    verifiers = [v for v in invocations if v['script'] == 'verify_certified_gap.py']
    return dict(inventoried=len(complete), requests=140, original=110, additional=30, declines=206,
        new_controls=4,
        statuses=dict(collections.Counter(r.get('producer', {}).get('result', {}).get('status', r['original_status']) for r in complete)),
        changed_gaps=[r['name'] for r in complete if r.get('gap_changed')],
        corruptions_rejected=sum(e['phase'] == 'Corruption' for e in events),
        calls=len(invocations), checker_steps=sum(v['result']['ledger']['steps'] for v in producers),
        independent_reserved_steps=sum(v['allowance'] for v in verifiers),
        new_supported_basis_answers=0, original_declines_resolved=[], operational_changes=[],
        lp_engine_planning=False, architectural_adoption=False, numerical_solves=0, construction_steps=0)


def prior_failed_work():
    prefix = DIRECTORY/'certified-gap-correction-v2'
    attempt = read(prefix.with_name(prefix.name+'-attempt.json'))
    calls = [json.loads(line) for line in prefix.with_name(prefix.name+'-invocations.jsonl').read_text().splitlines()]
    return dict(calls=len(calls), checker_steps=sum(json.loads(v['stdout'])['ledger']['steps']
        for v in calls if v['script'] == 'certified_gap.py'),
        independent_reserved_steps=sum(v['allowance'] for v in calls if v['script'] == 'verify_certified_gap.py'),
        enclosing_ns=attempt['enclosing_ns'], sampled_worker_rss_bytes=attempt['sampled_worker_rss_bytes'],
        phase_ns=sum(v['elapsed_ns'] for v in calls),
        unassigned_ns=attempt['enclosing_ns']-sum(v['elapsed_ns'] for v in calls),
        unavailable='Failed worker self-RSS and unassigned phase breakdown; v1 unexecuted freeze/setup time unavailable',
        failure='Harness incorrectly expected only rounded-third to lose its gap; small-primal-residual is affected too. Raw output and partial checkpoints retained. Dependency roots expanded from a fixed subset to all stdlib native modules.')


def worker():
    need(identity() == read(FROZEN), 'changed pre-run freeze')
    need(not any(p.exists() for p in (ATTEMPT, OUTPUT, COST, PROGRESS, INVOCATIONS)),
         'no direct worker overwrite or retry')
    with STARTED.open('x') as marker:
        json.dump(dict(started_ns=time.time_ns(), frozen_sha256=sha(FROZEN)), marker)
    start = time.monotonic_ns()
    rows, inventory = cases()
    calls = checker_steps = independent_reserved = 0
    producer_ns = verifier_ns = 0
    events = []
    invocations = []

    def checkpoint(row):
        with PROGRESS.open('a') as stream:
            stream.write(json.dumps(row, sort_keys=True)+'\n')
        events.append(row)

    def invoke(script, value, steps=2_000_000, reject=False):
        nonlocal calls, checker_steps, independent_reserved, producer_ns, verifier_ns
        calls += 1
        need(calls <= MAX_CALLS, 'shared invocation cap')
        before = time.monotonic_ns()
        with tempfile.TemporaryDirectory(prefix='certified-gap-') as folder:
            path = pathlib.Path(folder)/'input.json'
            path.write_text(json.dumps(value))
            try:
                process = subprocess.run([sys.executable, str(ROOT/'scripts'/script), 'check', str(path),
                                          '--steps', str(steps)], capture_output=True, text=True, timeout=30)
            except subprocess.TimeoutExpired as error:
                with INVOCATIONS.open('a') as stream:
                    stream.write(json.dumps(dict(script=script, allowance=steps,
                        elapsed_ns=time.monotonic_ns()-before, status='Timeout',
                        stdout=str(error.stdout), stderr=str(error.stderr), input=value,
                        consumed_steps='Unavailable; never free'))+'\n')
                raise
        elapsed = time.monotonic_ns()-before
        event = dict(script=script, allowance=steps, returncode=process.returncode,
                     stdout=process.stdout, stderr=process.stderr, elapsed_ns=elapsed)
        # Persist raw failed/successful output before parsing or asserting it.
        with INVOCATIONS.open('a') as stream:
            stream.write(json.dumps(event, sort_keys=True)+'\n')
        if script == 'certified_gap.py':
            producer_ns += elapsed
            need(process.returncode == 0, 'producer launch failed')
            event['result'] = json.loads(process.stdout)
            checker_steps += event['result']['ledger']['steps']
        else:
            verifier_ns += elapsed
            # Charge the full independent allowance even for rejected packets:
            # conservative reservation, not a measurement of consumed operations.
            independent_reserved += steps
        need((process.returncode != 0) == reject, 'unexpected public boundary outcome')
        invocations.append(event)
        return event

    for source in rows:
        checkpoint(dict(phase='Begin', name=source['name']))
        row = copy.deepcopy(source)
        if row['input'] is None:
            row['outcome'] = 'PacketlessHistoricalRefusalPreserved'
        else:
            value = migrated(row['input'])
            allowance = row.get('original_steps', 2_000_000)
            # Historical exact-budget controls are remeasured as separate new
            # correction checks. Preserve their original allowances above.
            if row['name'] in ('probe-exact-checking-budget', 'probe-one-step-short'):
                base = invoke('certified_gap.py', value)
                checkpoint(dict(phase='BudgetMeasurement', name=row['name'], input=value, invocation=base))
                allowance = base['result']['ledger']['steps']-(row['name'] == 'probe-one-step-short')
            produced = invoke('certified_gap.py', value, allowance)
            value['result'] = produced['result']
            row.update(corrected_input=value, producer=produced)
            if value['result']['status'] not in ('Invalid', 'ResourceLimit'):
                row['verifier'] = invoke('verify_certified_gap.py', value)
            else:
                need(all(value['result'].get(k) is None for k in ('upper', 'lower', 'gap')), 'failed result published bound')
            need(value['result']['status'] == row['original_status'], 'unexpected status change')
            old_gap = row['original_result'].get('gap')
            row['gap_changed'] = old_gap != value['result'].get('gap')
            if row['gap_changed']:
                need(row['original_result']['primal_feasible'] is False and
                     value['result']['upper'] is None and value['result']['gap'] is None,
                     'unexpected mathematical reporting change')
        checkpoint(dict(phase='Complete', record=row))

    # Corrupt complete corrected results through the independent public CLI.
    good = next(e['record']['corrected_input'] for e in events if e['phase'] == 'Complete' and
                e['record']['name'] == 'control-rational-third')
    rounded = next(e['record']['corrected_input'] for e in events if e['phase'] == 'Complete' and
                  e['record']['name'] == 'probe-rounded-third')
    mutations = [('result', 'gap', '-1/54043195528445952', rounded),
                 ('result', 'gap', '0', rounded)]
    for section, key, replacement in [
        ('result', 'upper', None), ('result', 'lower', None), ('result', 'gap', None),
        ('result', 'primal_feasible', False), ('result', 'source_confidence', 'WholeBox'),
        ('result', 'packet_sha256', '0'*64), ('packet', 'confidence', 'Fixed'),
        ('packet', 'revision', 'stale'), ('packet', 'model_sha256', '0'*64),
        ('packet', 'mapping', 'Scaled'), ('model', 'offset', (1.).hex()),
        ('packet', 'd', ['0']*10000)]:
        mutations.append((section, key, replacement, good))
    for i, (section, key, replacement, source) in enumerate(mutations):
        damaged = copy.deepcopy(source)
        damaged[section][key] = replacement
        event = invoke('verify_certified_gap.py', damaged, steps=384 if key == 'd' else 2_000_000, reject=True)
        checkpoint(dict(phase='Corruption', name=f'{i}:{section}.{key}', input=damaged, invocation=event))

    complete = [e['record'] for e in events if e['phase'] == 'Complete']
    summary = summarize(complete, events, invocations)
    result = dict(version=STEM, frozen_sha256=sha(FROZEN), inventory=inventory, events=events, summary=summary)
    with lzma.open(OUTPUT, 'wt') as stream:
        json.dump(result, stream, sort_keys=True)
    cost = dict(worker_ns=time.monotonic_ns()-start, producer_cli_ns=producer_ns,
        independent_cli_ns=verifier_ns, checker_steps=checker_steps,
        independent_reserved_steps=independent_reserved, calls=calls,
        worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform == 'darwin' else 1024),
        prior_failed_replay=prior_failed_work(),
        prior_attempt_cost='Inherited as pinned historical ledgers, not remeasured or repaired; earlier lost-launch total remains Unavailable',
        correction_development_cost='Unavailable: includes failing TDD/development checks and v1 freeze setup, not retrospectively timed; discarded v2 replay charged separately',
        verification_after_capture_cost='Separate validation record; never included in worker measurement',
        hard_memory='Unavailable; sampled process RSS cannot bound transient allocations or aggregate process-tree RSS',
        backend_fill='Unavailable; no new backend work',
        boundary='Worker imports/startup excluded; decode/hash/inventory/migration/serialization/compression included; all successful/failed child invocations timed; each independent rejection charged full reserved allowance')
    COST.write_text(json.dumps(cost, sort_keys=True, indent=2)+'\n')


def supervise():
    need(identity() == read(FROZEN), 'changed frozen identity')
    need(not any(p.exists() for p in (ATTEMPT, OUTPUT, COST, PROGRESS, STARTED, INVOCATIONS)), 'no replay overwrite or automatic retry')
    start = time.monotonic_ns()
    child = subprocess.Popen([sys.executable, __file__, 'worker'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    peak = samples = 0
    stop = None
    while child.poll() is None:
        sample = subprocess.run(['ps', '-o', 'rss=', '-p', str(child.pid)], capture_output=True, text=True)
        if sample.returncode == 0 and sample.stdout.strip():
            peak = max(peak, int(sample.stdout.strip())*1024)
            samples += 1
        if time.monotonic_ns()-start > 600*10**9 or peak > 1024**3:
            stop = 'duration/sampled worker RSS stop'
            child.kill()
        try:
            stdout, stderr = child.communicate(timeout=.05)
        except subprocess.TimeoutExpired:
            continue
    stdout, stderr = child.communicate()
    attempt = dict(returncode=child.returncode, stop=stop, stdout=stdout, stderr=stderr,
        enclosing_ns=time.monotonic_ns()-start, sampled_worker_rss_bytes=peak, samples=samples,
        frozen_sha256=sha(FROZEN), evidence_sha256=sha(OUTPUT) if OUTPUT.exists() else None)
    ATTEMPT.write_text(json.dumps(attempt, sort_keys=True, indent=2)+'\n')
    need(attempt['enclosing_ns']+prior_failed_work()['enclosing_ns'] <= 1800*10**9,
         'combined enclosing correction limit')
    need(child.returncode == 0 and stop is None, 'replay failed; partial progress/attempt retained; no retry')
    print(json.dumps(read(OUTPUT)['summary'], sort_keys=True))


def verify():
    need(identity() == read(FROZEN), 'changed frozen target/history')
    result, cost, attempt = read(OUTPUT), read(COST), read(ATTEMPT)
    need(result['frozen_sha256'] == attempt['frozen_sha256'] == sha(FROZEN), 'freeze binding')
    need(read(STARTED)['frozen_sha256'] == sha(FROZEN), 'exclusive worker-start identity')
    need(attempt['evidence_sha256'] == sha(OUTPUT) and attempt['returncode'] == 0 and attempt['stop'] is None, 'incomplete capture')
    expected, inventory = cases()
    complete = [e['record'] for e in result['events'] if e['phase'] == 'Complete']
    need(len(expected) == len(complete) == len(expected) and result['inventory'] == inventory, 'inventory completeness')
    for old, new in zip(expected, complete):
        need(all(new[k] == v for k, v in old.items()), 'changed original case/context/capture')
        if old['input'] is not None:
            need({k: new['corrected_input'][k] for k in ('model', 'packet')} ==
                 {k: migrated(old['input'])[k] for k in ('model', 'packet')}, 'migration changed supplied bits/declaration')
            answer = new['producer']['result']
            need(answer['status'] == old['original_status'], 'changed status')
            need(new['gap_changed'] == (old['original_result'].get('gap') != answer.get('gap')), 'changed gap inventory')
        else:
            need(new['outcome'] == 'PacketlessHistoricalRefusalPreserved', 'reconstructed packetless refusal')
    invocations = []
    for e in result['events']:
        if 'invocation' in e:
            invocations.append(e['invocation'])
        if e['phase'] == 'Complete':
            invocations.extend(e['record'][k] for k in ('producer', 'verifier') if k in e['record'])
    producers = [v for v in invocations if v['script'] == 'certified_gap.py']
    verifiers = [v for v in invocations if v['script'] == 'verify_certified_gap.py']
    need(result['summary'] == summarize(complete, result['events'], invocations), 'changed conclusions/summary')
    raw_invocations = [json.loads(line) for line in INVOCATIONS.read_text().splitlines()]
    need(len(raw_invocations) == len(invocations) and sorted(map(digest, raw_invocations)) ==
         sorted(digest({k: v for k, v in item.items() if k != 'result'}) for item in invocations),
         'lost failed/successful invocation capture')
    need(cost['calls'] == result['summary']['calls'] == len(invocations) <= MAX_CALLS, 'call conservation')
    need(cost['checker_steps'] == result['summary']['checker_steps'] == sum(v['result']['ledger']['steps'] for v in producers), 'checking conservation')
    need(cost['independent_reserved_steps'] == result['summary']['independent_reserved_steps'] == sum(v['allowance'] for v in verifiers), 'failed/success reference reservation')
    need(cost['producer_cli_ns'] == sum(v['elapsed_ns'] for v in producers) and
         cost['independent_cli_ns'] == sum(v['elapsed_ns'] for v in verifiers), 'time conservation')
    need(cost['worker_ns'] <= attempt['enclosing_ns'] <= 1800*10**9, 'elapsed cap')
    failed = prior_failed_work()
    need(cost['prior_failed_replay'] == failed, 'erased discarded replay cost')
    need(cost['calls']+failed['calls'] <= 2*MAX_CALLS and
         cost['checker_steps']+failed['checker_steps'] <= 2*MAX_CALLS*2_000_000 and
         cost['independent_reserved_steps']+failed['independent_reserved_steps'] <= 2*MAX_CALLS*2_000_000 and
         attempt['enclosing_ns']+failed['enclosing_ns'] <= 1800*10**9, 'shared correction limits')
    need(cost['worker_peak_rss_bytes'] <= 1024**3 and attempt['sampled_worker_rss_bytes'] <= 1024**3, 'sampled RSS cap')
    # Verification is new work, charged/timed by its caller, with fresh explicit
    # finite allowances; it cannot retroactively change captured trial ledgers.
    from certified_gap import check
    from verify_certified_gap import verify as independent
    for row in complete:
        if 'producer' not in row:
            continue
        p = row['producer']
        need(check(row['corrected_input'], steps=p['allowance']) == p['result'], 'producer replay')
        if 'verifier' in row:
            need(independent(row['corrected_input']) == json.loads(row['verifier']['stdout']), 'independent replay')
    for e in result['events']:
        if e['phase'] == 'BudgetMeasurement':
            p = e['invocation']
            need(check(e['input'], steps=p['allowance']) == p['result'], 'budget measurement replay')
        if e['phase'] == 'Corruption':
            try:
                independent(e['input'], steps=e['invocation']['allowance'])
            except (ValueError, KeyError, TypeError):
                continue
            raise ValueError('accepted corrupted result')
    return result['summary']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'run', 'worker', 'verify'])
    args = parser.parse_args()
    if args.action == 'freeze':
        need(not FROZEN.exists(), 'immutable freeze exists')
        FROZEN.write_text(json.dumps(identity(), sort_keys=True, indent=2)+'\n')
        print(sha(FROZEN))
    elif args.action == 'run':
        supervise()
    elif args.action == 'worker':
        worker()
    else:
        print(json.dumps(verify(), sort_keys=True))


if __name__ == '__main__':
    main()
