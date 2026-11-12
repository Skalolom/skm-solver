#!/usr/bin/env python3
"""Independent actual-bit references for tiny-rhs-v1; never operational."""
import collections
import gzip
import hashlib
import json
import math
import pathlib
import statistics
import struct
import sys
import time
from fractions import Fraction as Q
from evaluate_basis_reliability import norm
from evaluate_readiness import Matrix, decode, relative
from evaluate_revised_lifecycle import ProofAudit, confidence_audit, entry_dict, hashed
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'tiny-rhs-v1'
FIXTURE = ROOT/'docs/benchmarks/tiny-rhs-fixtures-v1.json'
CASES = ['rows-b0', 'rows-b3', 'columns-b3', 'both-b3', 'nonbinary-b3', 'tight-backward',
         'tight-forward', 'strong', 'outside-f64', 'near-range', 'unsafe-coefficient', 'singular']
DIRECTIONS = ['Normal', 'Transpose']
MODELS = ['Unknown', 'Fixed', 'SmallBox', 'LargeBox', 'Invalid']
INPUT_KEYS = {'S_SESSION': ['n', 'cap', 'budget', 'forward_limit', 'backward_limit', 'broad', 'zero', 'rows', 'columns'],
              'S_MATRIX': ['n', 'entries'], 'S_COLUMN': ['position', 'rows', 'values'],
              'S_REQUEST': ['direction', 'model', 'declaration', 'radii', 'delta', 'rhs', 'known']}
STUDY = dict(version=VERSION, policy='rounded-primary-v1', rounds='3', warmups='1', threads='1', precision='f64', raw_bound='7', corrections='3', refactors='1')


def schedule():
    result = {}
    for round_ in range(3):
        for mode in ['Selected', 'Rounded']:
            for case in CASES:
                ops = [('factor', None, None)]
                if case == 'unsafe-coefficient': ops.append(('replace', None, None))
                for _ in range(2 if case in ['strong', 'outside-f64', 'near-range'] else 11):
                    ops.extend(('solve', d, m) for d in DIRECTIONS for m in MODELS)
                result[f'r{round_}/{case}/{mode}'] = ops
            for cap in [1, 8]:
                for budget in [0, 3]:
                    ops = [('factor', None, None)] + [('solve', d, 'Unknown') for d in DIRECTIONS]
                    for _ in range(16):
                        ops.append(('replace', None, None))
                        ops.extend(('solve', d, 'Unknown') for d in DIRECTIONS)
                    result[f'r{round_}/cyclic-cap{cap}-b{budget}/{mode}'] = ops
    return result


def parse(lines):
    singles = {}; tables = {p: {} for p in ['S_SESSION', 'S_MATRIX', 'S_COLUMN', 'S_EVENT', 'S_REQUEST', 'S_END']}
    details = collections.defaultdict(list); steps = collections.defaultdict(list)
    for line in lines:
        prefix = line.split(' ', 1)[0]
        if prefix in ['METADATA', 'PROCESS_RESOURCE', 'T_STUDY', 'T_SUMMARY']:
            assert prefix not in singles, ('duplicate', prefix)
            singles[prefix] = json.loads(line.split(' ', 1)[1]) if prefix in ['METADATA', 'PROCESS_RESOURCE'] else fields(line)
        elif prefix in tables or prefix in ['S_DETAIL', 'S_STEP']:
            r = fields(line); name = r['case']
            key = name if prefix in ['S_SESSION', 'S_END'] else (name, int(r['revision'] if prefix == 'S_MATRIX' else r['op']))
            if prefix in ['S_DETAIL', 'S_STEP']:
                if prefix == 'S_DETAIL': r['message'] = json.loads(line.split(' error=', 1)[1])
                (details if prefix == 'S_DETAIL' else steps)[key].append(r)
            else:
                assert key not in tables[prefix], ('duplicate', prefix, key)
                tables[prefix][key] = r
        else: assert prefix in ['HOST_MEMORY_BEFORE', 'HOST_MEMORY_AFTER'], ('unknown evidence', prefix)
    return singles, tables, details, steps


def manifest(tables):
    inputs = {}; outcomes = {}
    for prefix, keys in INPUT_KEYS.items():
        for row in tables[prefix].values():
            case = row['case'].split('/')[1]
            key = '|'.join([case, prefix, row.get('revision', row.get('op', ''))])
            value = hashed(row, keys)
            assert inputs.setdefault(key, value) == value, 'changed inputs across modes/repeats'
    for row in tables['S_EVENT'].values():
        key = '|'.join([row['case'].split('/', 1)[1], row['op']])
        assert outcomes.setdefault(key, row['outcome']) == row['outcome']
    history = 'docs/benchmarks/subnormal-witness-fixtures-v1.json'
    return dict(version=VERSION, inputs=inputs, outcomes=outcomes,
                historical_sha256={history: hashlib.sha256((ROOT/history).read_bytes()).hexdigest()})


def audit(lines):
    singles, t, details, steps = parse(lines)
    assert singles.keys() == {'METADATA', 'PROCESS_RESOURCE', 'T_STUDY', 'T_SUMMARY'}, 'missing study evidence'
    assert singles['T_STUDY'] == STUDY and singles['T_SUMMARY'] == dict(version=VERSION)
    meta = singles['METADATA']
    assert meta['study'] == VERSION and singles['PROCESS_RESOURCE']['exit_code'] == 0
    required = {str(p.relative_to(ROOT)) for p in ROOT.joinpath('src').rglob('*.rs')}
    required.update(['Cargo.toml', 'Cargo.lock', 'scripts/run_foundation_benchmark.py',
                     'scripts/evaluate_tiny_rhs.py', 'scripts/test_tiny_rhs.py', 'scripts/evaluate_revised_lifecycle.py',
                     'scripts/evaluate_readiness.py', 'scripts/evaluate_basis_reliability.py',
                     'scripts/evaluate_sparse_safeguards.py', str(FIXTURE.relative_to(ROOT))])
    assert required <= meta['source_sha256'].keys(), 'missing source provenance'
    for path, sha in meta['source_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == sha, ('source mismatch', path)
    assert meta['build_command'] == 'cargo build --locked --release' and len(meta['binary_sha256']) == 64
    expected = schedule(); sessions = t['S_SESSION']; events = t['S_EVENT']; requests = t['S_REQUEST']; matrices = t['S_MATRIX']
    assert sessions.keys() == t['S_END'].keys() == expected.keys(), 'incomplete sessions'
    assert events.keys() == {(s, i) for s, ops in expected.items() for i in range(len(ops))}, 'incomplete operations'
    assert requests.keys() == {k for k, r in events.items() if r['kind'] == 'solve'}, 'incomplete requests'
    assert t['S_COLUMN'].keys() == {k for k, r in events.items() if r['kind'] == 'replace'}, 'incomplete columns'
    assert matrices.keys() == {(k[0], int(r[f])) for k, r in events.items() for f in ['previous', 'revision']}
    assert details.keys() <= events.keys() and steps.keys() <= events.keys()
    fixture = json.loads(FIXTURE.read_text())
    assert manifest(t) == fixture, 'changed or incomplete actual fixtures/outcomes'
    for path, sha in fixture['historical_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == sha, 'changed historical evidence'
    history = json.loads((ROOT/'docs/benchmarks/subnormal-witness-fixtures-v1.json').read_text())
    signatures = {}
    for name, ops in expected.items():
        s = sessions[name]; case, mode = name.split('/')[1:]; n = int(s['n'])
        budget = 0 if case.endswith('-b0') or case.startswith('tight-') else 3
        assert int(s['budget']) == budget and s['cap'] == ('1' if case.startswith('cyclic-cap1-') else '8')
        assert s['rounded_rhs'] == str(mode == 'Rounded').lower() and s['broad'] == s['zero'] == 'true'
        assert s['forward_limit'] == ('1e-320' if case == 'tight-forward' else '1e-10')
        assert s['backward_limit'] == ('0e0' if case == 'tight-backward' else '1e-12')
        assert int(t['S_END'][name]['ops']) == len(ops)
        revision = updates = 0; accepted = False; previous_proof = None
        for op, (kind, direction, model) in enumerate(ops):
            key = name, op; r = events[key]; status = r['outcome']
            assert r['kind'] == kind and status in ['Accepted', 'NumericalFailure', 'Unavailable']
            assert int(r['previous']) == revision and int(r['before']) == updates
            assert 0 <= int(r['raw']) <= (0 if kind == 'factor' else 1 if kind == 'replace' else budget+4)
            assert r['exhaustive'] == '0' and 0 <= int(r['corrections']) <= budget
            assert 0 <= int(r['refactors']) <= (0 if kind == 'factor' else 1)
            assert 0 <= int(r['lu']) <= (1 if kind == 'factor' else int(r['refactors']))
            for field, limit in [('orderings', 2), ('checks', 132), ('passes', 128)]:
                assert 0 <= int(r[field]) <= (limit if kind in ['factor', 'replace'] else 0)
            assert 0 <= int(r['mapping_checks']) <= int(r['raw'])
            assert 0 <= int(r['rounded_zeros']) <= int(r['rounded']) <= n*int(r['raw'])
            assert 0 <= int(r['steps']) <= budget+2
            assert int(r['wall_ns']) >= int(r['total_ns']) >= 0
            assert all(int(value) >= 0 for field, value in r.items() if field.endswith('_ns'))
            assert [int(d['index']) for d in details[key]] == list(range(int(r['details'])))
            assert [int(x['step']) for x in steps[key]] == list(range(int(r['steps'])))
            if kind == 'factor': accepted = status == 'Accepted'
            else: assert (status == 'Unavailable') == (not accepted)
            if kind == 'replace' and status == 'Accepted':
                column = t['S_COLUMN'][key]; p = int(column['position'])
                old = {ij: v for ij, v in entry_dict(matrices[name, revision]).items() if ij[1] != p}
                old.update({(int(i), p): v for i, v in zip(column['rows'].split(','), decode(column['values'])) if v})
                revision += 1
                assert entry_dict(matrices[name, revision]) == old
            assert int(r['revision']) == revision
            proof = tuple(r[f] for f in ['order', 'proof_rows', 'proof_columns'])
            if accepted: assert sorted(map(int, r['order'].split(','))) == list(range(n))
            else: assert proof == ('none', 'none', 'none')
            if status != 'Accepted': assert int(r['after']) == updates and (kind == 'factor' or proof == previous_proof)
            messages = [d['message'] for d in details[key]]
            if kind == 'solve':
                req = requests[key]
                assert (req['direction'], req['model']) == (direction, model)
                assert req['declaration'] == ('Unknown' if model == 'Unknown' else 'Fixed' if model == 'Fixed' else 'Box')
                raw = sum(m in ['primary succeeded', 'witness succeeded'] or m.startswith(('primary failed:', 'witness failed:')) for m in messages)
                assert raw == int(r['raw']), 'missing failed primary/witness work'
                assert messages.count('fresh attempt') <= int(r['refactors'])
                if status == 'Accepted': assert messages[-1] == 'original enclosure accepted'
                rounded = [fields('R '+m.split('primary RHS rounded ', 1)[1]) for m in messages if m.startswith('primary RHS rounded ')]
                assert len(rounded) <= 2*n
                if mode == 'Selected': assert not rounded
                factors = decode(s['rows' if direction == 'Normal' else 'columns'])
                expected_loss = []
                for i, (v, f) in enumerate(zip(decode(req['rhs']), factors)):
                    mapped = float(v)*float(f)
                    if math.isfinite(mapped) and ((v != 0 and mapped == 0) or (0 < abs(mapped) < sys.float_info.min and Q.from_float(mapped/float(f)) != v)):
                        expected_loss.append(i)
                primaries = sum(m == 'primary succeeded' or m.startswith('primary failed:') for m in messages)
                if mode == 'Rounded':
                    assert collections.Counter(int(row['component']) for row in rounded) == collections.Counter({i: primaries for i in expected_loss}), 'missing primary transformation rounding work'
                for row in rounded:
                    assert row.keys() == {'attempt', 'component', 'input', 'factor', 'mapped'}
                    i = int(row['component']); assert 0 <= i < n
                    v, factor, mapped = [decode(row[k])[0] for k in ['input', 'factor', 'mapped']]
                    assert v == decode(req['rhs'])[i] and factor == factors[i]
                    assert 1 <= int(row['attempt']) <= int(r['raw'])
                    actual = float(v)*float(factor)
                    assert Q.from_float(actual) == mapped and abs(mapped) < Q.from_float(sys.float_info.min)
                    assert (v != 0 and mapped == 0) or Q.from_float(float(mapped)/float(factor)) != v
                mapped_answers = [fields('R '+m[len('answer rounded '):]) for m in messages if m.startswith('answer rounded ')]
                assert len(mapped_answers) == int(r['rounded']), 'missing answer mapping work'
                assert sum(decode(row['mapped'])[0] == 0 for row in mapped_answers) == int(r['rounded_zeros'])
                assert len({row['attempt'] for row in mapped_answers}) == int(r['mapping_checks'])
                for row in mapped_answers:
                    assert row.keys() == {'attempt', 'component', 'input', 'factor', 'mapped'}
                    i = int(row['component']); assert 0 <= i < n and 1 <= int(row['attempt']) <= int(r['raw'])
                    v, factor, mapped = [decode(row[k])[0] for k in ['input', 'factor', 'mapped']]
                    answer_factors = decode(s['columns' if direction == 'Normal' else 'rows'])
                    assert factor == answer_factors[i] and Q.from_float(float(v)*float(factor)) == mapped
                    assert (v != 0 and mapped == 0) or (0 < abs(mapped) < Q.from_float(sys.float_info.min) and Q.from_float(float(mapped)/float(factor)) != v)
                assert sum(m.startswith('enclosure candidate ') for m in messages) <= budget+2
                assert sum(m.startswith('enclosure result ') for m in messages) == (int(r['steps']) if mode == 'Rounded' else 0)
            if case.startswith('cyclic-'):
                h = history['caps'][s['cap']]
                assert hashed(s, ['rows', 'columns']) == h['scaling']
                assert hashed(matrices[name, revision], ['n', 'entries']) == h['matrices'][str(revision)]
                if kind == 'solve': assert hashed(requests[key], ['direction', 'rhs', 'known']) == h['requests'][str(op)]
                if kind == 'replace': assert hashed(t['S_COLUMN'][key], ['position', 'rows', 'values']) == h['columns'][str(op)]
                assert status == 'Accepted', 'retained witness availability regressed'
            updates = int(r['after']); previous_proof = proof
            signature = tuple(r[k] for k in ['kind', 'outcome', 'revision', 'before', 'after', 'raw', 'corrections', 'refactors', 'order', 'proof_rows', 'proof_columns']) + tuple(messages)
            if kind == 'solve': signature += tuple(requests[key][k] for k in ['values', 'witness', 'bounds', 'relative_upper', 'backward_upper', 'confidence', 'variation', 'combined'])
            repeat = name.split('/', 1)[1], op
            assert signatures.setdefault(repeat, signature) == signature, 'non-deterministic numerical evidence'
        assert t['S_END'][name]['revision'] == str(revision) and t['S_END'][name]['updates'] == str(updates)
    return singles, t, details, steps


def representability(matrix, rhs, direction, forward_limit, backward_limit):
    """A witness proves existence; lattice distance supplies sufficient impossibility.

    OutsideF64 labels the exact reference only, never an impossibility proof.
    Otherwise return Unresolved rather than extrapolate a failed candidate.
    """
    if matrix.reference is None: return ('OriginalEquationBound', 'Unresolved')
    exact = matrix.reference.answer(rhs, direction)
    if exact is None: return ('Singular', 'Unresolved')
    maximum = Q.from_float(sys.float_info.max)
    domain = 'OutsideF64' if norm(exact) > maximum else 'WithinF64'
    nearest = [Q.from_float(float(x)) if abs(x) <= maximum else (maximum if x > 0 else -maximum) for x in exact]
    # Correct nearest-even conversion, including subnormals; saturating at MAX
    # is the nearest *finite* lattice point when the exact value exceeds it.
    distance = norm([x-y for x, y in zip(nearest, exact)])
    scale = max(Q(1), norm(exact))
    if distance/scale > forward_limit: return domain, 'NoF64CandidateForward'
    residual = norm([b-a for b, a in zip(rhs, matrix.multiply(nearest, direction))])
    denominator = matrix.matrix_norm(direction)*norm(nearest)+norm(rhs)
    backward = residual/denominator if denominator else residual
    if backward <= backward_limit: return domain, 'FiniteCandidateMeetsLimits'
    # For diagonal systems, each residual component has an independently
    # minimal lattice distance. If backward <= e and amin > e*amax, then
    # ||x|| <= ||b||/(amin-e*amax). This bounds every feasible denominator.
    entries = matrix.equations(direction)
    if len(entries) == matrix.n and all(i == j for i, j in entries):
        diagonal = [abs(entries[i, i]) for i in range(matrix.n)]
        amin, amax = min(diagonal), max(diagonal)
        gap = amin-backward_limit*amax
        if gap > 0:
            upper = amax*norm(rhs)/gap+norm(rhs)
            if residual > backward_limit*upper: return domain, 'NoF64CandidateBackward'
    return domain, 'Unresolved'


def refusal(messages, status):
    if status == 'Accepted': return 'Supported'
    if status == 'Unavailable': return 'NoAcceptedBasis'
    last = messages[-1] if messages else ''
    if 'RHS transformation:' in last: return 'PrimaryRhsTransformation'
    if 'answer mapping:' in last: return 'AnswerMapping'
    if 'numerical solve:' in last: return 'NumericalSolve'
    if any(x in last for x in ['enclosure', 'bound', 'stagnated', 'correction budget']): return 'AccuracyEnclosure'
    if 'scaling transformation' in last: return 'CoefficientTransformation'
    return 'UnresolvedExplicit'


def computed_residual(matrix, encoded_rhs, encoded_values, direction):
    """Reconstruct witness input bits, independently of the Rust recorder.

    This checks trace construction, not solution accuracy; exact rational
    original-equation enclosures below supply the latter independently.
    """
    def floats(encoded):
        return [struct.unpack('>d', bytes.fromhex(b))[0] for b in encoded.split(',')]
    rhs, values = floats(encoded_rhs), floats(encoded_values)
    residual = rhs[:]; compensation = [0.]*matrix.n
    for (i, j), a in sorted(matrix.entries.items(), key=lambda item: (item[0][1], item[0][0])):
        out, input_ = (i, j) if direction == 'Normal' else (j, i)
        coefficient = -float(a)
        product = coefficient*values[input_]
        # An exact rational fallback supports Python versions before math.fma.
        low = math.fma(coefficient, values[input_], -product) if hasattr(math, 'fma') else float(Q.from_float(coefficient)*Q.from_float(values[input_])-Q.from_float(product))
        old = residual[out]; next_ = old+product
        compensation[out] += (old-next_)+product if abs(old) >= abs(product) else (product-next_)+old
        compensation[out] += low
        residual[out] = next_
    return ','.join(struct.pack('>d', r+c).hex() for r, c in zip(residual, compensation))


def check_trace(proof, messages, direction, event, session):
    """Audit even declined experimental candidates without applying solve limits."""
    pending = None; checked = 0
    p = proof.proofs[direction]
    for message in messages:
        if message.startswith('enclosure candidate '):
            pending = fields('R '+message[len('enclosure candidate '):])
            assert pending.keys() == {'values', 'witness', 'residual'}, 'missing witness RHS trace'
            assert len(decode(pending['residual'])) == proof.n
            assert pending['residual'] == computed_residual(proof.original, session['rhs'], pending['values'], direction), 'altered witness RHS bits'
        elif message.startswith('enclosure result '):
            assert pending is not None and p is not None
            row = fields('R '+message[len('enclosure result '):])
            assert row.keys() == {'bounds', 'relative', 'backward', 'supported'}
            x, z, bounds = [decode(v) for v in [pending['values'], pending['witness'], row['bounds']]]
            assert all(len(v) == proof.n for v in [x, z, bounds])
            original = proof.original; rhs = decode(session['rhs'])
            rem = [b-a for b, a in zip(rhs, original.multiply([a+b for a,b in zip(x,z)], direction))]
            required = [abs(v)+e for v, e in zip(z, proof.inverse(rem, direction))]
            assert all(b >= r for b, r in zip(bounds, required)), 'invalid intermediate enclosure'
            relative_bound = norm(bounds)/max(Q(1), norm(x)-norm(bounds))
            assert relative_bound <= Q.from_float(float(row['relative']))
            residual = norm([b-a for b,a in zip(rhs,original.multiply(x,direction))])
            den = original.matrix_norm(direction)*norm(x)+norm(rhs)
            assert (residual/den if den else residual) <= Q.from_float(float(row['backward']))
            pending = None; checked += 1
    assert checked == int(event['steps'])
    return checked


def evaluate(lines, emit=False):
    start = time.perf_counter_ns(); singles, t, details, steps = audit(lines)
    counts = collections.Counter(); classes = collections.Counter(); stages = collections.Counter(); confidences = collections.Counter(); costs = collections.defaultdict(list)
    maxima = collections.defaultdict(float); work = collections.Counter(); proofs = {}; answers = {}; reference_ns = 0; traces = 0; corners = 0
    for key, e in t['S_EVENT'].items():
        name, op = key; case, mode = name.split('/')[1:]; s = t['S_SESSION'][name]
        phase = 'warmup' if name.startswith('r0/') else 'measured'
        counts[phase, mode, e['kind'], e['outcome']] += 1
        messages = [d['message'] for d in details[key]]
        stages[phase, mode, e['kind'], refusal(messages, e['outcome'])] += 1
        costs[phase, mode, case, e['kind'], e['outcome']].append(int(e['total_ns']))
        for f in ['raw', 'corrections', 'refactors', 'steps', 'mapping_checks']:
            work[mode, e['kind'], f] = max(work[mode, e['kind'], f], int(e[f]))
        if key not in t['S_REQUEST']: continue
        r = t['S_REQUEST'][key]; matrix = t['S_MATRIX'][name, int(e['revision'])]
        confidences[phase, mode, r['declaration'], r['confidence']] += 1
        assert 0 <= int(r['comparisons']) <= 1 and 0 <= int(r['inverse_bounds']) <= 2
        assert 0 <= int(r['visits']) <= 2*len(r['radii'].split(',')) if r['declaration'] == 'Box' else int(r['visits']) == 0
        pkey = matrix['entries'], e['order'], e['proof_rows'], e['proof_columns'], s['rows'], s['columns']
        before = time.perf_counter_ns()
        if pkey not in proofs: proofs[pkey] = ProofAudit(matrix, e, s)
        proof = proofs[pkey]
        signature = pkey, tuple(r[k] for k in ['direction', 'rhs', 'known', 'values', 'witness', 'bounds', 'weights', 'relative_upper', 'backward_upper', 'contraction', 'declaration', 'confidence', 'radii', 'delta', 'beta', 'variation', 'combined']), e['outcome'], s['forward_limit'], s['backward_limit']
        if signature not in answers:
            metrics = proof.nominal(r, e, s)
            try:
                corners += confidence_audit(proof, r, e['outcome'] == 'Accepted')
            except ValueError:
                # Caller-declared boxes can themselves overflow when a radius
                # is generated near MAX. They remain invalid declarations,
                # separate from the nominal request and its representability.
                assert r['declaration'] == 'Box' and r['confidence'] == 'Invalid'
                assert any(not math.isfinite(struct.unpack('>d', bytes.fromhex(b))[0]) for b in r['delta'].split(','))
                assert r['variation'] == r['combined'] == 'none'
            domain = representability(proof.original, decode(r['rhs']), r['direction'], Q.from_float(float(s['forward_limit'])), Q.from_float(float(s['backward_limit'])))
            answers[signature] = metrics, domain
        metrics, domain = answers[signature]
        classes[phase, mode, e['outcome'], *domain] += 1
        if mode == 'Rounded': traces += check_trace(proof, messages, r['direction'], e, dict(s, rhs=r['rhs']))
        reference_ns += time.perf_counter_ns()-before
        for k in ['supplied_error', 'supplied_error_upper', 'backward_error', 'known_error', 'rhs_generation_error', 'rhs_generation_error_upper']:
            maxima[k] = max(maxima[k], metrics.get(k, 0.))
        if emit:
            print('T_REFERENCE case='+name+f' op={op} outcome='+e['outcome']+' reference='+domain[0]+' representability='+domain[1]+' accuracy='+metrics['accuracy']+' stage='+refusal(messages,e['outcome'])+' metrics='+json.dumps(metrics,sort_keys=True))
    result = dict(version=VERSION, counts={'|'.join(k):v for k,v in sorted(counts.items())},
                  classifications={'|'.join(k):v for k,v in sorted(classes.items())},
                  stages={'|'.join(k):v for k,v in sorted(stages.items())}, maxima=dict(maxima),
                  input_confidence={'|'.join(k):v for k,v in sorted(confidences.items())},
                  work_maxima={'|'.join(k):v for k,v in sorted(work.items())},
                  checked_intermediate_enclosures=traces, exact_box_corners=corners,
                  cached_answer_audits=len(answers), reference_ns=reference_ns, evaluator_ns=time.perf_counter_ns()-start,
                  operational_process=singles['PROCESS_RESOURCE'])
    if emit:
        print('T_AUDIT '+json.dumps(result,sort_keys=True))
        for key, values in sorted(costs.items()):
            print('T_COST group='+'|'.join(key)+f' samples={len(values)} median_ns={statistics.median(values)} min_ns={min(values)} max_ns={max(values)}')
    return result


if __name__ == '__main__':
    with (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1], 'rt') as source: lines=list(source)
    if len(sys.argv) == 3 and sys.argv[2] == '--freeze':
        _, tables, _, _ = parse(lines)
        FIXTURE.write_text(json.dumps(manifest(tables), sort_keys=True, indent=2)+'\n')
    else: evaluate(lines, emit=True)
