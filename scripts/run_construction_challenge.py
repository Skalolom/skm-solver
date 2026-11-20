#!/usr/bin/env python3
"""Exclusive frozen ticket-71 challenge; no producer code imports."""
import argparse
import collections
import copy
import importlib.util
import json
import pathlib
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import time

import challenge_construction as audit

ROOT, DIRECTORY = audit.ROOT, audit.DIRECTORY
STEM = 'construction-independent-challenge-v2'
PRIOR = 'construction-independent-challenge-v1'
FREEZE = DIRECTORY / (STEM + '-frozen.json')
CAPTURE = DIRECTORY / (STEM + '.json')
JOURNAL = DIRECTORY / (STEM + '-journal.jsonl')
LIMITS = dict(public_calls=768, construction_reserved_steps=512_000_000,
    checking_reserved_steps=512_000_000, static_audit_reserved_steps=8_000_000_000,
    seconds=600, observed_rss_bytes=768 * 1024**2, archive_bytes=128 * 1024**2,
    archive_total_bytes=1024**3, decoded_reference_bytes=96 * 1024**2,
    retries=0, new_cases=32)
SOURCES = ['scripts/challenge_construction.py', 'scripts/run_construction_challenge.py',
           'scripts/test_construction_challenge.py', 'docs/construction-independent-challenge.md']


def h(value):
    return float(value).hex()


def new_cases():
    """Independent inputs; worked witnesses remain outside operational requests."""
    matrices = {
        'signed-path': [[3, -1, 0, 0], [-1, 3, -1, 0], [0, -1, 3, -1], [0, 0, -1, 3]],
        'signed-band': [[4, -1, .25, 0], [-1, 4, -1, .25], [.25, -1, 4, -1], [0, .25, -1, 4]],
        'nonnormal': [[1, -32, 0], [0, 1, 8], [0, 0, 1]],
        'indefinite': [[1, -3], [-3, -1]],
        'saddle': [[3, 0, -1], [0, 1, 2], [-1, 2, 0]],
        'rotation': [[0, 1], [-1, 0]],
        'orthogonal': [[.5, .5, -.5, .5], [.5, -.5, -.5, -.5],
                       [.5, .5, .5, -.5], [.5, -.5, .5, .5]],
        'fill-arrow': [[5, -1, 1, -1, 1], [-1, 5, 0, 0, 0], [1, 0, 5, 0, 0],
                       [-1, 0, 0, 5, 0], [1, 0, 0, 0, 5]],
        'graded': [[2**-29, -2**-30, 0], [-1, 2, -1], [0, -2**29, 2**30]],
    }
    output = []
    def add(name, model, claim, reference):
        request = dict(claim=claim, confidence='Unknown', mapping='Original')
        output.append(dict(name=name, input=dict(model=model, requests=[request]),
                           steps=2_000_000, offline_reference=reference))
    for family, matrix in matrices.items():
        n = len(matrix)
        # Cyclic original row/column orders differ from ticket 70's reversal.
        order = list(range(1, n)) + [0]
        rows = [dict(a=sorted([[order.index(j), h(v)] for j, v in enumerate(row) if v]),
                     lower=h(sum(row)), upper=h(sum(row) + 2)) for row in matrix]
        model = dict(revision='independent-' + family, sense='min', offset=h(-3),
            c=[h(matrix[0][j]) for j in order], rows=rows[1:] + rows[:1], bounds=[[None, None] for _ in range(n)])
        add(family + '-cyclic-optimal', model, 'Optimal', 'ones attain the objective row lower bound')
        contradiction = copy.deepcopy(model)
        contradiction['rows'] = [dict(a=copy.deepcopy(rows[0]['a']), lower=h(1), upper=None),
                                 dict(a=copy.deepcopy(rows[0]['a']), lower=None, upper=h(0))]
        add(family + '-free-row-contradiction', contradiction, 'Infeasible',
            'same nonzero linear form >=1 and <=0; free variables, no fixed-zero reduction')
        ray = copy.deepcopy(model)
        for row in ray['rows']:
            first = next((float.fromhex(v) for j, v in row['a'] if j == 0), 0)
            if first:
                row['a'].append([n, h(-first)])
        ray['c'] = [h(0)] * n + [h(-1)]
        ray['bounds'].append([None, None])
        add(family + '-coupled-ray', ray, 'Unbounded', 'start(ones,0), direction(e0,1) cancels added column')
    n = 66
    rows = [dict(a=[[j, h(2 if j == i else -1)] for j in range(max(0, i-1), min(n, i+2))],
                 lower=h(1 if i in (0, n-1) else 0), upper=h(3 if i in (0, n-1) else 2)) for i in range(n)]
    model = dict(revision='independent-dimension66', sense='min', offset=h(-3),
        c=[h(2), h(-1)] + [h(0)] * (n-2), rows=rows, bounds=[[None, None] for _ in range(n)])
    add('beyond64-optimal', model, 'Optimal', 'ones attain first lower row; dimension66 is outside construction')
    return output


def existence(row):
    """New-family witnesses derived here, not taken from produced certificates."""
    model = row['input']['model']
    n = len(model['c'])
    claim = row['input']['requests'][0]['claim']
    packet = dict(x=['1'] * n, d=['0'] * n, y=['0'] * (2 * len(model['rows'])))
    if claim == 'Optimal':
        objective = {j: v for j, v in enumerate(model['c']) if audit.Arithmetic().binary(v)}
        index = next(i for i, r in enumerate(model['rows']) if dict(r['a']) == objective)
        packet['y'][2 * index + 1] = '1'
    elif claim == 'Infeasible':
        packet.update(x=['0'] * n, y=['1', '1'])
    else:
        packet['x'][-1] = '0'
        packet['d'][0] = packet['d'][-1] = '1'
    reference = audit.mathematics(model, packet, audit.Arithmetic())
    audit.need(reference['claims'][claim], 'independent existence derivation ' + row['name'])
    return dict(claim=claim, x=packet['x'], y=packet['y'], d=packet['d'],
        optimum=str(reference['lower']) if claim == 'Optimal' else None,
        argument=row['offline_reference'])


def bundle():
    return dict(capture=audit.read(audit.EVIDENCE), capture_sha256=audit.sha(audit.EVIDENCE),
        prior=[json.loads(l) for l in (DIRECTORY / 'construction-breadth-v1-journal.jsonl').read_text().splitlines()],
        journal=[json.loads(l) for l in (DIRECTORY / 'construction-breadth-v2-journal.jsonl').read_text().splitlines()])


def identities():
    target = audit.read(audit.TARGET)
    for group in ('source_sha256', 'operational_sha256', 'authority_sha256', 'historical_sha256'):
        for path, expected in target[group].items():
            audit.need(audit.sha(ROOT / path) == expected, 'changed challenged authority ' + path)
    audit.need(sys.version == target['python'] and audit.sha(pathlib.Path(sys.executable)) == target['executable_sha256'], 'execution target')
    for path, expected in target['dependencies']['file_sha256'].items():
        audit.need(audit.sha(pathlib.Path(path)) == expected, 'dependency identity ' + path)
    paths = set(target['historical_sha256']) | {str(p.relative_to(ROOT)) for pattern in ('construction-breadth-v2*', PRIOR + '*')
                                             for p in DIRECTORY.glob(pattern) if p.is_file()}
    sizes = {p: (ROOT / p).stat().st_size for p in paths}
    audit.need(max(sizes.values()) <= LIMITS['archive_bytes'] and sum(sizes.values()) <= LIMITS['archive_total_bytes'], 'archive preflight')
    differential = dict(highs=shutil.which('highs'), scip=shutil.which('scip'),
        highspy=bool(importlib.util.find_spec('highspy')), pyscipopt=bool(importlib.util.find_spec('pyscipopt')))
    audit.need(not any(differential.values()), 'available differential needs pinned independent adapter')
    return dict(version=STEM, review_base='2702cb0c36bc47d4b9f9bdeb838e3b37710269c2',
        target_sha256=audit.sha(audit.TARGET), evidence_sha256=audit.sha(audit.EVIDENCE),
        source_sha256={p: audit.sha(ROOT / p) for p in SOURCES},
        source_snapshot={p: (ROOT / p).read_text() for p in SOURCES},
        archive_sha256={p: audit.sha(ROOT / p) for p in sorted(paths)}, archive_sizes=sizes,
        target=target, python=sys.version, executable=sys.executable, platform=platform.platform(), machine=platform.machine(),
        new_cases_sha256=audit.digest(new_cases()), limits=LIMITS, differential=dict(status='Unavailable', probes=differential),
        target_changes={k: 'None; independent audit only' for k in
            ('acceptance_status', 'confidence', 'arithmetic', 'representations', 'mappings', 'transformations',
             'configuration_declarations', 'source_build', 'supported_domain', 'budgets')},
        prior_audit=dict(capture_sha256=audit.sha(DIRECTORY / (PRIOR + '.json')),
            correction='Sort sparse coordinates after cyclic permutation; strengthen independent phase-order audit; no challenged-target change',
            affected_new_cases=[r['name'] for r in audit.read(DIRECTORY / (PRIOR + '.json'))['new'] if r['result']['status'] == 'Invalid'],
            replay='All61 original and28 new inputs and all controls replayed; preserve all old costs'),
        affected_operational_cases=[], planning=False, adoption=False)


def retained_inventory():
    setup = audit.read(DIRECTORY / 'construction-breadth-v2-preflight.json')
    retained = setup['retained']
    disposition = audit.read(DIRECTORY / 'replacement-disposition-v1.json')
    audit.need(all(retained[k] == disposition[k] for k in retained), 'ticket66 inventory authority')
    requests = retained['request_associations']
    by_id = {r['identity']: r for r in requests}
    audit.need(len(by_id) == 140 and len(retained['inventory']['planned']) == 110 and
         len(retained['inventory']['additional']) == 30 and len(retained['inventory']['declines']) == 206, 'retained counts')
    for r in requests:
        partner = by_id[r['partner_identity']]
        audit.need(partner['partner_identity'] == r['identity'] and partner['direction'] != r['direction'] and
             partner['matrix_sha256'] == r['matrix_sha256'] and partner['limits'] == r['limits'], 'directional partner')
    # Compare original contexts/limits/controls with their separately pinned
    # authorities, without pretending that their absent LPs can be reconstructed.
    contract = audit.read(DIRECTORY / 'alternative-certification-contract-v1.json')
    audit.need(contract['probe_requests'] == retained['inventory']['planned'], 'original110 authority')
    challenge = audit.read(DIRECTORY / 'contract-revision-challenge-v1.json.xz')
    audit.need(challenge['original_declines'] == retained['inventory']['declines'], 'original206 authority')
    audit.need(len(challenge['records']) == 140, 'original30 authority')
    return dict(**retained, new_supported_basis_answers=0, original_declines_resolved=[],
        affected_readiness_lifecycle_whole_box_cases=[], historical_lp_models='Unavailable; new LPs distinct')


def retained_existence(records):
    """Independently derive the decisive old availability counterexamples."""
    proofs = []
    for row in records:
        name, model = row['name'], row['input']['model']
        n = len(model['c'])
        packet = dict(x=['1'] * n, d=['0'] * n, y=['0'] * (2 * len(model['rows'])))
        claim = row['input']['requests'][0]['claim']
        if row['family'] not in ('control', 'beyond-domain') or name.startswith('dimension-'):
            if claim == 'Optimal':
                objective = {j: v for j, v in enumerate(model['c']) if audit.Arithmetic().binary(v)}
                k = next(i for i, r in enumerate(model['rows']) if dict(r['a']) == objective)
                packet['y'][2 * k + 1] = '1'
            elif claim == 'Infeasible':
                packet['x'] = ['0'] * n
                packet['y'] += ['0'] * n
                k = next(i for i, r in enumerate(model['rows']) if audit.Arithmetic().binary(r['lower']) > 0)
                packet['y'][2 * k + 1] = '1'
                for j, v in model['rows'][k]['a']:
                    packet['y'][2 * len(model['rows']) + j] = str(audit.Arithmetic().binary(v))
            else:
                packet['x'][-1] = '0'
                packet['d'][0] = packet['d'][-1] = '1'
        elif name == 'retained68-near-singular-refusal':
            epsilon = audit.Arithmetic().binary(model['rows'][1]['a'][1][1]) - 1
            packet.update(x=['1', '0'], y=[str(-1 - 1/epsilon), str(1/epsilon)])
        elif name == 'retained68-lineality-no-vertex':
            packet.update(x=['1', '0'], y=['0', '1'])
        elif name == 'retained69-existing-ray-beyond-prefix':
            packet.update(x=['-1/3', '0', '2', '0', '0'], d=['-1/3', '1', '0', '0', '0'], y=['0'] * 7)
        else:
            continue
        reference = audit.mathematics(model, packet, audit.Arithmetic())
        audit.need(reference['claims'][claim], 'retained independent existence ' + name)
        proofs.append(dict(name=name, claim=claim, witness=packet, constructor_status=row['result']['status'],
            optimum=str(reference['lower']) if claim == 'Optimal' else None,
            interpretation='Offline existence proof only; never a constructor input'))
    return proofs


def new_probes(records):
    by_name = {r['name']: dict(input=r['input'], result=r['result']) for r in records}
    output = []
    def add(name, base, mutate, rebind=False):
        value = copy.deepcopy(by_name[base])
        mutate(value)
        if rebind:
            model = value['input']['model']
            audit.need(model['sense'] == 'min', 'rebound probe sense')
            value['result']['input_sha256'] = audit.digest(value['input'])
            for attempt in value['result']['attempts']:
                result = attempt['result']
                result.update(model_sha256=audit.digest(model), request_sha256=audit.digest(value['input']['requests'][attempt['index']]))
                if 'certificate' in result:
                    p = result['certificate']['packet']
                    p['model_sha256'] = audit.digest(model)
                    result['certificate']['normalized_result'].update(model_sha256=audit.digest(model), packet_sha256=audit.digest(p))
        output.append(dict(name=name, input=value))
    opt, far, ray = 'retained68-mixed-optimal', 'retained69-mixed-farkas', 'retained69-mixed-ray'
    def packet(v):
        return v['result']['attempts'][-1]['result']['certificate']['packet']
    add('rebound-false-primal', opt, lambda v: packet(v)['x'].__setitem__(2, '0'), True)
    add('rebound-false-dual', opt, lambda v: packet(v)['y'].__setitem__(1, '0'), True)
    add('rebound-tiny-objective', opt, lambda v: v['input']['model']['c'].__setitem__(0, h(1 + 2**-52)), True)
    add('rebound-false-Farkas', far, lambda v: packet(v)['y'].__setitem__(1, '0'), True)
    add('rebound-wrong-ray-direction', ray, lambda v: packet(v)['d'].__setitem__(1, '-1'), True)
    add('rebound-missing-start', ray, lambda v: packet(v).pop('x'), True)
    add('rebound-noncanonical-rational', opt, lambda v: packet(v)['x'].__setitem__(0, 'nan'), True)
    add('rebound-zero-denominator', opt, lambda v: packet(v)['x'].__setitem__(0, '1/0'), True)
    add('rebound-arithmetic-version', opt, lambda v: packet(v).__setitem__('version', 'rounded-f64'), True)
    add('rebound-stale-revision', opt, lambda v: packet(v).__setitem__('revision', 'stale'), True)
    add('rebound-unsupported-mapping', opt, lambda v: packet(v).__setitem__('mapping', 'Scaled'), True)
    add('rebound-changed-bound', opt, lambda v: v['input']['model']['bounds'][2].__setitem__(0, h(3)), True)
    add('rebound-offset', opt, lambda v: v['input']['model'].__setitem__('offset', h(6)), True)
    add('confidence-upgrade', opt, lambda v: v['result'].__setitem__('source_confidence', 'FixedConditional'))
    add('nominal-to-box-source', 'retained68-box-0.125', lambda v: v['result'].__setitem__('source_confidence', 'BoxCertified'))
    add('wrong-max-restoration', 'retained68-max-Gap', lambda v: v['result'].__setitem__('lower', '2/3'))
    add('uncertified-zero-gap', 'retained68-misleading-rounded-third', lambda v: v['result'].__setitem__('gap', '0'))
    add('uncertified-feasible-upper', 'retained68-misleading-rounded-third', lambda v: v['result'].__setitem__('upper', '1/3'))
    add('continued-after-certificate', opt, lambda v: v['result']['attempts'].append(copy.deepcopy(v['result']['attempts'][0])))
    add('failed-search-free-refund', 'shared-three-claims', lambda v: v['result']['ledger'].__setitem__('steps', 327680))
    return output


def run():
    frozen = audit.read(FREEZE)
    audit.need(frozen == identities(), 'audit frozen identity')
    audit.need(not CAPTURE.exists(), 'exclusive capture exists')
    start = time.monotonic_ns()
    prior_audit = audit.read(DIRECTORY / (PRIOR + '.json'))
    events, static, new, replay, probes, correction = [], [], [], [], [], []
    held = dict(prior_audit['reservations'])
    with JOURNAL.open('x') as stream:
        stream.write(json.dumps(dict(type='start', freeze_sha256=audit.sha(FREEZE))) + '\n')
    def append(value):
        with JOURNAL.open('a') as stream:
            stream.write(json.dumps(value, sort_keys=True) + '\n')
    def static_check(name, function, value, reservation=12_000_000):
        # A maximum of three packets with two <=2M traversals each. These
        # separate audit reservations cannot replenish operational budgets.
        held['static_audit_reserved_steps'] += reservation
        audit.need(held['static_audit_reserved_steps'] <= LIMITS['static_audit_reserved_steps'], 'static audit budget')
        append(dict(type='static-launch', name=name, reservation=reservation))
        before = time.monotonic_ns()
        answer = function(value)
        item = dict(name=name, result=answer, elapsed_ns=time.monotonic_ns()-before)
        static.append(item)
        append(dict(type='static-result', **item))
        return answer
    def call(script, value, allowance, *, reject=False):
        key = 'checking_reserved_steps' if script.startswith('verify') else 'construction_reserved_steps'
        audit.need(len(events) + len(prior_audit['events']) < LIMITS['public_calls'] and held[key] + allowance <= LIMITS[key], 'shared CLI budget')
        held[key] += allowance
        launch = dict(index=len(events), script=script, input=value, allowance=allowance, reject=reject)
        append(dict(type='launch', **launch))
        before = time.monotonic_ns()
        remaining = LIMITS['seconds'] - (before-start + prior_audit['elapsed_ns'])/1e9
        audit.need(remaining > 0, 'enclosing time budget')
        try:
            with tempfile.TemporaryDirectory() as folder:
                path = pathlib.Path(folder) / 'input.json'
                path.write_text(json.dumps(value, ensure_ascii=False))
                command = [sys.executable, str(ROOT / 'scripts' / script)]
                if script in ('certified_gap.py', 'verify_certified_gap.py'):
                    command.append('check')
                command += [str(path), '--steps', str(allowance)]
                process = subprocess.run(command, text=True, capture_output=True, timeout=min(30, remaining))
                event = dict(**launch, returncode=process.returncode, stdout=process.stdout, stderr=process.stderr,
                             elapsed_ns=time.monotonic_ns()-before)
        except (OSError, subprocess.TimeoutExpired) as error:
            event = dict(**launch, returncode=type(error).__name__, stdout=str(getattr(error, 'stdout', '')),
                         stderr=str(error), elapsed_ns=time.monotonic_ns()-before)
        events.append(event)
        append(dict(type='invocation', **event))
        audit.need(type(event['returncode']) is int and (event['returncode'] != 0) == reject, 'unexpected public outcome ' + script)
        return None if reject else json.loads(event['stdout'])
    try:
        evidence_bundle = bundle()
        static_check('inherited-evidence', audit.evidence_audit, evidence_bundle, 61 * 12_000_000)
        retained = retained_inventory()
        append(dict(type='retained-inventory', value=retained))
        evidence = evidence_bundle['capture']
        negative_proofs = static_check('retained-existence', retained_existence, evidence['records'], 61 * 2_000_000)
        append(dict(type='retained-existence', value=negative_proofs))
        for row in evidence['records']:
            answer = call('evaluate_construction.py', row['input'], row['steps'])
            audit.need(audit.without_time(answer) == audit.without_time(row['result']), 'changed deterministic construction ' + row['name'])
            record = dict(name=row['name'], input=row['input'], result=answer)
            static_check('replay-' + row['name'], audit.evaluation_audit, record)
            checked = call('verify_construction_evaluation.py', dict(input=row['input'], result=answer), 1_000_000)
            replay.append(dict(**record, public_verification=checked, original_record_sha256=audit.digest(row)))
        for row in new_cases():
            audit.need(len(new) < LIMITS['new_cases'], 'new cohort budget')
            reference = static_check('existence-' + row['name'], existence, row)
            answer = call('evaluate_construction.py', row['input'], row['steps'])
            record = dict(**row, result=answer, existence=reference)
            static_check(row['name'], audit.evaluation_audit, record)
            checked = call('verify_construction_evaluation.py', dict(input=row['input'], result=answer), 1_000_000)
            new.append(dict(**record, public_verification=checked))
            append(dict(type='new-record', record=new[-1]))
        for probe in evidence['probes'] + new_probes(evidence['records']):
            call('verify_construction_evaluation.py', probe['input'], 1_000_000, reject=True)
            probes.append(probe)
        for row in evidence['correction']:
            made = call('certified_gap.py', row['input'], 2_000_000)
            audit.need(audit.without_time(made) == audit.without_time(row['result']), 'corrected producer replay')
            value = dict(**row['input'], result=made)
            static_check('correction-' + row['name'], audit.packet_audit, value)
            call('verify_certified_gap.py', value, 1_000_000)
            damaged = copy.deepcopy(value)
            damaged['result']['gap'] = row['original_gap']
            call('verify_certified_gap.py', damaged, 1_000_000, reject=True)
            correction.append(dict(name=row['name'], input=value, rejected_gap=row['original_gap']))
        oversized = audit.read(DIRECTORY / 'construction-breadth-v2-oversize-input.json')
        diagnostic = call('evaluate_construction.py', oversized, 2_000_000)
        audit.need(diagnostic['status'] == 'ResourceLimit' and 'input_sha256' not in diagnostic and
                   diagnostic['ledger']['steps'] == 327680, 'known encoding diagnostic')
        call('verify_construction_evaluation.py', dict(input=oversized, result=diagnostic), 1_000_000, reject=True)
        elapsed = time.monotonic_ns()-start
        worker, child = [resource.getrusage(who).ru_maxrss for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
        audit.need(sys.platform == 'darwin' and max(worker, child) <= LIMITS['observed_rss_bytes'] and
                   elapsed + prior_audit['elapsed_ns'] <= LIMITS['seconds'] * 10**9, 'observed audit limits')
        capture = dict(version=STEM, freeze_sha256=audit.sha(FREEZE), retained=retained, static=static,
            retained_existence=negative_proofs,
            replay=replay, new=new, probes=probes, correction=correction, events=events, reservations=held,
            encoding_diagnostic=diagnostic, elapsed_ns=elapsed, combined_elapsed_ns=elapsed + prior_audit['elapsed_ns'],
            inherited_audit_costs=prior_audit['costs'], inherited_audit_reservations=prior_audit['reservations'],
            inherited_audit_public_calls=len(prior_audit['events']), worker_peak_rss_bytes=worker, child_peak_rss_bytes=child,
            costs=dict(cli_ns=sum(e['elapsed_ns'] for e in events), static_ns=sum(e['elapsed_ns'] for e in static),
                construction_steps=sum(r['result']['ledger']['steps'] for r in replay + new),
                correction_steps=sum(r['input']['result']['ledger']['steps'] for r in correction),
                diagnostic_steps=diagnostic['ledger']['steps'],
                internal_phase_wall_times='Unavailable', hard_process_memory='Unavailable',
                backend_fill='Unavailable; no sparse backend invoked', historical_and_development_aggregate='Unavailable'),
            summary=dict(replayed=61, new_cases=len(new), new_statuses=dict(collections.Counter(r['result']['status'] for r in new)),
                corruption_rejections=len(probes), corrected_gaps=len(correction), encoding_consistency='Failed; no model authority',
                supported_basis_answers=0, original_declines_resolved=[], planning=False, adoption=False))
        with CAPTURE.open('x') as stream:
            json.dump(capture, stream, sort_keys=True, indent=2)
        append(dict(type='complete', capture_sha256=audit.sha(CAPTURE)))
        return capture['summary']
    except Exception as error:
        append(dict(type='failed', reason=str(error), elapsed_ns=time.monotonic_ns()-start,
                    reservations=held, invocations=len(events), partial_work='Retained; no automatic retry or replenishment'))
        raise


def verify_capture():
    """Checking only; charge this separately from the frozen operational run."""
    audit.need(audit.read(FREEZE) == identities(), 'audit identity replay')
    capture = audit.read(CAPTURE)
    journal = [json.loads(l) for l in JOURNAL.read_text().splitlines()]
    audit.need(journal[0] == dict(type='start', freeze_sha256=audit.sha(FREEZE)) and
               journal[-1] == dict(type='complete', capture_sha256=audit.sha(CAPTURE)), 'audit endpoints')
    events = capture['events']
    launches = [e for e in journal if e['type'] == 'launch']
    terminals = [e for e in journal if e['type'] == 'invocation']
    audit.need(len(launches) == len(terminals) == len(events), 'audit launch conservation')
    for index, (launch, terminal, event) in enumerate(zip(launches, terminals, events)):
        audit.need(terminal == dict(type='invocation', **event) and event['index'] == index and
                   all(event[k] == v for k, v in launch.items() if k != 'type'), 'audit invocation association')
        audit.need(type(event['returncode']) is int and (event['returncode'] != 0) == event['reject'], 'audit invocation outcome')
    old = bundle()
    audit.evidence_audit(old)
    audit.need(capture['retained'] == retained_inventory() and
               capture['retained_existence'] == retained_existence(old['capture']['records']), 'retained replay')
    expected = []
    def expect(script, value, allowance, result=None, reject=False):
        expected.append(dict(script=script, input=value, allowance=allowance, result=result, reject=reject))
    for row, original in zip(capture['replay'], old['capture']['records']):
        audit.need(row['input'] == original['input'] and row['original_record_sha256'] == audit.digest(original) and
            audit.without_time(row['result']) == audit.without_time(original['result']), 'deterministic original replay')
        audit.evaluation_audit(row)
        expect('evaluate_construction.py', row['input'], original['steps'], row['result'])
        expect('verify_construction_evaluation.py', dict(input=row['input'], result=row['result']), 1_000_000, row['public_verification'])
    audit.need(len(capture['replay']) == 61 and len(capture['new']) == len(new_cases()), 'replayed cohort completeness')
    for row, fixture in zip(capture['new'], new_cases()):
        audit.need(all(row[k] == v for k, v in fixture.items()) and row['existence'] == existence(fixture), 'new cohort/reference replay')
        audit.evaluation_audit(row)
        expect('evaluate_construction.py', row['input'], row['steps'], row['result'])
        expect('verify_construction_evaluation.py', dict(input=row['input'], result=row['result']), 1_000_000, row['public_verification'])
    probes = old['capture']['probes'] + new_probes(old['capture']['records'])
    audit.need(capture['probes'] == probes, 'probe completeness')
    for probe in probes:
        expect('verify_construction_evaluation.py', probe['input'], 1_000_000, reject=True)
    for row, original in zip(capture['correction'], old['capture']['correction']):
        audit.packet_audit(row['input'])
        audit.need(row['name'] == original['name'] and row['input']['result'] == original['result'], 'gap correction association')
        expect('certified_gap.py', original['input'], 2_000_000, row['input']['result'])
        expect('verify_certified_gap.py', row['input'], 1_000_000)
        damaged = copy.deepcopy(row['input'])
        damaged['result']['gap'] = original['original_gap']
        expect('verify_certified_gap.py', damaged, 1_000_000, reject=True)
    audit.need(len(capture['correction']) == 4, 'gap correction completeness')
    oversized = audit.read(DIRECTORY / 'construction-breadth-v2-oversize-input.json')
    expect('evaluate_construction.py', oversized, 2_000_000, capture['encoding_diagnostic'])
    expect('verify_construction_evaluation.py', dict(input=oversized, result=capture['encoding_diagnostic']), 1_000_000, reject=True)
    audit.need(len(expected) == len(events), 'audit expected call count')
    for requested, event in zip(expected, events):
        audit.need(all(requested[k] == event[k] for k in ('script', 'input', 'allowance', 'reject')), 'audit expected call')
        if requested['result'] is not None:
            audit.need(json.loads(event['stdout']) == requested['result'], 'audit stdout association')
    for key, predicate in [('construction_reserved_steps', lambda e: not e['script'].startswith('verify')),
                           ('checking_reserved_steps', lambda e: e['script'].startswith('verify'))]:
        audit.need(capture['reservations'][key] == capture['inherited_audit_reservations'][key] +
                   sum(e['allowance'] for e in events if predicate(e)) <= LIMITS[key], 'audit reserved conservation')
    static_launches = [e for e in journal if e['type'] == 'static-launch']
    audit.need(capture['reservations']['static_audit_reserved_steps'] == capture['inherited_audit_reservations']['static_audit_reserved_steps'] +
               sum(e['reservation'] for e in static_launches) <= LIMITS['static_audit_reserved_steps'], 'static reservation conservation')
    audit.need([dict(type='static-result', **v) for v in capture['static']] == [e for e in journal if e['type'] == 'static-result'], 'static journal')
    audit.need(len(static_launches) == len(capture['static']) and
               all(launch['name'] == terminal['name'] for launch, terminal in zip(static_launches, capture['static'])), 'static launch/result pairing')
    costs = capture['costs']
    audit.need(costs['cli_ns'] == sum(e['elapsed_ns'] for e in events) and
               costs['static_ns'] == sum(e['elapsed_ns'] for e in capture['static']) and
               costs['cli_ns'] + costs['static_ns'] <= capture['elapsed_ns'] <= LIMITS['seconds'] * 10**9, 'audit time conservation')
    audit.need(costs['construction_steps'] == sum(r['result']['ledger']['steps'] for r in capture['replay'] + capture['new']), 'new/replayed work conservation')
    prior = audit.read(DIRECTORY / (PRIOR + '.json'))
    audit.need(capture['inherited_audit_costs'] == prior['costs'] and capture['inherited_audit_reservations'] == prior['reservations'] and
               capture['combined_elapsed_ns'] == capture['elapsed_ns'] + prior['elapsed_ns'], 'inherited audit cost conservation')
    audit.need(capture['combined_elapsed_ns'] <= LIMITS['seconds'] * 10**9 and
               capture['inherited_audit_public_calls'] == len(prior['events']) and
               len(events) + len(prior['events']) <= LIMITS['public_calls'], 'combined elapsed/public-call cap')
    audit.need(max(capture['worker_peak_rss_bytes'], capture['child_peak_rss_bytes'],
                   prior['worker_peak_rss_bytes'], prior['child_peak_rss_bytes']) <= LIMITS['observed_rss_bytes'], 'combined observed RSS cap')
    audit.need(costs['correction_steps'] == sum(r['input']['result']['ledger']['steps'] for r in capture['correction']) and
               costs['diagnostic_steps'] == capture['encoding_diagnostic']['ledger']['steps'], 'correction/diagnostic conservation')
    return dict(**capture['summary'], verification='Passed', static_check_reservation_upper_bound=8_000_000_000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'run', 'verify'])
    action = parser.parse_args().action
    if action == 'freeze':
        value = identities()
        with FREEZE.open('x') as stream:
            json.dump(value, stream, sort_keys=True, indent=2)
        print(json.dumps(dict(freeze_sha256=audit.sha(FREEZE))))
    elif action == 'run':
        print(json.dumps(run(), sort_keys=True))
    else:
        print(json.dumps(verify_capture(), sort_keys=True))


if __name__ == '__main__':
    main()
