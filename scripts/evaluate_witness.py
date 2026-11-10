#!/usr/bin/env python3
"""Exact original-bit references for subnormal-witness-v1; never operational."""
import collections
import gzip
import hashlib
import json
import pathlib
import statistics
import sys
import time
from evaluate_readiness import Matrix, decode, exact_metrics
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'subnormal-witness-v1'
MODES = ['Supported', 'WitnessFallback']


def digest(row, keys):
    return hashlib.sha256(json.dumps({k: row[k] for k in keys}, sort_keys=True).encode()).hexdigest()


def inventory():
    cases = {f'cyclic-cap{cap}-b{budget}': 51 for cap in [1, 8] for budget in [0, 3]}
    cases.update({f'fresh-cp{cp}': 3 for cp in [2, 8, 16]})
    cases.update({'tight-witness': 5, 'nearby': 13, 'tight': 13,
                  'unrepresentable': 8, 'unsafe-coefficient': 4, 'singular': 3})
    return {(f'r{r}/{case}', mode): count for r in range(3) for case, count in cases.items() for mode in MODES}


def audit(lines):
    singles = {}; sessions = {}; matrices = {}; events = {}; requests = {}; columns = {}; ends = {}
    details = collections.defaultdict(list); steps = collections.defaultdict(list); searches = {}; rounding = {}
    for line in lines:
        prefix = line.split(' ', 1)[0]
        if prefix in ['METADATA', 'PROCESS_RESOURCE', 'W_STUDY', 'W_SUMMARY']:
            assert prefix not in singles, ('duplicate', prefix)
            singles[prefix] = json.loads(line.split(' ', 1)[1]) if prefix in ['METADATA', 'PROCESS_RESOURCE'] else fields(line)
        elif prefix.startswith('R_'):
            row = fields(line); pair = row['case'], row['mode']
            key = pair if prefix in ['R_SESSION', 'R_END'] else pair + (int(row.get('revision', row.get('op'))),)
            if prefix == 'R_DETAIL':
                row['message'] = json.loads(line.split(' error=', 1)[1])
                details[key].append(row); continue
            if prefix == 'R_STEP': steps[key].append(row); continue
            if prefix == 'R_SEARCH': key += (row['direction'],)
            target = {'R_SESSION': sessions, 'R_MATRIX': matrices, 'R_EVENT': events, 'R_REQUEST': requests,
                      'R_COLUMN': columns, 'R_END': ends, 'R_SEARCH': searches, 'R_ROUNDING': rounding}[prefix]
            # Event revision is matrix state, whereas the event key is its op.
            if prefix not in ['R_SESSION', 'R_END', 'R_MATRIX']:
                key = pair + (int(row['op']),) + ((row['direction'],) if prefix == 'R_SEARCH' else ())
            assert key not in target, ('duplicate', prefix, key)
            target[key] = row
    assert singles.keys() == {'METADATA', 'PROCESS_RESOURCE', 'W_STUDY', 'W_SUMMARY'}, 'missing study evidence'
    meta, study = singles['METADATA'], singles['W_STUDY']
    assert study == dict(version=VERSION, threads='1', precision='f64', raw_bound='7', corrections='3', refactors='1', caps='1,8', rounds='3', warmups='1', backward_limit='1e-12', forward_limit='1e-10')
    assert meta['study'] == singles['W_SUMMARY']['version'] == VERSION and singles['PROCESS_RESOURCE']['exit_code'] == 0
    required = {str(p.relative_to(ROOT)) for p in ROOT.joinpath('src').rglob('*.rs')}
    required.update(['Cargo.toml', 'Cargo.lock', 'scripts/run_foundation_benchmark.py', 'scripts/evaluate_witness.py', 'scripts/test_witness.py',
                     'scripts/evaluate_readiness.py', 'scripts/evaluate_conditioning_challenge.py', 'scripts/evaluate_basis_reliability.py',
                     'scripts/evaluate_sparse_safeguards.py', 'docs/benchmarks/subnormal-witness-fixtures-v1.json'])
    assert required <= meta['source_sha256'].keys(), 'missing source provenance'
    for path, sha in meta['source_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == sha, ('source hash mismatch', path)
    assert meta['build_command'] == 'cargo build --locked --release' and len(meta['binary_sha256']) == 64
    expected = inventory()
    assert sessions.keys() == ends.keys() == expected.keys(), 'incomplete sessions'
    assert events.keys() == {pair + (op,) for pair, count in expected.items() for op in range(count)}, 'incomplete operations'
    assert requests.keys() == {k for k, r in events.items() if r['kind'] == 'solve'}, 'incomplete requests'
    assert columns.keys() == {k for k, r in events.items() if r['kind'] == 'replace'}, 'incomplete columns'
    assert matrices.keys() == {k[:2] + (int(r[f]),) for k, r in events.items() for f in ['previous', 'revision']}, 'incomplete matrices'
    assert searches.keys() == {k + (d,) for k in events for d in ['Normal', 'Transpose']}, 'incomplete searches'
    assert rounding.keys() == {k for k, r in events.items() if int(r['components']) > 0}, 'incomplete rounding evidence'
    assert details.keys() <= events.keys() and steps.keys() <= events.keys()
    fixture = json.loads((ROOT/'docs/benchmarks/subnormal-witness-fixtures-v1.json').read_text())
    assert fixture['version'] == VERSION
    assert hashlib.sha256((ROOT/fixture['historical_fragment']).read_bytes()).hexdigest() == fixture['historical_sha256'], 'changed historical provenance'
    input_keys = {'R_SESSION': ['n', 'cap', 'budget', 'forward_limit', 'backward_limit', 'rows', 'columns'],
                  'R_MATRIX': ['n', 'entries'], 'R_REQUEST': ['direction', 'pattern', 'requested_budget', 'requested_limit', 'rhs', 'known', 'delta'],
                  'R_COLUMN': ['position', 'rows', 'values']}
    actual_inputs = {}
    for prefix, records in [('R_SESSION', sessions), ('R_MATRIX', matrices), ('R_REQUEST', requests), ('R_COLUMN', columns)]:
        for key, row in records.items():
            case = key[0].split('/')[1]
            identity = '|'.join([case, prefix, row.get('revision', row.get('op', ''))])
            value = digest(row, input_keys[prefix])
            assert actual_inputs.setdefault(identity, value) == value, 'actual input mismatch across modes/repeats'
    assert actual_inputs == fixture['inputs'], 'changed or missing actual fixture'
    signatures = {}
    for pair, count in expected.items():
        s = sessions[pair]; case = pair[0].split('/')[1]
        assert int(ends[pair]['ops']) == count
        assert s['cap'] == ('1' if case.startswith('cyclic-cap1-') else '8')
        assert s['budget'] == ('0' if case.endswith('-b0') or case in ['tight', 'tight-witness'] else '3')
        assert s['backward_limit'] == ('0e0' if case == 'tight' else '1e-12')
        assert s['forward_limit'] == ('1e-30' if case == 'tight-witness' else '1e-10')
        if case.startswith('cyclic-'):
            history = fixture['caps'][s['cap']]
            assert digest(s, ['rows', 'columns']) == history['scaling'], 'changed historical scaling'
            for op in range(count):
                key = pair + (op,); r = events[key]
                matrix = matrices[pair + (int(r['revision']),)]
                assert digest(matrix, ['n', 'entries']) == history['matrices'][r['revision']], 'changed historical actual columns'
                if key in requests: assert digest(requests[key], ['direction', 'rhs', 'known']) == history['requests'][str(op)], 'changed historical RHS bits'
                if key in columns: assert digest(columns[key], ['position', 'rows', 'values']) == history['columns'][str(op)], 'changed historical candidate bits'
                if pair[1] == 'Supported': assert r['outcome'] == history['outcomes'][str(op)], 'baseline no longer reproduces historical failure'
                else: assert r['outcome'] == 'Accepted', 'target availability still unresolved'
        revision = updates = 0; accepted_basis = False
        for op in range(count):
            key = pair + (op,); r = events[key]; kind = r['kind']; status = r['outcome']
            assert status in ['Accepted', 'NumericalFailure', 'Unavailable']
            assert status == fixture['outcomes']['|'.join([case, pair[1], str(op)])], 'changed fixture outcome'
            assert int(r['previous']) == revision and int(r['before']) == updates
            assert 0 <= int(r['raw']) <= (0 if kind == 'factor' else 1 if kind == 'replace' else int(s['budget']) + 4)
            assert r['exhaustive'] == '0' and all(not searches[key + (d,)]['values'] for d in ['Normal', 'Transpose'])
            assert 0 <= int(r['corrections']) <= int(s['budget']) and 0 <= int(r['refactors']) <= (0 if kind == 'factor' else 1)
            assert 0 <= int(r['lu_count']) <= (1 if kind == 'factor' else int(r['refactors']))
            assert int(r['wall_ns']) >= int(r['total_ns']) >= 0
            assert [int(d['index']) for d in details[key]] == list(range(int(r['details'])))
            assert [int(t['step']) for t in steps[key]] == list(range(int(r['steps'])))
            if kind == 'factor': accepted_basis = status == 'Accepted'
            else: assert (status == 'Unavailable') == (not accepted_basis)
            if kind == 'replace' and status == 'Accepted':
                column = columns[key]; p = int(column['position'])
                old = Matrix(matrices[pair + (revision,)]).entries.copy()
                old = {ij: v for ij, v in old.items() if ij[1] != p}
                old.update({(int(i), p): v for i, v in zip(column['rows'].split(','), decode(column['values'])) if v != 0})
                revision += 1
                assert Matrix(matrices[pair + (revision,)]).entries == old, 'accepted matrix differs from candidate'
            assert int(r['revision']) == revision
            if status != 'Accepted': assert int(r['after']) == updates, 'failure changed accepted eta state'
            if kind == 'solve':
                messages = [d['message'] for d in details[key]]
                raw = sum(m in ['primary succeeded', 'witness succeeded'] or m.startswith(('primary failed:', 'witness failed:')) for m in messages)
                assert raw == int(r['raw']), 'missing primary/witness failed-work records'
                assert messages.count('fresh attempt') <= int(r['refactors'])
                if status == 'Accepted': assert messages[-1] == 'original enclosure accepted'
                if pair[1] == 'Supported': assert 'using zero witness enclosure' not in messages
            updates = int(r['after'])
            sig = tuple(r[k] for k in ['kind', 'direction', 'outcome', 'revision', 'before', 'after', 'raw', 'corrections', 'refactors'])
            if key in requests: sig += tuple(requests[key][k] for k in ['rhs', 'known', 'values', 'witness', 'absolute_bounds'])
            repeat_key = case, pair[1], op
            assert signatures.setdefault(repeat_key, sig) == sig, 'non-deterministic actual trial'
        assert ends[pair]['revision'] == str(revision) and ends[pair]['updates'] == str(updates)
    return singles, sessions, matrices, events, requests, details


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    singles, sessions, matrices, events, requests, details = audit(lines)
    counts = collections.Counter(); stages = collections.Counter(); costs = collections.defaultdict(list); work = collections.Counter()
    references = collections.Counter(); maxima = collections.defaultdict(float); matrix_cache = {}; answer_cache = {}
    reference_ns = 0
    for key, event in events.items():
        session = sessions[key[:2]]; case = key[0].split('/')[1]; phase = 'warmup' if key[0].startswith('r0/') else 'measured'
        counts[phase, key[1], event['kind'], event['outcome']] += 1
        work[key[1], event['kind']] = max(work[key[1], event['kind']], int(event['raw']))
        costs[phase, key[1], case, event['kind'], event['outcome']].append(int(event['total_ns']))
        for d in details[key]:
            message = d['message']
            for stage in ['primary succeeded', 'primary failed:', 'witness succeeded', 'witness failed:', 'using zero witness enclosure', 'fresh attempt', 'original enclosure accepted']:
                if message.startswith(stage): stages[phase, key[1], stage] += 1
        if key not in requests: continue
        row = matrices[key[:2] + (int(event['revision']),)]; request = requests[key]
        signature = row['entries'], tuple(sorted((k, v) for k, v in request.items() if k not in ['case', 'mode', 'op'])), session['forward_limit'], session['backward_limit'], event['outcome']
        t = time.perf_counter_ns()
        if signature not in answer_cache:
            identity = row['entries']
            if identity not in matrix_cache: matrix_cache[identity] = Matrix(row)
            # Both modes use the same supplied-system theorem. The fallback's
            # recorded arbitrary witness (including zero) is audited verbatim.
            answer_cache[signature] = exact_metrics(matrix_cache[identity], request, dict(session, mode='Supported'), event['outcome'])
        metrics = answer_cache[signature]
        reference_ns += time.perf_counter_ns() - t
        references[phase, metrics['reference'], metrics['accuracy']] += 1
        for name in ['supplied_error', 'supplied_error_upper', 'backward_error', 'known_error', 'rhs_generation_error_upper']:
            maxima[name] = max(maxima[name], metrics.get(name, 0.))
    result = dict(version=VERSION, counts={'|'.join(k): v for k, v in sorted(counts.items())},
                  stages={'|'.join(k): v for k, v in sorted(stages.items())}, references={'|'.join(k): v for k, v in sorted(references.items())},
                  maxima=dict(maxima), cached_matrices=len(matrix_cache), cached_answer_audits=len(answer_cache),
                  max_raw_work={'|'.join(k): v for k, v in sorted(work.items())},
                  reference_ns=reference_ns, evaluator_ns=time.perf_counter_ns()-start,
                  operational_process=singles['PROCESS_RESOURCE'])
    if emit:
        print('W_AUDIT ' + json.dumps(result, sort_keys=True))
        for key, values in sorted(costs.items()):
            print('W_COST group=' + '|'.join(key) + f' samples={len(values)} median_ns={statistics.median(values)} min_ns={min(values)} max_ns={max(values)}')
    return result


if __name__ == '__main__':
    opener = gzip.open if sys.argv[1].endswith('.gz') else open
    with opener(sys.argv[1], 'rt') as source: evaluate(list(source), emit=True)
