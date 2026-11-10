"""Tests at the agreed integrated evidence-verifier boundary."""
import unittest
from evaluate_planning_readiness import audit


class InventoryTests(unittest.TestCase):
    def test_missing_integrated_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])


import os
from evaluate_planning_readiness import Capture, evaluate


class Edited:
    def __init__(self,source,prefix,change):self.source=source;self.prefix=prefix;self.change=change
    def __iter__(self):
        changed=False
        for line in self.source:
            if not changed and line.startswith(self.prefix):
                changed=True
                replacement=self.change(line)
                assert replacement != line, 'mutation must change its evidence record'
                if replacement is not None:yield from replacement.splitlines(keepends=True)
            else:yield line
        assert changed, 'mutation did not reach its evidence record'


def replace_field(line,field,value):
    return ' '.join(field+'='+value if word.startswith(field+'=') else word for word in line.split())+'\n'


@unittest.skipUnless(os.environ.get('PLANNING_EVIDENCE'),'provide PLANNING_EVIDENCE capture')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.source=Capture(os.environ['PLANNING_EVIDENCE'])

    def test_complete_capture_and_gate_are_verified(self):
        result=evaluate(self.source)
        self.assertEqual(result['verdict'],'RetainFaerProvisionallyBlockLpPlanning')
        self.assertEqual(result['events'],80430)
        self.assertGreater(result['answers'],0)
        self.assertTrue(result['complete_equivalent_cases'])
        self.assertTrue(any('NumericalFailure' in key for key in result['counts']))
        self.assertTrue(any('Unavailable' in key for key in result['counts']))

    def test_missing_and_duplicated_evidence_is_rejected(self):
        for prefix in ['S_SESSION ','S_MATRIX ','S_COLUMN ','S_REQUEST ','S_EVENT ','S_DETAIL ','S_STEP ','S_PAIR ','P_STORAGE ']:
            for change in [lambda line:None,lambda line:line+line]:
                with self.subTest(prefix=prefix,change=change):
                    with self.assertRaises(AssertionError):audit(Edited(self.source,prefix,change))

    def test_altered_answers_bounds_input_diagnostics_and_work_are_rejected(self):
        for prefix,field,value in [('S_REQUEST ','values','0000000000000000,0000000000000000'),
                                   ('S_REQUEST ','bounds','0000000000000000,0000000000000000'),
                                   ('S_REQUEST ','confidence','Supported'),('S_EVENT ','raw','8'),
                                   ('S_EVENT ','exhaustive','1'),('P_STORAGE ','eta_payload_bytes','8')]:
            with self.subTest(field=field):
                with self.assertRaises(AssertionError):audit(Edited(self.source,prefix,lambda line:replace_field(line,field,value)))
        with self.assertRaises(AssertionError):
            audit(Edited(self.source,'S_DETAIL ',lambda line:line.replace(' attempt',' fabricated_ns=1 attempt',1)))

    def test_trial_order_and_truncation_are_rejected(self):
        with self.assertRaises(AssertionError):audit(Edited(self.source,'P_BEGIN ',lambda line:replace_field(line,'cap','16')))
        class Truncated:
            def __iter__(self_):
                for line in self.source:
                    if line.startswith('S_END '):return
                    yield line
        with self.assertRaises(AssertionError):audit(Truncated())


if __name__ == "__main__":
    unittest.main()
