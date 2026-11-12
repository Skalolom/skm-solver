"""Agreed actual-bit evidence boundary for ticket 25."""
import gzip
import os
import unittest
from fractions import Fraction as Q
from evaluate_tiny_rhs import audit, evaluate, representability
from evaluate_readiness import Matrix


class TinyReferenceTests(unittest.TestCase):
    def test_missing_capture(self):
        with self.assertRaises(AssertionError): audit([])

    def test_out_of_range_reference_is_not_impossibility(self):
        m = Matrix(dict(case='near-range', n='1', entries='0:0:3fefffffffffffff'))
        r = representability(m, [Q.from_float(float.fromhex('0x1.fffffffffffffp1023'))], 'Normal', Q('1e-10'), Q('1e-12'))
        self.assertEqual(r, ('OutsideF64', 'FiniteCandidateMeetsLimits'))


@unittest.skipUnless(os.environ.get('TINY_RHS_EVIDENCE'), 'provide TINY_RHS_EVIDENCE')
class TinyEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['TINY_RHS_EVIDENCE']
        with (gzip.open if path.endswith('.gz') else open)(path, 'rt') as source: cls.lines = list(source)

    def test_complete_capture(self): evaluate(self.lines)

    def test_missing_duplicate_and_truncated_records(self):
        for prefix in ['METADATA ', 'PROCESS_RESOURCE ', 'T_STUDY ', 'T_SUMMARY ', 'S_SESSION ', 'S_MATRIX ', 'S_COLUMN ', 'S_REQUEST ', 'S_EVENT ', 'S_DETAIL ', 'S_STEP ', 'S_END ']:
            i = next(i for i, line in enumerate(self.lines) if line.startswith(prefix))
            for changed in [self.lines[:i]+self.lines[i+1:], self.lines+[self.lines[i]], self.lines[:i]]:
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError): audit(changed)

    def test_work_and_mapping_tampering(self):
        for field, value in [('raw', '8'), ('corrections', '4'), ('refactors', '2'), ('mapping_checks', '9'), ('details', '0'), ('exhaustive', '1')]:
            i = next(i for i, line in enumerate(self.lines) if line.startswith('S_EVENT ') and 'kind=solve' in line and 'outcome=NumericalFailure' in line)
            changed = self.lines.copy()
            changed[i] = ' '.join(f'{field}={value}' if w.startswith(field+'=') else w for w in changed[i].split())+'\n'
            with self.subTest(field=field), self.assertRaises(AssertionError): audit(changed)
        changed = [line.replace('mapped=0000000000000000', 'mapped=3ff0000000000000') if line.startswith('S_DETAIL ') and 'primary RHS rounded' in line else line for line in self.lines]
        with self.assertRaises(AssertionError): audit(changed)

    def test_false_answers_and_enclosures(self):
        for field, value in [('values', '3ff0000000000000,3ff0000000000000'), ('bounds', '0000000000000000,0000000000000000'), ('relative_upper', '0')]:
            changed = []
            for line in self.lines:
                if line.startswith('S_REQUEST ') and '/rows-b3/Rounded ' in line and 'rhs=0000000000000001,3ff0000000000000 ' in line:
                    line = ' '.join(f'{field}={value}' if w.startswith(field+'=') else w for w in line.split())+'\n'
                changed.append(line)
            with self.subTest(field=field), self.assertRaises(AssertionError): evaluate(changed)

    def test_missing_or_altered_witness_rhs_is_rejected(self):
        for replacement in [None, '0000000000000000,0000000000000000']:
            changed = []
            for line in self.lines:
                if line.startswith('S_DETAIL ') and '/rows-b3/Rounded ' in line and 'enclosure candidate ' in line:
                    # The final quote belongs to the JSON-encoded message.
                    head, tail = line.rsplit(' residual=', 1)
                    line = head + ('"\n' if replacement is None else ' residual='+replacement+'"\n')
                changed.append(line)
            with self.subTest(residual=replacement), self.assertRaises(AssertionError): evaluate(changed)


if __name__ == '__main__': unittest.main()
