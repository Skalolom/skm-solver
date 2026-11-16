#!/usr/bin/env python3
"""Ticket 61 offline challenge. Rational references never enter the gate.

packet FILE checks mathematical evidence without trusting capture hashes.
audit OUTPUT reconstructs the actual retained inputs under separate audit limits.
verify OUTPUT repeats that audit and compares the complete published result.
"""
import argparse
import collections
import json
import lzma
import math
import pathlib
import platform
import resource
import sys
import time
from fractions import Fraction as Q

from contract_probe_gate import gate
from run_signed_lu_defect import sha, digest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIRECTORY = ROOT/'docs/benchmarks'
VERSION = 'contract-revision-independent-challenge-v1'
BASE = 'aeeae8779ad4a0631f33f6fa099ec56c049d96d5'
FROZEN = DIRECTORY/'contract-revision-challenge-frozen-v1.json'
REFERENCE_LIMITS = dict(dimension=512, updates=8_000_000, fraction_bits=262_144)
ARCHIVE_LIMITS = dict(records=150_000, decoded_bytes=512*1024**2, line_bytes=16*1024**2)
AUDIT_WORK = collections.Counter()


def recorded_gate(model, packet, *, term_limit):
    """Expose all gate work, including independent trace re-executions."""
    result = gate(model, packet, term_limit=term_limit)
    AUDIT_WORK['gate_calls'] += 1
    AUDIT_WORK['gate_checking_terms'] += result['terms']
    AUDIT_WORK['gate_checking_limits'] += result['limit']
    AUDIT_WORK['peak_gate_slots'] = max(AUDIT_WORK['peak_gate_slots'], result['slots_reserved'])
    return result


def archive_lines(path, ledger):
    """Separate audit decode allowance; never replenish ticket 60's allowance."""
    count = size = 0
    with lzma.open(path, 'rb') as source:
        while True:
            line = source.readline(ARCHIVE_LIMITS['line_bytes']+1)
            if not line:
                break
            count += 1
            size += len(line)
            assert count <= ARCHIVE_LIMITS['records'] and size <= ARCHIVE_LIMITS['decoded_bytes']
            assert len(line) <= ARCHIVE_LIMITS['line_bytes']
            yield line.decode()
    ledger[str(path.relative_to(ROOT))] = dict(records=count, decoded_bytes=size)


def actual_inputs(plan):
    """Replay source identities including original session/declaration context."""
    from evaluate_sparse_safeguards import fields
    from run_signed_lu_defect import requests
    decode, data = {}, {}
    raw = DIRECTORY/'ordering-equilibration-v1-2026-11-13.txt.xz'
    for line in archive_lines(raw, decode):
        prefix = line.split(' ', 1)[0]
        if prefix not in ('S_MATRIX', 'S_SESSION', 'S_REQUEST', 'D_RESULT', 'D_CONTROL', 'O_RESULT'):
            continue
        row = fields(line)
        if not row['case'].startswith(('r1/', 'diagnostic/')):
            continue
        key = row['case'], int(row.get('op', 0))
        assert key not in data.setdefault(prefix, {})
        data[prefix][key] = row
    original = {(r['case'], r['op']): r for r in plan['original_declines']}
    selected = {(r['cohort'], r['case'], r['op']): r for r in plan['probe_requests']}
    inputs, declines = [], []
    for key, a, b, x, result, identifier in requests(data):
        if key in original:
            assert original[key]['input_sha256'] == identifier, 'changed original decline context'
            declines.append(original.pop(key))
        if ('retained', *key) in selected:
            inputs.append(dict(cohort='retained', case=key[0], op=key[1], input_sha256=identifier,
                matrix=a, rhs=b, candidate=x, direction=result['direction'],
                limits=[float(result['forward_limit']), float(result['backward_limit'])]))
    assert not original and len(declines) == 206
    additions = {'connected-saddle-n70', 'connected-rotations-n66'}
    prior, extra = {}, []
    for line in archive_lines(DIRECTORY/'signed-sparse-action-v1-2026-11-14.jsonl.xz', decode):
        record = json.loads(line)
        if 'cohort' not in record:
            continue
        key = record['cohort'], record['case'], record['op']
        prior[key] = record
    for line in archive_lines(DIRECTORY/'signed-lu-defect-challenge-v1-2026-11-14.jsonl.xz', decode):
        record = json.loads(line)
        key = record.get('cohort'), record.get('case'), record.get('op')
        if key[0] != 'independent' or (key not in selected and key[1] not in additions):
            continue
        s = dict(record['supplied'])
        s['matrix'] = [{int(j): v for j, v in row.items()} for row in s['matrix']]
        assert digest(s) == record['input_sha256']
        item = dict(cohort=key[0], case=key[1], op=key[2], input_sha256=record['input_sha256'],
                    **{k: s[k] for k in ('matrix', 'rhs', 'candidate', 'direction', 'limits')})
        (inputs if key in selected else extra).append(item)
    # These are actual ticket-53 supplied bits, not a regenerated numerical solve.
    extra_path = DIRECTORY/'sparse-action-challenge-v1-2026-11-14.jsonl.xz'
    for line in archive_lines(extra_path, decode):
        record = json.loads(line)
        if record.get('cohort') != 'extra':
            continue
        s = record['supplied']
        s['matrix'] = [{int(j): v for j, v in row.items()} for row in s['matrix']]
        assert digest(s) == record['input_sha256']
        extra.append(dict(cohort='extra', case=record['case'], op=record['op'],
                          input_sha256=record['input_sha256'],
                          **{k: s[k] for k in ('matrix', 'rhs', 'candidate', 'direction', 'limits')}))
        prior['extra', record['case'], record['op']] = record
    assert len(inputs) == 110 and len(extra) == 30
    for item in inputs:
        expected = selected[item['cohort'], item['case'], item['op']]
        assert item['input_sha256'] == expected['input_sha256']
        for field in ('matrix', 'rhs', 'candidate'):
            assert digest(item[field]) == expected[field+'_sha256']
        assert item['direction'] == expected['direction'] and item['limits'] == expected['limits']
    return inputs, extra, declines, prior, decode


def directed(matrix, direction):
    assert direction in ('Normal', 'Transpose')
    if direction == 'Normal':
        return [{int(j): Q(v) for j, v in row.items()} for row in matrix]
    result = [{} for _ in matrix]
    for i, row in enumerate(matrix):
        for j, value in row.items():
            result[int(j)][i] = Q(value)
    return result


def basis_reference(supplied):
    """Independent max-absolute-pivot rational elimination and substitution.

    No predecessor factors, reference points or generated answers are used.
    Limits/counters concern offline references only, including failed work.
    """
    a = directed(supplied['matrix'], supplied['direction'])
    b = list(map(Q, supplied['rhs']))
    n = len(a)
    work = dict(updates=0, peak_fraction_bits=0)

    def bounded(value):
        work['updates'] += 1
        bits = max(value.numerator.bit_length(), value.denominator.bit_length())
        work['peak_fraction_bits'] = max(work['peak_fraction_bits'], bits)
        if work['updates'] > REFERENCE_LIMITS['updates'] or bits > REFERENCE_LIMITS['fraction_bits']:
            raise ArithmeticError('offline reference limit')
        return value

    if n > REFERENCE_LIMITS['dimension']:
        return dict(kind='Unavailable', work=work, reason='offline dimension limit')
    rows, rhs, pivots = [row.copy() for row in a], b[:], []
    try:
        for j in range(n):
            k = len(pivots)
            i = max(range(k, n), key=lambda i: abs(rows[i].get(j, Q(0))), default=k)
            if not rows[i].get(j):
                continue
            rows[k], rows[i] = rows[i], rows[k]
            rhs[k], rhs[i] = rhs[i], rhs[k]
            for i in range(k+1, n):
                if not rows[i].get(j):
                    continue
                ratio = bounded(rows[i].pop(j)/rows[k][j])
                for col, value in rows[k].items():
                    if col > j:
                        value = bounded(rows[i].get(col, Q(0))-ratio*value)
                        if value:
                            rows[i][col] = value
                        else:
                            rows[i].pop(col, None)
                rhs[i] = bounded(rhs[i]-ratio*rhs[k])
            pivots.append(j)
        singular = len(pivots) < n
        point = [Q(0)]*n
        if singular:
            point[next(j for j in range(n) if j not in pivots)] = Q(1)
        for k, j in reversed(list(enumerate(pivots))):
            value = Q(0) if singular else rhs[k]
            for col, coefficient in rows[k].items():
                if col > j:
                    value = bounded(value-coefficient*point[col])
            point[j] = bounded(value/rows[k][j])
    except ArithmeticError as error:
        return dict(kind='Unavailable', reason=str(error), work=work)
    product = [sum((v*point[j] for j, v in row.items()), Q(0)) for row in a]
    assert product == ([Q(0)]*n if singular else b), 'invalid independent reference'
    if singular:
        assert any(point)
        return dict(kind='Singular', null_vector=list(map(str, point)), work=work)
    norm = lambda v: max(map(abs, v), default=Q(0))
    x = list(map(Q, supplied['candidate']))
    forward = norm([v-w for v, w in zip(x, point)])/max(Q(1), norm(point))
    residual = norm([u-sum((v*x[j] for j, v in row.items()), Q(0)) for u, row in zip(b, a)])
    denominator = max(sum(map(abs, row.values())) for row in a)*norm(x)+norm(b)
    backward = residual/denominator if denominator else residual
    accurate = forward <= Q(supplied['limits'][0]) and backward <= Q(supplied['limits'][1])
    return dict(kind='ExactRational', point=list(map(str, point)), work=work,
                accuracy='Accurate' if accurate else 'Inaccurate', forward=str(forward), backward=str(backward),
                approximate_representability='Demonstrated' if accurate else 'Unresolved')


def exact_claims(model, packet):
    """Direct rational substitution and weak-duality/Farkas/ray identities.

    This implementation shares neither gate interval arithmetic nor ticket 60's
    reference routines. Every rational comes from the supplied binary64 bits.
    """
    x, y, d = ([Q(v) for v in packet[k]] for k in ('x', 'y', 'd'))
    c = list(map(Q, model['c']))
    primal, ray = [], []
    weighted = [Q(0) for _ in c]
    signs = True
    for multiplier, row in zip(y, model['rows']):
        primal.append(sum((Q(a)*x[j] for j, a in row['a']), Q(0))-Q(row['b']))
        ray.append(sum((Q(a)*d[j] for j, a in row['a']), Q(0)))
        signs &= row['sense'] == 'eq' or multiplier >= 0
        for j, a in row['a']:
            weighted[j] += Q(a)*multiplier
    feasible = all(v == 0 if row['sense'] == 'eq' else v <= 0
                   for v, row in zip(primal, model['rows']))
    recession = all(v == 0 if row['sense'] == 'eq' else v <= 0
                    for v, row in zip(ray, model['rows']))
    margin = sum((Q(row['b'])*v for row, v in zip(model['rows'], y)), Q(0))
    upper = Q(model['offset'])+sum((v*w for v, w in zip(c, x)), Q(0))
    lower = Q(model['offset'])-margin
    station = [v+w for v, w in zip(c, weighted)]
    slope = sum((v*w for v, w in zip(c, d)), Q(0))
    return dict(Optimal=bool(feasible and signs and not any(station) and upper == lower),
                Infeasible=bool(signs and not any(weighted) and margin < 0),
                Unbounded=bool(feasible and recession and slope < 0),
                primal=primal, ray=ray, station=station, weighted=weighted,
                upper=upper, lower=lower, farkas_margin=margin, slope=slope)


def check_packet(record):
    """Check exact claims before trace equality, so hashes cannot mask errors."""
    model, packet, result = (record[k] for k in ('model', 'packet', 'result'))
    n, r = model['n'], model['r']
    assert len(model['rows']) == r and len(model['c']) == n
    assert len(packet['x']) == len(packet['d']) == n and len(packet['y']) == r
    reference = exact_claims(model, packet)
    if result['status'] in ('Optimal', 'Infeasible', 'Unbounded'):
        assert reference[result['status']], 'false original-model conclusion'

    def enclosed(interval, value):
        assert len(interval) == 2 and Q(interval[0]) <= value <= Q(interval[1]), 'false enclosure'

    if 'rows' in result:
        assert len(result['rows']) == r and len(result['station']) == n, 'incomplete bounds'
        claim = packet['claim']
        if claim != 'Infeasible':
            for row, value in zip(result['rows'], reference['primal']):
                enclosed(row['primal'], value)
        if claim != 'Unbounded':
            values = reference['weighted' if claim == 'Infeasible' else 'station']
            for interval, value in zip(result['station'], values):
                enclosed(interval, value)
        if claim == 'Optimal':
            enclosed(result['objective'], reference['upper'])
            enclosed(result['lower'], reference['lower'])
        elif claim == 'Unbounded':
            for row, value in zip(result['rows'], reference['ray']):
                enclosed(row['ray'], value)
        if claim != 'Optimal':
            enclosed(result['margin'], reference['slope' if claim == 'Unbounded' else 'farkas_margin'])
    size = n+r+model['z']+1
    expected = recorded_gate(model, packet, term_limit=56*size)
    expected['construction_terms_reserved'] = 8*size
    assert result == expected, 'changed state, confidence, budget or checking trace'
    checked = {k: [str(v) for v in value] if isinstance(value, list)
               else value if isinstance(value, bool) else str(value)
               for k, value in reference.items() if k != 'weighted'}
    if 'exact_packet_reference' in record:
        assert record['exact_packet_reference'] == checked, 'changed exact packet reference'
    return checked


def probes(inputs):
    """Rebuild both original-coordinate equality LPs from actual paired bits."""
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for item in sorted(inputs, key=lambda s: (s['cohort'], s['case'], s['op'])):
        groups[item['cohort'], item['case'], digest(item['matrix']), tuple(item['limits'])][item['direction']].append(item)
    output = []
    for directions in groups.values():
        left, right = directions['Normal'], directions['Transpose']
        assert len(left) == len(right), 'missing directional partner'
        for normal, transpose in zip(left, right):
            for s, t in ((normal, transpose), (transpose, normal)):
                a = directed(s['matrix'], s['direction'])
                model = dict(n=len(a), r=len(a), z=sum(map(len, a)), c=t['rhs'],
                             rows=[dict(a=[[j, float(v)] for j, v in sorted(row.items())],
                                        b=b, sense='eq') for row, b in zip(a, s['rhs'])],
                             offset=0., revision='immutable-v1')
                packet = dict(x=s['candidate'], y=[-v for v in t['candidate']],
                              d=[0.]*len(a), claim='Optimal', confidence='Unknown', revision=model['revision'])
                output.append(dict(identity=s['input_sha256'], partner_identity=t['input_sha256'],
                                   model=model, packet=packet))
    return output


def check_evidence(evidence):
    """Reconstruct expected evidence; never authorize it by capture hash alone."""
    from run_contract_experiment import supplied
    plan, available, decode = supplied()  # decoding/identity only, no references
    assert [r['request'] for r in evidence['requests']] == plan['probe_requests'], 'missing/changed request'
    assert evidence['available_inputs'] == json.loads(json.dumps(list(available.values())))
    inputs = [dict(r['supplied'], cohort=r['identity']['cohort'], case=r['identity']['case'],
                   op=r['identity']['op'], input_sha256=r['identity']['input_sha256']) for r in available.values()]
    expected = {r['identity']: r for r in probes(inputs)}
    assert len(expected) == len(evidence['pairs']) == 30
    by_id, references = {}, {}
    for record in evidence['pairs']:
        key = record['identity']
        assert key in expected and key not in by_id, 'unexpected/duplicate probe'
        for field in ('model', 'packet', 'partner_identity'):
            assert record[field] == expected[key][field], 'changed original-coordinate direction/mapping'
        size = record['model']['n']+record['model']['r']+record['model']['z']+1
        assert record['construction_terms_reserved'] == 8*size
        check_packet(record)
        by_id[key] = record
    assert by_id.keys() == expected.keys()
    source = {r['identity']['input_sha256']: r for r in available.values()}
    for record in evidence['requests']:
        key = record['request']['input_sha256']
        if key not in source:
            assert record == dict(request=record['request'], status='Unavailable',
                                 reason='retained raw archive ResourceLimit',
                                 inherited_work='Unavailable: source archive refused; no numerical/gate claim')
            continue
        assert record['status'] == 'Tested' and record['identity'] == key
        assert record['operational_supported'] is False
        assert record['source_confidence'] == 'Unknown/Unavailable; nominal diagnostics only'
        references[key] = basis_reference(source[key]['supplied'])
        reference = references[key]
        assert reference['kind'] == 'ExactRational'
        assert record['basis_reference'] == dict(
            **{k: v for k, v in reference.items() if k != 'work'}, consistency='Unique')
        producers = [source[key], source[by_id[key]['partner_identity']]]
        inherited = []
        for producer in producers:
            old = producer['historical']['work']
            inherited.append(dict(terms=old['proof_terms_or_prior_reserved'],
                term_limit=old['proof_plus_driver_term_limit'], payload_ceiling_bytes=old['complete_payload_ceiling_bytes'],
                numerical_raw_solves=old['numerical_raw_solves'], numerical_corrections=old['numerical_corrections'],
                numerical_fresh_attempts=old['numerical_fresh_attempts'], complete_prior_work=old))
        both = {k: sum(r[k] for r in inherited) for k in ('terms', 'term_limit', 'payload_ceiling_bytes')}
        both.update(normal_or_primary=inherited[0], transpose_or_partner=inherited[1])
        assert record['inherited'] == both, 'discarded/uncharged paired inherited work'
        result = by_id[key]['result']
        assert record['gate'] == dict(terms=result['terms']+result['construction_terms_reserved'])
        assert record['combined_terms'] == both['terms']+record['gate']['terms']
    frozen = json.loads((DIRECTORY/'contract-experiment-frozen-v1.json').read_text())
    assert evidence['controls'].keys() == frozen['controls'].keys()
    for name, record in evidence['controls'].items():
        assert {k: record[k] for k in ('model', 'packet')} == frozen['controls'][name]
        check_packet(record)
    assert evidence['ratio_control'] == dict(step='0', leaving=[0, 1], authority='offline rational bound ratios')
    summary = dict(verdict='RejectGeneralReplacement', merits_independent_challenge=True,
        requested=110, tested=30, unavailable=80, original_declines=plan['original_declines'],
        original_declines_resolved=[], operational_additions=0, operational_losses=0,
        architectural_revision_adopted=False, lp_engine_planning=False, faer=plan['faer'], eta_cap=plan['eta_cap'],
        statuses=dict(collections.Counter(r['result']['status'] for r in by_id.values())),
        tiny_statuses={name: r['result']['status'] for name, r in evidence['controls'].items()},
        candidate_accuracy=dict(collections.Counter(r['accuracy'] for r in references.values())),
        false_conclusions=0, new_supported_basis_answers=0, numerical_work_added=0)
    assert evidence['summary'] == summary, 'changed completeness, decline or status summary'
    return dict(summary=summary, independent_references=references,
                decode={name: {k: v for k, v in r.items() if k != 'elapsed_ns'} for name, r in decode.items()})


def challenge_identity():
    from run_contract_experiment import identity
    old = json.loads((DIRECTORY/'contract-experiment-frozen-v1.json').read_text())
    assert identity() == old, 'changed original challenged experiment'
    parent = json.loads((DIRECTORY/'sparse-action-challenge-inventory-v1.json').read_text())
    extra = parent['captures']['challenge']
    assert sha(ROOT/extra['path']) == extra['sha256']
    files = ['docs/alternative-certification-contract.md', 'docs/contract-experiment.md',
             'docs/benchmarks/alternative-certification-contract-v1.json',
             'docs/benchmarks/contract-experiment-frozen-v1.json',
             'docs/benchmarks/contract-experiment-v1.json.xz',
             'docs/benchmarks/contract-experiment-cost-v1.json',
             'docs/benchmarks/contract-experiment-attempts-v1.jsonl',
             'docs/benchmarks/planning-permission-retained-inventory-v1.json',
             'docs/benchmarks/retained-complete-operation-costs-v1.json',
             'docs/benchmarks/sparse-action-challenge-inventory-v1.json', extra['path'],
             'scripts/challenge_contract_revision.py', 'scripts/test_contract_challenge.py']
    return dict(version=VERSION, review_base=BASE, challenged=old,
                authority_sha256={name: sha(ROOT/name) for name in files},
                audit_reference_limits=REFERENCE_LIMITS, audit_archive_limits=ARCHIVE_LIMITS,
                audit_inputs='110 original requests plus 30 actual saddle/rotation/band/orthogonal requests',
                arithmetic='offline rationals for references only; unchanged binary64 gate',
                reference_pivot='independent maximum-absolute row pivot; exact substitution',
                numerical_work_added=0, python=sys.version, platform=platform.platform(),
                python_binary_sha256=sha(pathlib.Path(sys.executable)),
                resource_boundary='Separate offline audit. OS high-water RSS and enclosing time; no hard RSS cap or equivalent lifecycle timing claim.')


def check_costs(costs, expected_decode=None):
    """Independent conservation/association audit of ticket 60's measured work."""
    phases = ['reference_basis_ns', 'reference_gate_validation_ns', 'gate_ns',
              'output_write_ns', 'unassigned_worker_ns']
    times = [costs[k] for k in phases]+[r['elapsed_ns'] for r in costs['decode'].values()]
    assert all(type(t) is int and t >= 0 for t in times)
    assert sum(times) == costs['worker_total_ns'] <= 600*10**9, 'time conservation or duration limit'
    assert costs['supervisor_wall_ns'] >= costs['worker_total_ns']
    assert costs['hard_memory_bound'] == 'Unavailable: sampling cannot exclude transient over-limit allocations'
    assert costs['enforcement'] == 'sampled resident memory, not a hard instantaneous allocation limit'
    assert costs['sample_interval_seconds'] == .05 and costs['rss_samples'] > 0
    assert all(0 < costs[k] <= 1024**3 for k in ('sampled_worker_rss_bytes', 'worker_peak_rss_bytes'))
    assert costs['numerical_new_counts'] == dict(corrections=0, factors=0, inverse_proofs=0, solves=0)
    assert costs['eta_payload_bytes'] == costs['proposal_fill_entries'] == 0
    assert costs['backend_lu_fill_bytes'] == 'Unavailable'
    if expected_decode is None:
        from run_contract_experiment import supplied
        _, _, decoded = supplied()
        expected_decode = {name: {k: v for k, v in row.items() if k != 'elapsed_ns'}
                           for name, row in decoded.items()}
    measured_decode = {name: {k: v for k, v in row.items() if k != 'elapsed_ns'}
                       for name, row in costs['decode'].items()}
    assert measured_decode == expected_decode, 'changed archive decode work/refusal'
    attempts = [json.loads(line) for line in (DIRECTORY/'contract-experiment-attempts-v1.jsonl').read_text().splitlines()]
    final = attempts[-1]
    assert final['returncode'] == 0 and final['stderr'] == final['stdout'] == costs['stderr'] == costs['stdout'] == ''
    assert final['frozen_sha256'] == costs['frozen_sha256'] == sha(DIRECTORY/'contract-experiment-frozen-v1.json')
    assert final['sampled_peak_rss_bytes'] == costs['sampled_worker_rss_bytes']
    assert 0 <= final['wall_ns'] <= costs['supervisor_wall_ns']
    with lzma.open(DIRECTORY/'contract-experiment-v1.json.xz', 'rt') as source:
        evidence = json.load(source)
    encoded = json.dumps(evidence, sort_keys=True, allow_nan=False, separators=(',', ':')).encode()
    assert costs['output_bytes'] == len(encoded)+1
    assert costs['evidence_sha256'] == sha(DIRECTORY/'contract-experiment-v1.json.xz')
    gates = evidence['pairs']+list(evidence['controls'].values())
    checking = sum(r['result']['terms'] for r in gates)
    construction = sum(r['result']['construction_terms_reserved'] for r in gates)
    inherited = sum(r['inherited']['terms'] for r in evidence['requests'] if r['status'] == 'Tested')
    return dict(checking_terms=checking, construction_terms=construction,
                inherited_terms=inherited, partial_combined_terms=inherited+checking+construction,
                uncosted_requests=80, hard_memory_bound='Unavailable', measured_costs=costs)


def corner_challenges():
    """Bounded diagnostic arithmetic samples and immutable-packet controls."""
    from contract_probe_gate import controls, product, endpoint_add, Inconclusive
    values = [0., math.ulp(0.), sys.float_info.min, sys.float_info.max]
    for exponent in (-1073, -1022, -969, -968, -500, -1, 0, 500, 1023):
        value = 2.**exponent
        values += [value, math.nextafter(value, 0.), math.nextafter(value, math.inf)]
    values += [-v for v in values]
    counts = collections.Counter()
    for i, a in enumerate(values):
        for b in values:
            for label, operation, exact in (
                ('product', product, Q(a)*Q(b)), ('sum', endpoint_add, Q(a)+Q(b))):
                try:
                    lo, hi = operation(a, b)
                    if not math.isfinite(lo) or not math.isfinite(hi):
                        counts[label+'_range'] += 1
                        continue
                    assert Q(lo) <= exact <= Q(hi), 'invalid arithmetic enclosure'
                    counts[label+'_enclosed'] += 1
                except Inconclusive:
                    counts[label+'_range'] += 1
    model, packet = controls()['P']
    unchanged = json.dumps([model, packet], sort_keys=True)
    variants = []
    for field, value, status in [('revision', 'stale', 'Invalid'),
                                 ('confidence', 'Box', 'UnsupportedConfidence'),
                                 ('confidence', 'Fixed', 'Optimal')]:
        result = recorded_gate(model, dict(packet, **{field: value}), term_limit=224)
        assert result['status'] == status
        variants.append(dict(change={field: value}, result=result))
    for cap in (0, 40, 100):
        result = recorded_gate(model, packet, term_limit=cap)
        assert result['status'] == 'ResourceLimit' and 0 <= result['terms'] <= cap
        variants.append(dict(term_limit=cap, result=result))
    continued = recorded_gate(model, packet, term_limit=224)
    assert continued['status'] == 'Optimal' and json.dumps([model, packet], sort_keys=True) == unchanged
    invalid_header = recorded_gate(dict(model, n=0), packet, term_limit=224)
    assert invalid_header['status'] == 'ResourceLimit' and invalid_header['reason'] == 'header limit'
    return dict(arithmetic=dict(counts), packet_controls=variants, continuation=continued,
                invalid_header=invalid_header,
                header_limitation='n=0 reports ResourceLimit rather than Invalid; no LP conclusion',
                scope='Finite corner diagnostics; no whole-box theorem or changing-basis state proof')


def audit():
    AUDIT_WORK.clear()
    assert challenge_identity() == json.loads(FROZEN.read_text()), 'changed independent freeze'
    with lzma.open(DIRECTORY/'contract-experiment-v1.json.xz', 'rt') as source:
        experiment = check_evidence(json.load(source))
    plan = json.loads((DIRECTORY/'alternative-certification-contract-v1.json').read_text())
    inputs, extra, declines, prior, decoding = actual_inputs(plan)
    records = []
    all_inputs = inputs+extra
    source = {s['input_sha256']: s for s in all_inputs}
    assert len(source) == 140
    original_ids = {s['input_sha256'] for s in inputs}
    available_ids = set(experiment['independent_references'])
    for probe in probes(all_inputs):
        identifier = probe['identity']
        supplied = source[identifier]
        reference = basis_reference(supplied)
        assert reference['kind'] == 'ExactRational', ('unavailable independent reference', identifier, reference)
        size = probe['model']['n']+probe['model']['r']+probe['model']['z']+1
        result = recorded_gate(probe['model'], probe['packet'], term_limit=56*size)
        result['construction_terms_reserved'] = 8*size
        packet_reference = check_packet(dict(probe, result=result))
        producer_work = []
        for key in (identifier, probe['partner_identity']):
            s = source[key]
            producer_work.append(prior[s['cohort'], s['case'], s['op']]['work'])
        inherited = sum(w['proof_terms_or_prior_reserved'] for w in producer_work)
        ceiling = sum(w['proof_plus_driver_term_limit'] for w in producer_work)
        terms = result['terms']+result['construction_terms_reserved']
        assert inherited <= ceiling and terms <= 64*size
        records.append(dict(request=supplied, probe=probe, reference=reference,
                            packet_reference=packet_reference, result=result,
                            original_experiment_status=('Tested' if identifier in available_ids else 'Unavailable')
                                if identifier in original_ids else 'AdditionalActualInput',
                            inherited_producer_work=producer_work, inherited_terms=inherited,
                            combined_terms=inherited+terms, combined_limit=ceiling+64*size))
    assert len(records) == 140
    # This exact dyadic residual independently disproves the rounded equality.
    residual = Q(1)-3*Q(1/3)
    assert residual == Q(1, 2**54) and 3*(1/3) == 1.
    ordered_declines = sorted(declines, key=lambda r: (r['case'], r['op']))
    assert ordered_declines == sorted(plan['original_declines'], key=lambda r: (r['case'], r['op']))
    corners = corner_challenges()
    costs = check_costs(json.loads((DIRECTORY/'contract-experiment-cost-v1.json').read_text()), experiment['decode'])
    assert challenge_identity() == json.loads(FROZEN.read_text()), 'source changed during audit'
    return dict(version=VERSION, frozen_sha256=sha(FROZEN), experiment=experiment,
        records=records, decoding=decoding, corner_challenges=corners, experiment_cost_audit=costs,
        original_declines=plan['original_declines'], original_declines_resolved=[],
        verdict='RejectGeneralReplacementRetainBaseline', lp_engine_planning=False,
        faer='0.24.4 provisional', eta_cap='8 experimental',
        operational_changes=[], architectural_revision_adopted=False,
        representability=dict(nondyadic_exact_witness='Impossible', exact_residual=str(residual),
                              approximate_default_answer='Possible; not operational support'),
        outcomes=dict(collections.Counter(r['result']['status'] for r in records)),
        accuracy=dict(collections.Counter(r['reference']['accuracy'] for r in records)),
        probe_gate_terms=sum(r['result']['terms']+r['result']['construction_terms_reserved'] for r in records),
        complete_audit_gate_work=dict(AUDIT_WORK),
        inherited_terms=sum(r['inherited_terms'] for r in records),
        numerical_work_added=0, new_supported_basis_answers=0,
        offline_reference_updates=sum(r['reference']['work']['updates'] for r in records),
        offline_peak_fraction_bits=max(r['reference']['work']['peak_fraction_bits'] for r in records),
        maximum_gate_reserved_bytes=max(8*r['result']['slots_reserved'] for r in records),
        unavailable=['hard instantaneous memory cap', 'backend LU fill/bytes',
                     'equivalent lifecycle timings', 'production LP integration', 'new whole-box confidence theorem'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['packet', 'evidence', 'costs', 'freeze', 'audit', 'verify'])
    parser.add_argument('path', type=pathlib.Path, nargs='?',
                        default=DIRECTORY/'contract-revision-challenge-v1.json.xz')
    args = parser.parse_args()
    assert __debug__, 'run without -O'
    if args.action == 'freeze':
        FROZEN.write_text(json.dumps(challenge_identity(), sort_keys=True, indent=2)+'\n')
        print('CONTRACT_CHALLENGE_FROZEN', sha(FROZEN))
    elif args.action in ('packet', 'evidence', 'costs'):
        value = json.loads(args.path.read_text())
        checks = dict(packet=check_packet, evidence=check_evidence, costs=check_costs)
        result = checks[args.action](value)
        print(json.dumps(result, sort_keys=True))
    else:
        start = time.perf_counter_ns()
        result = audit()
        if args.action == 'verify':
            with lzma.open(args.path, 'rt') as source:
                assert json.load(source) == json.loads(json.dumps(result)), 'changed challenge evidence'
            costs = json.loads(args.path.with_suffix('.cost.json').read_text())
            assert costs['evidence_sha256'] == sha(args.path) and costs['frozen_sha256'] == sha(FROZEN)
            assert costs['hard_memory_bound'] == 'Unavailable'
            assert costs['rss_units'] == ('bytes' if sys.platform == 'darwin' else 'KiB')
            assert type(costs['elapsed_ns']) is int and costs['elapsed_ns'] > 0
            assert type(costs['os_high_water_rss']) is int and costs['os_high_water_rss'] > 0
            assert costs['boundary'] == 'complete offline audit and compressed output; imports excluded; no numerical engine'
        else:
            with lzma.open(args.path, 'wt') as target:
                json.dump(result, target, sort_keys=True)
            costs = dict(elapsed_ns=time.perf_counter_ns()-start,
                         os_high_water_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                         rss_units='bytes' if sys.platform == 'darwin' else 'KiB',
                         boundary='complete offline audit and compressed output; imports excluded; no numerical engine',
                         hard_memory_bound='Unavailable', evidence_sha256=sha(args.path), frozen_sha256=sha(FROZEN))
            args.path.with_suffix('.cost.json').write_text(json.dumps(costs, sort_keys=True, indent=2)+'\n')
        print('CONTRACT_CHALLENGE_PASS', result['outcomes'], result['accuracy'])


if __name__ == '__main__':
    main()
