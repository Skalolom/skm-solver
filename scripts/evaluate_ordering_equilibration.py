#!/usr/bin/env python3
"""Offline exact supplied-bit checks of ticket-41 proof transformations."""
import collections
import json
import lzma
import math
import pathlib
import struct
import sys
import time
from fractions import Fraction as Q
import evaluate_dependency_controlled as prior
from historical_evidence import ORDERING_REVISION, source_snapshot, verified_inventory, verify_files
from evaluate_basis_reliability import vector, norm
from evaluate_connected_signed import sparse, directed, residual, apply_factors
from evaluate_declined_references import exact_elimination, ResourceLimit
from evaluate_sparse_safeguards import fields

ROOT = prior.ROOT
VERSION = 'ordering-equilibration-v1'
POLICY = 'ordered-equilibrated-energy-v1'
UNION = 'combined-comparison-rounded-energy-ordered-v1'
MANIFEST = ROOT / 'docs/benchmarks/ordering-equilibration-fixtures-v1.json'
# Recorded in the ticket-51 predecessor inventory.
MANIFEST_SHA256 = 'ea9e1f5f538382eeb7c1cd7198129f22a486740bfe18566ef6dc0b819bf5355b'
PREVIOUS = ROOT / 'docs/benchmarks/dependency-controlled-v1-2026-11-12.txt.xz'


def power(value):
    if not value:
        return Q(1)
    bits = int.from_bytes(struct.pack('>d', float(value)), 'big')
    exponent = ((bits >> 52) & 2047) - 1023
    return Q(2) ** -max(-512, min(512, exponent))


def exact_float(value):
    try:
        converted = float(value)
    except OverflowError:
        raise AssertionError('lossy mapping') from None
    assert math.isfinite(converted) and Q.from_float(converted) == value, 'lossy mapping'
    return value


def mapping(a, index):
    """Independent exact reconstruction of the stated two-pass power-of-two rule."""
    n = len(a)
    maxima = [max(map(abs, row.values()), default=Q(0)) for row in a]
    permutation = list(range(n)) if index == 0 else [
        min((j for j, v in row.items() if abs(v) == maxima[i]), default=n)
        for i, row in enumerate(a)]
    assert sorted(permutation) == list(range(n)), 'nonbijective mapping'
    rows = [power(v) for v in maxima]
    row_scaled = [{j: exact_float(v * rows[i]) for j, v in row.items()}
                  for i, row in enumerate(a)]
    colmax = [Q(0)] * n
    for row in row_scaled:
        for j, v in row.items():
            colmax[j] = max(colmax[j], abs(v))
    columns = [power(v) for v in colmax]
    inverse = {j: i for i, j in enumerate(permutation)}
    transformed = [{inverse[j]: exact_float(v * columns[j]) for j, v in row.items()}
                   for row in row_scaled]
    return permutation, rows, columns, transformed


def check_mapping(a, b, x, point, direction, row, limits, index):
    p, rows, columns, c = mapping(a, index)
    assert list(map(int, row['permutation'].split(','))) == p, 'wrong permutation'
    assert vector(row['rows']) == rows and vector(row['columns']) == columns, 'wrong scales'
    if direction == 'Normal':
        rhs = [exact_float(v * s) for v, s in zip(b, rows)]
        y = [exact_float(x[j] / columns[j]) for j in p]
        scale = max(columns)
    else:
        assert direction == 'Transpose'
        rhs = [exact_float(b[j] * columns[j]) for j in p]
        y = [exact_float(v / s) for v, s in zip(x, rows)]
        scale = max(rows)
    sums = [Q(0)] * len(a)
    for i, entries in enumerate(c):
        for j, v in entries.items():
            if i == j or (i > j and c[j].get(i)):
                continue
            term = abs(v + c[j].get(i, Q(0))) / 2
            sums[i] += term
            sums[j] += term
    margin = min(c[i].get(i, Q(0)) - sums[i] for i in range(len(a)))
    alpha = Q.from_float(float(row['alpha']))
    assert 0 < alpha <= margin, 'invalid transformed margin'
    absolute = Q.from_float(float(row['absolute']))
    transformed_residual = residual(directed(c, direction), rhs, y)
    # Squaring verifies the sqrt(n) theorem without an approximate square root.
    assert absolute >= 0 and absolute**2 * alpha**2 >= len(a) * transformed_residual**2 * scale**2, 'false mapped theorem bound'
    assert point is not None and absolute >= norm([v-w for v, w in zip(point, x)]), 'false original-coordinate bound'
    relative = Q.from_float(float(row['relative']))
    backward = Q.from_float(float(row['backward']))
    assert relative >= absolute / max(Q(1), norm(x)-absolute) >= 0
    original = directed(a, direction)
    denominator = max(sum(map(abs, r.values())) for r in original)*norm(x)+norm(b)
    rho = residual(original, b, x)
    assert backward >= (rho/denominator if denominator else rho) >= 0
    accepted = relative <= Q.from_float(limits[0]) and backward <= Q.from_float(limits[1])
    assert row['status'] == ('Supported' if accepted else 'Rejected')


def base_lines(lines):
    result = []
    for line in lines:
        if line.startswith('O_'):
            continue
        if line.startswith('METADATA '):
            meta = json.loads(line.split(' ', 1)[1])
            assert meta['study'] == VERSION
            meta['study'] = prior.VERSION
            line = 'METADATA ' + json.dumps(meta) + '\n'
        result.append(line)
    return result


def audit_orderings(data, lines):
    proposals = {}
    results = {}
    for line in lines:
        if not line.startswith('O_'):
            continue
        prefix = line.split(' ', 1)[0]
        row = fields(line)
        if ' error=' in line:
            row['error'] = json.loads(line.split(' error=', 1)[1])
        key = row['case'], int(row['op'])
        if prefix == 'O_PROPOSAL':
            key += (int(row['index']),)
            target = proposals
        else:
            assert prefix == 'O_RESULT', 'unknown ordering record'
            target = results
        assert key not in target, 'duplicate ordering record'
        target[key] = row
    assert results.keys() == data['D_RESULT'].keys(), 'missing ordering results'
    rounds = {}
    normalized = collections.defaultdict(list)
    for line in lines:
        if line.startswith(('O_PROPOSAL ', 'O_RESULT ')):
            row = fields(line)
            name = row['case']
            if name.startswith(('r0/', 'r1/', 'r2/')):
                normalized[name].append(prior.stable(line).replace('case='+name, 'case='+name.split('/',1)[1]))
    for name, records in normalized.items():
        assert rounds.setdefault(name.split('/',1)[1], records) == records, 'nondeterministic ordering replay'
    expected = {key+(i,) for key, r in data['D_RESULT'].items() if r['candidate'] != 'none' for i in (0, 1)}
    assert proposals.keys() == expected, 'missing ordering proposals'
    for key, result in results.items():
        old = data['D_RESULT'][key]
        assert result['previous'] == str(old['combined'] == 'Supported').lower()
        supported = False
        for i in (0, 1):
            if key+(i,) not in proposals:
                continue
            row = proposals[key+(i,)]
            n = len(vector(old['candidate']))
            m = int(old['nnz'])
            proof = m*(m.bit_length()+16)+24*n+64
            reservation = proof+32*m+80*n
            assert int(row['attempts']) == i+1
            assert int(row['terms']) == 3*n+(i+1)*reservation
            assert int(row['term_limit']) == 3*n+2*reservation
            assert int(row['fill_limit']) == m
            assert int(row['heap_limit']) == 128*m+512*n+64
            assert row['direction'] == old['direction'], 'wrong request direction'
            assert row['status'] in ('Supported', 'Rejected', 'Unsupported')
            if row['status'] == 'Unsupported':
                assert isinstance(row.get('error'), str) and row['error'], 'missing failure reason'
            assert all(int(v) >= 0 for k, v in row.items() if k.endswith('_ns'))
            if row['status'] != 'Unsupported':
                assert int(row['fill']) == m
            supported |= row['status'] == 'Supported'
        assert result['transformed'] == str(supported).lower()
        assert result['union'] == str(supported or old['combined'] == 'Supported').lower()
        assert result['operational'] == 'false'
    return proposals, results


def audit_provenance(lines, *, integrity=True):
    metadata = [s for s in lines if s.startswith('METADATA ')]
    assert len(metadata) == 1, 'missing/duplicate metadata'
    meta = json.loads(metadata[0].split(' ', 1)[1])
    assert meta['study'] == VERSION
    assert meta['proof_contract'] == dict(policy=POLICY, union=UNION, proposals=2, numerical_attempts_added=0, scaling='exact-power-two-two-pass', operational=False)
    if integrity:
        frozen = verified_inventory(MANIFEST, MANIFEST_SHA256)
        assert frozen['version'] == VERSION and frozen['policy'] == POLICY and frozen['union'] == UNION
        assert prior.transcript(lines) == frozen['transcript_sha256'], 'altered ordering transcript'
        assert prior.provenance_identity(meta) == prior.provenance_identity(frozen['metadata']), 'changed provenance'
        verify_files(ROOT, frozen['history_sha256'])
        return source_snapshot(ROOT, ORDERING_REVISION, meta['source_sha256'])


def audit(lines, *, integrity=True):
    sources = audit_provenance(lines, integrity=integrity)
    data = prior.audit(base_lines(lines), integrity=False, policy_sources=sources)
    proposals, results = audit_orderings(data, lines)
    # Compare complete non-timing records, including failure strings discarded
    # by the legacy field parser. The predecessor includes all numerical work.
    prefixes = ('S_', 'P_', 'K_', 'D_RESULT ', 'D_CONTROL ')
    with lzma.open(PREVIOUS, 'rt') as source:
        previous = [prior.stable(line) for line in source if line.startswith(prefixes)]
    current = [prior.stable(line) for line in lines if line.startswith(prefixes)]
    assert current == previous, 'changed ticket-40 inputs/outcomes/failures'
    return data, proposals, results


def evaluate(lines, *, integrity=True, emit=False):
    start = time.perf_counter_ns()
    data, proposals, results = audit(lines, integrity=integrity)
    audit_ns = time.perf_counter_ns()-start
    matrices = {name: sparse(r) for name, r in data['S_MATRIX'].items()}
    matrices.update({name: prior.control_matrix(r) for name, r in data['D_CONTROL'].items()})
    factors, points = {}, {}
    counts, families, delta, costs, maxima = (collections.Counter() for _ in range(5))
    checked = set()
    proposal_statuses = collections.Counter()
    failures = collections.Counter()
    confidence = collections.Counter()
    historical = __import__("run_dependency_controlled").retained()["C_RESULT"]
    for key, old in data['D_RESULT'].items():
        name, op = key
        control = name in data['D_CONTROL']
        request = data['D_CONTROL'][name] if control else data['S_REQUEST'][key]
        original = matrices[name]
        a = directed(original, old['direction'])
        b, x = vector(request['rhs']), vector(old['candidate'])
        ak = tuple(tuple(sorted(r.items())) for r in a)
        rk = ak, tuple(b)
        if ak not in factors:
            try:
                factors[ak] = prior.reference_factors(a)
            except ResourceLimit:
                factors[ak] = 'IndeterminateReference'
        if rk not in points:
            lu = factors[ak]
            if lu == 'IndeterminateReference':
                kind, point = 'IndeterminateReference', None
            elif lu is None:
                singular, null = exact_elimination([[r.get(j, Q(0)) for j in range(len(a))] for r in a], [Q(0)]*len(a))
                assert singular and norm(null)>0 and residual(a, [Q(0)]*len(a), null)==0
                kind, point = 'Singular', None
            else:
                point = apply_factors(*lu, b)
                assert residual(a, b, point) == 0
                kind = 'OutsideF64' if norm(point)>Q.from_float(sys.float_info.max) else 'Point'
            points[rk] = kind, point
        kind, point = points[rk]
        accuracy, error = 'UnavailableAnswer', None
        limits = float(old['forward_limit']), float(old['backward_limit'])
        if x is not None:
            denominator = max(sum(map(abs, r.values())) for r in a)*norm(x)+norm(b)
            rho = residual(a, b, x)
            backward = rho/denominator if denominator else rho
            error = None if point is None else norm([v-w for v, w in zip(x, point)])/max(Q(1), norm(point))
            accuracy = 'Indeterminate' if error is None else 'Accurate' if error<=Q.from_float(limits[0]) and backward<=Q.from_float(limits[1]) else 'Inaccurate'
            if old['baseline'] == 'true':
                prior.check_baseline(request, point, backward, limits)
            check_key = rk, old['candidate'], tuple(sorted((k,v) for k,v in old.items() if k in ('complete','alpha','absolute','relative','backward','signed','forward_limit','backward_limit')))
            if check_key not in checked:
                prior.check_certificate(a, b, old, point)
                checked.add(check_key)
            for i in (0, 1):
                row = proposals[key+(i,)]
                if row['status'] != 'Unsupported':
                    ck = check_key, i, tuple(sorted((k,v) for k,v in row.items() if not k.endswith('_ns') and k not in ('case','op')))
                    if ck not in checked:
                        check_mapping(original, b, x, point, old['direction'], row, limits, i)
                        checked.add(ck)
        result = results[key]
        if result['union'] == 'true':
            assert accuracy == 'Accurate', ('inaccurate or unproved support', key)
            maxima['union_relative_point_error'] = max(maxima['union_relative_point_error'], float(error))
        if control:
            assert accuracy == 'Inaccurate' and result['union'] == 'false'
        phase = 'control' if control else 'warmup' if name.startswith('r0/') else 'measured'
        cohort = 'additional' if '/energy-' in name else 'retained'
        counts[phase, cohort, old['baseline'], old['combined'], result['transformed'], result['union'], accuracy, kind] += 1
        if kind == 'OutsideF64':
            distance = (norm(point)-Q.from_float(sys.float_info.max))/max(Q(1),norm(point))
            counts[phase, 'RepresentabilityImpossible' if distance>Q.from_float(limits[0]) else 'ApproximateRepresentabilityUnresolved'] += 1
        if not control:
            confidence[phase, request['confidence']] += 1
        if name.startswith('r1/'):
            if key in historical:
                prior_supported = historical[key]['combined'] == 'Supported'
                delta['ticket39_research_additions'] += result['union']=='true' and not prior_supported
                delta['ticket39_research_losses'] += result['union']!='true' and prior_supported
            family = name.split('/',2)[1]
            families[family, old['baseline'], old['combined'], result['transformed'], result['union'], accuracy] += 1
            delta['previous_additions'] += result['union']=='true' and old['combined']!='Supported'
            delta['previous_losses'] += result['union']!='true' and old['combined']=='Supported'
            delta['baseline_additions'] += result['union']=='true' and old['baseline']!='true'
            delta['baseline_losses'] += result['union']!='true' and old['baseline']=='true'
        for i in (0, 1):
            row = proposals.get(key+(i,))
            if row is None:
                continue
            proposal_statuses[phase, str(i), row['status']] += 1
            if row['status'] == 'Unsupported':
                failures[phase, row['error']] += 1
            for field, value in row.items():
                if field.endswith('_ns'):
                    costs[name.split('/',1)[0], field] += int(value)
            for field in ('terms','term_limit','fill_limit','heap_limit'):
                maxima[field] = max(maxima[field], int(row[field]))
        if emit and (name.startswith('r1/') or control):
            print('ANSWER '+json.dumps(dict(accuracy=accuracy,reference=kind,
                baseline=old['baseline'],previous_policy=old['combined'],**result,
                point_error=None if error is None else str(error)),sort_keys=True))
    for prefix, records in data.items():
        for row in records.values():
            if 'case' not in row:
                continue
            for field, value in row.items():
                if field.endswith('_ns'):
                    costs[row['case'].split('/',1)[0],prefix+'_'+field] += int(value)
    summary = dict(version=VERSION,policy=POLICY,union=UNION,operational_policy='combined-comparison-rounded-v1',
        sessions=len(data['S_SESSION']),requests=len(data['S_REQUEST']),controls=len(data['D_CONTROL']),
        counts={'|'.join(k):v for k,v in sorted(counts.items())},
        families={'|'.join(k):v for k,v in sorted(families.items())},research_delta_round1=dict(delta),
        proposal_statuses={'|'.join(k):v for k,v in sorted(proposal_statuses.items())},
        failures={'|'.join(k):v for k,v in sorted(failures.items())},
        input_confidence={'|'.join(k):v for k,v in sorted(confidence.items())},
        operational_additions=0,operational_losses=0,false_acceptances=0,invalid_bounds=0,
        maxima=dict(maxima),costs={'|'.join(k):v for k,v in sorted(costs.items())},
        audit_ns=audit_ns,evaluator_ns=time.perf_counter_ns()-start,process=data['PROCESS_RESOURCE'][''])
    if emit:
        print('VERIFIED '+json.dumps(summary,sort_keys=True))
    return summary


def freeze(lines):
    audit(lines, integrity=False)
    meta = json.loads(next(s.split(' ',1)[1] for s in lines if s.startswith('METADATA ')))
    predecessor = json.loads(prior.MANIFEST.read_text())
    history = dict(predecessor['history_sha256'])
    for path in (PREVIOUS, prior.MANIFEST, ROOT/'docs/dependency-controlled-certification.md'):
        history[str(path.relative_to(ROOT))] = prior.sha(path)
    MANIFEST.write_text(json.dumps(dict(version=VERSION,policy=POLICY,union=UNION,
        metadata=meta,transcript_sha256=prior.transcript(lines),history_sha256=history),sort_keys=True,indent=2)+'\n')


if __name__ == '__main__':
    path = sys.argv[1]
    with (lzma.open if path.endswith('.xz') else open)(path,'rt') as source:
        lines = list(source)
    if '--freeze' in sys.argv[2:]:
        freeze(lines)
    else:
        evaluate(lines, emit=True, integrity='--development' not in sys.argv[2:])
