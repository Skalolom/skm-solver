"""Behavior at the agreed offline evidence-verifier seam."""
import unittest
from evaluate_acceptance_challenge import audit


class InventoryTests(unittest.TestCase):
    def test_missing_challenge_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])


import os
from evaluate_acceptance_challenge import evaluate


@unittest.skipUnless(os.environ.get('ACCEPTANCE_EVIDENCE'), 'provide ACCEPTANCE_EVIDENCE capture')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.environ['ACCEPTANCE_EVIDENCE']) as source:
            cls.lines = list(source)

    def test_complete_capture_is_verified(self):
        counts = evaluate(self.lines)
        self.assertGreater(sum(v for k,v in counts.items() if k[1:3]==('Unsupported','Accurate')), 0)
        self.assertGreater(sum(v for k,v in counts.items() if k[1:3]==('Unsupported','Inaccurate')), 0)
        self.assertGreater(sum(v for k,v in counts.items() if k[3]=='OutsideF64'), 0)
        self.assertGreater(sum(v for k,v in counts.items() if k[3]=='Singular'), 0)

    def test_missing_and_duplicate_evidence_is_rejected(self):
        for prefix in ['METADATA ', 'F_STUDY ', 'F_CASE ', 'F_SYSTEM ', 'F_RESULT ', 'F_STEP ', 'F_ATTEMPT ', 'F_INVALID ', 'F_SUMMARY ', 'PROCESS_RESOURCE ']:
            with self.subTest(prefix=prefix):
                index = next(i for i,line in enumerate(self.lines) if line.startswith(prefix))
                with self.assertRaises(AssertionError):
                    audit(self.lines[:index]+self.lines[index+1:])
                with self.assertRaises(AssertionError):
                    audit(self.lines+[self.lines[index]])

    def test_changed_nonselected_iterate_and_failed_attempt_are_rejected(self):
        step = next(i for i,line in enumerate(self.lines) if line.startswith('F_STEP ') and
                    'case=signed-cycle-n7-g0.125-pfalse ' in line and 'direction=Normal ' in line and
                    'pattern=Alternate ' in line and 'budget=3 ' in line and 'round=0 ' in line and 'step=0 ' in line)
        changed = ' '.join('values='+','.join(['0000000000000000']*7) if word.startswith('values=') else word
                           for word in self.lines[step].split())+'\n'
        with self.assertRaises(AssertionError):
            audit(self.lines[:step]+[changed]+self.lines[step+1:])
        attempt = next(i for i,line in enumerate(self.lines) if line.startswith('F_ATTEMPT ') and 'stop=NumericalFailure ' in line)
        changed = self.lines[attempt].split(' error=')[0]+' error=Some("fabricated failure")\n'
        with self.assertRaises(AssertionError):
            audit(self.lines[:attempt]+[changed]+self.lines[attempt+1:])

    def test_failure_text_cannot_hide_as_a_timing_field(self):
        index = next(i for i,line in enumerate(self.lines) if line.startswith('F_ATTEMPT ') and 'stop=NumericalFailure ' in line)
        # A timing-like token inside the quoted error is evidence, not timing.
        head, tail = self.lines[index].split(" error=", 1)
        first, rest = tail.split(" ", 1)
        changed = head+" error="+first+" fabricated_ns=1 "+rest
        with self.assertRaises(AssertionError):
            audit(self.lines[:index]+[changed]+self.lines[index+1:])

    def test_changed_answer_bound_proof_and_failed_work_is_rejected(self):
        index = next(i for i,line in enumerate(self.lines) if line.startswith('F_RESULT ') and 'outcome=Supported' in line and 'case=signed-cycle-n7-g0.125-pfalse ' in line and 'pattern=Alternate ' in line)
        for change in ['candidate='+','.join(['0000000000000000']*7),
                       'bounds='+','.join(['0000000000000000']*7),
                       'order=0,0,0,0,0,0,0', 'raw=7', 'raw=-1', 'exhaustive=1',
                       'corrections=4', 'refactors=2', 'checks=133', 'passes=129',
                       'relative=NaN', 'backward=NaN', 'initial_ns=-1']:
            with self.subTest(change=change):
                field=change.split('=')[0]
                changed=' '.join(change if word.startswith(field+'=') else word for word in self.lines[index].split())+'\n'
                with self.assertRaises(AssertionError):
                    audit(self.lines[:index]+[changed]+self.lines[index+1:])


if __name__ == "__main__":
    unittest.main()
