"""Ticket-38 regressions at the established emitted-evidence boundary."""
import gzip
import os
import unittest

from evaluate_connected_challenge import (audit_challenge, challenge_exclusions,
                                          check_coercive_request)
from evaluate_signed_challenge import audit_retained_operation


class InventoryTests(unittest.TestCase):
    def test_missing_challenge_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit_challenge([])


class ReferenceTests(unittest.TestCase):
    def check(self, direction, rhs, candidate):
        # A=[[1,1],[-1,1]]; the two RHSs below both give x=[1,2].
        matrix = dict(n='2', entries='0:0:3ff0000000000000,0:1:3ff0000000000000,'
                      '1:0:bff0000000000000,1:1:3ff0000000000000')
        return check_coercive_request(matrix, dict(direction=direction, rhs=rhs),
                                     dict(candidate=candidate, forward_limit='1e-10',
                                          backward_limit='1e-12'))

    def test_supplied_bit_coercivity_in_both_directions(self):
        for direction, rhs in [('Normal', '4008000000000000,3ff0000000000000'),
                               ('Transpose', 'bff0000000000000,4008000000000000')]:
            answer = self.check(direction, rhs, '3ff0000000000000,4000000000000000')
            self.assertEqual(answer['accuracy'], 'AccurateEnclosure')
            self.assertEqual(answer['relative_upper'], '0')
            self.assertEqual(answer['condition_inf_upper'], '4')

    def test_inaccurate_candidate_cannot_be_promoted_to_accuracy(self):
        answer = self.check('Normal', '4008000000000000,3ff0000000000000',
                            '0000000000000000,0000000000000000')
        self.assertEqual(answer['accuracy'], 'UnresolvedByCoercivity')


@unittest.skipUnless(os.environ.get('CONNECTED_CHALLENGE_EVIDENCE'),
                     'provide CONNECTED_CHALLENGE_EVIDENCE')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['CONNECTED_CHALLENGE_EVIDENCE']
        with (gzip.open if path.endswith('.gz') else open)(path, 'rt') as source:
            cls.lines = list(source)

    def test_decisive_exclusions_and_every_readiness_claim(self):
        data = audit_challenge(self.lines)
        answers = challenge_exclusions(data)
        self.assertEqual(len(answers), 192)
        self.assertEqual({r['accuracy'] for r in answers}, {'AccurateEnclosure'})
        counts = audit_retained_operation(data)['initializations']
        self.assertEqual(sum(v for k, v in counts.items() if k.endswith('|Accepted')), 549)

    def test_invalid_mathematics_fails_without_transcript_check(self):
        data = audit_challenge(self.lines)
        key = next(k for k in data['C_RESULT'] if 'connected-n128-w3-natural:' in k[0])
        data['C_RESULT'][key]['candidate'] = ','.join(['0000000000000000']*128)
        with self.assertRaises(AssertionError): challenge_exclusions(data)

    def test_invalid_initialization_fails_without_transcript_check(self):
        data = audit_challenge(self.lines)
        key = next(k for k, r in data['S_EVENT'].items()
                   if k[1] == 0 and r['outcome'] == 'Accepted' and r['order'] != 'none')
        data['S_EVENT'][key]['proof_columns'] = 'none'
        with self.assertRaises((AssertionError, ValueError)): audit_retained_operation(data)


if __name__ == '__main__':
    unittest.main()
