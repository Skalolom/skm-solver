#!/usr/bin/env python3
"""Independent exact supplied-bit verification of signed-schulz-v1 evidence."""
import collections
import gzip
import hashlib
import json
import math
import pathlib
import sys
import time
from fractions import Fraction as F
from evaluate_basis_reliability import backward, error, norm, solve, vector
from evaluate_fresh_acceptance import audit as audit_fresh, evaluate as evaluate_fresh, identity
from evaluate_acceptance_challenge import digest, signature, transcript_record
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURE = 'docs/benchmarks/signed-accuracy-fixtures-v1.json'
VERSION = 'bounded-signed-v1'
PATTERNS = ('Known', 'Alternate', 'Cancellation', 'Zero')
SOURCES = (FIXTURE, 'scripts/evaluate_signed_accuracy.py', 'scripts/test_signed_accuracy.py',
           'scripts/evaluate_acceptance_challenge.py', 'docs/benchmarks/planning-readiness-fixtures-v1.json',
           'docs/benchmarks/acceptance-challenge-fixtures-v1.json')


def transcript(lines):
    """Every non-timing bit, including complete errors, is immutable evidence."""
    records = {}
    for line in lines:
        if line.startswith(('F_RESULT ', 'F_STEP ', 'F_ATTEMPT ', 'S_RESULT ')):
            key, round_, value = transcript_record(line)
            assert (key, round_) not in records, ('duplicate transcript', key, round_)
            records[key, round_] = value
    return records


def audit(lines):
    assert lines, 'missing evidence'
    fixture = json.loads((ROOT/FIXTURE).read_text())
    assert fixture['version'] == VERSION and fixture['policy_identity'] == 'signed-schulz-v1'
    for path, expected in fixture['history_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, ('history changed', path)
    # Preserve the prior policy's complete digest map as an identity. Numerical
    # compatibility is additionally checked by replay below, not assumed from it.
    for path, expected in fixture['baseline_policy_sha256'].items():
        content = (ROOT/path).read_bytes()
        if path == 'src/simplex/basis_probe/scaling/safeguards.rs':
            content = content.replace(b'pub(crate) mod signed_accuracy;\n', b'')
        assert hashlib.sha256(content).hexdigest() == expected, ('baseline arithmetic changed', path)
    old_planning = json.loads((ROOT/'docs/benchmarks/planning-readiness-fixtures-v1.json').read_text())
    assert fixture['baseline_policy_sha256'] == old_planning['policy_sha256']
    records = transcript(lines)
    assert records == {(key, r): value for key, value in fixture['transcript'].items() for r in range(4)}, 'changed/missing transcript'
    policy = [line.strip() for line in lines if line.startswith('S_POLICY ')]
    invalid = [line.strip() for line in lines if line.startswith('S_INVALID ')]
    controls = [line.strip() for line in lines if line.startswith('S_CONTROL ')]
    assert controls == fixture['controls'] and len(controls) == 4
    assert policy == fixture['policy'] and invalid == fixture['invalid']
    assert len(invalid) == 2 and all(fields(line)['rejected'] == 'true' and fields(line)['raw'] == '0' for line in invalid)
    parsed = audit_fresh(lines, version=VERSION, case_count=76, fixture=FIXTURE,
                         patterns=PATTERNS, extra_sources=SOURCES)
    cases, systems, results, steps, attempts, summary, resource = parsed
    signed = {}
    for line in lines:
        if line.startswith('S_RESULT '):
            row = fields(line); key = identity(row)
            assert key not in signed
            signed[key] = row
    assert signed.keys() == results.keys(), 'incomplete signed inventory'
    old = {prefix: json.loads((ROOT/path).read_text()) for prefix, path in [
        ('development', 'docs/benchmarks/fresh-acceptance-fixtures-v1.json'),
        ('challenge', 'docs/benchmarks/acceptance-challenge-fixtures-v1.json')]}
    for name, row in cases.items():
        prefix, original = name.split('/', 1)
        assert digest(dict(row, case=original)) == old[prefix]['cases'][original], 'baseline matrix changed'
    for key, row in systems.items():
        prefix, original = key[0].split('/', 1)
        if prefix == 'development' and key[2] not in ('Known', 'Alternate'): continue
        assert digest(dict(row, case=original)) == old[prefix]['systems']['|'.join((original, *key[1:]))], 'baseline RHS changed'
    for key, row in results.items():
        prefix, original = key[0].split('/', 1)
        # Ticket 18 froze inputs, ticket 22 also froze complete selected outcomes.
        if prefix == 'challenge':
            assert signature(dict(row, case=original)) == old[prefix]['results']['|'.join(map(str, (original, *key[1:4])))], 'baseline outcome changed'
        elif key[2] in ('Known', 'Alternate'):
            assert signature(dict(row, case=original)) == fixture['development_baseline']['|'.join(map(str, (original, *key[1:4])))], 'development outcome changed'
        s = signed[key]; n = int(cases[key[0]]['n'])
        assert 0 <= int(s['products']) <= 24 and 0 <= int(s['checks']) <= 1
        assert 0 <= int(s['terms']) <= 25*n**3+n*n
        assert int(s['proof_ns']) >= 0 and s['forward_limit'] == '1e-10' and s['backward_limit'] == '1e-12'
        inverse = vector(s['inverse'])
        assert inverse is None or (n <= 64 and len(inverse) == n*n)
        if n > 64 or row['candidate'] == 'none':
            assert inverse is None and s['products'] == s['checks'] == s['terms'] == '0'
        if inverse is not None: assert s['products'] == '24' and s['checks'] == '1'
    return parsed, signed


def signed_bound(matrix, rhs, candidate, row, cache):
    """Verify the theorem in exact rationals, independently of interval code."""
    n = len(rhs); flat = vector(row['inverse'])
    if flat is None:
        assert row['outcome'] in ('Unsupported', 'Unavailable')
        return
    key = row['case'], row['direction'], row['inverse']
    if key not in cache:
        m = [flat[i*n:(i+1)*n] for i in range(n)]
        columns = [[(k, matrix[k][j]) for k in range(n) if matrix[k][j]] for j in range(n)]
        q = max(sum(abs(F(i == j)-sum(m[i][k]*v for k,v in columns[j])) for j in range(n)) for i in range(n))
        cache[key] = q, max(sum(map(abs, line)) for line in m)
    q, inverse_norm = cache[key]
    if math.isfinite(float(row['q'])):
        assert q <= F.from_float(float(row['q'])), 'invalid signed defect bound'
    if row['outcome'] in ('Unsupported', 'Unavailable'): return
    assert candidate is not None and 0 <= q <= F.from_float(float(row['q'])) < 1
    residual = norm([b-sum(a*x for a,x in zip(line,candidate)) for line,b in zip(matrix,rhs)])
    absolute = F.from_float(float(row['absolute']))
    assert absolute >= inverse_norm*residual/(1-q), 'invalid signed error enclosure'
    relative = absolute/max(F(1), norm(candidate)-absolute)
    assert F.from_float(float(row['relative'])) >= relative >= 0
    denominator = max(sum(map(abs, line)) for line in matrix)*norm(candidate)+norm(rhs)
    exact_backward = residual/denominator if denominator else residual
    assert F.from_float(float(row['backward'])) >= exact_backward >= 0
    supported = float(row['relative']) <= float(row['forward_limit']) and float(row['backward']) <= float(row['backward_limit'])
    assert row['outcome'] == ('Supported' if supported else 'Rejected')


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    parsed, signed = audit(lines)
    cases, systems, results, steps, attempts, summary, resource = parsed
    # Independently check every baseline returned answer and comparison witness.
    evaluate_fresh(lines, auditor=lambda _: parsed)
    matrices = {}
    for name, row in cases.items():
        n = int(row['n']); values = vector(row['matrix'])
        assert len(values) == n*n
        matrices[name] = [values[i*n:(i+1)*n] for i in range(n)]
    cache = {}
    for line in lines:
        if not line.startswith('S_CONTROL '): continue
        row = fields(line); rhs = vector(row['rhs']); n = len(rhs); flat = vector(row['matrix'])
        matrix = [flat[i*n:(i+1)*n] for i in range(n)]
        if row['direction'] == 'Transpose': matrix = list(map(list, zip(*matrix)))
        candidate = vector(row['candidate'])
        signed_bound(matrix, rhs, candidate, row, cache)
        assert row['operational'] == 'false' and row['outcome'] != 'Supported'
        assert int(row['products']) <= 24 and int(row['checks']) <= 1 and int(row['terms']) <= 25*n**3+n*n
        if row['case'] == 'inaccurate-small-residual':
            point = solve(matrix, rhs)
            assert error(candidate, point) > 1e-10 and backward(matrix, rhs, candidate) < 1e-12
    references = {}; counts = collections.Counter(); maximum = 0.; costs = collections.defaultdict(list)
    reference_ns = 0
    for key, row in sorted(signed.items()):
        name, direction, pattern, budget, round_ = key
        matrix = matrices[name] if direction == 'Normal' else list(map(list, zip(*matrices[name])))
        rhs = vector(systems[key[:3]]['rhs']); candidate = vector(results[key]['candidate'])
        before = time.perf_counter_ns()
        signed_bound(matrix, rhs, candidate, row, cache)
        refkey = key[:3]
        if refkey not in references:
            if len(rhs) <= 64:
                try:
                    point = solve(matrix, rhs)
                    category = 'Point' if norm(point) <= F.from_float(sys.float_info.max) else 'OutsideF64'
                except StopIteration: point = None; category = 'Singular'
            else: point = None; category = 'UnavailableGeneralSparse'
            references[refkey] = point, category
        point, category = references[refkey]
        supplied = error(candidate, point)
        accuracy = 'Unavailable' if candidate is None else 'ReferenceUnavailable' if point is None else 'Accurate' if supplied <= 1e-10 and backward(matrix,rhs,candidate) <= 1e-12 else 'Inaccurate'
        if row['outcome'] == 'Supported':
            assert point is not None and category == 'Point'
            assert supplied <= 1e-10 and backward(matrix,rhs,candidate) <= 1e-12
            assert norm([x-y for x,y in zip(candidate,point)]) <= F.from_float(float(row['absolute']))
            maximum = max(maximum, supplied)
        reference_ns += time.perf_counter_ns()-before
        baseline = results[key]['outcome']
        combined = 'Supported' if 'Supported' in (baseline, row['outcome']) else row['outcome']
        phase = 'warmup' if round_ == 0 else 'measured'
        counts[phase, baseline, row['outcome'], combined, accuracy, category] += 1
        costs[phase].append(int(row['proof_ns']))
        if emit and round_ == 1:
            print(f'ANSWER case={name} direction={direction} pattern={pattern} budget={budget} baseline={baseline} signed={row["outcome"]} combined={combined} accuracy={accuracy} reference={category} error={supplied:.9e}')
    if emit:
        print('COUNTS '+json.dumps({'|'.join(k):v for k,v in sorted(counts.items())}, sort_keys=True))
        print('COST '+json.dumps(dict(signed_ns={k:sum(v) for k,v in costs.items()}, independent_reference_ns=reference_ns, evaluator_ns=time.perf_counter_ns()-start, process=resource),sort_keys=True))
        print(f'VERIFIED trials={len(signed)} max_signed_point_error={maximum:.9e} false_acceptances=0 policy=signed-schulz-v1 lifecycle_adopted=false')
    return counts


if __name__ == '__main__':
    assert __debug__, 'evidence checks require assertions'
    opener = gzip.open if sys.argv[1].endswith('.gz') else open
    with opener(sys.argv[1], 'rt') as source: evaluate(list(source), emit=True)
