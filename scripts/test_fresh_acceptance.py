"""Checks at the agreed emitted-capture / offline-evaluator boundary."""
import os
import unittest
from evaluate_fresh_acceptance import audit, evaluate


class FreshInventoryTests(unittest.TestCase):
    def test_missing_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])


@unittest.skipUnless(os.environ.get('FRESH_EVIDENCE'), 'provide FRESH_EVIDENCE capture')
class FreshEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.environ['FRESH_EVIDENCE']) as source:
            cls.lines = list(source)

    def test_capture_is_verified(self):
        evaluate(self.lines)

    def test_missing_and_duplicate_records_are_rejected(self):
        for prefix in ['METADATA ', 'F_STUDY ', 'F_CASE ', 'F_SYSTEM ', 'F_RESULT ', 'F_STEP ', 'F_ATTEMPT ', 'F_SUMMARY ', 'PROCESS_RESOURCE ']:
            with self.subTest(prefix=prefix):
                index = next(i for i,line in enumerate(self.lines) if line.startswith(prefix))
                with self.assertRaises(AssertionError):
                    audit(self.lines[:index]+self.lines[index+1:])
                with self.assertRaises(AssertionError):
                    audit(self.lines+[self.lines[index]])

    def test_corrupted_answer_bound_order_and_work_are_rejected(self):
        index = next(i for i,line in enumerate(self.lines) if line.startswith('F_RESULT ') and 'outcome=Supported' in line and 'case=ordered-3 ' in line and 'pattern=Alternate ' in line)
        for change in ['candidate=0000000000000000,0000000000000000,0000000000000000', 'bounds=0000000000000000,0000000000000000,0000000000000000', 'order=0,0,0', 'raw=7', 'exhaustive=1', 'corrections=4', 'refactors=2', 'checks=133', 'passes=129']:
            with self.subTest(change=change):
                field=change.split('=')[0]
                row=' '.join(change if word.startswith(field+'=') else word for word in self.lines[index].split())+'\n'
                with self.assertRaises(AssertionError):
                    (evaluate if field=='bounds' else audit)(self.lines[:index]+[row]+self.lines[index+1:])


if __name__ == '__main__': unittest.main()
