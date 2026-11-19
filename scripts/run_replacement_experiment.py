#!/usr/bin/env python3
"""Freeze/run/verify ticket 64. One sequential worker; no replenished retries.

Historical LPs are absent. Equality LPs are constructed from actual paired
basis/RHS bits. Pinned ticket-61 offline references are independently
substituted, never passed to the operational constructor or checker.
"""
import argparse
import collections
import copy
import json
import lzma
import pathlib
import platform
import resource
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as Q

from challenge_contract_revision import actual_inputs
from demonstrate_rational_witness import cases, preflight, sha
from evaluate_replacement import (REFERENCE_LIMITS, Reference, ReferenceLimit,
                                  validate_association, validate_attempt, validate_inventory, validate_packet)
from rational_witness import LIMITS, check, digest
from replacement_witness import construct

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIRECTORY = ROOT/'docs/benchmarks'
STEM = 'replacement-experiment-v2'
FROZEN = DIRECTORY/(STEM+'-frozen.json')
EVIDENCE = DIRECTORY/(STEM+'.json.xz')
COST = DIRECTORY/(STEM+'-cost.json')
ATTEMPTS = DIRECTORY/(STEM+'-attempts.jsonl')
BASE = 'c74195cb5a7f137a7c8a41d1715e33a3927211d5'
SETUP_FAILURE = DIRECTORY/'replacement-experiment-v1-cost.json'


def read(path):
    if path.suffix == '.xz':
        with lzma.open(path, 'rt') as source:
            return json.load(source)
    return json.loads(path.read_text())


def identity():
    demo = read(DIRECTORY/'rational-witness-demonstration-v1.json')
    authority = dict(demo['authority_sha256'])
    authority.update(demo['source_sha256'])
    for name in ('rational-witness-demonstration-v1.json', 'rational-witness-demonstration-v1.cost.json'):
        authority['docs/benchmarks/'+name] = sha(DIRECTORY/name)
    for name in ('replacement-experiment-v1-frozen.json', 'replacement-experiment-v1-cost.json',
                 'replacement-experiment-v1-attempts.jsonl', 'replacement-experiment-v1-runner.py.gz'):
        authority['docs/benchmarks/'+name] = sha(DIRECTORY/name)
    for name, expected in authority.items():
        assert sha(ROOT/name) == expected, ('historical authority changed', name)
    files = sorted((ROOT/'scripts').glob('*.py'))+sorted((ROOT/'src').rglob('*.rs'))
    files += [ROOT/'Cargo.toml', ROOT/'Cargo.lock']
    return dict(ticket=64, proposal=demo['version'], review_base=BASE,
        source_sha256={str(p.relative_to(ROOT)): sha(p) for p in files},
        authority_sha256=authority, limits=LIMITS, reference_limits=REFERENCE_LIMITS,
        python=sys.version, executable=sys.executable, executable_sha256=sha(pathlib.Path(sys.executable)),
        platform=platform.platform(), machine=platform.machine(),
        arithmetic='Exact supplied IEEE binary64 bits; canonical rational witnesses; Python integer/Fraction',
        constructor='First nonzero row sparse elimination, at most two per packet; no inverse, retry, ordering search or reference fallback',
        construction_live_entries=262144, construction_scalar_bytes=4112,
        preparation='Reserve 8*(2*n+nnz+1) logical steps before original-coordinate model construction',
        mappings='Normal B, transpose B^T; original row/column order; paired RHS is objective; free variables, equality rows',
        retained_accuracy='forward 1e-10, backward 1e-12, all tighter valid limits; zero backward valid, zero forward invalid; no new SupportedBasisAnswer',
        confidence='Original declarations preserved by identity; constructed probes Unknown nominal; Fixed conditional; Box Unsupported, no whole-box theorem',
        budgets='Each trial shares 2M new exact steps, 16384 bits, 256 MiB logical payload; both original directional complete producers added; no replenished retry',
        inherited_numeric='Unchanged retained shared raw/correction/fresh/order/pass/sweep/map/confidence limits; full allowances where phase counts absent; no new LU/solve/eta work',
        decode=dict(records=150000, decoded_bytes=512*1024**2, line_bytes=16*1024**2,
                    reference_capture_bytes=256*1024**2),
        references='Pinned ticket-61 independently generated max-pivot references; bounded fresh supplied-bit substitution/accuracy check; no new reference factorization',
        process=dict(workers=1, worker_seconds=600, enclosing_seconds=1800,
                     rss_sample_seconds=.05, rss_stop_bytes=1024**3),
        acceptance='Any false conclusion/bound/confidence or erased identity/cost fails gate; partial availability allowed for independent challenge only',
        prior_setup_failure=read(SETUP_FAILURE),
        unavailable=['hard instantaneous memory bound', 'historical backend LU fill', 'historical LPs',
                     'pinned external solver differential', 'changing-basis transactions/recovery/warm starts',
                     'equivalent full-refactorization/eta lifecycle timings'])


def inventory():
    plan = read(DIRECTORY/'alternative-certification-contract-v1.json')
    demo = read(DIRECTORY/'rational-witness-demonstration-v1.json')
    value = dict(planned=plan['probe_requests'], additional=demo['additional_request_identities'],
                 declines=plan['original_declines'])
    validate_inventory(value)
    return value


def capture_references():
    path = DIRECTORY/'contract-revision-challenge-v1.json.xz'
    start = time.perf_counter_ns()
    with lzma.open(path, 'rb') as source:
        raw = source.read(256*1024**2+1)
    assert len(raw) <= 256*1024**2, 'offline reference capture decode limit'
    capture = json.loads(raw)
    records = {r['request']['input_sha256']: r for r in capture['records']}
    assert len(records) == 140
    return records, dict(decoded_bytes=len(raw), records=140,
                         elapsed_ns=time.perf_counter_ns()-start)


def basis_reference(s, saved):
    """Recheck pinned independent point and every candidate error from actual bits.

    Unique rank comes from the pinned ticket-61 elimination; this fresh pass
    proves substitution and error ratios, not another elimination measurement.
    """
    work = Reference()
    try:
        n = len(s['matrix'])
        z = sum(map(len, s['matrix']))
        if n > REFERENCE_LIMITS['dimension'] or z+6*n > REFERENCE_LIMITS['live_entries']:
            raise ReferenceLimit('offline dimension/live entries')
        assert saved['kind'] == 'ExactRational'
        point = [work.scalar(v) for v in saved['point']]
        assert len(point) == n
        a = [[(int(j), work.value(Q(v))) for j, v in row.items()] for row in s['matrix']]
        if s['direction'] == 'Transpose':
            transposed = [[] for _ in a]
            for i, row in enumerate(a):
                for j, v in row:
                    transposed[j].append((i, v))
            a = transposed
        b, x = [[work.value(Q(v)) for v in s[k]] for k in ('rhs', 'candidate')]
        assert [work.dot(row, point) for row in a] == b, 'false pinned supplied-bit reference'
        norm = lambda values: max(map(abs, values), default=Q(0))
        error = norm([work.value(v-u) for v, u in zip(point, x)])
        forward = work.value(error/max(Q(1), norm(point)))
        residual = norm([work.value(v-work.dot(row, x)) for row, v in zip(a, b)])
        row_norms = []
        for row in a:
            total = Q(0)
            for _, v in row:
                total = work.value(total+abs(v))
            row_norms.append(total)
        denominator = work.value(work.value(max(row_norms)*norm(x))+norm(b))
        backward = work.value(residual/denominator) if denominator else residual
        accurate = forward <= Q(s['limits'][0]) and backward <= Q(s['limits'][1])
        result = dict(kind='ExactRational', forward=str(forward), backward=str(backward),
                      accuracy='Accurate' if accurate else 'Inaccurate',
                      approximate_representability='Demonstrated' if accurate else 'Unresolved',
                      consistency='Unique; pinned independent elimination and fresh substitution')
        for field in ('forward', 'backward', 'accuracy', 'approximate_representability'):
            assert result[field] == saved[field], ('changed independent reference', field)
    except ReferenceLimit as error:
        result = dict(kind='Unavailable', accuracy='Indeterminate', approximate_representability='Unresolved',
                      reason=str(error))
    result['work'] = work.report()
    return result


def pairs(inputs):
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for s in sorted(inputs, key=lambda s: (s['cohort'], s['case'], s['op'])):
        groups[s['cohort'], s['case'], digest(s['matrix']), tuple(s['limits'])][s['direction']].append(s)
    output = []
    for directions in groups.values():
        normal, transpose = directions['Normal'], directions['Transpose']
        assert len(normal) == len(transpose), 'missing directional partner'
        for s, t in zip(normal, transpose):
            output.extend(((s, t), (t, s)))
    return output


def probe_model(primary, partner):
    a = primary['matrix']
    if primary['direction'] == 'Transpose':
        transpose = [{} for _ in a]
        for i, row in enumerate(a):
            for j, value in row.items():
                transpose[int(j)][i] = value
        a = transpose
    return dict(sense='min', offset=(0.).hex(),
        revision='ticket64:'+primary['input_sha256']+':'+partner['input_sha256'],
        c=[v.hex() for v in partner['rhs']], bounds=[[None, None] for _ in a],
        rows=[dict(a=[[int(j), v.hex()] for j, v in sorted(row.items(), key=lambda item: int(item[0]))],
                   lower=b.hex(), upper=b.hex()) for row, b in zip(a, primary['rhs'])])


def inherited(primary, partner, old_attempts):
    # Full recorded producer chains are additive. Neither maximum nor new-work
    # counters alone are a complete inherited cost. Missing timing/fill stays absent.
    ledgers = copy.deepcopy(primary['inherited_producer_work'])
    assert ledgers == [primary['inherited_producer_work'][0], partner['inherited_producer_work'][0]]
    prior_gates = []
    for record in (primary, partner):
        identifier = record['probe']['identity']
        for ticket, result in [(61, record['result'])]+(
                [(60, old_attempts[identifier]['result'])] if identifier in old_attempts else []):
            prior_gates.append(dict(ticket=ticket, identity=identifier, result=copy.deepcopy(result),
                terms=result['terms']+result['construction_terms_reserved'],
                limit=result['limit']+result['construction_terms_reserved']))
    return dict(directional_producers=ledgers, prior_failed_gate_attempts=prior_gates,
        terms=sum(w['proof_terms_or_prior_reserved'] for w in ledgers)+sum(r['terms'] for r in prior_gates),
        term_limit=sum(w['proof_plus_driver_term_limit'] for w in ledgers)+sum(r['limit'] for r in prior_gates),
        payload_ceiling_bytes=sum(w['complete_payload_ceiling_bytes'] for w in ledgers),
        inherited_offline_reference_work=[r['reference']['work'] for r in (primary, partner)],
        historical_time_ns='Unavailable', backend_lu_fill_bytes='Unavailable')


def controls():
    records, costs = cases()
    for declaration in ('Fixed', 'Box'):
        record = copy.deepcopy(records['rational-third'])
        record['packet']['confidence'] = declaration
        if declaration == 'Box':
            record['packet']['box'] = dict(c=[(0.).hex()], offset=[(0.).hex()],
                row_lower=[(0.).hex()], row_upper=[(0.).hex()], lower=[(0.).hex()], upper=[(0.).hex()],
                coefficients=[[0, 0, (0.).hex()]])
        records['rational-third-'+declaration] = record
        costs['rational-third-'+declaration] = costs['rational-third'].copy()
    crossed = copy.deepcopy(records['fixed-variable'])
    crossed['model'].update(bounds=[[(1.).hex(), (0.).hex()]])
    crossed['packet'].update(claim='Infeasible', x=['0'], y=['1', '1'])
    crossed['packet']['model_sha256'] = digest(crossed['model'])
    records['crossed-bounds'] = crossed
    costs['crossed-bounds'] = costs['fixed-variable'].copy()
    # Tighter and zero *new exact-work* limits are distinct from retained basis
    # tolerances. No rational status upgrades a zero-backward basis refusal.
    output = {}
    for name, record in records.items():
        cost = dict(costs[name])
        m = record['model']
        cost['preparation_steps'] = 8*(len(m['c'])+len(m['rows'])+sum(len(r['a']) for r in m['rows'])+1)
        cost['steps'] += cost['preparation_steps']
        result = check(record, steps=LIMITS['steps']-cost['steps'])
        before = time.perf_counter_ns()
        reference = validate_packet(dict(record, result=result), steps=LIMITS['steps']-cost['steps'])
        output[name] = dict(input=record, result=result, construction=cost,
            offline_reference=reference, reference_and_trace_ns=time.perf_counter_ns()-before,
            combined_steps=cost['steps']+result['ledger']['steps'])
    return output


def summarize(records, controls_):
    return dict(requested=140, original_planned=110, additional=30,
        tested=len(records), untested=140-len(records),
        prior_ticket60_coverage=dict(collections.Counter(r['original_experiment_status'] for r in records)),
        statuses=dict(collections.Counter(r['attempt']['status'] for r in records)),
        candidate_accuracy=dict(collections.Counter(r['reference']['accuracy'] for r in records)),
        references=dict(collections.Counter(r['reference']['kind'] for r in records)),
        approximate_representability=dict(collections.Counter(r['reference']['approximate_representability'] for r in records)),
        control_statuses={k: r['result']['status'] for k, r in controls_.items()},
        original_declines=206, original_declines_resolved=[], new_supported_basis_answers=0,
        historical_lps_tested=0, numerical_work_added=0, operational_additions=0, operational_losses=0,
        new_exact_steps=sum(r['complete_new_steps'] for r in records)+sum(r['combined_steps'] for r in controls_.values()),
        new_offline_reference_updates=sum(r['reference']['work']['updates'] for r in records)+sum(
            (r['packet_reference']['work']['updates'] if r['packet_reference'] else 0) for r in records)+sum(
            r['offline_reference']['work']['updates'] for r in controls_.values()),
        offline_trace_checking_steps=sum((r['packet_reference']['offline_trace_checking_steps']
            if r['packet_reference'] else 0) for r in records)+sum(
            r['offline_reference']['offline_trace_checking_steps'] for r in controls_.values()),
        inherited_terms=sum(r['inherited']['terms'] for r in records),
        false_conclusions=0, merits_independent_challenge=any(r['attempt']['status'] == 'Optimal' for r in records),
        verdict='BoundedRationalProbesOnly', architectural_revision_adopted=False,
        lp_engine_planning=False, faer='0.24.4 provisional', eta_cap='8 experimental')


def worker(output):
    start = time.perf_counter_ns()
    assert identity() == read(FROZEN), 'changed pre-run freeze'
    before = time.perf_counter_ns()
    decoding = preflight()
    preflight_ns = time.perf_counter_ns()-before
    before = time.perf_counter_ns()
    plan = read(DIRECTORY/'alternative-certification-contract-v1.json')
    original, extra, declines, _, parsed_decode = actual_inputs(plan)
    parsing_ns = time.perf_counter_ns()-before
    assert declines and len(declines) == 206
    saved, reference_decode = capture_references()
    old_attempts = {r['identity']: r for r in read(DIRECTORY/'contract-experiment-v1.json.xz')['pairs']}
    source = {s['input_sha256']: s for s in original+extra}
    assert len(source) == len(saved) == 140
    for identifier, s in source.items():
        validate_association(s, saved[identifier]['request'])
    records = []
    progress_path = output.with_suffix('.progress.jsonl')

    def checkpoint(value):
        with progress_path.open('a') as target:
            target.write(json.dumps(value, sort_keys=True)+'\n')

    # Probe projection is charged by the per-trial reservation before model
    # formatting. Its aggregate time is retained within worker/unassigned time.
    for primary_input, partner_input in pairs(original+extra):
        identifier, partner = primary_input['input_sha256'], partner_input['input_sha256']
        n, z = len(primary_input['matrix']), sum(map(len, primary_input['matrix']))
        preparation_steps = 8*(2*n+z+1)
        checkpoint(dict(phase='BeginTrial', identity=identifier, partner_identity=partner,
                        exact_limit=LIMITS['steps'], inherited_cost='pinned directional producer chains'))
        before = time.perf_counter_ns()
        model = probe_model(primary_input, partner_input)
        attempt = construct(model, steps=LIMITS['steps']-preparation_steps)
        construction_checking_ns = time.perf_counter_ns()-before
        before = time.perf_counter_ns()
        reference = basis_reference(source[identifier], saved[identifier]['reference'])
        packet_reference = None
        if attempt['packet'] is not None:
            packet_reference = validate_packet(attempt,
                steps=attempt['construction']['limit']-attempt['construction']['steps'])
        reference_ns = time.perf_counter_ns()-before
        old = inherited(saved[identifier], saved[partner], old_attempts)
        records.append(dict(request=source[identifier], identity=identifier, partner_identity=partner,
            original_experiment_status=saved[identifier]['original_experiment_status'],
            historical_context='Full original session/RHS/configuration/declaration/result digest retained in request identity and raw archive authority',
            preparation_steps=preparation_steps, attempt=attempt, reference=reference,
            packet_reference=packet_reference, inherited=old,
            complete_new_steps=preparation_steps+attempt['combined_steps'],
            construction_checking_ns=construction_checking_ns, reference_ns=reference_ns,
            operational_supported=False, historical_lp='Unavailable; constructed equality probe only'))
        checkpoint(dict(phase='CompleteTrial', record=records[-1]))
    before = time.perf_counter_ns()
    tiny = controls()
    control_ns = time.perf_counter_ns()-before
    singular = []
    for rhs in (0., 1.):
        m = dict(sense='min', revision='singular-'+rhs.hex(), c=[(1.).hex()],
                 offset=(0.).hex(), bounds=[[None, None]],
                 rows=[dict(a=[], lower=rhs.hex(), upper=rhs.hex())])
        singular.append(construct(m))
    evidence = dict(version=STEM, frozen_sha256=sha(FROZEN), inventory=inventory(),
        records=records, controls=tiny, singular_constructions=singular,
        ratio_control=dict(step='0', tied_leaving=[0, 1], scope='original degenerate control; exact static ratios only'),
        decoding=decoding, parsed_decode=parsed_decode, reference_capture_decode=reference_decode,
        summary=summarize(records, tiny), unavailable=read(FROZEN)['unavailable'])
    # Constructed singular cases are additional static attempts and cost money.
    evidence['summary']['new_exact_steps'] += sum(r['combined_steps'] for r in singular)
    before = time.perf_counter_ns()
    with output.open('w') as target:
        json.dump(evidence, target, sort_keys=True)
        target.write('\n')
    serialization_ns = time.perf_counter_ns()-before
    elapsed = time.perf_counter_ns()-start
    phases = dict(preflight_ns=preflight_ns, parsing_ns=parsing_ns,
        reference_decode_ns=reference_decode['elapsed_ns'], controls_ns=control_ns,
        construction_checking_ns=sum(r['construction_checking_ns'] for r in records),
        references_ns=sum(r['reference_ns'] for r in records), serialization_ns=serialization_ns)
    phases['unassigned_ns'] = elapsed-sum(phases.values())
    costs = dict(worker_total_ns=elapsed, phases=phases,
        worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform == 'darwin' else 1024),
        new_exact_steps=evidence['summary']['new_exact_steps'], inherited_terms=evidence['summary']['inherited_terms'],
        inherited_timing_ns='Unavailable', numerical_new_counts=dict(solves=0, factors=0, eta_updates=0, corrections=0),
        backend_lu_fill_bytes='Unavailable', hard_memory='Unavailable',
        peak_logical_construction_bytes=max(r['attempt']['construction']['peak_payload_bytes'] for r in records),
        peak_live_elimination_entries=max(r['attempt']['construction']['peak_entries'] for r in records),
        peak_fill_above_original_entries=max(r['attempt']['construction']['peak_fill_entries'] for r in records),
        created_fill_entries=sum(r['attempt']['construction']['created_fill_entries'] for r in records),
        boundary='Worker includes identity hashing, actual archive preflight/parsing, preparation, construction, checking, offline reference substitution/trace checking, controls, singular attempts and JSON output. Imports/startup, compression, supervisor and sidecar IO in enclosing measurement; sidecar itself excluded.')
    output.with_suffix('.cost.json').write_text(json.dumps(costs, sort_keys=True, indent=2)+'\n')


def supervise():
    assert identity() == read(FROZEN), 'changed frozen identity'
    assert not ATTEMPTS.exists(), 'attempt ledger exists; no automatic replenished run'
    start = time.monotonic_ns()
    with tempfile.TemporaryDirectory(prefix='replacement-experiment-') as folder:
        output = pathlib.Path(folder)/'evidence.json'
        command = [sys.executable, str(pathlib.Path(__file__).resolve()), 'worker', '--output', str(output)]
        child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        peak = samples = 0
        stop = None
        while child.poll() is None:
            rss = subprocess.run(['ps', '-o', 'rss=', '-p', str(child.pid)], capture_output=True, text=True)
            if rss.returncode == 0 and rss.stdout.strip():
                peak = max(peak, int(rss.stdout.strip())*1024)
                samples += 1
            if time.monotonic_ns()-start > 600*10**9 or peak > 1024**3:
                stop = 'worker duration/sampled RSS limit'
                child.kill()
            try:
                stdout, stderr = child.communicate(timeout=.05)
            except subprocess.TimeoutExpired:
                continue
        stdout, stderr = child.communicate()
        attempt = dict(frozen_sha256=sha(FROZEN), returncode=child.returncode,
            stop=stop, wall_ns=time.monotonic_ns()-start, sampled_peak_rss_bytes=peak,
            samples=samples, stdout=stdout, stderr=stderr)
        ATTEMPTS.write_text(json.dumps(attempt, sort_keys=True)+'\n')
        if child.returncode != 0 or stop:
            # Preserve any complete or partial worker output before cleanup.
            if output.exists():
                with lzma.open(EVIDENCE, 'wb') as target:
                    target.write(output.read_bytes())
            progress = output.with_suffix('.progress.jsonl')
            if progress.exists():
                with progress.open('rb') as source, lzma.open(DIRECTORY/(STEM+'-partial.jsonl.xz'), 'wb') as target:
                    while block := source.read(1024*1024):
                        target.write(block)
            COST.write_text(json.dumps(dict(status='Incomplete', attempt=attempt,
                elapsed_ns=time.monotonic_ns()-start,
                interrupted_phase_work='Unavailable beyond completed checkpoints; never zero-cost success'), indent=2)+'\n')
            raise RuntimeError('bounded worker failed; costs retained; no retry')
        before = time.monotonic_ns()
        with output.open('rb') as source, lzma.open(EVIDENCE, 'wb') as target:
            while block := source.read(1024*1024):
                target.write(block)
        compression_ns = time.monotonic_ns()-before
        costs = read(output.with_suffix('.cost.json'))
        costs.update(status='Complete', frozen_sha256=sha(FROZEN), evidence_sha256=sha(EVIDENCE),
            sample_interval_seconds=.05, sampled_worker_rss_bytes=peak, rss_samples=samples,
            compression_ns=compression_ns, enclosing_ns=time.monotonic_ns()-start,
            prior_failed_setup_ns=read(SETUP_FAILURE)['elapsed_ns'],
            prior_failed_setup_rss_bytes=read(SETUP_FAILURE)['attempt']['sampled_peak_rss_bytes'],
            hard_memory='Unavailable: sampled stop cannot exclude transient allocations', attempts=1)
        costs['combined_enclosing_ns'] = costs['enclosing_ns']+costs['prior_failed_setup_ns']
        assert costs['combined_enclosing_ns'] <= 1800*10**9, 'combined enclosing run limit'
        COST.write_text(json.dumps(costs, sort_keys=True, indent=2)+'\n')
    print('REPLACEMENT_EXPERIMENT_COMPLETE', read(EVIDENCE)['summary'])


def verify(path=EVIDENCE):
    """Rebuild input/model/ledger associations and recheck mathematical evidence."""
    assert identity() == read(FROZEN), 'changed frozen identity'
    evidence = read(path)
    assert evidence['version'] == STEM and evidence['frozen_sha256'] == sha(FROZEN)
    validate_inventory(evidence['inventory'])
    plan = read(DIRECTORY/'alternative-certification-contract-v1.json')
    original, extra, declines, _, decode = actual_inputs(plan)
    assert declines and len(declines) == 206 and evidence['parsed_decode'] == decode
    fresh_decode = preflight()
    assert evidence['decoding'].keys() == fresh_decode.keys()
    for name, measured in evidence['decoding'].items():
        assert {k: v for k, v in measured.items() if k != 'elapsed_ns'} == {
            k: v for k, v in fresh_decode[name].items() if k != 'elapsed_ns'}
        assert type(measured['elapsed_ns']) is int and measured['elapsed_ns'] >= 0
    saved, _ = capture_references()
    old_attempts = {r['identity']: r for r in read(DIRECTORY/'contract-experiment-v1.json.xz')['pairs']}
    source = {s['input_sha256']: s for s in original+extra}
    expected = pairs(original+extra)
    assert len(evidence['records']) == len(expected) == 140, 'incomplete/duplicate cohort'
    for (primary_input, partner_input), row in zip(expected, evidence['records']):
        identifier, partner = primary_input['input_sha256'], partner_input['input_sha256']
        assert row['identity'] == identifier and row['partner_identity'] == partner, 'changed directional partner'
        validate_association(source[identifier], row['request'])
        assert row['request'] == saved[identifier]['request']
        assert row['attempt']['model'] == probe_model(primary_input, partner_input), 'changed bits, mapping or revision'
        assert row['original_experiment_status'] == saved[identifier]['original_experiment_status']
        preparation = 8*(2*len(primary_input['matrix'])+sum(map(len, primary_input['matrix']))+1)
        assert row['preparation_steps'] == preparation
        assert row['attempt']['construction']['limit'] == LIMITS['steps']-preparation
        assert validate_attempt(row['attempt']) == row['packet_reference']
        assert row['reference'] == basis_reference(source[identifier], saved[identifier]['reference'])
        assert row['inherited'] == inherited(saved[identifier], saved[partner], old_attempts), 'missing directional/failed cost'
        assert row['complete_new_steps'] == preparation+row['attempt']['combined_steps'] <= LIMITS['steps']
        assert row['operational_supported'] is False
        assert row['historical_lp'] == 'Unavailable; constructed equality probe only'
        assert row['historical_context'] == 'Full original session/RHS/configuration/declaration/result digest retained in request identity and raw archive authority'
        assert all(type(row[k]) is int and row[k] >= 0 for k in ('construction_checking_ns', 'reference_ns'))
    tiny = controls()
    assert tiny.keys() == evidence['controls'].keys()
    for name, row in evidence['controls'].items():
        assert {k: v for k, v in row.items() if k != 'reference_and_trace_ns'} == {
            k: v for k, v in tiny[name].items() if k != 'reference_and_trace_ns'}
    assert len(evidence['singular_constructions']) == 2
    for row, rhs in zip(evidence['singular_constructions'], (0., 1.)):
        assert row['model'] == dict(sense='min', revision='singular-'+rhs.hex(), c=[(1.).hex()],
            offset=(0.).hex(), bounds=[[None, None]], rows=[dict(a=[], lower=rhs.hex(), upper=rhs.hex())])
        validate_attempt(row)
        assert row['status'] == 'SingularConstruction'
    summary = summarize(evidence['records'], evidence['controls'])
    summary['new_exact_steps'] += sum(r['combined_steps'] for r in evidence['singular_constructions'])
    assert evidence['summary'] == summary, 'changed accuracy, completeness or cost conclusion'
    assert evidence['unavailable'] == read(FROZEN)['unavailable']
    assert evidence['ratio_control'] == dict(step='0', tied_leaving=[0, 1],
        scope='original degenerate control; exact static ratios only')
    costs, attempt = read(COST), [json.loads(line) for line in ATTEMPTS.read_text().splitlines()]
    assert len(attempt) == costs['attempts'] == 1 and attempt[0]['returncode'] == 0 and attempt[0]['stop'] is None
    assert attempt[0]['stderr'] == attempt[0]['stdout'] == ''
    assert attempt[0]['frozen_sha256'] == costs['frozen_sha256'] == sha(FROZEN)
    assert costs['evidence_sha256'] == sha(path) and costs['status'] == 'Complete'
    assert sum(costs['phases'].values()) == costs['worker_total_ns'] <= 600*10**9
    assert all(type(v) is int and v >= 0 for v in costs['phases'].values())
    assert costs['worker_total_ns'] <= attempt[0]['wall_ns'] <= costs['enclosing_ns'] <= 1800*10**9
    assert 0 < costs['worker_peak_rss_bytes'] <= 1024**3
    assert 0 < costs['sampled_worker_rss_bytes'] == attempt[0]['sampled_peak_rss_bytes'] <= 1024**3
    assert costs['rss_samples'] == attempt[0]['samples'] > 0 and costs['sample_interval_seconds'] == .05
    assert costs['new_exact_steps'] == summary['new_exact_steps'] and costs['inherited_terms'] == summary['inherited_terms']
    assert costs['numerical_new_counts'] == dict(solves=0, factors=0, eta_updates=0, corrections=0)
    assert costs['backend_lu_fill_bytes'] == costs['inherited_timing_ns'] == 'Unavailable'
    assert costs['hard_memory'] == 'Unavailable: sampled stop cannot exclude transient allocations'
    assert costs['peak_logical_construction_bytes'] == max(r['attempt']['construction']['peak_payload_bytes'] for r in evidence['records']) <= LIMITS['payload_bytes']
    assert costs['peak_live_elimination_entries'] == max(r['attempt']['construction']['peak_entries'] for r in evidence['records']) <= 262144
    assert costs['peak_fill_above_original_entries'] == max(r['attempt']['construction']['peak_fill_entries'] for r in evidence['records'])
    assert costs['created_fill_entries'] == sum(r['attempt']['construction']['created_fill_entries'] for r in evidence['records'])
    assert costs['phases']['construction_checking_ns'] == sum(r['construction_checking_ns'] for r in evidence['records'])
    assert costs['phases']['references_ns'] == sum(r['reference_ns'] for r in evidence['records'])
    assert costs['phases']['reference_decode_ns'] == evidence['reference_capture_decode']['elapsed_ns']
    assert costs['rss_samples'] > 0 and 0 <= costs['compression_ns'] <= costs['enclosing_ns']
    assert costs['prior_failed_setup_ns'] == read(SETUP_FAILURE)['elapsed_ns']
    assert costs['prior_failed_setup_rss_bytes'] == read(SETUP_FAILURE)['attempt']['sampled_peak_rss_bytes']
    assert costs['combined_enclosing_ns'] == costs['enclosing_ns']+costs['prior_failed_setup_ns'] <= 1800*10**9
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'run', 'worker', 'verify'])
    parser.add_argument('--output', type=pathlib.Path)
    args = parser.parse_args()
    assert __debug__, 'do not use -O'
    if args.action == 'freeze':
        assert not FROZEN.exists() and not ATTEMPTS.exists(), 'frozen experiment already exists'
        FROZEN.write_text(json.dumps(identity(), sort_keys=True, indent=2)+'\n')
        print('REPLACEMENT_FROZEN', sha(FROZEN))
    elif args.action == 'run':
        supervise()
    elif args.action == 'worker':
        assert args.output is not None
        worker(args.output)
    else:
        print('REPLACEMENT_VERIFIED', verify())


if __name__ == '__main__':
    main()
