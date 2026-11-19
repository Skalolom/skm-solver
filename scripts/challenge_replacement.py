#!/usr/bin/env python3
"""Ticket 65 independent supplied-bit mathematics and frozen evidence audit.

No producer checker, factors, canonicalizer or saved reference points establish
mathematics here. Fraction/Python integers remain shared trusted dependencies.
The historical decoder is reused only to recover bits and context associations.
"""
import argparse
import collections
import copy
import hashlib
import json
import lzma
import math
import pathlib
import platform
import resource
import struct
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as Q

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIRECTORY = ROOT/'docs/benchmarks'
STEM = 'replacement-independent-challenge-v2'
FROZEN = DIRECTORY/(STEM+'-frozen.json')
TARGET = DIRECTORY/'replacement-experiment-v2-frozen.json'
EVIDENCE = DIRECTORY/'replacement-experiment-v2.json.xz'
sys.set_int_max_str_digits(10000)


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as source:
        while block := source.read(1024*1024):
            h.update(block)
    return h.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def read(path):
    opener = lzma.open if path.suffix == '.xz' else open
    with opener(path, 'rb') as source:
        raw = source.read(256*1024**2+1)
    need(len(raw) <= 256*1024**2, 'audit capture decode limit')
    return json.loads(raw)


def binary(text):
    """Decode the sign/exponent/significand bits, independently of Fraction(float)."""
    value = float.fromhex(text)
    need(math.isfinite(value) and value.hex() == text, 'noncanonical binary64')
    bits = struct.unpack('>Q', struct.pack('>d', value))[0]
    exponent = (bits >> 52) & 2047
    mantissa = (bits & ((1 << 52)-1)) | ((1 << 52) if exponent else 0)
    power = exponent-1075 if exponent else -1074
    numerator = -mantissa if bits >> 63 else mantissa
    return Q(numerator*(1 << max(0, power)), 1 << max(0, -power))


def packet_reference(record):
    """Direct original-side Lagrangian, feasibility and recession conditions.

    With g*x<=h and equality e*x=f, use nonnegative inequality and free
    equality multipliers. c+G^T*y=0 gives lower=offset-h^T*y. For Farkas use
    G^T*y=0, h^T*y<0. A feasible start and negative-cost recession ray prove
    unboundedness. Each condition is exact; no residual tolerance is used.
    """
    m, p, result = record['model'], record['packet'], record['result']
    need(m['sense'] == 'min', 'sense')
    need(p['model_sha256'] == digest(m) and p['revision'] == m['revision'], 'stale model binding')
    need(p['version'] == 'rational-original-model-witness-v1', 'proposal')
    need(p.get('mapping', 'Original') == 'Original', 'mapping')
    need(p['confidence'] in ('Unknown', 'Fixed', 'Box'), 'confidence')
    n = len(m['c'])
    x, y, d = [[Q(v) for v in p[key]] for key in ('x', 'y', 'd')]
    need(len(x) == len(d) == n, 'vector dimensions')
    c = list(map(binary, m['c']))
    weighted = [Q(0)]*n
    margin, cursor = Q(0), 0
    feasible = recession = signs = True
    # Traverse original row and variable sides directly, without a transformed model.
    originals = [(row['a'], row['lower'], row['upper']) for row in m['rows']]
    originals += [([(j, (1.).hex())], lo, hi) for j, (lo, hi) in enumerate(m['bounds'])]
    visits = 0
    for entries, lo_text, hi_text in originals:
        a = [(j, binary(v)) for j, v in entries]
        lo = None if lo_text is None else binary(lo_text)
        hi = None if hi_text is None else binary(hi_text)
        activity = sum((v*x[j] for j, v in a), Q(0))
        movement = sum((v*d[j] for j, v in a), Q(0))
        feasible &= (lo is None or lo <= activity) and (hi is None or activity <= hi)
        sides = [(1, hi, True)] if lo is not None and lo == hi else (
            ([(1, hi, False)] if hi is not None else [])+
            ([(-1, lo, False)] if lo is not None else []))
        for sign, bound, equality in sides:
            need(cursor < len(y), 'missing multiplier')
            multiplier = y[cursor]
            cursor += 1
            signs &= equality or multiplier >= 0
            recession &= movement == 0 if equality else sign*movement <= 0
            margin += sign*bound*multiplier
            for j, v in a:
                weighted[j] += sign*v*multiplier
                visits += 1
    need(cursor == len(y), 'extra multiplier')
    upper = binary(m['offset'])+sum((v*u for v, u in zip(c, x)), Q(0))
    lower = binary(m['offset'])-margin
    stationary = all(v+u == 0 for v, u in zip(c, weighted))
    gap = upper-lower
    slope = sum((v*u for v, u in zip(c, d)), Q(0))
    claims = dict(Optimal=feasible and signs and stationary and gap == 0,
                  Gap=feasible and signs and stationary and 0 <= gap <= Q(p.get('gap_limit', '0')),
                  Infeasible=signs and not any(weighted) and margin < 0,
                  Unbounded=feasible and recession and slope < 0)
    status = result['status']
    if status in claims:
        need(p['claim'] == status and claims[status], 'false mathematical conclusion')
    for name, value, valid in [('upper', upper, feasible), ('lower', lower, signs and stationary),
                               ('gap', gap, signs and stationary)]:
        if result.get(name) is not None:
            need(valid and Q(result[name]) == value, 'false original-model '+name)
    expected_confidence = ('FixedConditional' if p['confidence'] == 'Fixed' else
                           'Unsupported' if p['confidence'] == 'Box' else 'Unavailable')
    need(result['source_confidence'] == (expected_confidence if status in claims else 'Unavailable'),
         'false source confidence')
    flags = dict(primal_feasible=bool(feasible), multiplier_signs=bool(signs),
                 stationary=not any(weighted) if p['claim'] == 'Infeasible' else stationary,
                 recession=bool(recession) if p['claim'] == 'Unbounded' else True)
    for name, expected in flags.items():
        if name in result:
            need(type(result[name]) is bool and result[name] == expected, 'false '+name+' diagnostic')
    for name, expected in [('farkas_margin', margin), ('ray_slope', slope if p['claim'] == 'Unbounded' else Q(0))]:
        if name in result:
            need(Q(result[name]) == expected, 'false '+name+' diagnostic')
    return dict(claims=claims, upper=str(upper), lower=str(lower), gap=str(gap),
                feasible=bool(feasible), stationary=stationary, signs=bool(signs),
                margin=str(margin), slope=str(slope), recession=bool(recession), coefficient_visits=visits)


def audit_costs(bundle):
    e, c, attempts, failed = [bundle[k] for k in ('evidence', 'cost', 'attempts', 'failed')]
    need(len(attempts) == c['attempts'] == 1, 'attempt completeness')
    attempt = attempts[0]
    need(attempt['returncode'] == 0 and attempt['stop'] is None, 'successful attempt')
    need(c['frozen_sha256'] == e['frozen_sha256'] == attempt['frozen_sha256'], 'cost identity')
    need(sum(c['phases'].values()) == c['worker_total_ns'], 'phase conservation')
    need(all(type(v) is int and v >= 0 for v in c['phases'].values()), 'negative phase')
    need(c['worker_total_ns'] <= attempt['wall_ns'] <= c['enclosing_ns'], 'time boundary')
    need(c['combined_enclosing_ns'] == c['enclosing_ns']+failed['elapsed_ns'] <= 1800*10**9,
         'discarded setup cost')
    need(c['prior_failed_setup_ns'] == failed['elapsed_ns'] and
         c['prior_failed_setup_rss_bytes'] == failed['attempt']['sampled_peak_rss_bytes'], 'failed RSS/time')
    steps = inherited = fills = 0
    for row in e['records']:
        a, old = row['attempt'], row['inherited']
        construction = a['construction']
        checking = a['result']['ledger']['steps'] if a['result'] else 0
        need(a['combined_steps'] == construction['steps']+checking, 'missing checking work')
        need(construction['steps'] <= construction['limit'] == 2_000_000-row['preparation_steps'],
             'replenished construction allowance')
        if a['result']:
            need(a['result']['ledger']['limit'] == construction['limit']-construction['steps'],
                 'replenished checking allowance')
        need(row['complete_new_steps'] == row['preparation_steps']+a['combined_steps'] <= 2_000_000,
             'shared trial allowance')
        need(old['terms'] == sum(w['proof_terms_or_prior_reserved'] for w in old['directional_producers'])+
             sum(w['terms'] for w in old['prior_failed_gate_attempts']) <= old['term_limit'], 'inherited sum')
        need(old['term_limit'] == sum(w['proof_plus_driver_term_limit'] for w in old['directional_producers'])+
             sum(w['limit'] for w in old['prior_failed_gate_attempts']), 'inherited allowance')
        need(old['payload_ceiling_bytes'] == sum(w['complete_payload_ceiling_bytes']
             for w in old['directional_producers']), 'inherited payload')
        for w in old['prior_failed_gate_attempts']:
            need(w['terms'] == w['result']['terms']+w['result']['construction_terms_reserved'], 'failed gate')
        steps += row['complete_new_steps']
        inherited += old['terms']
        fills += construction['created_fill_entries']
    steps += sum(r['combined_steps'] for r in e['controls'].values())
    steps += sum(r['combined_steps'] for r in e['singular_constructions'])
    need(c['new_exact_steps'] == e['summary']['new_exact_steps'] == steps, 'exact work conservation')
    need(c['inherited_terms'] == inherited == e['summary']['inherited_terms'], 'inherited work conservation')
    need(c['created_fill_entries'] == fills, 'fill conservation')
    for field, source in [('construction_checking_ns', 'construction_checking_ns'), ('references_ns', 'reference_ns')]:
        need(c['phases'][field] == sum(r[source] for r in e['records']), 'phase association')
    need(c['phases']['reference_decode_ns'] == e['reference_capture_decode']['elapsed_ns'], 'decode association')
    need(c['phases']['preflight_ns'] >= sum(r['elapsed_ns'] for r in e['decoding'].values()), 'preflight association')
    for name, field in [('peak_logical_construction_bytes', 'peak_payload_bytes'),
                        ('peak_live_elimination_entries', 'peak_entries'),
                        ('peak_fill_above_original_entries', 'peak_fill_entries')]:
        need(c[name] == max(r['attempt']['construction'][field] for r in e['records']), 'payload association')
    need(c['rss_samples'] == attempt['samples'] > 0 and c['sample_interval_seconds'] == .05, 'RSS sampling')
    need(c['sampled_worker_rss_bytes'] == attempt['sampled_peak_rss_bytes'] <= 1024**3, 'RSS association')
    need(0 < c['worker_peak_rss_bytes'] <= 1024**3, 'OS high water')
    need(c['backend_lu_fill_bytes'] == c['inherited_timing_ns'] == 'Unavailable', 'unavailable cost')
    need(c['hard_memory'].startswith('Unavailable'), 'invented hard memory')
    need(c['numerical_new_counts'] == dict(corrections=0, eta_updates=0, factors=0, solves=0), 'numerical work')
    return dict(new_exact_steps=steps, inherited_terms=inherited, created_fill_entries=fills,
                combined_enclosing_ns=c['combined_enclosing_ns'], historical_phase_costs='Unavailable',
                hard_memory='Unavailable', backend_fill='Unavailable')


class ReferenceWork:
    """Offline allowance per request, distinct from all operational allowances."""
    def __init__(self):
        self.products = 0

    def charge(self, count=1):
        self.products += count
        need(self.products <= 8_000_000, 'offline reference operation allowance')

    def dot(self, row, point):
        self.charge(len(row))
        result = sum((v*point[j] for j, v in row.items()), Q(0))
        need(max(result.numerator.bit_length(), result.denominator.bit_length()) <= 262144,
             'offline reference bit allowance')
        return result


def modular_rank(a, work):
    # Dyadic coefficient denominators are invertible modulo this prime. Full
    # rank over F_p implies a nonzero rational determinant. Failure is only an
    # unavailable proof; it does not imply rational singularity.
    prime = 2147483647
    rows = [{j: (v.numerator*pow(v.denominator, -1, prime)) % prime for j, v in row.items()}
            for row in a]
    determinant = 1
    for j in range(len(rows)):
        pivot = next((i for i in range(j, len(rows)) if rows[i].get(j, 0)), None)
        need(pivot is not None, 'modular rank proof Unavailable')
        if pivot != j:
            rows[j], rows[pivot] = rows[pivot], rows[j]
            determinant = -determinant
        determinant = determinant*rows[j][j] % prime
        inverse = pow(rows[j][j], -1, prime)
        for i in range(j+1, len(rows)):
            factor = rows[i].pop(j, 0)*inverse % prime
            if factor:
                for col, v in rows[j].items():
                    if col > j:
                        work.charge()
                        value = (rows[i].get(col, 0)-factor*v) % prime
                        if value:
                            rows[i][col] = value
                        else:
                            rows[i].pop(col, None)
    return dict(method='FullRankModuloPrime', prime=prime, determinant_mod_prime=determinant)


def original_matrix(s):
    a = [{int(j): binary(v.hex()) for j, v in row.items()} for row in s['matrix']]
    if s['direction'] == 'Transpose':
        transpose = [{} for _ in a]
        for i, row in enumerate(a):
            for j, v in row.items():
                transpose[j][i] = v
        a = transpose
    else:
        need(s['direction'] == 'Normal', 'direction')
    return a


def basis_reference(s, packet):
    a, work = original_matrix(s), ReferenceWork()
    n = len(a)
    need(n <= 512 and sum(map(len, a))+6*n <= 262144, 'offline dimension/live entry allowance')
    b = [binary(v.hex()) for v in s['rhs']]
    if packet is None:
        # Construct a fresh reference only after proving the actual signed
        # matrix's Gram identity. No family name or generated vector is authority.
        scale = next(iter(a[0].values()))
        need(all(set(row) == set(range(n)) for row in a), 'dense Gram columns')
        integers = [[row[j]/scale for j in range(n)] for row in a]
        need(all(v in (-1, 1) for row in integers for v in row), 'signed Gram representation')
        integers = [list(map(int, row)) for row in integers]
        for i in range(n):
            for j in range(i+1):
                work.charge(n)
                product = sum(v*u for v, u in zip(integers[i], integers[j]))
                need(product == (n if i == j else 0), 'false exact Gram identity')
        point = [sum((a[i][j]*b[i] for i in range(n)), Q(0))/(n*scale*scale)
                 for j in range(n)]
        work.charge(n*n)
        rank = dict(method='ExactIntegerGram', diagonal=n, scale=str(scale))
    else:
        point = list(map(Q, packet['x']))
        rank = modular_rank(a, work)
    need(len(point) == n and [work.dot(row, point) for row in a] == b, 'false original basis solution')
    candidate = [binary(v.hex()) for v in s['candidate']]
    norm = lambda v: max(map(abs, v), default=Q(0))
    forward = norm([v-u for v, u in zip(candidate, point)])/max(Q(1), norm(point))
    residual = norm([v-work.dot(row, candidate) for row, v in zip(a, b)])
    denominator = max(sum(map(abs, row.values())) for row in a)*norm(candidate)+norm(b)
    backward = residual/denominator if denominator else residual
    accurate = forward <= binary(s['limits'][0].hex()) and backward <= binary(s['limits'][1].hex())
    return dict(kind='ExactRational', rank=rank, forward=str(forward), backward=str(backward),
                accuracy='Accurate' if accurate else 'Inaccurate',
                approximate_representability='Demonstrated' if accurate else 'Unresolved',
                offline_products=work.products,
                fresh_point=list(map(str, point)) if packet is None else None)


def identity():
    target = read(TARGET)
    for name, expected in (target['source_sha256'] | target['authority_sha256']).items():
        need(sha(ROOT/name) == expected, 'changed historical target: '+name)
    sources = ['scripts/challenge_replacement.py', 'scripts/test_replacement_challenge.py']
    artifacts = [TARGET, EVIDENCE]+[DIRECTORY/name for name in (
        'replacement-experiment-v2-cost.json', 'replacement-experiment-v2-attempts.jsonl',
        'replacement-experiment-v1-cost.json')]
    artifacts += sorted(DIRECTORY.glob('replacement-independent-challenge-v1*'))
    return dict(ticket=65, review_base='e4f1640', target_sha256=sha(TARGET),
                artifact_sha256={str(p.relative_to(ROOT)): sha(p) for p in artifacts},
                source_sha256={name: sha(ROOT/name) for name in sources},
                executable=sys.executable, executable_sha256=sha(pathlib.Path(sys.executable)),
                python=sys.version, platform=platform.platform(), machine=platform.machine(),
                target_changes=[], arithmetic='New direct original-side substitution and IEEE bit decoder; shared Python integer/Fraction',
                references='Witness substitution plus independent modular rank; exact integer Gram for packetless refusals; no saved references',
                reused='actual_inputs archive/context decoder and its parsers only; original check CLI used solely as challenged boundary',
                budgets=dict(capture_bytes=256*1024**2, archive_records=150000,
                    archive_bytes=512*1024**2, line_bytes=16*1024**2,
                    reference_dimension=512, reference_products=8_000_000,
                    reference_bits=262144, reference_entries=262144,
                    worker_seconds=600, rss_stop_bytes=1024**3, rss_sample_seconds=.05),
                source_and_configuration_changes='Independent audit only; every frozen ticket-64 contract/operational limit unchanged')


def compare_model(row, s, partner):
    a = original_matrix(s)
    expected = dict(sense='min', offset=(0.).hex(),
        revision='ticket64:'+s['input_sha256']+':'+partner['input_sha256'],
        c=[v.hex() for v in partner['rhs']], bounds=[[None, None] for _ in a],
        rows=[dict(a=[[j, float(v).hex()] for j, v in sorted(ar.items())],
                   lower=b.hex(), upper=b.hex()) for ar, b in zip(a, s['rhs'])])
    need(row['attempt']['model'] == expected, 'changed original direction/mapping/objective/revision')


def boundary_probes():
    """Execute corruptions through the frozen public checker CLI, retaining inputs."""
    e = read(EVIDENCE)
    controls = e['controls']
    base = controls['rational-third']['input']
    requests = []

    def add(name, source, expected, section=None, key=None, value=None, rebind=False, steps=2_000_000):
        record = copy.deepcopy(source)
        if section:
            record[section][key] = value
        if rebind:
            record['packet']['model_sha256'] = digest(record['model'])
        requests.append((name, record, expected, steps))

    for name in controls:
        add('replay-'+name, controls[name]['input'], controls[name]['result']['status'])
    # Hand-derived, nonzero, nonsymmetric signed probe: A*x=(1,1),
    # x=(-1/7,4/7), c=(1,2), y=(-1,0), so both objective bounds equal 1.
    signed = copy.deepcopy(base)
    signed['model'].update(c=[(1.).hex(), (2.).hex()], bounds=[[None, None]]*2,
        rows=[dict(a=[[0, (1.).hex()], [1, (2.).hex()]], lower=(1.).hex(), upper=(1.).hex()),
              dict(a=[[0, (-3.).hex()], [1, (1.).hex()]], lower=(1.).hex(), upper=(1.).hex())])
    signed['packet'].update(x=['-1/7', '4/7'], y=['-1', '0'], d=['0', '0'])
    add('nonzero-signed-direction', signed, 'Optimal', rebind=True)
    wrong = copy.deepcopy(signed)
    wrong['model']['rows'][0]['a'][1][1] = (-3.).hex()
    wrong['model']['rows'][1]['a'][0][1] = (2.).hex()
    add('transposed-equations-with-normal-witness', wrong, 'Inconclusive', rebind=True)
    for name, key, value, expected in [
            ('rounded-third', 'x', ['6004799503160661/18014398509481984'], 'Inconclusive'),
            ('dual-sign', 'y', ['1/3'], 'Inconclusive'),
            ('wrong-denominator', 'x', ['1/4'], 'Inconclusive'),
            ('unreduced-rational', 'x', ['2/6'], 'Invalid'),
            ('zero-denominator', 'x', ['1/0'], 'Invalid'),
            ('rational-bit-overflow', 'x', [str(1 << 16384)], 'ResourceLimit'),
            ('negative-denominator', 'y', ['1/-3'], 'Invalid'),
            ('missing-vector', 'y', [], 'Invalid'),
            ('stale-revision', 'revision', 'old', 'Invalid'),
            ('stale-model', 'model_sha256', '0'*64, 'Invalid'),
            ('scaled-mapping', 'mapping', 'Scaled', 'Invalid'),
            ('direction-as-mapping', 'mapping', 'Transpose', 'Invalid'),
            ('confidence-upgrade', 'confidence', 'WholeBox', 'Invalid'),
            ('wrong-proposal', 'version', 'point-binary64', 'Invalid')]:
        add(name, base, expected, 'packet', key, value)
    add('changed-objective-stale', base, 'Invalid', 'model', 'c', [(2.).hex()])
    add('changed-objective-bound', base, 'Inconclusive', 'model', 'c', [(2.).hex()], rebind=True)
    add('nonfinite-objective', base, 'Invalid', 'model', 'c', ['inf'], rebind=True)
    flushed = copy.deepcopy(controls['rational-subnormal-third']['input'])
    flushed['model']['rows'][0]['a'][0][1] = (0.).hex()
    add('subnormal-explicit-zero', flushed, 'Invalid', rebind=True)
    flushed['model']['rows'][0]['a'] = []
    add('subnormal-flushed', flushed, 'Inconclusive', rebind=True)
    for source, name, field, value in [
            ('original-U', 'ray-direction', 'd', ['1']),
            ('original-U', 'missing-feasible-start', 'x', ['-1']),
            ('original-F', 'farkas-sign', 'y', ['-1'])]:
        # Use the original vector dimension while reversing every nonzero entry.
        record = copy.deepcopy(controls[source]['input'])
        if name != 'missing-feasible-start':
            value = [str(-Q(v)) for v in record['packet'][field]]
        else:
            value = [str(Q(v)-1) for v in record['packet'][field]]
        add(name, record, 'Inconclusive', 'packet', field, value)
    add('negative-gap-limit', controls['bounded-gap']['input'], 'Invalid', 'packet', 'gap_limit', '-1')
    add('tighter-gap-limit', controls['bounded-gap']['input'], 'Inconclusive', 'packet', 'gap_limit', '0')
    # Independently measured CLI work for this unprepared packet; no historical
    # experiment allowance is replenished by these new audit trials.
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder)/'packet.json'
        path.write_text(json.dumps(base))
        initial = subprocess.run([sys.executable, str(ROOT/'scripts/rational_witness.py'), 'check', str(path)],
                                 capture_output=True, text=True, timeout=30)
        need(initial.returncode == 0, 'initial checker invocation')
        initial_result = json.loads(initial.stdout)
        exact_steps = initial_result['ledger']['steps']
        add('initial-budget-measurement', base, 'Optimal')
        add('zero-checking-budget', base, 'ResourceLimit', steps=0)
        add('one-step-short', base, 'ResourceLimit', steps=exact_steps-1)
        add('exact-checking-budget', base, 'Optimal', steps=exact_steps)
        outcomes = [dict(name='budget-preprobe', input=base, result=initial_result,
                         stdout=initial.stdout, stderr=initial.stderr, steps=2_000_000)]
        for name, record, expected, steps in requests:
            path.write_text(json.dumps(record))
            before = time.perf_counter_ns()
            proc = subprocess.run([sys.executable, str(ROOT/'scripts/rational_witness.py'), 'check', str(path),
                                   '--steps', str(steps)], capture_output=True, text=True, timeout=30)
            elapsed = time.perf_counter_ns()-before
            need(proc.returncode == 0, 'checker CLI crash: '+name)
            result = json.loads(proc.stdout)
            need(result['status'] == expected, 'unexpected checker result: '+name+' '+str(result))
            mathematics = packet_reference(dict(record, result=result)) if result['status'] in (
                'Optimal', 'Gap', 'Infeasible', 'Unbounded', 'Inconclusive') else None
            outcomes.append(dict(name=name, input=record, result=result, expected=expected,
                                 mathematics=mathematics, stdout=proc.stdout, stderr=proc.stderr,
                                 steps=steps, enclosing_ns=elapsed))
    return outcomes


def audit(progress):
    start = time.perf_counter_ns()
    need(identity() == read(FROZEN), 'independent freeze changed')
    # Association infrastructure only: never call the old mathematical checker,
    # basis_reference, or operational gate via this module.
    from challenge_contract_revision import actual_inputs
    plan = read(DIRECTORY/'alternative-certification-contract-v1.json')
    original, extra, declines, prior, decoding = actual_inputs(plan)
    e = read(EVIDENCE)
    need(e['frozen_sha256'] == sha(TARGET), 'target association')
    need(e['inventory']['planned'] == plan['probe_requests'] and
         e['inventory']['declines'] == plan['original_declines'], 'original inventory')
    demo = read(DIRECTORY/'rational-witness-demonstration-v1.json')
    need(e['inventory']['additional'] == demo['additional_request_identities'], 'additional inventory')
    need(sorted(declines, key=lambda r: (r['case'], r['op'])) ==
         sorted(plan['original_declines'], key=lambda r: (r['case'], r['op'])), '206 actual declines')
    source = {s['input_sha256']: s for s in original+extra}
    need(len(source) == len(e['records']) == 140, 'request completeness')
    by_id = {r['identity']: r for r in e['records']}
    need(by_id.keys() == source.keys(), 'missing/duplicate request')
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for s in source.values():
        groups[s['cohort'], s['case'], digest(s['matrix']), tuple(s['limits'])][s['direction']].append(s)
    partners = {}
    for directions in groups.values():
        normal = sorted(directions['Normal'], key=lambda s: s['op'])
        transpose = sorted(directions['Transpose'], key=lambda s: s['op'])
        need(len(normal) == len(transpose), 'missing partner')
        for s, t in zip(normal, transpose):
            partners[s['input_sha256']] = t['input_sha256']
            partners[t['input_sha256']] = s['input_sha256']
    # Old captures are read for associations and cost ledgers only; discard the
    # mathematical reference fields without consulting them.
    old61 = {r['request']['input_sha256']: r for r in
             read(DIRECTORY/'contract-revision-challenge-v1.json.xz')['records']}
    old60 = {r['identity']: r for r in read(DIRECTORY/'contract-experiment-v1.json.xz')['pairs']}
    results = []
    for identifier, s in source.items():
        row = by_id[identifier]
        partner_id = partners[identifier]
        need(row['partner_identity'] == partner_id, 'changed partner')
        need(json.loads(json.dumps(s)) == row['request'], 'changed supplied request')
        need(row['request'] == old61[identifier]['request'], 'changed historical context')
        compare_model(row, s, source[partner_id])
        ledgers, gates = [], []
        for key in (identifier, partner_id):
            partner = source[key]
            ledgers.append(prior[partner['cohort'], partner['case'], partner['op']]['work'])
            old_id = old61[key]['probe']['identity']
            for ticket, saved in [(61, old61[key])]+([(60, old60[old_id])] if old_id in old60 else []):
                r = saved['result']
                gates.append(dict(ticket=ticket, identity=old_id, result=r,
                    terms=r['terms']+r['construction_terms_reserved'],
                    limit=r['limit']+r['construction_terms_reserved']))
        need(row['inherited']['directional_producers'] == ledgers and
             row['inherited']['prior_failed_gate_attempts'] == gates, 'erased producer/failed/fallback work')
        need(row['original_experiment_status'] == old61[identifier]['original_experiment_status'], 'erased ticket60 history')
        attempt = row['attempt']
        mathematical = packet_reference(attempt) if attempt['packet'] else None
        reference = basis_reference(s, attempt['packet'])
        for key in ('forward', 'backward', 'accuracy', 'approximate_representability', 'kind'):
            need(reference[key] == row['reference'][key], 'false claimed candidate '+key)
        need(row['preparation_steps'] == 8*(2*len(s['matrix'])+sum(map(len, s['matrix']))+1), 'preparation')
        requested = 16*(2*len(s['matrix'])+sum(map(len, s['matrix']))+1)*4112
        need(attempt['construction']['requested_base_payload_bytes'] == requested, 'logical reservation')
        if attempt['packet'] is None:
            need(attempt['status'] == 'ResourceLimit' and requested > 256*1024**2 and
                 attempt['construction']['steps'] == attempt['construction']['eliminations'] == 0,
                 'false/unaccounted refusal')
        need(not row['operational_supported'] and row['historical_lp'].startswith('Unavailable'), 'unsupported LP/basis promotion')
        results.append(dict(identity=identifier, partner_identity=partner_id, request=row['request'],
                            status=attempt['status'], reference=reference, mathematics=mathematical,
                            original_experiment_status=row['original_experiment_status']))
        with progress.open('a') as target:
            target.write(json.dumps(results[-1], sort_keys=True)+'\n')
    controls = {name: packet_reference(dict(row['input'], result=row['result'])) for name, row in e['controls'].items()}
    need(len(controls) == 21 and sum(name.startswith('original-') for name in controls) == 12, 'control completeness')
    original_controls = read(DIRECTORY/'contract-experiment-frozen-v1.json')['controls']
    for name, old in original_controls.items():
        current = e['controls']['original-'+name]['input']
        model, packet = current['model'], current['packet']
        expected_rows = [dict(a=[[j, v.hex()] for j, v in r['a']],
                              lower=r['b'].hex() if r['sense'] == 'eq' else None,
                              upper=r['b'].hex()) for r in old['model']['rows']]
        need(model['rows'] == expected_rows and model['c'] == [v.hex() for v in old['model']['c']]
             and model['offset'] == old['model']['offset'].hex(), 'changed original control model')
        for key in ('x', 'y', 'd'):
            need(list(map(Q, packet[key])) == [binary(v.hex()) for v in old['packet'][key]],
                 'changed original control supplied point')
        need(packet['claim'] == old['packet']['claim'], 'changed original control claim')
    singular = []
    for row, rhs in zip(e['singular_constructions'], (0, 1)):
        need(row['status'] == 'SingularConstruction' and row['packet'] is None and
             row['model']['rows'] == [dict(a=[], lower=float(rhs).hex(), upper=float(rhs).hex())],
             'changed singular control')
        singular.append(dict(input=row, independent_model_status='Unbounded' if rhs == 0 else 'Infeasible',
                             justification='0*x=0 with min x, free x' if rhs == 0 else '0*x=1 is contradictory'))
    need(len(singular) == len(e['singular_constructions']) == 2, 'singular inventory')
    for old, new in [('original-N', 'rational-third'), ('original-subnormal-N', 'rational-subnormal-third')]:
        need(not controls[old]['claims']['Optimal'] and controls[new]['claims']['Optimal'] and
             controls[new]['upper'] == '1/3', 'nondyadic counterexample/replacement')
    cost_bundle = dict(evidence=e, cost=read(DIRECTORY/'replacement-experiment-v2-cost.json'),
                       attempts=[json.loads(line) for line in
                                 (DIRECTORY/'replacement-experiment-v2-attempts.jsonl').read_text().splitlines()],
                       failed=read(DIRECTORY/'replacement-experiment-v1-cost.json'))
    need(cost_bundle['cost']['evidence_sha256'] == sha(EVIDENCE), 'measured evidence association')
    costs = audit_costs(cost_bundle)
    probes = boundary_probes()
    return dict(version=STEM, frozen_sha256=sha(FROZEN), records=results, controls=controls,
                inventory=e['inventory'], decoding=decoding, cost_audit=costs, boundary_probes=probes,
                singular_controls=singular,
                statuses=dict(collections.Counter(r['status'] for r in results)),
                candidate_accuracy=dict(collections.Counter(r['reference']['accuracy'] for r in results)),
                nonzero_optimal=sum(r['mathematics'] is not None and r['mathematics']['upper'] != '0' for r in results),
                independent_reference_products=sum(r['reference']['offline_products'] for r in results),
                historical_coverage=dict(collections.Counter(r['original_experiment_status'] for r in results)),
                new_supported_basis_answers=0, original_declines_resolved=[], operational_changes=[],
                verdict='AccurateFiniteRationalEvidenceRetainBaseline', seek_adoption=False,
                lp_engine_planning=False, faer='0.24.4 provisional', eta_cap='8 experimental',
                unavailable=read(TARGET)['unavailable'], elapsed_before_output_ns=time.perf_counter_ns()-start)


def supervise(output):
    """One sequential measured audit, retaining failures and sampled RSS honestly."""
    start = time.perf_counter_ns()
    attempts = output.with_suffix('.attempts.jsonl')
    need(not output.exists() and not attempts.exists(), 'audit output/attempt ledger already exists')
    frozen_hash = sha(FROZEN)
    with tempfile.TemporaryDirectory() as folder:
        raw = pathlib.Path(folder)/'worker.json'
        with (pathlib.Path(folder)/'stdout').open('w+') as stdout, (pathlib.Path(folder)/'stderr').open('w+') as stderr:
            process_start = time.perf_counter_ns()
            worker = subprocess.Popen([sys.executable, str(pathlib.Path(__file__).resolve()), 'audit', str(raw)],
                                      stdout=stdout, stderr=stderr)
            samples = peak = 0
            stop = None
            while worker.poll() is None:
                try:
                    measured = subprocess.run(['ps', '-o', 'rss=', '-p', str(worker.pid)], capture_output=True, text=True)
                except OSError as error:
                    stop = 'memory sampling failed: '+str(error)
                    worker.terminate()
                    break
                if measured.stdout.strip():
                    samples += 1
                    peak = max(peak, int(measured.stdout.strip())*1024)
                if peak > 1024**3 or time.perf_counter_ns()-process_start > 600*10**9:
                    stop = 'sampled RSS/deadline limit'
                    worker.terminate()
                    try:
                        worker.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        worker.kill()
                    break
                time.sleep(.05)
            code = worker.wait()
            stdout.seek(0)
            stderr.seek(0)
            attempt = dict(returncode=code, stop=stop, stdout=stdout.read(), stderr=stderr.read(),
                           elapsed_ns=time.perf_counter_ns()-process_start, samples=samples,
                           sampled_peak_rss_bytes=peak, frozen_sha256=frozen_hash)
        attempts.write_text(json.dumps(attempt, sort_keys=True)+'\n')
        progress = raw.with_suffix('.progress.jsonl')
        if progress.exists():
            with lzma.open(output.with_suffix('.progress.jsonl.xz'), 'wb') as target:
                target.write(progress.read_bytes())
        if code == 0 and stop is None:
            raw_value = json.loads(raw.read_text())
            before = time.perf_counter_ns()
            with lzma.open(output, 'wb') as target:
                target.write(raw.read_bytes())
            compression_ns = time.perf_counter_ns()-before
            costs = dict(status='Complete', evidence_sha256=sha(output), frozen_sha256=frozen_hash,
                         enclosing_before_sidecar_ns=time.perf_counter_ns()-start,
                         worker_ns=attempt['elapsed_ns'], compression_ns=compression_ns,
                         worker_before_output_ns=raw_value['elapsed_before_output_ns'],
                         sampled_peak_rss_bytes=peak, samples=samples,
                         child_os_high_water=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                         rss_units='bytes on macOS; KiB on Linux',
                         operational_steps=0, offline_reference_products=raw_value['independent_reference_products'],
                         public_checker_steps=sum(p['result']['ledger']['steps'] for p in raw_value['boundary_probes']),
                         boundary='Includes worker startup, decodes, hashes, math, all CLI probes, checkpoints, output, compression and supervisor; own sidecar excluded',
                         prior_inherited_validator='Passed before new files; its enclosing time/RSS Unavailable and not included in this audit run',
                         hard_memory='Unavailable: sampled stop is not an instantaneous limit', backend_fill='Unavailable')
        else:
            costs = dict(status='Incomplete', elapsed_ns=time.perf_counter_ns()-start,
                         partial_work='Completed records retained; interrupted phase work Unavailable', attempt=attempt)
        output.with_suffix('.cost.json').write_text(json.dumps(costs, indent=2, sort_keys=True)+'\n')
        need(code == 0 and stop is None, 'audit failed; retained attempt: '+attempt['stderr'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['packet', 'costs', 'freeze', 'audit', 'probes', 'run'])
    parser.add_argument('path', type=pathlib.Path)
    args = parser.parse_args()
    if args.action == 'freeze':
        need(not args.path.exists(), 'freeze already exists')
        args.path.write_text(json.dumps(identity(), indent=2, sort_keys=True)+'\n')
    elif args.action == 'audit':
        need(__debug__, 'archive association decoder requires assertions')
        args.path.write_text(json.dumps(audit(args.path.with_suffix('.progress.jsonl')), sort_keys=True)+'\n')
    elif args.action == 'probes':
        print(json.dumps(boundary_probes(), sort_keys=True))
    elif args.action == 'run':
        supervise(args.path)
    else:
        print(json.dumps(dict(packet=packet_reference, costs=audit_costs)[args.action](read(args.path)), sort_keys=True))


if __name__ == '__main__':
    main()
