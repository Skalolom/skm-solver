#!/usr/bin/env python3
"""Ticket-38 offline challenge of the frozen non-adoption outcome.

The complete historical checker verifies every answer and interval certificate.
An additional exact coercivity argument checks the decisive ordinary connected
exclusions without using the proposed factors, generating vectors or any solve.
Neither reference participates in operational acceptance.
"""
import collections
import gzip
import hashlib
import json
import lzma
import pathlib
import sys
import time
from fractions import Fraction as Q

from evaluate_basis_reliability import norm, vector
from evaluate_connected_signed import (ROOT, audit, directed, evaluate as evaluate_frozen,
                                       residual, sparse)
from evaluate_signed_challenge import audit_retained_operation

VERSION = 'connected-challenge-non-adoption-v1'
ARCHIVE = 'docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz'
MANIFEST = ROOT/'docs/benchmarks/connected-challenge-inventory-v1.json'


def check_coercive_request(matrix, request, result):
    """Certify A=alpha I+K, K^T=-K, from exact supplied bits.

    v^T A v = alpha ||v||2^2 implies ||A^-1||2 <= 1/alpha.
    Thus ||A^-1 r||inf <= sqrt(n)||r||inf/alpha <= n||r||inf/alpha.
    The reverse triangle inequality supplies a relative-error denominator.
    This is a rigorous sufficient bound, never an exact-error classification
    when the bound exceeds a limit.
    """
    a = directed(sparse(matrix), request['direction'])
    n = len(a)
    assert n > 0
    alpha = a[0].get(0, Q(0))
    assert alpha > 0, 'no positive symmetric part'
    for i, row in enumerate(a):
        assert row.get(i) == alpha, 'nonconstant symmetric part'
        assert all(i == j or value == -a[j].get(i, Q(0))
                   for j, value in row.items()), 'not supplied-bit skew symmetric'
    b, x = vector(request['rhs']), vector(result['candidate'])
    assert b is not None and len(b) == n
    forward, backward = (Q.from_float(float(result[f]))
                         for f in ('forward_limit', 'backward_limit'))
    assert 0 <= forward <= Q.from_float(1e-10)
    assert 0 <= backward <= Q.from_float(1e-12)
    a_norm = max(sum(map(abs, row.values())) for row in a)
    answer = dict(n=n, nnz=sum(map(len, a)), condition_inf_upper=str(n*a_norm/alpha),
                  accuracy='UnavailableAnswer', relative_upper=None, backward=None)
    if x is not None:
        assert len(x) == n
        r = residual(a, b, x)
        absolute = n*r/alpha
        relative = absolute/max(Q(1), norm(x)-absolute)
        denominator = a_norm*norm(x)+norm(b)
        eta = r/denominator if denominator else r
        answer.update(accuracy='AccurateEnclosure' if relative <= forward and eta <= backward
                      else 'UnresolvedByCoercivity', relative_upper=str(relative), backward=str(eta))
    return answer


def challenge_exclusions(data):
    """Check every frozen direction/RHS/budget/round of the decisive bands."""
    sources = ('skew-path-n96', 'skew-path-n128',
               'connected-n96-w3-natural', 'connected-n128-w3-natural')
    names = {f'r{r}/extension:{source}:b{budget}/Revised/chain'
             for r in range(3) for source in sources for budget in (0, 3)}
    observed = {name for name in data['S_MATRIX']
                if any(f'/extension:{source}:' in name for source in sources)}
    assert observed == names, 'missing or extra exclusion matrices'
    expected = {(name, op) for name in names for op in range(1, 9)}
    assert {key for key in data['C_RESULT'] if key[0] in names} == expected
    answers = []
    for name, op in sorted(expected):
        key = name, op
        initial, event = data['S_EVENT'][name, 0], data['S_EVENT'][key]
        assert initial['outcome'] == 'NumericalFailure'
        assert initial['raw'] == initial['lu'] == '0'
        assert event['outcome'] == 'Unavailable'
        result = data['C_RESULT'][key]
        assert result['baseline'] == 'false'
        answer = check_coercive_request(data['S_MATRIX'][name], data['S_REQUEST'][key], result)
        assert answer['accuracy'] == 'AccurateEnclosure', ('unverified declined candidate', key)
        if 'connected-n128-w3-natural:' in name:
            assert result['signed'] == result['combined'] == 'Unsupported'
            assert 'pivot' in result['error'], 'changed decisive interval refusal'
        answer.update(case=name, op=op, direction=data['S_REQUEST'][key]['direction'],
                      signed=result['signed'], combined=result['combined'], error=result['error'])
        answers.append(answer)
    return answers


def actual_inventory(data):
    """Index every actual system; full bits, certificates and failures stay in raw."""
    records = {}
    for prefix in ('S_SESSION', 'S_MATRIX', 'S_REQUEST', 'K_CASE', 'K_CONTROL', 'K_REPLAY'):
        records[prefix] = {'|'.join(map(str, key)) if isinstance(key, tuple) else key:
                          hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
                          for key, row in sorted(data[prefix].items())}
    return dict(version=VERSION, archive=ARCHIVE,
                archive_sha256=hashlib.sha256((ROOT/ARCHIVE).read_bytes()).hexdigest(),
                selected_policy='combined-comparison-rounded-v1',
                research_policy='combined-comparison-rounded-interval-lu-v1',
                fixture_sha256=hashlib.sha256(
                    (ROOT/'docs/benchmarks/connected-signed-fixtures-v1.json').read_bytes()).hexdigest(),
                build=data['METADATA'][''], records=records)


def audit_challenge(lines):
    """Reject incomplete, changed or over-budget evidence before references."""
    data = audit(lines)
    assert actual_inventory(data) == json.loads(MANIFEST.read_text()), 'changed actual-input inventory'
    for line in lines:
        if line.startswith('C_RESULT '):
            header, separator, error = line.rstrip().partition(' error=')
            assert separator, 'missing full failure text'
            fields = dict(word.split('=', 1) for word in header.split()[1:])
            data['C_RESULT'][fields['case'], int(fields['op'])]['error'] = error
    return data


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    # All supplied-bit points/enclosures, historical identities and failed work.
    frozen = evaluate_frozen(lines)
    data = audit_challenge(lines)
    readiness = audit_retained_operation(data)
    reference_start = time.perf_counter_ns()
    exclusions = challenge_exclusions(data)
    counts = collections.Counter((r['signed'], r['accuracy']) for r in exclusions)
    rounds = collections.defaultdict(collections.Counter)
    for (name, _), row in data['C_RESULT'].items():
        if not name.startswith('r'): continue
        for field in ('import_ns', 'generation_ns', 'construction_ns', 'checking_ns',
                      'proof_ns', 'recorder_ns', 'wall_ns'):
            rounds[name[:2]][field] += int(row[field])
    result = dict(version=VERSION, selected_policy='combined-comparison-rounded-v1',
                  adoption='retained baseline after non-adoption', operational_additions=0,
                  operational_losses=0, readiness=readiness, exclusions=len(exclusions),
                  exclusion_counts={'|'.join(k): v for k, v in sorted(counts.items())},
                  exclusion_reference_ns=time.perf_counter_ns()-reference_start,
                  round_totals_ns=dict(rounds), frozen=frozen,
                  evaluator_ns=time.perf_counter_ns()-start)
    if emit:
        for row in exclusions: print('EXCLUSION '+json.dumps(row, sort_keys=True))
        print('VERIFIED '+json.dumps(result, sort_keys=True))
    return result


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    path = pathlib.Path(sys.argv[1])
    opener = lzma.open if path.suffix == '.xz' else gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as source: lines = list(source)
    if '--inventory' in sys.argv[2:]:
        # Explicit offline publication, never part of evaluation/acceptance.
        MANIFEST.write_text(json.dumps(actual_inventory(audit(lines)), sort_keys=True, indent=2)+'\n')
    else:
        print('CHALLENGE_PROVENANCE '+json.dumps(dict(
            capture_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sorted((ROOT/'scripts').glob('*.py'))}), sort_keys=True))
        evaluate(lines, emit=True)
