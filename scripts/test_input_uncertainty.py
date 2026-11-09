"""Tests at the agreed emitted-capture and offline-evaluator boundary."""
import os
import unittest
from evaluate_input_uncertainty import audit, evaluate, verify_confidence


class InputInventoryTests(unittest.TestCase):
    def test_missing_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])


@unittest.skipUnless(os.environ.get('INPUT_EVIDENCE'), 'provide INPUT_EVIDENCE capture')
class InputEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.environ['INPUT_EVIDENCE']) as source:
            cls.lines=list(source)
        cls.data=audit(cls.lines)

    def test_whole_capture_is_verified(self):
        evaluate(self.lines)

    def test_missing_and_duplicate_evidence_is_rejected(self):
        for prefix in ['METADATA ','PROCESS_RESOURCE ','U_STUDY ','U_CASE ','U_SYSTEM ','U_DECL ','U_RESULT ','U_STEP ','U_DETAIL ','U_SUMMARY ']:
            with self.subTest(prefix=prefix):
                i=next(i for i,line in enumerate(self.lines) if line.startswith(prefix))
                with self.assertRaises(AssertionError):audit(self.lines[:i]+self.lines[i+1:])
                with self.assertRaises(AssertionError):audit(self.lines+[self.lines[i]])

    def test_excess_work_and_changed_nominal_answers_are_rejected(self):
        i=next(i for i,line in enumerate(self.lines) if line.startswith('U_RESULT ') and 'case=scalar ' in line and 'model=Joint ' in line)
        for change in ['raw=8','exhaustive=1','corrections=4','refactors=2','checks=2','inverse_bounds=3','visits=3','candidate=0000000000000000']:
            with self.subTest(change=change):
                field=change.split('=')[0]
                row=' '.join(change if word.startswith(field+'=') else word for word in self.lines[i].split())+'\n'
                with self.assertRaises(AssertionError):audit(self.lines[:i]+[row]+self.lines[i+1:])

    def test_invalid_whole_box_enclosures_are_rejected(self):
        cases,systems,declarations,results,_=self.data
        identity=next(k for k,r in results.items() if k[0]=='scalar' and k[3]=='Joint' and r['confidence']=='Supported')
        original=results[identity]
        for field in ['beta','variation','combined']:
            with self.subTest(field=field):
                row=dict(original);row[field]='0' if field=='beta' else '0000000000000000'
                with self.assertRaises(AssertionError):verify_confidence(cases[identity[0]],systems[identity[:3]],declarations[identity[:4]],row)
        identity=next(k for k,r in results.items() if k[0]=='diagonal' and k[1]=='Transpose' and k[3]=='IndependentEntry' and r['confidence']=='Supported')
        row=dict(results[identity],direction='Normal')
        with self.assertRaises(AssertionError):verify_confidence(cases[identity[0]],systems[identity[:3]],declarations[identity[:4]],row)

    def test_absent_fixed_invalid_and_unproved_declarations_remain_distinct(self):
        cases,systems,declarations,results,_=self.data
        for model,status in [('Unknown','Unavailable'),('Fixed','Supported'),('ZeroBox','Supported'),('LargeBox','Unsupported'),('NonfiniteRhs','Invalid')]:
            identity=next(k for k in results if k[0]=='scalar' and k[3]==model)
            self.assertEqual(results[identity]['confidence'],status)
            row=dict(results[identity],confidence='Supported' if status!='Supported' else 'Unavailable')
            with self.assertRaises(AssertionError):verify_confidence(cases[identity[0]],systems[identity[:3]],declarations[identity[:4]],row)


if __name__ == '__main__': unittest.main()
