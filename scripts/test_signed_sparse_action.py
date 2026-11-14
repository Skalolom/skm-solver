"""Ticket-52 tests at the confirmed certification and evidence seams."""
import copy
import unittest

from signed_sparse_action import certify
from evaluate_signed_sparse_action import check_answer
from run_signed_sparse_action import supplied_inputs, index_records


class CertificateTests(unittest.TestCase):
    def test_original_coordinate_bounds_both_directions(self):
        # A*[1,3]=[6,-2], A^T*[1,3]=[3,-1], independent worked points.
        a = [{1: 2.}, {0: 1., 1: -1.}]
        x = [1.+2.**-40, 3.]
        for direction, b in [('Normal', [6., -2.]), ('Transpose', [3., -1.])]:
            result = certify(a, b, x, direction)
            with self.subTest(direction=direction):
                self.assertEqual(result['status'], 'Supported')
                self.assertGreaterEqual(result['bounds'][0], 2.**-40)
                self.assertLess(max(result['bounds']), 1e-10)
                self.assertEqual(result['confidence'], 'Unavailable')

    def test_independent_verifier_rejects_false_action_bound_and_acceptance(self):
        a, b, x = [{0: 1., 1: 2.}, {0: -2., 1: 1.}], [7., 1.], [1.+2.**-40, 3.]
        result = certify(a, b, x, 'Normal')
        checked = check_answer(a, b, x, 'Normal', (1e-10, 1e-12), result, {})
        self.assertEqual(checked['accuracy'], 'Accurate')
        for field, value in [('bounds', [0., 0.]), ('action', [0., 0.]),
                             ('status', 'Rejected'), ('confidence', 'Fixed')]:
            changed = copy.deepcopy(result)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                check_answer(a, b, x, 'Normal', (1e-10, 1e-12), changed, {})

    def test_limits_zero_rhs_tiny_arithmetic_and_partial_failures(self):
        a, b, x = [{0: 1.}], [1.], [1.+2.**-40]
        for limits in ((1e-14, 1e-12), (1e-10, 0.)):
            result = certify(a, b, x, 'Normal', limits)
            self.assertEqual(result['status'], 'Rejected')
            self.assertEqual(check_answer(a, b, x, 'Normal', limits, result, {})['accuracy'], 'Inaccurate')
        self.assertEqual(certify(a, b, x, 'Normal', (0., 1e-12))['status'], 'Unsupported')
        exact = certify(a, [0.], [0.], 'Normal', (1e-10, 0.))
        self.assertEqual(exact['status'], 'Supported')
        self.assertEqual(exact['bounds'], [0.])
        for ceiling in (0, 30, 200):
            result = certify(a, b, x, 'Normal', term_limit=ceiling)
            self.assertEqual(result['status'], 'Unsupported')
            self.assertEqual(result['reason'], 'complete-operation term limit')
            check_answer(a, b, x, 'Normal', (1e-10, 1e-12), result, {}, term_limit=ceiling)
        tiny = certify([{0: 2.**-1070}], [2.**-1070], [1.], 'Normal')
        self.assertEqual(tiny['status'], 'Unsupported')
        self.assertEqual(tiny['reason'], 'nonfinite proof arithmetic')
        self.assertGreater(tiny['work']['terms'], 0)

    def test_retained_n129_improves_while_grading_stays_declined(self):
        inputs, _ = supplied_inputs()
        keys = {'band-n129-natural', 'band-n129-independent', 'graded-path-n65'}
        selected = [s for s in inputs if s['cohort'] == 'independent' and s['case'] in keys
                    and s['limits'] == (1e-10, 1e-12)]
        self.assertEqual(len(selected), 6)
        for s in selected:
            result = certify(s['matrix'], s['rhs'], s['candidate'], s['direction'], s['limits'])
            checked = check_answer(s['matrix'], s['rhs'], s['candidate'], s['direction'], s['limits'], result, {})
            with self.subTest(case=s['case'], direction=s['direction']):
                self.assertEqual(checked['accuracy'], 'Accurate')
                self.assertEqual(result['status'], 'Unsupported' if s['case'] == 'graded-path-n65' else 'Supported')
                self.assertLessEqual(result['work']['peak_matrix_entries'], 32*len(s['matrix']))


class EvidenceTests(unittest.TestCase):
    def test_exact_retained_decline_identities_and_complete_index(self):
        inputs, previous_declines = supplied_inputs()
        self.assertEqual(len(inputs), 2998)
        self.assertEqual(len(previous_declines), 206)
        expected = {(r['cohort'], r['case'], r['op']): r['input_sha256'] for r in inputs}
        records = [dict(cohort=k[0], case=k[1], op=k[2], input_sha256=v) for k, v in expected.items()]
        self.assertEqual(len(index_records(records, expected)), 2998)
        for bad in (records[:-1], records+[records[0]], [dict(records[0], input_sha256='changed')]+records[1:]):
            with self.assertRaises(AssertionError):
                index_records(bad, expected)


if __name__ == '__main__':
    unittest.main()
