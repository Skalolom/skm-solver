"""Lifecycle replay and independent audit regression boundary."""
import os
import unittest
from evaluate_witness import audit, evaluate


class WitnessInventoryTests(unittest.TestCase):
    def test_missing_capture_is_rejected(self):
        with self.assertRaises(AssertionError): audit([])


@unittest.skipUnless(os.environ.get('WITNESS_EVIDENCE'), 'provide WITNESS_EVIDENCE capture')
class WitnessEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.environ['WITNESS_EVIDENCE']) as source: cls.lines = list(source)

    def test_capture_is_independently_verified(self):
        evaluate(self.lines)

    def test_missing_or_duplicate_evidence_is_rejected(self):
        for prefix in ['METADATA ', 'PROCESS_RESOURCE ', 'W_STUDY ', 'W_SUMMARY ', 'R_SESSION ', 'R_MATRIX ', 'R_COLUMN ', 'R_REQUEST ', 'R_EVENT ', 'R_DETAIL ', 'R_STEP ', 'R_SEARCH ', 'R_ROUNDING ', 'R_END ']:
            with self.subTest(prefix=prefix):
                i = next(i for i, line in enumerate(self.lines) if line.startswith(prefix))
                with self.assertRaises(AssertionError): audit(self.lines[:i] + self.lines[i+1:])
                with self.assertRaises(AssertionError): audit(self.lines + [self.lines[i]])

    def test_changed_work_and_state_are_rejected(self):
        i = next(i for i, line in enumerate(self.lines) if line.startswith('R_EVENT ') and 'kind=solve ' in line and 'outcome=NumericalFailure ' in line)
        for change in ['raw=8', 'corrections=4', 'refactors=2', 'exhaustive=1', 'after=7', 'details=0']:
            with self.subTest(change=change):
                field = change.split('=')[0]
                row = ' '.join(change if word.startswith(field+'=') else word for word in self.lines[i].split()) + '\n'
                with self.assertRaises(AssertionError): audit(self.lines[:i] + [row] + self.lines[i+1:])

    def test_corrupted_returned_enclosure_is_rejected(self):
        for name in ['values', 'absolute_bounds']:
            with self.subTest(field=name):
                change = name + '=' + ','.join(['0000000000000000']*1024)
                changed = []
                for line in self.lines:
                    if line.startswith('R_REQUEST ') and 'mode=WitnessFallback ' in line and '/fresh-cp2 ' in line and 'direction=Normal ' in line:
                        line = ' '.join(change if word.startswith(name+'=') else word for word in line.split()) + '\n'
                    changed.append(line)
                # Mutate every repeat so the exact answer audit, rather than
                # only the deterministic-repeat check, must reject this proof.
                audit(changed)
                with self.assertRaises(AssertionError): evaluate(changed)


if __name__ == '__main__': unittest.main()
