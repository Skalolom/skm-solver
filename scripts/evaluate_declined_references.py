#!/usr/bin/env python3
"""Offline supplied-bit references. Never imported by operational Rust code.

Exact point references are zero-width rational enclosures. A separate modular
rank calculation proves uniqueness; exact substitution checks the answer.
Neither an f64 factorization nor a generating vector is a reference.
"""
import hashlib
import json
import sys
import collections
import argparse
import gzip
import pathlib
import platform
import resource
import time
from fractions import Fraction as Q

from evaluate_basis_reliability import norm, vector

if not __debug__:
    raise RuntimeError('run without -O; evidence checks require assertions')

VERSION = 'declined-references-v1'
LIMITS = dict(max_dimension=128, max_updates=2_000_000, max_fraction_bits=262_144)
PRIME = 2_147_483_647
SYSTEM_FIELDS = ('n', 'matrix', 'rhs', 'direction', 'rows', 'columns',
                 'revision', 'order', 'basis')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def system_identity(request):
    # Retain signed-zero bits and ordering/scaling/revision context even when
    # the rational equations would happen to coincide.
    return digest({k: request[k] for k in SYSTEM_FIELDS})


def equations(request):
    n = request['n']
    assert isinstance(n, int) and 0 < n <= 4096, 'invalid dimension'
    assert request['direction'] in ('Normal', 'Transpose'), 'invalid direction'
    flat = vector(request['matrix'])
    rhs = vector(request['rhs'])
    assert flat is not None and len(flat) == n*n and rhs is not None and len(rhs) == n
    matrix = [flat[i*n:(i+1)*n] for i in range(n)]
    if request['direction'] == 'Transpose':
        matrix = list(map(list, zip(*matrix)))
    return matrix, rhs


def multiply(matrix, values):
    return [sum((a*x for a, x in zip(row, values)), Q(0)) for row in matrix]


def relative(values, reference):
    return norm([a-b for a, b in zip(values, reference)]) / max(Q(1), norm(reference))


def backward(matrix, rhs, values):
    residual = norm([a-b for a, b in zip(multiply(matrix, values), rhs)])
    denominator = max(map(lambda row: sum(map(abs, row)), matrix))*norm(values)+norm(rhs)
    return residual/denominator if denominator else residual


class ResourceLimit(Exception):
    pass


def exact_elimination(matrix, rhs):
    """Sparse rational echelon solve, or a nonzero exact null vector.

    First nonzero pivots suffice over Q. Limits bound dimension, arithmetic
    updates and numerator/denominator size, not operational solver work.
    """
    n = len(rhs)
    if n > LIMITS['max_dimension']:
        raise ResourceLimit('dimension exceeds 128; no general large sparse reference method selected')
    rows = [{j: a for j, a in enumerate(row) if a} for row in matrix]
    b = rhs[:]
    columns = []
    updates = 0

    def bounded(value):
        nonlocal updates
        updates += 1
        if updates > LIMITS['max_updates']:
            raise ResourceLimit('exact elimination arithmetic-update limit exceeded')
        if max(value.numerator.bit_length(), value.denominator.bit_length()) > LIMITS['max_fraction_bits']:
            raise ResourceLimit('exact elimination fraction-size limit exceeded')
        return value

    for col in range(n):
        rank = len(columns)
        pivot = next((i for i in range(rank, n) if rows[i].get(col)), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        b[rank], b[pivot] = b[pivot], b[rank]
        for i in range(rank+1, n):
            if not rows[i].get(col):
                continue
            ratio = rows[i].pop(col)/rows[rank][col]
            for j, a in rows[rank].items():
                if j <= col:
                    continue
                value = bounded(rows[i].get(j, Q(0))-ratio*a)
                if value:
                    rows[i][j] = value
                else:
                    rows[i].pop(j, None)
            b[i] = bounded(b[i]-ratio*b[rank])
        columns.append(col)
    singular = len(columns) < n
    answer = [Q(0)]*n
    if singular:
        answer[next(j for j in range(n) if j not in columns)] = Q(1)
    for i in reversed(range(len(columns))):
        col = columns[i]
        numerator = Q(0) if singular else b[i]
        numerator -= sum((a*answer[j] for j, a in rows[i].items() if j > col), Q(0))
        answer[col] = bounded(numerator/rows[i][col])
    return singular, answer


def modular_rank(matrix):
    """Full rank modulo a prime implies full rank over Q.

    All f64 denominators are powers of two, hence invertible modulo this odd
    prime. A modular rank failure is inconclusive, never a singularity proof.
    """
    n = len(matrix)
    a = [[(v.numerator % PRIME)*pow(v.denominator, -1, PRIME) % PRIME for v in row]
         for row in matrix]
    rank = 0
    for col in range(n):
        pivot = next((i for i in range(rank, n) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        inverse = pow(a[rank][col], -1, PRIME)
        for i in range(rank+1, n):
            if not a[i][col]:
                continue
            ratio = a[i][col]*inverse % PRIME
            for j in range(col+1, n):
                a[i][j] = (a[i][j]-ratio*a[rank][j]) % PRIME
            a[i][col] = 0
        rank += 1
    return rank


def make_reference(request):
    identity = system_identity(request)
    try:
        matrix, rhs = equations(request)
    except ValueError:
        return dict(identity=identity, kind='NonfiniteInput')
    try:
        singular, values = exact_elimination(matrix, rhs)
    except ResourceLimit as error:
        return dict(identity=identity, kind='UnavailableReference', reason=str(error))
    if singular:
        return dict(identity=identity, kind='Singular', null_vector=list(map(str, values)))
    rank = modular_rank(matrix)
    if rank != len(rhs):
        return dict(identity=identity, kind='UnavailableReference',
                    reason='selected prime divides determinant; modular uniqueness certificate inconclusive')
    kind = 'OutsideF64' if norm(values) > Q.from_float(sys.float_info.max) else 'ExactRational'
    point = list(map(str, values))
    return dict(identity=identity, kind=kind, point=point,
                enclosure=dict(radius='0'),
                uniqueness=dict(method='FullRankModuloPrime', prime=PRIME, rank=rank))


def verify_reference(request, reference):
    assert reference['identity'] == system_identity(request), 'wrong-system reference'
    kind = reference['kind']
    assert kind in ('NonfiniteInput', 'Singular', 'UnavailableReference', 'ExactRational', 'OutsideF64'), 'invalid reference kind'
    try:
        matrix, rhs = equations(request)
    except ValueError:
        assert kind == 'NonfiniteInput', 'nonfinite reference mismatch'
        return
    assert kind != 'NonfiniteInput', 'finite input mislabeled'
    if kind == 'UnavailableReference':
        assert reference.get('reason'), 'missing concrete reference limitation'
        return
    if kind == 'Singular':
        null = list(map(Q, reference['null_vector']))
        assert len(null) == len(rhs) and norm(null) > 0
        assert multiply(matrix, null) == [0]*len(rhs), 'invalid singularity certificate'
        return
    point = list(map(Q, reference['point']))
    assert len(point) == len(rhs) and multiply(matrix, point) == rhs, 'invalid point reference'
    certificate = reference['uniqueness']
    assert certificate == dict(method='FullRankModuloPrime', prime=PRIME, rank=len(rhs))
    assert modular_rank(matrix) == len(rhs), 'uniqueness not proved'
    # An infinity-norm ball around the exact rational point, with radius zero.
    # Positive-width intervals are deliberately unsupported by this version.
    assert reference['enclosure'] == dict(radius='0'), 'invalid zero-width exact enclosure'
    outside = norm(point) > Q.from_float(sys.float_info.max)
    assert (kind == 'OutsideF64') == outside, 'wrong representability category'


def classify(request, reference):
    result = dict(accuracy='UnavailableAnswer', supplied_error=None, backward_error=None,
                  generating_error=None, rhs_generation_error=None, rhs_generation_residual=None)
    if reference['kind'] == 'NonfiniteInput':
        result['accuracy'] = 'NonfiniteInput'
        return result
    matrix, rhs = equations(request)
    try:
        candidate = vector(request['candidate'])
    except ValueError:
        result['accuracy'] = 'NonfiniteCandidate'
        return result
    known = vector(request['known'])
    n = len(rhs)
    assert candidate is None or len(candidate) == n
    assert known is None or len(known) == n
    point = list(map(Q, reference['point'])) if 'point' in reference else None
    if known is not None:
        result['rhs_generation_residual'] = str(norm([a-b for a, b in zip(multiply(matrix, known), rhs)]))
        if point is not None:
            result['rhs_generation_error'] = str(relative(point, known))
    if candidate is None:
        return result
    back = backward(matrix, rhs, candidate)
    result['backward_error'] = str(back)
    if known is not None:
        result['generating_error'] = str(relative(candidate, known))
    # Limits are the original emitted f64 policy values, not decimal real limits.
    backward_limit = Q.from_float(float(request['backward_limit']))
    if point is not None:
        error = relative(candidate, point)
        result['supplied_error'] = str(error)
        result['accuracy'] = ('Accurate' if error <= Q.from_float(float(request['forward_limit']))
                              and back <= backward_limit else 'Inaccurate')
    else:
        result['accuracy'] = 'Inaccurate' if back > backward_limit else 'Indeterminate'
    return result


def reference_request(request, cached=None):
    """Public offline boundary; a cached result must match all system bits/context."""
    reference = make_reference(request) if cached is None else cached
    verify_reference(request, reference)
    return dict(reference=reference, metrics=classify(request, reference))


def summary(records, references):
    return dict(requests=len(records), unique_systems=len(references),
                accuracy=dict(sorted(collections.Counter(r['metrics']['accuracy'] for r in records).items())),
                references=dict(sorted(collections.Counter(references[r['system']]['kind'] for r in records).items())),
                outcomes=dict(sorted(collections.Counter(r['input']['outcome'] for r in records).items())))


def request_metrics(request, reference, cache):
    key = (system_identity(request), request['candidate'], request['known'],
           request['forward_limit'], request['backward_limit'])
    if key not in cache:
        cache[key] = classify(request, reference)
    return cache[key]


def build_corpus(requests):
    references = {}
    metrics = {}
    matrices = {}
    records = []
    ids = set()
    for request in sorted(requests, key=lambda r: r['id']):
        assert request['id'] not in ids, 'duplicate request'
        ids.add(request['id'])
        identity = system_identity(request)
        if identity not in references:
            references[identity] = make_reference(request)
            verify_reference(request, references[identity])
        matrix_id = hashlib.sha256(request['matrix'].encode()).hexdigest()
        matrices[matrix_id] = request['matrix']
        stored = {k: v for k, v in request.items() if k != 'matrix'}
        stored['matrix_id'] = matrix_id
        records.append(dict(input=stored, system=identity,
                            metrics=request_metrics(request, references[identity], metrics)))
    return dict(version=VERSION, limits=LIMITS, requests=records, references=references, matrices=matrices,
                summary=summary(records, references))


def verify_corpus(corpus, requests):
    """Compare against independently re-extracted history, then verify all proofs."""
    assert corpus['version'] == VERSION and corpus['limits'] == LIMITS, 'wrong corpus version/limits'
    expected = {r['id']: r for r in requests}
    assert len(expected) == len(requests), 'duplicate expected request'
    records = corpus['requests']
    assert len(records) == len(expected), 'missing/duplicate corpus request'
    assert [r['input']['id'] for r in records] == sorted(expected), 'changed request inventory'
    references = corpus['references']
    assert references.keys() == {system_identity(r) for r in requests}, 'missing/orphan reference'
    expected_matrices = {hashlib.sha256(r['matrix'].encode()).hexdigest(): r['matrix'] for r in requests}
    assert corpus['matrices'] == expected_matrices, 'missing/altered actual matrix bits'
    checked = set()
    metrics = {}
    for record in records:
        request = dict(record['input'])
        matrix_id = request.pop('matrix_id')
        request['matrix'] = corpus['matrices'][matrix_id]
        assert request == expected[request['id']], 'changed original inputs/outcomes/work'
        identity = system_identity(request)
        assert record['system'] == identity, 'wrong-system reference cache key'
        reference = references[identity]
        if identity not in checked:
            verify_reference(request, reference)
            # An unavailable label cannot silently replace a certifiable point.
            if reference['kind'] == 'UnavailableReference':
                assert reference == make_reference(request), 'unjustified reference limitation'
            checked.add(identity)
        assert record['metrics'] == request_metrics(request, reference, metrics), 'altered classification/errors'
    result = summary(records, references)
    assert corpus['summary'] == result, 'altered corpus summary'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('build', 'verify'))
    parser.add_argument('corpus', type=pathlib.Path)
    parser.add_argument('--cost', type=pathlib.Path, help='write separate offline time/resource observations')
    args = parser.parse_args()
    from collect_declined_requests import HISTORY, collect_requests
    start = time.perf_counter_ns()
    requests = collect_requests()
    extracted = time.perf_counter_ns()
    if args.command == 'build':
        corpus = build_corpus(requests)
        corpus['history_sha256'] = HISTORY
        encoded = json.dumps(corpus, sort_keys=True, separators=(',', ':')).encode()+b'\n'
        args.corpus.write_bytes(gzip.compress(encoded, compresslevel=9, mtime=0))
        result = corpus['summary']
    else:
        with gzip.open(args.corpus, 'rt') as source:
            corpus = json.load(source)
        assert corpus['history_sha256'] == HISTORY, 'changed history provenance'
        result = verify_corpus(corpus, requests)
    finished = time.perf_counter_ns()
    cost = dict(version=VERSION, command=args.command, precision='unbounded exact rationals within recorded finite limits',
                limits=LIMITS, extraction_ns=extracted-start, reference_and_corpus_ns=finished-extracted,
                total_ns=finished-start, peak_rss_native=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                peak_rss_units='bytes' if sys.platform == 'darwin' else 'KiB',
                resource_boundary='whole offline Python process, extraction, references, caches and corpus IO',
                python=sys.version, platform=platform.platform(), operational_work=0,
                source_sha256={p: hashlib.sha256(pathlib.Path(__file__).with_name(p).read_bytes()).hexdigest()
                               for p in ('evaluate_declined_references.py', 'collect_declined_requests.py',
                                         'test_declined_references.py')})
    if args.cost:
        args.cost.write_text(json.dumps(cost, sort_keys=True, indent=2)+'\n')
    print('VERIFIED '+json.dumps(result, sort_keys=True))
    print('OFFLINE_COST '+json.dumps(cost, sort_keys=True))


if __name__ == '__main__':
    main()
