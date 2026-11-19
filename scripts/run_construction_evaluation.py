#!/usr/bin/env python3
"""Immutable bounded ticket-70 evaluation with explicit inherited authorities."""
import argparse
import collections
import copy
import hashlib
import importlib.util
import json
import lzma
import pathlib
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as Q

from construction_cohort import cases, check_reference
from replay_certified_gap import ROOT, dependencies, digest, need, read, sha

STEM = 'construction-breadth-v2'
PRIOR = 'construction-breadth-v1'
DIRECTORY = ROOT/'docs/benchmarks'
PREFLIGHT = DIRECTORY/(STEM+'-preflight.json')
FREEZE = DIRECTORY/(STEM+'-frozen.json')
CAPTURE = DIRECTORY/(STEM+'.json')
JOURNAL = DIRECTORY/(STEM+'-journal.jsonl')
RUN_LIMITS = dict(cases=64, constructor_attempts=128, independent_calls=256,
    mathematical_steps=256_000_000, independent_reserved_steps=256_000_000,
    control_steps=16384, public_calls=512, seconds=300, observed_rss_bytes=512*1024**2,
    historical_file_bytes=128*1024**2, historical_total_bytes=1024**3,
    reference_decoded_bytes=96*1024**2, retries=0)
SOURCES = ['scripts/evaluate_construction.py', 'scripts/verify_construction_evaluation.py',
    'scripts/construction_cohort.py', 'scripts/run_construction_evaluation.py',
    'scripts/test_construction_evaluation.py', 'docs/construction-breadth-evaluation.md',
    'scripts/construct_bounded_certificate.py', 'scripts/construct_status_certificate.py',
    'scripts/verify_bounded_certificate.py', 'scripts/verify_status_certificate.py',
    'scripts/certified_gap.py', 'scripts/verify_certified_gap.py', 'scripts/replay_certified_gap.py',
    'scripts/demonstrate_bounded_certificate.py', 'scripts/demonstrate_status_certificate.py']
PREDECESSORS = ['bounded-certificate-construction-v2-frozen.json', 'status-certificate-construction-v1-frozen.json']
CORRECTED = ('control-small-primal-residual', 'probe-replay-small-primal-residual',
             'probe-rounded-third', 'probe-wrong-denominator')


def history():
    return {str(p.relative_to(ROOT)): sha(p) for p in DIRECTORY.iterdir()
            if p.is_file() and not p.name.startswith(STEM)}


def prior_attempt():
    frozen = read(DIRECTORY/(PRIOR+'-frozen.json'))
    snapshot = read(DIRECTORY/(PRIOR+'-source-snapshot.json'))
    need(snapshot['freeze_sha256'] == sha(DIRECTORY/(PRIOR+'-frozen.json')), 'prior snapshot identity')
    for path, expected in frozen['source_sha256'].items():
        item = snapshot['sources'][path]
        need(item['sha256'] == expected == hashlib.sha256(item['utf8'].encode()).hexdigest(), 'prior source snapshot')
        if path not in ('scripts/run_construction_evaluation.py', 'docs/construction-breadth-evaluation.md'):
            need(sha(ROOT/path) == expected, 'changed constructor/cohort/checker requires new affected search evaluation')
    journal = [json.loads(line) for line in (DIRECTORY/(PRIOR+'-journal.jsonl')).read_text().splitlines()]
    need(journal[0] == dict(type='start', freeze_sha256=sha(DIRECTORY/(PRIOR+'-frozen.json'))) and
         journal[-1]['type']=='failed', 'prior failed attempt identity')
    records = [e['record'] for e in journal if e['type']=='record']
    events = [{k:v for k,v in e.items() if k!='type'} for e in journal if e['type']=='invocation']
    launches = [{k:v for k,v in e.items() if k!='type'} for e in journal if e['type']=='launch']
    need(len(records)==len(cases()) and len(events)==2*len(records)+1 and
         len(events)==len(launches)==journal[-1]['launches'], 'complete prior LP inventory')
    for index,(fixture,row) in enumerate(zip(cases(),records)):
        need(all(row[k]==v for k,v in fixture.items()), 'unchanged LP/cohort/reference identity')
        made,checked = events[2*index:2*index+2]
        need(made['script']=='evaluate_construction.py' and made['input']==row['input'] and
             made['allowance']==row['steps'] and made['returncode']==0 and json.loads(made['stdout'])==row['result'], 'prior construction association')
        need(checked['script']=='verify_construction_evaluation.py' and checked['returncode']==0 and
             checked['input']==dict(input=row['input'],result=row['result']) and
             json.loads(checked['stdout'])==row['verification'], 'prior independent association')
    for i,(launch,event) in enumerate(zip(launches,events)):
        need(launch['index']==event['index']==i and all(launch[k]==event[k] for k in launch), 'prior durable launch')
    need(events[-1]['script']=='certified_gap.py' and events[-1]['returncode']==0, 'prior partial correction')
    return dict(records=records, events=events, failed=journal[-1], frozen=frozen)


def preflight():
    start = time.monotonic_ns()
    # Exclusive marker retains incomplete/failed setup rather than overwriting.
    with PREFLIGHT.open('x') as stream:
        json.dump(dict(state='Started'), stream)
    try:
        prior = prior_attempt()
        historical = history()
        sizes = {p: (ROOT/p).stat().st_size for p in historical}
        need(max(sizes.values()) <= RUN_LIMITS['historical_file_bytes'] and
             sum(sizes.values()) <= RUN_LIMITS['historical_total_bytes'], 'archive encoded limits')
        for name in PREDECESSORS:
            frozen = read(DIRECTORY/name)
            for group in ('source_sha256', 'operational_sha256', 'historical_sha256'):
                need(all(sha(ROOT/p) == expected for p, expected in frozen[group].items()), 'changed predecessor '+name)
        decoded = []
        def reference(name):
            path = DIRECTORY/name
            with (lzma.open(path, 'rb') if path.suffix == '.xz' else path.open('rb')) as stream:
                raw = stream.read(RUN_LIMITS['reference_decoded_bytes']+1)
            need(len(raw) <= RUN_LIMITS['reference_decoded_bytes'], 'reference decode limit')
            decoded.append(dict(path=str(path.relative_to(ROOT)), sha256=sha(path),
                                encoded_bytes=path.stat().st_size, decoded_bytes=len(raw)))
            return json.loads(raw)
        disposition = reference('replacement-disposition-v1.json')
        retained = {k: disposition[k] for k in ('inventory', 'request_associations', 'replay_authorities',
                    'controls', 'singular_controls', 'public_probes')}
        need(len(retained['request_associations']) == 140 and len(retained['controls']) == 21 and
             len(retained['public_probes']) == 52, 'retained identity inventory')
        correction = reference('certified-gap-correction-v3.json.xz')
        affected = []
        for event in correction['events']:
            row = event.get('record', {})
            if row.get('name') in CORRECTED:
                clean = {k:row['corrected_input'][k] for k in ('model','packet')}
                affected.append(dict(name=row['name'], input=clean,
                    original_gap=row['original_result']['gap'],
                    corrected_lower=row['producer']['result']['lower'], source_record_sha256=digest(row)))
        need({r['name'] for r in affected} == set(CORRECTED), 'affected correction identities')
        del correction
        inherited = {}
        for name in ('bounded-certificate-construction-v2.json', 'status-certificate-construction-v1.json'):
            capture = reference(name)
            inherited[name] = dict(summary=capture['summary'], costs=capture['costs'],
                enclosing_ns=capture['enclosing_ns'], child_peak_rss_bytes=capture['child_peak_rss_bytes'])
        need(sys.platform == 'darwin', 'declared RSS units/platform')
        differential = dict(highs=shutil.which('highs'), scip=shutil.which('scip'),
            highspy=bool(importlib.util.find_spec('highspy')), pyscipopt=bool(importlib.util.find_spec('pyscipopt')))
        need(not any(differential.values()), 'available external solver requires a separately pinned differential adapter')
        value = dict(state='Complete', source_sha256={p: sha(ROOT/p) for p in SOURCES}, historical_sha256=historical,
            historical_sizes=sizes, references=decoded, retained=retained, affected_correction=affected,
            inherited=inherited, differential=dict(status='Unavailable', probes=differential,
                reason='No HiGHS/SCIP executable or Python binding available; no unpinned replacement'),
            elapsed_ns=time.monotonic_ns()-start, worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            bounds=RUN_LIMITS, incomplete_historical_development_costs='Unavailable; retained, not zero')
        value['prior_attempt'] = dict(freeze_sha256=sha(DIRECTORY/(PRIOR+'-frozen.json')),
            journal_sha256=sha(DIRECTORY/(PRIOR+'-journal.jsonl')), failed=prior['failed'],
            records_reused=len(prior['records']), invocations=len(prior['events']),
            process_high_water='Unavailable for failed run; prior preflight RSS remains separately recorded',
            correction='Strip saved result from four replay inputs only; model/packet bits and all61LP inputs unchanged; no construction retry')
        need(value['worker_peak_rss_bytes'] <= RUN_LIMITS['observed_rss_bytes'], 'preflight RSS limit')
        PREFLIGHT.write_text(json.dumps(value, sort_keys=True, indent=2))
        return dict(state=value['state'], reference_files=len(decoded), historical_files=len(historical),
                    elapsed_ns=value['elapsed_ns'], worker_peak_rss_bytes=value['worker_peak_rss_bytes'])
    except Exception as error:
        PREFLIGHT.write_text(json.dumps(dict(state='Failed', reason=str(error), elapsed_ns=time.monotonic_ns()-start)))
        raise


def identity():
    setup = read(PREFLIGHT)
    need(setup['state'] == 'Complete', 'completed preflight required')
    sources = {p: sha(ROOT/p) for p in SOURCES}
    need(sources == setup['source_sha256'] and history() == setup['historical_sha256'], 'changed after preflight')
    operational = {str(p.relative_to(ROOT)): sha(p) for p in ROOT.glob('src/**/*.rs')}
    operational.update({p: sha(ROOT/p) for p in ('Cargo.toml', 'Cargo.lock', '.scratch/sparse-milp-solver/spec.md')})
    operational.update({str(p.relative_to(ROOT)): sha(p) for p in ROOT.glob('docs/adr/*.md')})
    authorities = [p for p in ROOT.glob('.scratch/sparse-milp-solver/issues/*.md')
                   if p.name.startswith(('66-', '67-', '68-', '69-'))]
    dependency_identity = dependencies()
    prior = prior_attempt()
    need(dependency_identity==prior['frozen']['dependencies'] and sys.version==prior['frozen']['python'] and
         sha(pathlib.Path(sys.executable))==prior['frozen']['executable_sha256'], 'changed execution environment')
    return dict(version=STEM, review_base='391d2121376c1c6ae4810e9e5aceadd6ac3e7fbb', source_sha256=sources,
        operational_sha256=operational, authority_sha256={str(p.relative_to(ROOT)): sha(p) for p in authorities},
        historical_sha256=setup['historical_sha256'], preflight_sha256=sha(PREFLIGHT),
        predecessor_freeze_sha256={p: sha(DIRECTORY/p) for p in PREDECESSORS},
        cohort_sha256=digest(cases()), python=sys.version, executable=sys.executable,
        executable_sha256=sha(pathlib.Path(sys.executable)), dependencies=dependency_identity, run_limits=RUN_LIMITS,
        prior_attempt=setup['prior_attempt'],
        changes=dict(acceptance='Unchanged distinct 68/69 predicates; new shared-budget association and stopping boundary',
            confidence='Unknown nominal; Fixed conditional; Box Unsupported; no whole-box theorem',
            arithmetic='Unchanged binary64 search/exact reconstruction in68 and exact conic search in69; Python int/Fraction shared trust',
            representations='Original model plus up to3 declared requests; rational predecessor results and shared debit receipts',
            transformations='Unchanged original-side/max restoration; no new adapter', mappings='Original only; transformed declarations refuse',
            declarations='Full plan/model binding, finite shared mathematical/encoding/control/checking limits',
            domain='Distinct unchanged small-LP domains; general sparse intent retained, not narrowed by adoption',
            source_build='New stdlib evaluation/verifier/cohort/harness; no operational source/Cargo/spec/ADR change'),
        affected_operational_cases=[], new_supported_basis_answers=0, original_declines_resolved=[],
        planning=False, adoption=False)


def corruptions(records):
    by_name = {r['name']: dict(input=r['input'], result=r['result']) for r in records}
    probes = []
    def add(name, source, mutate, rebind=False):
        value = copy.deepcopy(by_name[source])
        mutate(value)
        if rebind:
            value['result']['input_sha256'] = digest(value['input'])
            model = value['input']['model']
            need(model['sense'] == 'min', 'rebound min-only probe')
            for attempt in value['result']['attempts']:
                answer = attempt['result']
                answer.update(model_sha256=digest(model), request_sha256=digest(value['input']['requests'][attempt['index']]))
                if 'certificate' in answer:
                    packet = answer['certificate']['packet']
                    packet['model_sha256'] = digest(model)
                    answer['certificate']['normalized_result'].update(model_sha256=digest(model), packet_sha256=digest(packet))
        probes.append(dict(name=name, input=value))
    opt, farkas, ray, shared = ('retained68-mixed-optimal', 'retained69-mixed-farkas', 'retained69-mixed-ray', 'shared-optimal-then-farkas')
    for key, replacement in [('revision', 'stale'), ('offset', (9.).hex()), ('sense', 'max')]:
        add('stale-'+key, opt, lambda v, k=key, x=replacement: v['input']['model'].__setitem__(k, x))
    add('stale-plan', shared, lambda v: v['input']['requests'].reverse())
    add('false-gap', opt, lambda v: v['result'].__setitem__('gap', '-1'))
    add('false-status', opt, lambda v: v['result'].__setitem__('status', 'Unbounded'))
    add('false-scope', opt, lambda v: v['result'].__setitem__('scope', 'MILP'))
    add('false-core-total', shared, lambda v: v['result']['ledger'].__setitem__('steps', 0))
    add('fresh-second-allowance', shared, lambda v: v['result']['attempts'][1].__setitem__('allowance', 2000000))
    add('false-constructor-target', shared, lambda v: v['result']['attempts'][1].__setitem__('target', '68'))
    add('reordered-attempts', shared, lambda v: v['result']['attempts'].reverse())
    def packet(v):
        return v['result']['attempts'][-1]['result']['certificate']['packet']
    add('tiny-free-stationarity', opt, lambda v: v['input']['model']['c'].__setitem__(0, (1+2**-52).hex()), True)
    add('rebound-integer-fields', opt, lambda v: v['input']['model'].__setitem__('integrality', ['Integer']*4), True)
    add('tiny-farkas-residual', farkas, lambda v: v['input']['model']['rows'][0]['a'].append([3, (2.**-1074).hex()]), True)
    add('negative-farkas-sign', farkas, lambda v: packet(v)['y'].__setitem__(1, '-1/2'), True)
    add('missing-start', ray, lambda v: packet(v).pop('x'), True)
    add('infeasible-start', ray, lambda v: packet(v)['x'].__setitem__(2, '0'), True)
    add('fixed-ray-movement', ray, lambda v: packet(v)['d'].__setitem__(2, '1'), True)
    add('two-sided-ray-movement', ray, lambda v: packet(v)['d'].__setitem__(3, '1'), True)
    add('row-violating-descent', ray, lambda v: packet(v)['d'].__setitem__(0, '0'), True)
    add('tiny-rebound-cost', ray, lambda v: v['input']['model']['c'].__setitem__(1, (2.**-1074).hex()), True)
    add('rebound-mapping', opt, lambda v: v['input']['requests'][0].__setitem__('mapping', 'Scaled'), True)
    add('rebound-confidence', opt, lambda v: v['input']['requests'][0].__setitem__('confidence', 'Fixed'), True)
    add('source-inflation', 'retained69-Box-confidence', lambda v: v['result'].__setitem__('source_confidence', 'WholeBox'))
    add('restored-uncertified-gap', 'retained68-misleading-rounded-third', lambda v: v['result'].__setitem__('gap', '0'))
    return probes


def summary(records, correction, probes, events, inherited_events=()):
    combined = list(inherited_events)+events
    attempts = [a for r in records for a in r['result']['attempts']]
    ledgers = [a['result']['ledger'] for a in attempts]
    def shape(row):
        model = row['input']['model']
        number = lambda text: None if text is None else Q(float.fromhex(text))
        if row['result']['status']=='Infeasible' and all(number(lo)==number(hi)==0 for lo,hi in model['bounds']):
            return 'fixed-zero-contradiction'
        if not model['rows']:
            return 'variable-bounds-only'
        if all(number(r['lower']) is not None and number(r['lower'])==number(r['upper']) for r in model['rows']):
            return 'equality-only-rows'
        return 'inequality-rows'
    certified = [r for r in records if r['result']['status'] in ('Optimal','Gap','Infeasible','Unbounded')]
    return dict(cases=len(records), statuses=dict(collections.Counter(r['result']['status'] for r in records)),
        certified_shapes=dict(collections.Counter(shape(r) for r in certified)),
        certified_farkas_shapes=dict(collections.Counter(shape(r) for r in certified if r['result']['status']=='Infeasible')),
        source_confidences=dict(collections.Counter(r['result']['source_confidence'] for r in certified)),
        max_certified_dimension=max(len(r['input']['model']['c']) for r in certified),
        family_statuses={family: dict(collections.Counter(r['result']['status'] for r in records if r['family'] == family))
                         for family in sorted({r['family'] for r in records})},
        constructor_attempts=len(attempts), core_steps=sum(r['result']['ledger']['steps'] for r in records),
        target_attempts=dict(collections.Counter(a['target'] for a in attempts)),
        wrapper_encoding_steps=sum(r['result']['ledger']['encoding_reserved_steps'] for r in records),
        delegated_steps=sum(l['steps'] for l in ledgers),
        delegated_control_steps=sum(a['control_steps'] for a in attempts),
        control_steps=sum(r['result']['ledger']['control_reserved_steps'] for r in records),
        correction_steps=sum(r['result']['ledger']['steps'] for r in correction)+sum(
            json.loads(e['stdout'])['ledger']['steps'] for e in inherited_events if e['script']=='certified_gap.py'),
        independent_reserved_steps=sum(e['allowance'] for e in combined if e['script'].startswith('verify')),
        independent_calls=sum(e['script'].startswith('verify') for e in combined), public_calls=len(combined),
        new_public_calls=len(events), inherited_public_calls=len(inherited_events),
        repeated_constructor_attempts=0,
        numerical_solves=sum(l.get('numerical_solves', 0) for l in ledgers),
        numerical_combinations=sum(l.get('combinations', 0) for l in ledgers),
        reconstructions=sum(l.get('reconstructions', 0) for l in ledgers),
        exact_basis_attempts=sum(l.get('basis_attempts', 0) for l in ledgers),
        singular_attempts=sum(l.get('singular_attempts', 0) for l in ledgers),
        peak_bits=max(l.get('peak_bits', 0) for l in ledgers),
        peak_requested_logical_payload_bytes=max(l.get('logical_payload_bytes', 0) for l in ledgers),
        peak_within_limit_logical_reservation_bytes=max(l.get('logical_payload_bytes', 0) for l in ledgers
            if l.get('logical_payload_bytes', 0) <= 32*1024**2),
        refused_payload_reservations=sum(l.get('logical_payload_bytes', 0)>32*1024**2 for l in ledgers),
        peak_dense_workspace_slots=max(l.get('dense_workspace_slots', 0) for l in ledgers),
        corruption_rejections=len(probes), correction_records=len(correction), nonzero_optimal=sum(
            r['result']['status'] == 'Optimal' and Q(r['result']['lower']) != 0 for r in records),
        positive_gap=sum(r['result']['status'] == 'Gap' and Q(r['result']['gap']) > 0 for r in records),
        supported_basis_answers=0, original_declines_resolved=[], planning=False, adoption=False)


def run():
    need(read(FREEZE) == identity(), 'frozen identity mismatch')
    need(not CAPTURE.exists(), 'immutable capture exists')
    start = time.monotonic_ns()
    with JOURNAL.open('x') as stream:
        stream.write(json.dumps(dict(type='start', freeze_sha256=sha(FREEZE)))+'\n')
    records, correction, probes, events, launches = [], [], [], [], []
    prior = prior_attempt()
    inherited_events = prior['events']
    inherited_ns = prior['failed']['elapsed_ns']
    def append(event):
        with JOURNAL.open('a') as stream:
            stream.write(json.dumps(event, sort_keys=True)+'\n')
    def call(script, value, allowance, reject=False):
        need(len(inherited_events)+len(launches) < RUN_LIMITS['public_calls'], 'shared public calls')
        checking = script.startswith('verify')
        if checking:
            held = [e for e in inherited_events+launches if e['script'].startswith('verify')]
            need(len(held) < RUN_LIMITS['independent_calls'] and
                 sum(e['allowance'] for e in held)+allowance <= RUN_LIMITS['independent_reserved_steps'], 'shared independent budget')
        else:
            held = [e for e in inherited_events+launches if not e['script'].startswith('verify')]
            need(sum(e['allowance'] for e in held)+allowance <= RUN_LIMITS['mathematical_steps'], 'shared construction/checker reservation')
        remaining = RUN_LIMITS['seconds']-(inherited_ns+time.monotonic_ns()-start)/1e9
        need(remaining > 0, 'shared elapsed budget')
        launch = dict(script=script, input=value, allowance=allowance, reject=reject, index=len(launches))
        launches.append(launch)
        append(dict(type='launch', **launch))
        before = time.monotonic_ns()
        try:
            with tempfile.TemporaryDirectory() as folder:
                path = pathlib.Path(folder)/'input.json'
                path.write_text(json.dumps(value))
                command = [sys.executable, str(ROOT/'scripts'/script)]
                if script in ('certified_gap.py', 'verify_certified_gap.py'):
                    command.append('check')
                command += [str(path), '--steps', str(allowance)]
                process = subprocess.run(command, capture_output=True, text=True, timeout=min(30, remaining))
                event = dict(**launch, returncode=process.returncode, stdout=process.stdout, stderr=process.stderr,
                             elapsed_ns=time.monotonic_ns()-before)
        except (OSError, subprocess.TimeoutExpired) as error:
            event = dict(**launch, returncode=type(error).__name__, stdout=str(getattr(error, 'stdout', '')),
                         stderr=str(error), elapsed_ns=time.monotonic_ns()-before)
        events.append(event)
        append(dict(type='invocation', **event))
        need(type(event['returncode']) is int and (event['returncode'] != 0) == reject, 'unexpected CLI outcome '+script)
        return None if reject else json.loads(event['stdout'])
    try:
        for fixture, previous in zip(cases(),prior['records']):
            need(len(records) < RUN_LIMITS['cases'], 'cohort case limit')
            result = previous['result']
            need(sum(len(r['result']['attempts']) for r in records)+len(result['attempts']) <= RUN_LIMITS['constructor_attempts'], 'constructor attempt limit')
            record = dict(**fixture, result=result, inherited_record_sha256=digest(previous))
            check_reference(record)
            record['verification'] = call('verify_construction_evaluation.py', dict(input=fixture['input'], result=result), 1_000_000)
            records.append(record)
            append(dict(type='record', record=record))
        for fixture in read(PREFLIGHT)['affected_correction']:
            result = call('certified_gap.py', fixture['input'], 2_000_000)
            need(result['status'] == 'Inconclusive' and result['upper'] is None and result['gap'] is None and
                 result['lower'] == fixture['corrected_lower'], 'corrected gap regression')
            checked = call('verify_certified_gap.py', dict(**fixture['input'], result=result), 1_000_000)
            correction.append(dict(**fixture, result=result, verification=checked))
        probes = corruptions(records)
        for probe in probes:
            call('verify_construction_evaluation.py', probe['input'], 1_000_000, reject=True)
        for row in correction:
            damaged = copy.deepcopy(row['result'])
            damaged['gap'] = row['original_gap']
            call('verify_certified_gap.py', dict(**row['input'], result=damaged), 1_000_000, reject=True)
        worker = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        children = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        need(sys.platform == 'darwin' and max(worker, children) <= RUN_LIMITS['observed_rss_bytes'], 'observed RSS limit')
        totals = summary(records, correction, probes, events, inherited_events)
        need(totals['control_steps'] <= RUN_LIMITS['control_steps'], 'control budget')
        elapsed = inherited_ns+time.monotonic_ns()-start
        need(elapsed <= RUN_LIMITS['seconds']*10**9, 'enclosing time')
        capture = dict(version=STEM, freeze_sha256=sha(FREEZE), records=records, correction=correction,
            probes=probes, events=events, inherited_events=inherited_events, summary=totals, enclosing_ns=elapsed,
            inherited_failed_enclosing_ns=inherited_ns, new_enclosing_ns=elapsed-inherited_ns,
            worker_peak_rss_bytes=worker, child_peak_rss_bytes=children,
            costs=dict(evaluation_cli_ns=sum(e['elapsed_ns'] for e in inherited_events if e['script']=='evaluate_construction.py'),
                correction_cli_ns=sum(e['elapsed_ns'] for e in inherited_events+events if e['script']=='certified_gap.py'),
                independent_cli_ns=sum(e['elapsed_ns'] for e in inherited_events+events if e['script'].startswith('verify')),
                failed_v1_process_high_water='Unavailable; no retrospective measurement invented',
                archive_preflight_ns=read(PREFLIGHT)['elapsed_ns'], backend_fill='Unavailable; no sparse backend invoked',
                sparse_lu_or_eta_work='None invoked; not an equivalent lifecycle study',
                internal_phase_wall_times='Unavailable; predecessor cumulative phase steps retained',
                hard_process_tree_memory='Unavailable', inherited_development_aggregate='Unavailable; retained, not zero'))
        with CAPTURE.open('x') as stream:
            json.dump(capture, stream, sort_keys=True, indent=2)
        append(dict(type='complete', capture_sha256=sha(CAPTURE)))
        return totals
    except Exception as error:
        append(dict(type='failed', reason=str(error), elapsed_ns=time.monotonic_ns()-start,
            launches=len(launches), terminal_invocations=len(events),
            mathematical_reserved_steps=sum(e['allowance'] for e in inherited_events+launches if not e['script'].startswith('verify')),
            independent_reserved_steps=sum(e['allowance'] for e in inherited_events+launches if e['script'].startswith('verify')),
            incomplete_actual_work='Unavailable; full invocation allowance retained, no retry'))
        raise


def verify_capture():
    from verify_construction_evaluation import verify
    from verify_certified_gap import verify as verify_gap
    need(read(FREEZE) == identity(), 'frozen identity mismatch')
    capture, setup = read(CAPTURE), read(PREFLIGHT)
    need(capture['version'] == STEM and capture['freeze_sha256'] == sha(FREEZE), 'capture identity')
    journal = [json.loads(line) for line in JOURNAL.read_text().splitlines()]
    need(journal[0] == dict(type='start', freeze_sha256=sha(FREEZE)) and
         journal[-1] == dict(type='complete', capture_sha256=sha(CAPTURE)), 'journal endpoints')
    events = capture['events']
    prior = prior_attempt()
    need(capture['inherited_events']==prior['events'], 'prior invocation evidence')
    need([e for e in journal if e['type']=='launch'] == [dict(type='launch', **{k:e[k] for k in
         ('script','input','allowance','reject','index')}) for e in events], 'prelaunch reservations')
    need([e for e in journal if e['type']=='invocation'] == [dict(type='invocation', **e) for e in events], 'invocation journal')
    need([e['record'] for e in journal if e['type']=='record'] == capture['records'], 'record journal')
    expected_calls = []
    def association(script, value, allowance, output=None, reject=False):
        expected_calls.append(dict(script=script, input=value, allowance=allowance, output=output, reject=reject))
    fixtures = cases()
    need(len(fixtures) == len(capture['records']), 'cohort length')
    for fixture, row, previous in zip(fixtures, capture['records'],prior['records']):
        need(all(row[k] == v for k,v in fixture.items()), 'cohort/reference binding')
        check_reference(row)
        need(row['inherited_record_sha256']==digest(previous) and row['result']==previous['result'], 'unchanged construction result')
        need(verify(dict(input=row['input'], result=row['result'])) == row['verification'], 'independent evaluation replay')
        association('verify_construction_evaluation.py', dict(input=row['input'], result=row['result']), 1_000_000, row['verification'])
    need(len(capture['correction']) == len(CORRECTED), 'correction count')
    for fixture, row in zip(setup['affected_correction'], capture['correction']):
        need(all(row[k] == v for k,v in fixture.items()), 'correction identity')
        need(row['result']['status']=='Inconclusive' and row['result']['gap'] is None and
             row['result']['upper'] is None and row['result']['lower']==fixture['corrected_lower'], 'correction boundary')
        need(verify_gap(dict(**row['input'], result=row['result']), steps=1_000_000) == row['verification'], 'independent correction replay')
        association('certified_gap.py', row['input'], 2_000_000, row['result'])
        association('verify_certified_gap.py', dict(**row['input'], result=row['result']), 1_000_000, row['verification'])
    probes = corruptions(capture['records'])
    need(capture['probes'] == probes, 'corruption inventory')
    for probe in probes:
        try:
            verify(probe['input'])
        except (ValueError, KeyError, TypeError):
            pass
        else:
            raise ValueError('accepted corruption '+probe['name'])
        association('verify_construction_evaluation.py', probe['input'], 1_000_000, reject=True)
    for row in capture['correction']:
        damaged = copy.deepcopy(row['result'])
        damaged['gap'] = row['original_gap']
        value = dict(**row['input'], result=damaged)
        try:
            verify_gap(value, steps=1_000_000)
        except (ValueError, KeyError, TypeError):
            pass
        else:
            raise ValueError('accepted historical uncertified gap')
        association('verify_certified_gap.py', value, 1_000_000, reject=True)
    need(len(expected_calls) == len(events), 'call inventory')
    for index, (expected, event) in enumerate(zip(expected_calls, events)):
        need(event['index']==index and all(event[k]==expected[k] for k in ('script','input','allowance','reject')), 'invocation association')
        need(type(event['returncode']) is int and (event['returncode']!=0)==expected['reject'], 'invocation outcome')
        if not expected['reject']:
            need(json.loads(event['stdout']) == expected['output'], 'stdout association')
    partial = prior['events'][-1]
    need(json.loads(partial['stdout'])==capture['correction'][0]['result'] and
         all(partial['input'][k]==capture['correction'][0]['input'][k] for k in ('model','packet')), 'unchanged partial correction math')
    totals = summary(capture['records'], capture['correction'], probes, events,prior['events'])
    need(totals == capture['summary'], 'summary conservation')
    need(totals['cases']<=RUN_LIMITS['cases'] and totals['constructor_attempts']<=RUN_LIMITS['constructor_attempts'] and
         totals['core_steps']+totals['correction_steps']<=RUN_LIMITS['mathematical_steps'] and
         totals['independent_calls']<=RUN_LIMITS['independent_calls'] and totals['control_steps']<=RUN_LIMITS['control_steps'] and
         totals['independent_reserved_steps']<=RUN_LIMITS['independent_reserved_steps'], 'shared limits')
    for key, prefix in [('evaluation_cli_ns','evaluate_construction'),('correction_cli_ns','certified_gap'),('independent_cli_ns','verify')]:
        need(capture['costs'][key]==sum(e['elapsed_ns'] for e in prior['events']+events if e['script'].startswith(prefix)), 'time conservation')
    need(capture['enclosing_ns']==capture['inherited_failed_enclosing_ns']+capture['new_enclosing_ns'] and
         capture['inherited_failed_enclosing_ns']==prior['failed']['elapsed_ns'], 'combined elapsed conservation')
    need(capture['enclosing_ns']<=RUN_LIMITS['seconds']*10**9 and
         max(capture['worker_peak_rss_bytes'],capture['child_peak_rss_bytes'])<=RUN_LIMITS['observed_rss_bytes'], 'time/RSS limits')
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['preflight','freeze','run','verify'])
    action = parser.parse_args().action
    if action == 'preflight':
        value = preflight()
    elif action == 'freeze':
        with FREEZE.open('x') as stream:
            json.dump(identity(), stream, sort_keys=True, indent=2)
        value = dict(freeze_sha256=sha(FREEZE))
    elif action == 'run':
        value = run()
    else:
        value = verify_capture()
    print(json.dumps(value, sort_keys=True))


if __name__ == '__main__':
    main()
