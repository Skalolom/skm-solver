"""Supplied-bit reference and complete-evidence seams for ticket 33."""
import gzip
import os
import unittest

from evaluate_signed_challenge import audit_retained_operation, challenge_blockers, check_skew_request
from evaluate_sparse_signed import inventory


class ReferenceTests(unittest.TestCase):
    def test_exact_signed_reference_in_both_directions(self):
        # A=[[1,1],[-1,1]]. These RHSs give x=[1,2], respectively.
        matrix = dict(n='2', entries='0:0:3ff0000000000000,0:1:3ff0000000000000,'
                      '1:0:bff0000000000000,1:1:3ff0000000000000')
        for direction, rhs in [('Normal', '4008000000000000,3ff0000000000000'),
                               ('Transpose', 'bff0000000000000,4008000000000000')]:
            result = check_skew_request(matrix, dict(direction=direction, rhs=rhs),
                                       dict(candidate='3ff0000000000000,4000000000000000',
                                            forward_limit='1e-10', backward_limit='1e-12'))
            self.assertEqual(result['accuracy'], 'Accurate')
            self.assertEqual(result['forward_error'], '0')
            self.assertEqual(result['condition_inf_upper'], '4')

    def test_inaccurate_candidate_is_not_recoverable_accuracy(self):
        result = check_skew_request(
            dict(n='2', entries='0:0:3ff0000000000000,0:1:3ff0000000000000,'
                 '1:0:bff0000000000000,1:1:3ff0000000000000'),
            dict(direction='Normal', rhs='4008000000000000,3ff0000000000000'),
            dict(candidate='0000000000000000,0000000000000000',
                 forward_limit='1e-10', backward_limit='1e-12'))
        self.assertEqual(result['accuracy'], 'Inaccurate')
        self.assertEqual(result['forward_error'], '1')

    def test_missing_blocker_evidence_fails(self):
        with self.assertRaises(AssertionError):
            challenge_blockers(inventory([]))


@unittest.skipUnless(os.environ.get('SIGNED_CHALLENGE_EVIDENCE'), 'provide SIGNED_CHALLENGE_EVIDENCE')
class BlockerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['SIGNED_CHALLENGE_EVIDENCE']
        with (gzip.open if path.endswith('.gz') else open)(path, 'rt') as source:
            cls.lines = list(source)

    def test_retained_blockers_have_independent_exact_references(self):
        result = challenge_blockers(inventory(self.lines))
        self.assertEqual(len(result), 96)
        self.assertEqual({r['condition_inf_upper'] for r in result}, {'1632', '2176'})
        self.assertEqual({r['accuracy'] for r in result}, {'Accurate'})

    def test_mathematical_corruption_fails_without_transcript_hash(self):
        # These checks bypass transcript matching to exercise the mathematics.
        data = inventory(self.lines)
        key = next(k for k in data['K_RESULT'] if 'extension:skew-path-n96' in k[0])
        data['K_RESULT'][key]['candidate'] = ','.join(['0000000000000000']*96)
        with self.assertRaises(AssertionError):
            challenge_blockers(data)
        data = inventory(self.lines)
        data['S_MATRIX'][key[0]]['entries'] = data['S_MATRIX'][key[0]]['entries'].replace(
            '0:0:3fc0000000000000', '0:0:0000000000000000')
        with self.assertRaises(AssertionError):
            challenge_blockers(data)

    def test_invalid_readiness_and_exceeded_initialization_work_fail(self):
        for field, value in [('proof_columns', 'none'), ('raw', '1')]:
            data = inventory(self.lines)
            key = next(k for k, r in data['S_EVENT'].items()
                       if r['kind'] == 'factor' and r['outcome'] == 'Accepted' and r['order'] != 'none')
            data['S_EVENT'][key][field] = value
            with self.subTest(field=field), self.assertRaises((AssertionError, ValueError)):
                audit_retained_operation(data)


if __name__ == '__main__':
    unittest.main()
