"""Agreed fresh-request and evidence replay seams for ticket 28."""
import gzip
import os
import unittest
from evaluate_wider_acceptance import audit, evaluate, validate_answer
from fractions import Fraction as F
from evaluate_online_accuracy import check_bound


class InventoryTests(unittest.TestCase):
    def test_missing_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])


class OriginalEquationTests(unittest.TestCase):
    def test_inaccurate_supported_answer_fails_the_gate(self):
        with self.assertRaises(AssertionError):
            validate_answer([[F(1)]], [F(1)], [F(2)], [F(1)], 'Supported')

    def test_false_certificate_for_wrong_answer_is_rejected_without_hashes(self):
        row = dict(weights='3ff0000000000000', absolute_bounds='0000000000000000',
                   contraction='0', relative_upper='0', backward_upper='0',
                   delta='none', variation='none', model='Unknown')
        with self.assertRaises(AssertionError):
            check_bound([[F(1)]], [F(1)], [F(2)], [F(0)], row)

    def test_accurate_declined_candidate_stays_distinct_from_inaccuracy(self):
        self.assertEqual(validate_answer([[F(1)]], [F(1)], [F(1)], [F(1)],
                                         'Unsupported')[0], 'Accurate')


@unittest.skipUnless(os.environ.get('WIDER_EVIDENCE'), 'provide WIDER_EVIDENCE capture')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['WIDER_EVIDENCE']
        with (gzip.open if path.endswith('.gz') else open)(path, 'rt') as source:
            cls.lines = list(source)

    def test_complete_capture_preserves_accuracy_and_availability_findings(self):
        counts = evaluate(self.lines)
        for outcome, accuracy in [('Supported', 'Accurate'), ('Unsupported', 'Accurate'),
                                  ('Unsupported', 'Inaccurate'), ('Unsupported', 'Indeterminate')]:
            self.assertGreater(sum(v for k, v in counts.items() if k[2:4] == (outcome, accuracy)), 0)
        for reference in ['Singular', 'OutsideF64', 'OriginalEquationBound']:
            self.assertGreater(sum(v for k, v in counts.items() if k[4] == reference), 0)
        # A benign signed system independently exposes conservative rejection.
        from evaluate_sparse_safeguards import fields
        rows = [fields(line) for line in self.lines if line.startswith('F_RESULT ')]
        self.assertTrue(any(r['case'] == 'new/hadamard-n8-gradedfalse' and
                            r['outcome'] == 'Unsupported' for r in rows))

    def test_missing_duplicate_and_truncated_records_are_rejected(self):
        for prefix in ['METADATA ', 'F_STUDY ', 'F_CASE ', 'F_SYSTEM ', 'F_RESULT ',
                       'F_STEP ', 'F_ATTEMPT ', 'F_INVALID ', 'F_SUMMARY ', 'PROCESS_RESOURCE ']:
            index = next(i for i, line in enumerate(self.lines) if line.startswith(prefix))
            for changed in [self.lines[:index]+self.lines[index+1:],
                            self.lines+[self.lines[index]], self.lines[:index]]:
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                    audit(changed)

    def test_altered_answers_certificates_and_work_are_rejected(self):
        index = next(i for i, line in enumerate(self.lines) if line.startswith('F_RESULT ')
                     and 'outcome=Supported ' in line)
        for change in ['candidate=0000000000000000', 'bounds=0000000000000000', 'order=0,0',
                       'raw=7', 'raw=-1', 'exhaustive=1', 'corrections=4', 'refactors=2',
                       'checks=133', 'passes=129', 'relative=NaN', 'checking_ns=-1']:
            field = change.split('=')[0]
            line = ' '.join(change if word.startswith(field+'=') else word
                            for word in self.lines[index].split())+'\n'
            with self.subTest(change=change), self.assertRaises(AssertionError):
                audit(self.lines[:index]+[line]+self.lines[index+1:])

    def test_altered_intermediate_values_and_failure_text_are_rejected(self):
        for prefix, field, value in [('F_STEP ', 'values', '0000000000000000'),
                                     ('F_ATTEMPT ', 'error', 'fabricated_ns=1')]:
            index = next(i for i, line in enumerate(self.lines) if line.startswith(prefix)
                         and ('stop=NumericalFailure ' in line if prefix == 'F_ATTEMPT ' else True))
            if field == 'error':
                line = self.lines[index].split(' error=')[0]+' error=Some("fabricated_ns=1 failure")\n'
            else:
                line = ' '.join(field+'='+value if word.startswith(field+'=') else word
                                for word in self.lines[index].split())+'\n'
            with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                audit(self.lines[:index]+[line]+self.lines[index+1:])


if __name__ == '__main__':
    unittest.main()
