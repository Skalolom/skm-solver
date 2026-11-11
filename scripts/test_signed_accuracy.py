"""Agreed evidence boundary: fail closed on incomplete or invalid captures."""
import gzip
import os
import unittest
from evaluate_signed_accuracy import audit, evaluate, signed_bound
from fractions import Fraction as F


class SignedCertificateTests(unittest.TestCase):
    def test_missing_evidence(self):
        with self.assertRaises(AssertionError): audit([])

    def test_mathematically_invalid_certificate(self):
        # Identity inverse, but a false zero error bound for a wrong answer.
        row = dict(case='control', direction='Normal', inverse='3ff0000000000000',
                   q='0', absolute='0', relative='0', backward='0', outcome='Supported',
                   forward_limit='1e-10', backward_limit='1e-12')
        with self.assertRaises(AssertionError):
            signed_bound([[F(1)]], [F(1)], [F(2)], row, {})


@unittest.skipUnless(os.environ.get('SIGNED_EVIDENCE'), 'provide SIGNED_EVIDENCE')
class SignedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['SIGNED_EVIDENCE']
        with (gzip.open if path.endswith('.gz') else open)(path, 'rt') as source: cls.lines = list(source)

    def test_complete_capture(self): evaluate(self.lines)

    def test_missing_duplicate_and_truncated_evidence(self):
        for prefix in ['METADATA ', 'F_CASE ', 'F_SYSTEM ', 'F_RESULT ', 'F_STEP ', 'F_ATTEMPT ', 'S_RESULT ', 'S_INVALID ', 'S_CONTROL ', 'S_POLICY ', 'F_SUMMARY ', 'PROCESS_RESOURCE ']:
            index = next(i for i,line in enumerate(self.lines) if line.startswith(prefix))
            for changed in [self.lines[:index]+self.lines[index+1:], self.lines+[self.lines[index]], self.lines[:index]]:
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError): audit(changed)

    def test_altered_certificate_answer_and_failed_work(self):
        for prefix, field, value in [('S_RESULT ', 'q', '0'), ('S_RESULT ', 'inverse', '0000000000000000'), ('S_RESULT ', 'terms', '999999999'), ('F_RESULT ', 'candidate', '0000000000000000'), ('F_STEP ', 'values', '0000000000000000')]:
            index = next(i for i,line in enumerate(self.lines) if line.startswith(prefix) and ('outcome=Supported' in line if prefix != 'F_STEP ' else True))
            line = ' '.join(f'{field}={value}' if word.startswith(field+'=') else word for word in self.lines[index].split())+'\n'
            with self.subTest(field=field), self.assertRaises(AssertionError): audit(self.lines[:index]+[line]+self.lines[index+1:])


if __name__ == '__main__': unittest.main()
