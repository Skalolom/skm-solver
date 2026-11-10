"""Lifecycle API capture and exact independent audit regression boundary."""
import os
import unittest
from evaluate_revised_lifecycle import audit, evaluate


class InventoryTests(unittest.TestCase):
    def test_missing_capture_is_rejected(self):
        with self.assertRaises(AssertionError):audit([])


@unittest.skipUnless(os.environ.get('REVISED_EVIDENCE'),'provide REVISED_EVIDENCE capture')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.environ['REVISED_EVIDENCE']) as source:cls.lines=list(source)

    def test_complete_capture_is_verified(self):evaluate(self.lines)

    def test_missing_and_duplicate_lifecycle_evidence_is_rejected(self):
        for prefix in ['METADATA ','PROCESS_RESOURCE ','S_STUDY ','S_SUMMARY ','S_SESSION ','S_MATRIX ','S_EVENT ','S_REQUEST ','S_COLUMN ','S_STEP ','S_DETAIL ','S_END ','S_PAIR ','S_DIAG_CASE ','S_DIAGNOSTIC ']:
            with self.subTest(prefix=prefix):
                i=next(i for i,line in enumerate(self.lines) if line.startswith(prefix))
                with self.assertRaises(AssertionError):audit(self.lines[:i]+self.lines[i+1:])
                with self.assertRaises(AssertionError):audit(self.lines+[self.lines[i]])

    def test_excess_work_and_changed_state_are_rejected(self):
        i=next(i for i,line in enumerate(self.lines) if line.startswith('S_EVENT ') and '/Revised/chain ' in line and 'kind=solve ' in line and 'outcome=NumericalFailure ' in line)
        for change in ['raw=8','corrections=4','refactors=2','exhaustive=1','after=7','details=0','checks=133']:
            with self.subTest(change=change):
                key=change.split('=')[0];row=' '.join(change if word.startswith(key+'=') else word for word in self.lines[i].split())+'\n'
                with self.assertRaises(AssertionError):audit(self.lines[:i]+[row]+self.lines[i+1:])

    def test_corrupted_nominal_and_input_enclosures_are_rejected(self):
        for field in ['values','bounds','variation','combined','beta']:
            with self.subTest(field=field):
                changed=[]
                for line in self.lines:
                    if line.startswith('S_REQUEST ') and '/order-change/Revised/chain ' in line and 'model=SmallBox ' in line and 'direction=Transpose ' in line:
                        replacement=field+'='+('0' if field=='beta' else '0000000000000000,0000000000000000')
                        line=' '.join(replacement if word.startswith(field+'=') else word for word in line.split())+'\n'
                    changed.append(line)
                audit(changed)
                with self.assertRaises(AssertionError):evaluate(changed)

    def test_corrupted_valid_permutation_is_rejected(self):
        changed=[]
        for line in self.lines:
            if line.startswith('S_EVENT ') and '/order-change/Revised/chain ' in line:
                line=' '.join('order=0,1' if word.startswith('order=') else word for word in line.split())+'\n'
            changed.append(line)
        audit(changed)
        with self.assertRaises(AssertionError):evaluate(changed)


if __name__=='__main__':unittest.main()
