#!/usr/bin/env python3
"""Ticket 58: reassess planning after verified successor non-adoption.

Offline original-system audits are mandatory; this never freezes a new target,
runs a performance study or grants permission to a changed numerical policy.
"""
import argparse
import collections
import json
import pathlib

from challenge_selected_policy import ROOT, POLICY, sha
from freeze_retained_readiness import DIFFERENCE_FIELDS

VERSION = 'planning-permission-retained-non-adoption-v1'
BASE = '90f721177133618acd0aa0c92c7a3424a826a8fc'
AUTHORITIES = {key: 'docs/benchmarks/'+name for key, name in (
    ('baseline', 'planning-reassessment-inventory-v1.json'),
    ('frozen', 'retained-readiness-frozen-v1.json'),
    ('lifecycle', 'retained-changing-basis-replay-v1.json'),
    ('challenge', 'retained-policy-challenge-inventory-v1.json'),
    ('cost', 'retained-complete-operation-costs-v1.json'))}
OUTPUT = ROOT/'docs/benchmarks/planning-permission-retained-inventory-v1.json'


def integrate(evidence):
    """Reconcile already mathematically validated inventories, never just names."""
    baseline, frozen, lifecycle, challenge, cost = (
        evidence[k] for k in AUTHORITIES)
    for record in evidence.values():
        assert record['selected_policy'] == POLICY
        for field in ('source_sha256', 'binary_sha256', 'operational_contract'):
            assert record[field] == baseline[field], ('changed target', field)
        assert record['operational_additions'] == record['operational_losses'] == 0
        assert record['lp_engine_planning'] is False
    differences = {field: [] for field in DIFFERENCE_FIELDS}
    assert frozen['differences_from_ticket53'] == differences
    assert lifecycle['differences_from_ticket54'] == cost['differences_from_frozen'] == differences
    for record in (frozen, lifecycle, challenge, cost):
        assert record['affected_original_cases'] == [], 'unreplayed affected originals'
    for record in (baseline, lifecycle, challenge, cost):
        assert record['numerical_corrections'] == [], 'changed numerical target'
    assert baseline['verdict'] == 'RetainBlockedPlanningGate'
    assert challenge['verdict'] == 'PassConditionalAccuracyRejectGeneralReadiness'
    assert cost['verdict'] == 'NoSuccessorRetainConditionalBaseline'
    assert cost['equivalent_complete_performance_cohorts'] == []
    assert cost['full_refactorization_successor'] == 'InapplicableNonAdoption'
    assert cost['successor_full_eta_caps'] == {
        str(cap): 'InapplicableNonAdoption' for cap in (1, 4, 8, 16)}
    research = cost['negative_findings']
    assert research == challenge['retained']['independently_replayed_research']
    assert research['inaccurate_support'] == research['invalid_bounds'] == 0, 'failed accuracy gate'
    declines = baseline['research_summary']['accurate_retained_union_declines']
    assert len(declines) == 206 and research['original_206_declines_remaining'] == declines
    assert research['original_206_declines_resolved'] == []
    counts = collections.Counter()
    for cohort in cost['retained_costs']['counts'].values():
        counts.update(cohort)
    # Counter equality includes explicit published zero statuses without
    # dropping failed or unavailable operations from the transaction cohort.
    assert counts == collections.Counter(lifecycle['transactions']['counts']), 'incomplete cost cohort'
    assert sum(counts.values()) == lifecycle['transactions']['events']
    return dict(version=VERSION, review_base=BASE, ticket=58,
        selected_policy=POLICY, verdict='RetainBlockedPlanningGate',
        accuracy='PassConditionalAccuracy', breadth='FailGeneralSparseBreadth',
        lp_engine_planning=False, operational_additions=0, operational_losses=0,
        numerical_corrections=[], affected_original_cases=[],
        differences_from_ticket56=differences, architectural_revision_adopted=False,
        source_sha256=baseline['source_sha256'], binary_sha256=baseline['binary_sha256'],
        operational_contract=baseline['operational_contract'],
        research=research, readiness=challenge['retained']['baseline']['readiness'],
        independent_extra=challenge['extra'], lifecycle_audit=lifecycle['audit'],
        transactions=lifecycle['transactions'], complete_operation_counts=dict(sorted(counts.items())),
        retained_exclusions=cost['retained_exclusions'], complete_limits=cost['limits'],
        total_work=cost['total_work'],
        costs_authority=AUTHORITIES['cost'],
        equivalent_complete_performance_cohorts=cost['equivalent_complete_performance_cohorts'],
        successor_full_eta_caps=cost['successor_full_eta_caps'],
        full_refactorization_successor=cost['full_refactorization_successor'],
        measurement_boundary=cost['measurement_boundary'], unavailable=cost['unavailable'],
        faer=cost['faer'], eta_cap=cost['eta_cap'],
        next_actions=[
            'Separate architectural review of the certification interface with an explicit replacement correctness contract; no revision adopted here.',
            'Alternatively demonstrate bounded signed inverse action and useful original-coordinate bounds on the retained actual exclusions, without relaxing accuracy or confidence.',
            'Only after justified independent selection, establish readiness and transactional lifecycle, replay every affected original case, measure equivalent full/eta caps 1/4/8/16, then reassess permission.'])


def assess():
    from assess_retained_costs import assess as assess_costs
    # Repeats ticket 56's exact supplied-system challenge and every retained
    # readiness/lifecycle/proof/confidence/budget audit before aggregation.
    verified = assess_costs()
    evidence = {key: json.loads((ROOT/path).read_text()) for key, path in AUTHORITIES.items()}
    assert evidence['cost'] == verified, 'changed complete cost publication'
    result = integrate(evidence)
    result['authority_sha256'] = {path: sha(ROOT/path) for path in AUTHORITIES.values()}
    result['assessor_sha256'] = {str(path.relative_to(ROOT)): sha(path) for path in (
        pathlib.Path(__file__), ROOT/'scripts/test_planning_permission.py')}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=pathlib.Path, nargs='?', default=OUTPUT)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    assert __debug__, 'run without -O; evidence checks require assertions'
    result = assess()
    if args.verify:
        assert json.loads(args.output.read_text()) == result, 'changed integrated verdict'
    else:
        args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print('PLANNING_PERMISSION_PASS', result['verdict'], result['complete_operation_counts'])


if __name__ == '__main__':
    main()
