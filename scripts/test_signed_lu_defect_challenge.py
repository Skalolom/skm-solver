"""Ticket-47 tests at the confirmed certificate and evidence boundaries."""
import copy
import unittest

from signed_lu_defect import certify
from challenge_signed_lu_defect import check_answer, complete_records, combined_work


class CertificateTests(unittest.TestCase):
    def test_tighter_limits_and_failed_work_are_preserved(self):
        a, b, x = [{1: 2.}, {0: 1., 1: -1.}], [6., -2.], [1.+2.**-40, 3.]
        for limits in ((1e-14, 1e-12), (1e-10, 0.)):
            result = certify(a, b, x, 'Normal', limits)
            self.assertEqual(result['status'], 'Rejected')
            self.assertEqual(check_answer(a, b, x, 'Normal', limits, result, {})['accuracy'], 'Inaccurate')
        self.assertEqual(certify(a, b, x, 'Normal', (0., 1e-12))['status'], 'Unsupported')
        for limit in (0, 20, 100):
            result = certify(a, b, x, 'Normal', term_limit=limit)
            self.assertEqual(result['status'], 'Unsupported')
            self.assertEqual(result['reason'], 'complete-operation term limit')
            self.assertLessEqual(result['work']['terms'], limit)

    def test_false_factors_mappings_and_work_caps_are_rejected(self):
        a, b, x = [{1: 2.}, {0: 1., 1: -1.}], [3., -1.], [1.+2.**-40, 3.]
        result = certify(a, b, x, 'Transpose')
        for field in ('order', 'factors', 'work', 'status', 'confidence'):
            changed = copy.deepcopy(result)
            if field == 'order':
                changed[field].reverse()
            elif field == 'factors':
                changed[field][0][0] *= 2
            elif field == 'work':
                changed[field]['slot_limit'] += 1
            elif field == 'status':
                changed[field] = 'Rejected'
            else:
                changed[field] = 'Fixed'
            with self.subTest(field=field), self.assertRaises(AssertionError):
                check_answer(a, b, x, 'Transpose', (1e-10, 1e-12), changed, {})

    def test_outside_domain_refusal_keeps_pre_scan_budget(self):
        a = [{i: 1.} for i in range(513)]
        result = certify(a, [1.]*513, [1.]*513, 'Normal')
        checked = check_answer(a, [1.]*513, [1.]*513, 'Normal', (1e-10, 1e-12), result, {})
        self.assertEqual(result['status'], 'Unsupported')
        self.assertEqual(checked['accuracy'], 'Indeterminate')
        self.assertEqual(checked['reference'], 'IndeterminateReference')

    def test_original_coordinate_bounds_both_directions(self):
        # Worked system: A*[1,3]=[6,-2], A^T*[1,3]=[3,-1].
        a = [{1: 2.}, {0: 1., 1: -1.}]
        x = [1.+2.**-40, 3.]
        for direction, b in [('Normal', [6., -2.]), ('Transpose', [3., -1.])]:
            result = certify(a, b, x, direction)
            with self.subTest(direction=direction):
                checked = check_answer(a, b, x, direction, (1e-10, 1e-12), result, {})
                self.assertEqual(checked['accuracy'], 'Accurate')
                self.assertEqual(checked['reference'], 'Point')
                changed = copy.deepcopy(result)
                changed['bounds'] = [0., 0.]
                with self.assertRaises(AssertionError):
                    check_answer(a, b, x, direction, (1e-10, 1e-12), changed, {})


class EvidenceTests(unittest.TestCase):
    def test_failed_predecessor_work_and_cumulative_ordering_are_counted(self):
        result = certify([{0: 1.}], [1.], [1.], 'Normal')
        ordering = [dict(terms='11', term_limit='40', heap_limit='50'),
                    dict(terms='22', term_limit='40', heap_limit='50')]
        work = combined_work(dict(terms='7', term_limit='10', heap_limit='20'), ordering, result)
        self.assertEqual(work['proof_terms'], 29+result['work']['terms'])
        self.assertEqual(work['proof_term_limit'], 50+result['work']['limit'])
        self.assertEqual(work['predecessor_proof_payload_bytes'], 70)
        self.assertEqual(work['combined_proof_8byte_payload_ceiling'], 70+8*result['work']['slot_limit'])

    def test_missing_duplicate_and_changed_input_are_rejected(self):
        expected = {('actual', 1): 'supplied-bits-hash'}
        row = dict(case='actual', op=1, input_sha256='supplied-bits-hash')
        self.assertEqual(complete_records([row], expected), {('actual', 1): row})
        for records in ([], [row, row], [dict(row, input_sha256='changed')]):
            with self.subTest(records=records), self.assertRaises(AssertionError):
                complete_records(records, expected)


if __name__ == '__main__':
    unittest.main()
