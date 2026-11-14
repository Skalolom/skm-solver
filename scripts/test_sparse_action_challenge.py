"""Ticket-53 regressions at the confirmed certification/evidence seams."""
import copy
import unittest

from signed_sparse_action import certify
from challenge_sparse_action import verify_result, complete_index, verify_ledger


class MathematicalTests(unittest.TestCase):
    def test_original_system_points_and_corrupt_certificates(self):
        # Independent worked solutions: [1,3] in both directed systems.
        a, x = [{1: 2.}, {0: 1., 1: -1.}], [1.+2.**-40, 3.]
        for direction, b in [('Normal', [6., -2.]), ('Transpose', [3., -1.])]:
            result = certify(a, b, x, direction)
            checked = verify_result(a, b, x, direction, (1e-10, 1e-12), result, {})
            self.assertEqual(checked['accuracy'], 'Accurate')
            self.assertTrue(checked['bound_checked'])
            for field, value in [('bounds', [0., 0.]), ('action', [0., 0.]),
                                 ('defect_rows', [0., 0.]), ('relative', 0.),
                                 ('backward', 0.), ('confidence', 'Fixed'),
                                 ('status', 'Rejected')]:
                changed = copy.deepcopy(result)
                changed[field] = value
                with self.subTest(direction=direction, field=field), self.assertRaises(AssertionError):
                    verify_result(a, b, x, direction, (1e-10, 1e-12), changed, {})

    def test_partial_proposals_tighter_limits_and_false_resource_claims(self):
        a, b, x = [{0: 1.}], [1.], [1.+2.**-40]
        for limits in ((1e-14, 1e-12), (1e-10, 0.)):
            result = certify(a, b, x, 'Normal', limits)
            self.assertEqual(result['status'], 'Rejected')
            checked = verify_result(a, b, x, 'Normal', limits, result, {})
            self.assertTrue(checked['bound_checked'])
            self.assertEqual(checked['accuracy'], 'Inaccurate')
        for cap in (0, 30, 200):
            result = certify(a, b, x, 'Normal', term_limit=cap)
            self.assertEqual(result['reason'], 'complete-operation term limit')
            verify_result(a, b, x, 'Normal', (1e-10, 1e-12), result, {}, term_limit=cap)
            for field, value in [('terms', cap+1), ('slot_limit', 0), ('products', 17),
                                 ('peak_row_entries', 2), ('peak_matrix_entries', 2)]:
                changed = copy.deepcopy(result)
                changed['work'][field] = value
                with self.subTest(cap=cap, field=field), self.assertRaises(AssertionError):
                    verify_result(a, b, x, 'Normal', (1e-10, 1e-12), changed, {}, term_limit=cap)


class EvidenceTests(unittest.TestCase):
    def test_index_rejects_missing_duplicate_changed_and_unexpected_inputs(self):
        row = dict(cohort='retained', case='example', op=1, input_sha256='supplied')
        expected = {('retained', 'example', 1): 'supplied'}
        self.assertEqual(len(complete_index([row], expected)), 1)
        for bad in ([], [row, row], [dict(row, input_sha256='changed')], [dict(row, op=2)]):
            with self.assertRaises(AssertionError):
                complete_index(bad, expected)

    def test_combined_ledger_charges_partial_failure_and_no_retry_reset(self):
        old = dict(proof_terms=100, proof_term_limit=200, combined_proof_8byte_payload_ceiling=800,
                   numerical_raw_solves=5, numerical_corrections=3, numerical_fresh_attempts=1)
        s = dict(cohort='retained', prior=dict(work=old), raw_limit=7, correction_limit=3)
        result = certify([{0: 1.}], [1.], [1.], 'Normal', term_limit=200)
        work = dict(proof_terms_or_prior_reserved=100+result['work']['terms'],
                    proof_plus_driver_term_limit=400, complete_payload_ceiling_bytes=800+8*result['work']['slot_limit'],
                    new_terms=result['work']['terms'], new_term_limit=200, new_slot_limit=result['work']['slot_limit'],
                    numerical_raw_solves=5, numerical_corrections=3, numerical_fresh_attempts=1,
                    numerical_solves_added=0, proof_proposals_added=1, applicable_raw_limit=7, prior_complete_work=old)
        verify_ledger(s, result, work)
        for field, value in [('proof_terms_or_prior_reserved', 0), ('proof_plus_driver_term_limit', 200),
                             ('complete_payload_ceiling_bytes', 800), ('numerical_solves_added', 1),
                             ('numerical_raw_solves', 8), ('numerical_corrections', 4),
                             ('numerical_fresh_attempts', 2), ('prior_complete_work', {})]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                verify_ledger(s, result, dict(work, **{field: value}))


if __name__ == '__main__':
    unittest.main()
