#!/usr/bin/env python3
"""Ticket 57: complete retained-operation costs after successor non-adoption.

Consumes archived actual inputs; never runs a numerical benchmark or changes a
freeze. Full independent mathematics are mandatory before publishing/verifying.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import statistics

from challenge_selected_policy import ROOT, POLICY, read_lines, sha
from evaluate_adopted_lifecycle import FIXTURE, INPUT_KEYS, scan
from evaluate_sparse_safeguards import fields
from evaluate_readiness import decode
from evaluate_revised_lifecycle import entry_dict
from freeze_retained_readiness import FROZEN, DIFFERENCE_FIELDS, verify_frozen
from validate_retained_lifecycle import audit_transactions

VERSION = 'retained-complete-operation-costs-v1'
BASE = '53969f943a756cd103cedccf4816fc95261fa3ec'
LIFECYCLE = ROOT/'docs/benchmarks/retained-changing-basis-replay-v1.json'
CHALLENGE = ROOT/'docs/benchmarks/retained-policy-challenge-inventory-v1.json'
OUTPUT = ROOT/'docs/benchmarks/retained-complete-operation-costs-v1.json'
TIMES = ('wall_ns', 'total_ns', 'proof_ns', 'check_ns', 'lu_ns', 'solve_ns',
         'eta_ns', 'scaling_ns', 'recovery_ns', 'mapping_ns', 'factor_wall_ns',
         'raw_wall_ns', 'import_ns', 'refinement_ns', 'unscaling_ns')
WORK = ('raw', 'corrections', 'refactors', 'lu', 'checks', 'passes', 'orderings',
        'mapping_checks', 'rounded', 'rounded_zeros')


def stats(values):
    assert values and min(values) >= 0
    return dict(count=len(values), total=sum(values), minimum=min(values),
                median=statistics.median(values), maximum=max(values))


def costs(lines):
    """Keep every operation, including failed transformations and fallback.

    Numerical correctness uses separate original-system auditors. Here the
    immutable non-timing fixture, transaction audit and complete operation keys
    prevent success-only subsets and misassociated confidence/storage records.
    """
    assert scan(lines)[0] == json.loads((ROOT/FIXTURE).read_text()), 'changed complete lifecycle fixture'
    transactions = audit_transactions(lines)
    records = collections.defaultdict(dict)
    session_order, event_order = [], []
    input_rows = collections.defaultdict(list)
    diagnostics = []
    matrices, columns = {}, {}
    for line in lines:
        prefix = line.split(' ', 1)[0]
        if prefix not in ('S_SESSION', 'S_EVENT', 'S_REQUEST', 'P_STORAGE',
                          'S_DIAGNOSTIC', *INPUT_KEYS):
            continue
        row = fields(line)
        if prefix == 'S_DIAGNOSTIC':
            row['error'] = line.rstrip().split(' error=', 1)[1]
            diagnostics.append(row)
            continue
        name = row['case']
        if prefix == 'S_DIAG_CASE':
            continue
        if prefix in ('S_MATRIX', 'S_COLUMN'):
            target, index = (matrices, 'revision') if prefix == 'S_MATRIX' else (columns, 'op')
            key = name, int(row[index])
            assert key not in target
            target[key] = row
        if prefix == 'S_SESSION':
            session_order.append(name)
        if prefix in ('S_SESSION', 'S_EVENT', 'S_REQUEST', 'P_STORAGE'):
            key = name if prefix == 'S_SESSION' else (name, int(row['op']))
            assert key not in records[prefix], ('duplicate cost record', prefix, key)
            records[prefix][key] = row
            if prefix == 'S_EVENT':
                event_order.append(key)
        if prefix in INPUT_KEYS:
            # Actual supplied bits, configuration and declarations, with only
            # the repetition label removed. Mode/policy remains in identity.
            normalized = name.split('/', 1)[1]
            payload = [prefix, normalized, {f: row[f] for f in INPUT_KEYS[prefix]}]
            if prefix == 'S_SESSION':
                payload.append({f: row[f] for f in ('cap', 'rounded_rhs')})
            input_rows[name.split('/')[0], name.split('/')[3]].append(payload)
    sessions, events, requests, storage = (records[p] for p in
        ('S_SESSION', 'S_EVENT', 'S_REQUEST', 'P_STORAGE'))
    assert len(events) == transactions['events']
    assert events.keys() == storage.keys()
    assert requests.keys() == {k for k, e in events.items() if e['kind'] == 'solve'}
    cohorts = {}
    for (round_, mode), rows in sorted(input_rows.items()):
        digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
        cohorts[round_+'|'+mode] = dict(records=len(rows), actual_input_sha256=digest)
    for mode in ('Combined', 'Selected'):
        assert cohorts['r0|'+mode] == cohorts['r1|'+mode] == cohorts['r2|'+mode]
    samples = collections.defaultdict(lambda: collections.defaultdict(list))
    work, counts, confidence = (collections.defaultdict(collections.Counter) for _ in range(3))
    totals = collections.defaultdict(lambda: collections.defaultdict(list))
    payload_maxima = collections.Counter()
    proposal_nonzeros = []
    for key, e in events.items():
        name, op = key
        s, stored = sessions[name], storage[key]
        round_, _, _, mode, *_ = name.split('/')
        cohort = '|'.join((round_, mode, 'cap'+s['cap']))
        group = '|'.join((cohort, e['kind'], e['outcome']))
        counts[cohort][e['kind']+'|'+e['outcome']] += 1
        if e['kind'] == 'replace':
            actual = entry_dict(matrices[name, int(e['previous'])])
            column = columns[key]
            position = int(column['position'])
            proposal = sum(j != position for i, j in actual)
            proposal += sum(v != 0 for v in decode(column['values']))
            assert 0 <= proposal <= int(s['n'])**2
            proposal_nonzeros.append(proposal)
        for f in TIMES:
            value = int(e[f])
            assert value >= 0, ('negative time', key, f)
            samples[group][f].append(value)
            totals[round_+'|'+mode][f].append(value)
        for f in WORK:
            value = int(e[f])
            assert value >= 0
            work[group][f] += value
        # This is a subphase of solve wall time; it is never added to wall.
        if key in requests:
            r = requests[key]
            confidence[cohort][r['confidence']] += 1
            value = int(r['input_ns'])
            assert 0 <= value <= int(e['wall_ns']), 'confidence timer outside complete request'
            samples[group]['input_ns'].append(value)
            totals[round_+'|'+mode]['input_ns'].append(value)
        for f in ('original_bytes', 'scaled_bytes', 'eta_payload_bytes', 'eta_entries', 'nnz'):
            value = int(stored[f])
            assert value >= 0
            payload_maxima[f] = max(payload_maxima[f], value)
        payload_maxima['n'] = max(payload_maxima['n'], int(s['n']))
        payload_maxima['simultaneous_recorded_bytes'] = max(
            payload_maxima['simultaneous_recorded_bytes'],
            sum(int(stored[f]) for f in ('original_bytes', 'scaled_bytes', 'eta_payload_bytes')))
    metadata = [json.loads(line.split(' ', 1)[1]) for line in lines if line.startswith('METADATA ')]
    resources = [json.loads(line.split(' ', 1)[1]) for line in lines if line.startswith('PROCESS_RESOURCE ')]
    assert len(metadata) == len(resources) == 1
    resource = resources[0]
    assert resource['exit_code'] == 0 and resource['ru_maxrss_unit'] == 'bytes'
    assert resource['peak_rss_bytes'] == resource['ru_maxrss'] > 0
    assert resource['process_wall_ns'] >= 0
    recorded_wall = sum(int(e['wall_ns']) for e in events.values())
    assert resource['process_wall_ns'] >= recorded_wall
    round_totals = {k: {f: sum(v) for f, v in values.items()} for k, values in sorted(totals.items())}
    for counter in counts.values():
        for kind in ('factor', 'replace', 'solve'):
            for outcome in ('Accepted', 'NumericalFailure', 'Unavailable'):
                counter.setdefault(kind+'|'+outcome, 0)
    measured_variation = {mode: {f: stats([round_totals[r+'|'+mode][f] for r in ('r1', 'r2')])
                                 for f in (*TIMES, 'input_ns')} for mode in ('Combined', 'Selected')}
    diagnostic_costs = dict(count=len(diagnostics),
        counts=dict(collections.Counter(r['error'] for r in diagnostics)),
        wall_ns=stats([int(r['wall_ns']) for r in diagnostics]),
        work={f: sum(int(r[f]) for r in diagnostics) for f in ('raw', 'corrections', 'refactors', 'exhaustive')})
    assert all(r['operational'] == 'false' for r in diagnostics)
    return dict(transactions=transactions, actual_input_cohorts=cohorts,
        session_order=session_order, event_order_sha256=hashlib.sha256(json.dumps(event_order).encode()).hexdigest(),
        counts={k: dict(sorted(v.items())) for k, v in sorted(counts.items())},
        confidence={k: dict(sorted(v.items())) for k, v in sorted(confidence.items())},
        timing_ns={k: {f: stats(v) for f, v in values.items()} for k, values in sorted(samples.items())},
        work_totals={k: dict(v) for k, v in sorted(work.items())},
        round_totals_ns=round_totals, measured_round_total_variation_ns=measured_variation,
        observed_storage_maxima=dict(payload_maxima), diagnostic_costs=diagnostic_costs,
        supplied_proposal_nonzeros=stats(proposal_nonzeros),
        capture_metadata=metadata[0], process_resource=resource,
        recorded_operation_wall_ns=recorded_wall,
        unassigned_process_wall_ns=resource['process_wall_ns']-recorded_wall)


def assess():
    from challenge_retained_policy import run as challenge, verify_lifecycle_handoff
    from validate_retained_lifecycle import replay
    frozen = json.loads(FROZEN.read_text())
    verify_frozen(frozen)
    lifecycle = replay()
    assert lifecycle == json.loads(LIFECYCLE.read_text())
    verify_lifecycle_handoff(lifecycle, frozen)
    challenged = challenge(CHALLENGE, verify=True)
    assert challenged['verdict'] == 'PassConditionalAccuracyRejectGeneralReadiness'
    assert challenged['lifecycle_handoff_sha256'] == sha(LIFECYCLE)
    assert challenged['source_sha256'] == lifecycle['source_sha256'] == frozen['source_sha256']
    assert challenged['binary_sha256'] == lifecycle['binary_sha256'] == frozen['binary_sha256']
    assert challenged['operational_contract'] == lifecycle['operational_contract'] == frozen['operational_contract']
    assert challenged['numerical_corrections'] == challenged['affected_original_cases'] == []
    research = challenged['retained']['independently_replayed_research']
    assert len(research['original_206_declines_remaining']) == 206
    assert research['original_206_declines_resolved'] == []
    assert research['inaccurate_support'] == research['invalid_bounds'] == 0
    capture = lifecycle['capture']
    retained = costs(read_lines(ROOT/capture['path']))
    assert retained['transactions'] == lifecycle['transactions']
    assert retained['capture_metadata']['binary_sha256'] == frozen['binary_sha256']
    total_work = {f: sum(g[f] for g in retained['work_totals'].values()) for f in WORK}
    assert total_work == lifecycle['audit']['work_totals']
    return dict(version=VERSION, review_base=BASE, selected_policy=POLICY,
        verdict='NoSuccessorRetainConditionalBaseline', successor_measurements='Inapplicable',
        successor_full_eta_caps={str(cap): 'InapplicableNonAdoption' for cap in (1, 4, 8, 16)},
        full_refactorization_successor='InapplicableNonAdoption',
        equivalent_complete_performance_cohorts=[],
        differences_from_frozen={f: [] for f in DIFFERENCE_FIELDS},
        numerical_corrections=[], affected_original_cases=[],
        operational_additions=0, operational_losses=0, lp_engine_planning=False,
        faer='0.24.4 provisional', eta_cap='8 experimental',
        authority_sha256={str(p.relative_to(ROOT)): sha(p) for p in (FROZEN, LIFECYCLE, CHALLENGE)},
        assessor_sha256={str(p.relative_to(ROOT)): sha(p) for p in (
            pathlib.Path(__file__), ROOT/'scripts/test_retained_costs.py')}, capture=capture,
        source_sha256=frozen['source_sha256'], binary_sha256=frozen['binary_sha256'],
        operational_contract=frozen['operational_contract'],
        negative_findings=research, independent_extra=challenged['extra'],
        retained_exclusions=lifecycle['retained_exclusions'], total_work=total_work,
        retained_costs=retained,
        measurement_boundary='Archived sequential locked-release validation; r0 warmup, r1/r2 observations. Phase timers overlap. No new timing run or equivalent full/eta study. Exact references are offline.',
        unavailable=['backend-only LU fill and bytes', 'allocator overhead', 'isolated proof capacity bytes',
                     'isolated recorder/serialization time', 'isolated transform failure timing',
                     'isolated discarded-eta timing', 'isolated proof-reuse bookkeeping timing'],
        limits=dict(proof_orderings=2, proof_checks=132, proof_passes=128,
                    replacement_raw=1, fresh_attempts=1, request_raw=7, shared_corrections=3,
                    guarded_mappings=7, residual_defect_passes=22, coefficient_sweeps_with_confidence=40,
                    confidence_inverse_applications=2, visits_per_radius_entry=2,
                    sparse_proof_transformation_storage='O(n+nnz) logical; no allocator byte cap',
                    eta_payload='8*n*(cap-1) bytes maximum',
                    backend='LU fill may be O(n^2), factorization O(n^3); bounded calls do not bound internals'),
        handoff='Ticket 58: non-adoption verified; conditional retained evidence only. No whole-solver competitiveness claim or planning permission. Original ticket-56 challenge preserved; any correction needs a distinct identity and all affected independent actual-case replays in both directions.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=pathlib.Path, nargs='?', default=OUTPUT)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    assert __debug__, 'run without -O; evidence checks require assertions'
    result = assess()
    if args.verify:
        assert json.loads(args.output.read_text()) == result, 'changed complete cost assessment'
    else:
        args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print('RETAINED_COSTS_PASS', result['verdict'], result['total_work'])


if __name__ == '__main__':
    main()
