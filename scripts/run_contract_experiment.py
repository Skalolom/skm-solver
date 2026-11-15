#!/usr/bin/env python3
"""Ticket 60: freeze, run, and independently verify bounded negative probes.

Use: python3 scripts/run_contract_experiment.py freeze|run|verify
No new solver calls. Oversized historical archives are refused, never filtered
and rebranded as a complete replay under a different cap.
"""
import argparse
import collections
import hashlib
import json
import lzma
import math
import pathlib
import platform
import resource
import subprocess
import sys
import time
from fractions import Fraction as Q

from contract_probe_gate import VERSION, Ledger, controls, gate, make_model
from evaluate_contract_experiment import validate_packet, validate_inventory, validate_ratio, validate_summary, validate_annotations, validate_costs
from run_signed_lu_defect import ROOT, sha, digest

BASE = 'bdcf2cac4686686dfa3fc2e995e885e4c10115e7'
DIRECTORY = ROOT/'docs/benchmarks'
PLAN = DIRECTORY/'alternative-certification-contract-v1.json'
FROZEN = DIRECTORY/'contract-experiment-frozen-v1.json'
EVIDENCE = DIRECTORY/'contract-experiment-v1.json.xz'
COST = DIRECTORY/'contract-experiment-cost-v1.json'
RAW = 'docs/benchmarks/ordering-equilibration-v1-2026-11-13.txt.xz'
INDEPENDENT = 'docs/benchmarks/signed-lu-defect-challenge-v1-2026-11-14.jsonl.xz'
PRIOR = 'docs/benchmarks/signed-sparse-action-v1-2026-11-14.jsonl.xz'
ARCHIVE_BYTES = 512*1024**2
ARCHIVE_RECORDS = 20000
PACKET_BYTES = 16*1024**2
SOURCES = ('scripts/contract_probe_gate.py', 'scripts/evaluate_contract_experiment.py',
           'scripts/run_contract_experiment.py', 'scripts/test_contract_experiment.py',
           'scripts/run_signed_lu_defect.py', 'scripts/evaluate_dependency_controlled.py',
           'scripts/evaluate_connected_signed.py')


def encoded(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(',', ':')).encode()


def identity():
    plan = json.loads(PLAN.read_text())
    for name, expected in {**plan['authority_sha256'], **plan['baseline_source_sha256']}.items():
        assert sha(ROOT/name) == expected, ('changed historical authority', name)
    assert sha(ROOT/'target/release/skm-solver') == plan['baseline_binary_sha256']
    return dict(ticket=60, version=VERSION, review_base=BASE,
                proposal_sha256=sha(PLAN), contract_sha256=sha(ROOT/'docs/alternative-certification-contract.md'),
                source_sha256={name: sha(ROOT/name) for name in SOURCES},
                baseline_binary_sha256=plan['baseline_binary_sha256'],
                baseline_source_sha256=plan['baseline_source_sha256'],
                authority_sha256=plan['authority_sha256'], limits=plan['new_gate_limits'],
                controls={k: dict(model=m, packet=p) for k, (m, p) in controls().items()},
                python=sys.version, python_binary_sha256=sha(pathlib.Path(sys.executable)),
                rustc=subprocess.check_output(['rustc', '--version'], text=True).strip(),
                platform=platform.platform(), machine=platform.machine(),
                arithmetic='binary64 nearest; gradual underflow; TwoSum/FMA; nextafter; no fast math',
                mappings='original coordinates; exact sparse transpose and negation only; no scaling',
                source_confidence='Unknown -> nominal evidence only; Fixed conditional; Box unsupported',
                numerical_work_added=0, offline_references='separate exact rationals, first nonzero pivot and substitution',
                reference_limits=dict(dimension=512, updates=4000000, fraction_bits=262144),
                inherited='all recorded work plus full bounds for absent phase counters; additive, not maximum',
                differential_reference='Unavailable: no optional external solver used',
                decoding='once per archive; cap 20000 records/512 MiB; reject entire oversized archive',
                packet_construction='8*(n+r+z+1) reserved gate terms before sparse view/packet construction',
                gate_terms='remaining shared 64*S; conservative block reservations before operations',
                payload='16*S logical eight-byte gate slots, includes canonical view and vectors; no inverse fill',
                supervisor='600 seconds and sampled worker RSS <=1 GiB; 50 ms sampling; parent trace separate')


def freeze():
    assert (sys.float_info.radix, sys.float_info.mant_dig) == (2, 53)
    assert math.ulp(0.) == 2.**-1074 and hasattr(math, 'fma')
    result = identity()
    FROZEN.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print('CONTRACT_EXPERIMENT_FROZEN', sha(FROZEN))


def bounded_archive(name, *, raw=False):
    """Read once. A refusal returns no partial records, including selected ones."""
    rows, count, size = [], 0, 0
    start = time.perf_counter_ns()
    with lzma.open(ROOT/name, 'rb') as source:
        while True:
            line = source.readline(min(PACKET_BYTES+1, ARCHIVE_BYTES-size+1))
            if not line:
                break
            count += 1
            size += len(line)
            if count > ARCHIVE_RECORDS or size > ARCHIVE_BYTES or len(line) > PACKET_BYTES:
                return [], dict(status='ResourceLimit', records_read=count, decoded_bytes=size,
                                elapsed_ns=time.perf_counter_ns()-start,
                                reason='archive records/bytes/line limit; entire archive refused')
            if raw:
                # We cannot know completeness until EOF. This archive exceeds
                # the frozen record cap; retain no partial family projection.
                continue
            rows.append(json.loads(line))
    return rows, dict(status='Complete', records_read=count, decoded_bytes=size,
                      elapsed_ns=time.perf_counter_ns()-start)


def supplied():
    plan = json.loads(PLAN.read_text())
    raw, raw_cost = bounded_archive(RAW, raw=True)
    assert not raw and raw_cost['status'] == 'ResourceLimit', 'review changed raw-archive coverage'
    independent, independent_cost = bounded_archive(INDEPENDENT)
    previous, previous_cost = bounded_archive(PRIOR)
    assert independent_cost['status'] == previous_cost['status'] == 'Complete'
    selected = {(r['cohort'], r['case'], r['op']): r for r in plan['probe_requests']}
    historical = {(r['cohort'], r['case'], r['op']): r for r in previous if 'cohort' in r}
    available = {}
    for r in independent:
        key = r.get('cohort'), r.get('case'), r.get('op')
        if key not in selected or key[0] != 'independent':
            continue
        s = dict(r['supplied'])
        s['matrix'] = [{int(j): v for j, v in row.items()} for row in s['matrix']]
        expected = selected[key]
        assert digest(s) == r['input_sha256'] == expected['input_sha256']
        a = [{int(j): v for j, v in row.items()} for row in s['matrix']]
        assert digest(a) == expected['matrix_sha256']
        assert digest(s['rhs']) == expected['rhs_sha256']
        assert digest(s['candidate']) == expected['candidate_sha256']
        assert s['direction'] == expected['direction'] and s['limits'] == expected['limits']
        assert key not in available
        available[key] = dict(identity=expected, supplied=dict(s, matrix=a),
                              historical=historical[key], numerical_producer=r)
    assert len(available) == 30
    assert previous[-1]['summary']['original_206_declines_remaining'] == plan['original_declines']
    return plan, available, {RAW: raw_cost, INDEPENDENT: independent_cost, PRIOR: previous_cost}


def inherited(record):
    # This is the COMPLETE prior proof chain, not just the latest proposal.
    old = record['historical']['work']
    return dict(terms=old['proof_terms_or_prior_reserved'],
                term_limit=old['proof_plus_driver_term_limit'],
                payload_ceiling_bytes=old['complete_payload_ceiling_bytes'],
                numerical_raw_solves=old['numerical_raw_solves'],
                numerical_corrections=old['numerical_corrections'],
                numerical_fresh_attempts=old['numerical_fresh_attempts'],
                complete_prior_work=old)


def orient(a, direction):
    if direction == 'Normal':
        return [{int(j): v for j, v in row.items()} for row in a]
    result = [{} for _ in a]
    for i, row in enumerate(a):
        for j, v in row.items():
            result[int(j)][i] = v
    return result


def pairs(available):
    grouped = collections.defaultdict(lambda: collections.defaultdict(list))
    for key, r in sorted(available.items()):
        s = r['supplied']
        group = key[:2], digest(s['matrix']), tuple(s['limits'])
        grouped[group][s['direction']].append(r)
    result = []
    for group, directions in sorted(grouped.items()):
        normal, transpose = directions['Normal'], directions['Transpose']
        assert len(normal) == len(transpose), ('missing directional partner', group)
        for left, right in zip(normal, transpose):
            for first, second in ((left, right), (right, left)):
                s, t = first['supplied'], second['supplied']
                n = len(s['matrix'])
                z = sum(map(len, s['matrix']))
                construction = Ledger(2*n+z+1)
                construction.charge(8*(2*n+z+1))
                a = orient(s['matrix'], s['direction'])
                model = make_model(t['rhs'], [dict(a=[[j, v] for j, v in sorted(row.items())],
                                   b=b, sense='eq') for row, b in zip(a, s['rhs'])])
                packet = dict(x=s['candidate'], y=[-v for v in t['candidate']],
                              d=[0.]*len(a), claim='Optimal', confidence='Unknown', revision=model['revision'])
                assert packet['x'] is not None
                result.append(dict(identity=first['identity']['input_sha256'],
                                   partner_identity=second['identity']['input_sha256'],
                                   model=model, packet=packet, construction_terms_reserved=construction.terms))
    assert len(result) == len(available)
    return result


def run_gate(model, packet):
    size = model['n']+model['r']+model['z']+1
    construction = 8*size
    # Pairs prepay their construction before orienting/copying sparse entries.
    # Tiny controls are frozen canonical input; reserve the same allowance.
    start = time.perf_counter_ns()
    result = gate(model, packet, term_limit=56*size)
    elapsed = time.perf_counter_ns()-start
    result['construction_terms_reserved'] = construction
    return result, elapsed


def check_gate(model, packet, result):
    size = model['n']+model['r']+model['z']+1
    value = dict(result)
    assert value.pop('construction_terms_reserved') == 8*size
    return validate_packet(model, packet, value, term_limit=56*size)


def basis_reference(s, cache):
    """Bounded exact first-pivot elimination with exact original substitution."""
    from evaluate_dependency_controlled import reference_factors, ResourceLimit
    from evaluate_connected_signed import apply_factors
    a = [{j: Q(v) for j, v in row.items()} for row in orient(s['matrix'], s['direction'])]
    key = digest(s['matrix']), s['direction']
    if key not in cache:
        try:
            cache[key] = reference_factors(a)
        except ResourceLimit:
            cache[key] = 'IndeterminateReference'
    factors = cache[key]
    if factors is None or factors == 'IndeterminateReference':
        return dict(kind='Singular' if factors is None else factors,
                    consistency='Unavailable', accuracy='Indeterminate', approximate_representability='Unresolved')
    b = list(map(Q, s['rhs']))
    point = apply_factors(*factors, b)
    assert all(sum((v*point[j] for j, v in row.items()), Q(0)) == u for row, u in zip(a, b))
    norm = lambda values: max(map(abs, values), default=Q(0))
    x = list(map(Q, s['candidate']))
    error = norm([v-u for v, u in zip(point, x)])/max(Q(1), norm(point))
    residual = norm([u-sum((v*x[j] for j, v in row.items()), Q(0)) for row, u in zip(a, b)])
    denominator = max(sum(map(abs, row.values())) for row in a)*norm(x)+norm(b)
    backward = residual/denominator if denominator else residual
    accurate = error <= Q(s['limits'][0]) and backward <= Q(s['limits'][1])
    return dict(kind='ExactRational', consistency='Unique', point=list(map(str, point)),
                accuracy='Accurate' if accurate else 'Inaccurate', forward=str(error), backward=str(backward),
                approximate_representability='Demonstrated' if accurate else 'Unresolved')


def summarize(plan, records, gates, tiny, references):
    return dict(verdict='RejectGeneralReplacement', merits_independent_challenge=True,
                   requested=len(records), tested=len(gates), unavailable=sum(r['status'] == 'Unavailable' for r in records),
                   original_declines=plan['original_declines'], original_declines_resolved=[],
                   operational_additions=0, operational_losses=0, architectural_revision_adopted=False,
                   lp_engine_planning=False, faer=plan['faer'], eta_cap=plan['eta_cap'],
                   statuses=dict(collections.Counter(r['result']['status'] for r in gates)),
                   tiny_statuses={name: r['result']['status'] for name, r in tiny.items()},
                   candidate_accuracy=dict(collections.Counter(r['accuracy'] for r in references.values())),
                   false_conclusions=0, new_supported_basis_answers=0, numerical_work_added=0)


def worker(output):
    assert identity() == json.loads(FROZEN.read_text()), 'changed frozen experiment'
    start = time.perf_counter_ns()
    plan, available, decode = supplied()
    reference_start = time.perf_counter_ns()
    cache, references = {}, {}
    for r in available.values():
        references[r['identity']['input_sha256']] = basis_reference(r['supplied'], cache)
    reference_ns = time.perf_counter_ns()-reference_start
    gates, gate_ns, check_ns = [], 0, 0
    for item in pairs(available):
        result, elapsed = run_gate(item['model'], item['packet'])
        gate_ns += elapsed
        then = time.perf_counter_ns()
        reference = check_gate(item['model'], item['packet'], result)
        check_ns += time.perf_counter_ns()-then
        gates.append(dict(item, result=result, exact_packet_reference=reference))
    tiny = {}
    for name, (model, packet) in controls().items():
        result, elapsed = run_gate(model, packet)
        gate_ns += elapsed
        then = time.perf_counter_ns()
        reference = check_gate(model, packet, result)
        check_ns += time.perf_counter_ns()-then
        tiny[name] = dict(model=model, packet=packet, result=result, exact_packet_reference=reference)
    # An independent algebraic reference, not a gate-side rational witness.
    assert Q(1)-3*Q(1/3) == Q(1, 2**54) and 3*(1/3) == 1.
    assert not tiny['N']['exact_packet_reference']['Optimal']
    assert not tiny['subnormal-N']['exact_packet_reference']['Optimal']
    for name in ('P', 'I', 'U', 'F', 'D', 'degenerate', 'fixed', 'zero-equality', 'graded-permuted'):
        assert tiny[name]['exact_packet_reference'][tiny[name]['packet']['claim']]
    m, p = controls()['degenerate']
    validate_ratio(m, p['x'], [-1.], dict(step='0', leaving=[0, 1]))
    expected, records = {}, []
    paired = {r['identity']: r for r in gates}
    for request in plan['probe_requests']:
        key = request['cohort'], request['case'], request['op']
        identifier = request['input_sha256']
        if key not in available:
            records.append(dict(request=request, status='Unavailable', reason='retained raw archive ResourceLimit',
                                inherited_work='Unavailable: source archive refused; no numerical/gate claim'))
            continue
        old = inherited(available[key])
        partner = available[next(k for k, v in available.items()
                                 if v['identity']['input_sha256'] == paired[identifier]['partner_identity'])]
        other = inherited(partner)
        combined = dict(terms=old['terms']+other['terms'], term_limit=old['term_limit']+other['term_limit'],
                        payload_ceiling_bytes=old['payload_ceiling_bytes']+other['payload_ceiling_bytes'],
                        normal_or_primary=old, transpose_or_partner=other)
        result = paired[identifier]['result']
        # Construction reservation is numerical/proof/checking work too.
        ledger = dict(terms=result['terms']+result['construction_terms_reserved'])
        assert ledger['terms'] <= result['limit']+result['construction_terms_reserved']
        expected[identifier] = combined
        records.append(dict(request=request, identity=identifier, status='Tested', inherited=combined,
                            gate=ledger, combined_terms=combined['terms']+ledger['terms'],
                            basis_reference=references[identifier],
                            source_confidence='Unknown/Unavailable; nominal diagnostics only',
                            operational_supported=False))
    validate_inventory([r for r in records if r['status'] == 'Tested'], expected)
    summary = summarize(plan, records, gates, tiny, references)
    evidence = dict(frozen_sha256=sha(FROZEN), requests=records, pairs=gates, controls=tiny,
                    available_inputs=list(available.values()), summary=summary,
                    ratio_control=dict(step='0', leaving=[0, 1], authority='offline rational bound ratios'),
                    unavailable=['Retained archive (80 requests) and independent recheck of its 206 identity associations',
                        'New supported basis answers and bounds; no retained policy replay performed',
                        'Box LP theorem; changing-basis lifecycle; recovery and warm starts',
                        'General candidate search; progress; differential solver; production LP engine',
                        'Backend LU fill/bytes; prior numerical per-probe elapsed time and RSS'])
    validate_annotations(evidence)
    result_bytes = encoded(evidence)
    then = time.perf_counter_ns()
    output.write_bytes(result_bytes+b'\n')
    serialization_ns = time.perf_counter_ns()-then
    total_ns = time.perf_counter_ns()-start
    costs = dict(decode=decode, reference_basis_ns=reference_ns, reference_gate_validation_ns=check_ns,
                 gate_ns=gate_ns, output_write_ns=serialization_ns, worker_total_ns=total_ns,
                 unassigned_worker_ns=total_ns-reference_ns-check_ns-gate_ns-serialization_ns-sum(r['elapsed_ns'] for r in decode.values()),
                 output_bytes=len(result_bytes)+1, worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 peak_rss_units='bytes on macOS; KiB on other Unix converted by supervisor',
                 numerical_new_counts=dict(solves=0, factors=0, corrections=0, inverse_proofs=0),
                 sparse_payload='canonical z entries; gate live slots reserved 16*S; source dictionaries/allocator excluded',
                 proposal_fill_entries=0, eta_payload_bytes=0, backend_lu_fill_bytes='Unavailable',
                 inherited_costs='Per-tested probe sum of both complete historical ledgers; repeated imports conservatively re-reserved',
                 timer_boundaries='sequential phases; no overlap; unassigned includes pairing/construction/hash/JSON encoding and imports')
    output.with_suffix('.cost.json').write_text(json.dumps(costs, sort_keys=True, indent=2)+'\n')


def supervise():
    output = ROOT/'.scratch/contract-experiment-worker.json'
    output.parent.mkdir(exist_ok=True)
    started = time.monotonic()
    command = [sys.executable, str(pathlib.Path(__file__).resolve()), 'worker', '--output', str(output)]
    child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    peak, samples = 0, 0
    while child.poll() is None:
        rss = subprocess.run(['ps', '-o', 'rss=', '-p', str(child.pid)], capture_output=True, text=True, check=False)
        if rss.returncode == 0 and rss.stdout.strip():
            peak = max(peak, int(rss.stdout.strip())*1024)
            samples += 1
        if time.monotonic()-started > 600 or peak > 1024**3:
            child.kill()
            stdout, stderr = child.communicate()
            COST.write_text(json.dumps(dict(status='ResourceLimit', command=command,
                            wall_seconds=time.monotonic()-started, sampled_rss_bytes=peak,
                            stdout=stdout, stderr=stderr), indent=2)+'\n')
            raise RuntimeError('worker resource limit; incomplete cost retained')
        try:
            stdout, stderr = child.communicate(timeout=.05)
        except subprocess.TimeoutExpired:
            continue
    stdout, stderr = child.communicate()
    attempt = dict(frozen_sha256=sha(FROZEN), returncode=child.returncode,
                   wall_ns=int((time.monotonic()-started)*1e9), sampled_peak_rss_bytes=peak,
                   stdout=stdout, stderr=stderr)
    with (DIRECTORY/'contract-experiment-attempts-v1.jsonl').open('a') as trace:
        trace.write(json.dumps(attempt, sort_keys=True)+'\n')
    if child.returncode != 0:
        COST.write_text(json.dumps(dict(status='WorkerFailure', frozen_sha256=sha(FROZEN),
                        command=command, wall_seconds=time.monotonic()-started,
                        sampled_worker_rss_bytes=peak, stdout=stdout, stderr=stderr), indent=2)+'\n')
        raise RuntimeError('worker failed; raw unsuccessful evidence retained in '+str(COST))
    with lzma.open(EVIDENCE, 'wb') as target:
        target.write(output.read_bytes())
    costs = json.loads(output.with_suffix('.cost.json').read_text())
    if sys.platform != 'darwin':
        costs['worker_peak_rss_bytes'] *= 1024
    costs.update(status='Complete', supervisor_wall_ns=int((time.monotonic()-started)*1e9),
                 sampled_worker_rss_bytes=peak, rss_samples=samples, sample_interval_seconds=.05,
                 enforcement='sampled resident memory, not a hard instantaneous allocation limit',
                 hard_memory_bound='Unavailable: sampling cannot exclude transient over-limit allocations',
                 evidence_sha256=sha(EVIDENCE), frozen_sha256=sha(FROZEN), command=command,
                 stdout=stdout, stderr=stderr)
    validate_costs(costs)
    COST.write_text(json.dumps(costs, sort_keys=True, indent=2)+'\n')
    print('CONTRACT_EXPERIMENT_COMPLETE', read_evidence()['summary']['statuses'])


def read_evidence():
    with lzma.open(EVIDENCE, 'rt') as source:
        return json.load(source)


def verify():
    assert identity() == json.loads(FROZEN.read_text()), 'changed frozen identity'
    costs, evidence = json.loads(COST.read_text()), read_evidence()
    validate_costs(costs)
    attempts = [json.loads(line) for line in (DIRECTORY/'contract-experiment-attempts-v1.jsonl').read_text().splitlines()]
    assert attempts[-1]['frozen_sha256'] == sha(FROZEN)
    assert attempts[-1]['returncode'] == 0 and attempts[-1]['stdout'] == attempts[-1]['stderr'] == ''
    assert attempts[-1]['sampled_peak_rss_bytes'] == costs['sampled_worker_rss_bytes']
    assert 0 <= attempts[-1]['wall_ns'] <= costs['supervisor_wall_ns']
    assert costs['output_bytes'] == len(encoded(evidence))+1
    assert costs['status'] == 'Complete' and costs['evidence_sha256'] == sha(EVIDENCE)
    assert evidence['frozen_sha256'] == costs['frozen_sha256'] == sha(FROZEN)
    validate_annotations(evidence)
    model, packet = controls()['degenerate']
    validate_ratio(model, packet['x'], [-1.], {k: evidence['ratio_control'][k] for k in ('step', 'leaving')})
    plan, available, decode = supplied()
    assert {k: {a: b for a, b in v.items() if a != 'elapsed_ns'} for k, v in decode.items()} == {
        k: {a: b for a, b in v.items() if a != 'elapsed_ns'} for k, v in costs['decode'].items()}
    assert evidence['available_inputs'] == json.loads(json.dumps(list(available.values())))
    derived = pairs(available)
    assert len(derived) == len(evidence['pairs']) == 30
    for expected, record in zip(derived, evidence['pairs']):
        for k, v in expected.items():
            assert v == record[k], ('changed original-model mapping/packet', k)
        assert check_gate(record['model'], record['packet'], record['result']) == record['exact_packet_reference']
    cache, expected_ledgers, references = {}, {}, {}
    by_identity = {r['identity']: r for r in evidence['pairs']}
    assert [r['request'] for r in evidence['requests']] == plan['probe_requests']
    for record in evidence['requests']:
        request = record['request']
        key = request['cohort'], request['case'], request['op']
        if key not in available:
            assert record == dict(request=request, status='Unavailable', reason='retained raw archive ResourceLimit',
                                  inherited_work='Unavailable: source archive refused; no numerical/gate claim')
            continue
        assert record['status'] == 'Tested' and record['identity'] == request['input_sha256']
        references[record['identity']] = basis_reference(available[key]['supplied'], cache)
        assert record['basis_reference'] == references[record['identity']]
        pair = by_identity[record['identity']]
        partner = next(v for v in available.values() if v['identity']['input_sha256'] == pair['partner_identity'])
        old, other = inherited(available[key]), inherited(partner)
        expected_ledgers[record['identity']] = dict(terms=old['terms']+other['terms'],
            term_limit=old['term_limit']+other['term_limit'],
            payload_ceiling_bytes=old['payload_ceiling_bytes']+other['payload_ceiling_bytes'],
            normal_or_primary=old, transpose_or_partner=other)
        assert record['gate']['terms'] == pair['result']['terms']+pair['result']['construction_terms_reserved']
    validate_inventory([r for r in evidence['requests'] if r['status'] == 'Tested'], expected_ledgers)
    for name, (model, packet) in controls().items():
        r = evidence['controls'][name]
        assert r['model'] == model and r['packet'] == packet
        assert check_gate(model, packet, r['result']) == r['exact_packet_reference']
    validate_summary(evidence['summary'], summarize(plan, evidence['requests'], evidence['pairs'], evidence['controls'], references))
    assert evidence['summary']['original_declines'] == plan['original_declines']
    assert evidence['summary']['original_declines_resolved'] == []
    assert evidence['summary']['verdict'] == 'RejectGeneralReplacement'
    assert evidence['summary']['lp_engine_planning'] is False
    print('CONTRACT_EXPERIMENT_VERIFIED 30 tested; 80 unavailable; 206 preserved')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'run', 'verify', 'worker'])
    parser.add_argument('--output', type=pathlib.Path)
    args = parser.parse_args()
    assert __debug__, 'run without -O'
    if args.action == 'freeze':
        freeze()
    elif args.action == 'run':
        supervise()
    elif args.action == 'verify':
        verify()
    else:
        assert args.output is not None
        worker(args.output)


if __name__ == '__main__':
    main()
