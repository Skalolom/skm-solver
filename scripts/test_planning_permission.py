"""Ticket 58: regressions at the user-confirmed published evidence boundary."""
import copy
import json
import unittest

from reassess_planning_permission import integrate, AUTHORITIES
from challenge_selected_policy import ROOT


class PlanningPermissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = {key: json.loads((ROOT/path).read_text())
                        for key, path in AUTHORITIES.items()}

    def test_changed_target_cannot_claim_empty_replay(self):
        for key, field, value in (
                ('cost', 'affected_original_cases', ['original-normal-request']),
                ('challenge', 'numerical_corrections', ['changed mapping']),
                ('lifecycle', 'differences_from_ticket54', {'mappings': ['changed']})):
            changed = copy.deepcopy(self.evidence)
            changed[key][field] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                integrate(changed)

    def test_accuracy_failure_cannot_receive_conditional_pass(self):
        changed = copy.deepcopy(self.evidence)
        # Keep matching summaries: an accuracy defect is decisive even when
        # every publisher agrees and availability is otherwise unchanged.
        for record in (changed['cost']['negative_findings'],
                       changed['challenge']['retained']['independently_replayed_research']):
            record['invalid_bounds'] = 1
        with self.assertRaises(AssertionError):
            integrate(changed)

    def test_nonadoption_requires_complete_failed_costs(self):
        changed = copy.deepcopy(self.evidence)
        changed['cost']['retained_costs']['counts']['r1|Combined|cap8']['solve|NumericalFailure'] -= 1
        with self.assertRaises(AssertionError):
            integrate(changed)

    def test_no_adoption_cannot_introduce_performance_cohorts(self):
        for field, value in (
                ('equivalent_complete_performance_cohorts', ['invented full/eta cohort']),
                ('successor_full_eta_caps', {'8': 'Measured'}),
                ('full_refactorization_successor', 'Measured')):
            changed = copy.deepcopy(self.evidence)
            changed['cost'][field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                integrate(changed)

    def test_retained_verdict_keeps_original_declines_and_failure_counts(self):
        result = integrate(self.evidence)
        self.assertFalse(result['lp_engine_planning'])
        self.assertEqual(result['verdict'], 'RetainBlockedPlanningGate')
        self.assertEqual(result['complete_operation_counts']['solve|Accepted'], 19353)
        self.assertEqual(result['complete_operation_counts']['solve|NumericalFailure'], 8391)
        self.assertEqual(result['complete_operation_counts']['solve|Unavailable'], 432)
        self.assertEqual(result['research']['original_206_declines_remaining'],
                         self.evidence['baseline']['research_summary']['accurate_retained_union_declines'])
        for key, field, value in (
                ('challenge', 'binary_sha256', 'different executable'),
                ('cost', 'operational_contract', {}),
                ('baseline', 'lp_engine_planning', True)):
            changed = copy.deepcopy(self.evidence)
            changed[key][field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                integrate(changed)
        changed = copy.deepcopy(self.evidence)
        for record in (changed['cost']['negative_findings'],
                       changed['challenge']['retained']['independently_replayed_research']):
            record['original_206_declines_remaining'][0]['op'] = -1
        with self.assertRaises(AssertionError):
            integrate(changed)


if __name__ == '__main__':
    unittest.main()
