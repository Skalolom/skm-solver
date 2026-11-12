"""Ticket-29 regressions at the agreed emitted-evidence verifier boundary."""
import os
import json
import pathlib
import subprocess
import sys
import unittest
from evaluate_planning_gate import audit, evaluate
from evaluate_planning_readiness import Capture
from test_planning_readiness import Edited, replace_field


class InventoryTests(unittest.TestCase):
    def test_missing_evidence_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])

    def test_optimized_python_is_rejected_before_reading_evidence(self):
        script=pathlib.Path(__file__).with_name('evaluate_planning_gate.py')
        result=subprocess.run([sys.executable,'-O','-B',str(script),'missing-capture'],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('checks require assertions',result.stderr)


@unittest.skipUnless(os.environ.get('GATE_EVIDENCE'), 'provide GATE_EVIDENCE')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Capture(os.environ['GATE_EVIDENCE'])

    def test_complete_study(self):
        result = evaluate(self.source)
        self.assertEqual(result['verdict'], 'RetainFaerProvisionallyBlockLpPlanning')
        self.assertGreater(result['answers'], 0)
        self.assertTrue(result['complete_equivalent_cases'])
        self.assertTrue(result['replay_comparisons'])

    def test_missing_duplicate_and_truncated_records_are_rejected(self):
        for prefix in ['S_SESSION ', 'S_MATRIX ', 'S_COLUMN ', 'S_REQUEST ',
                       'S_EVENT ', 'S_DETAIL ', 'S_STEP ', 'S_PAIR ', 'S_END ',
                       'P_STORAGE ', 'P_BEGIN ', 'P_END ', 'P_REPLAY ', 'P_INVALID ']:
            for change in [lambda line: None, lambda line: line+line]:
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                    audit(Edited(self.source, prefix, change))
        class Truncated:
            def __iter__(inner):
                for line in self.source:
                    if line.startswith('S_END '): return
                    yield line
        with self.assertRaises(AssertionError): audit(Truncated())

    def test_altered_work_bounds_inputs_and_order_are_rejected(self):
        def corrupt_binary(line):
            metadata=json.loads(line.split(' ',1)[1]); metadata['binary_sha256']='0'*64
            return 'METADATA '+json.dumps(metadata)+'\n'
        with self.assertRaises(AssertionError): audit(Edited(self.source,'METADATA ',corrupt_binary))
        for prefix, field, value in [
            ('S_EVENT ', 'raw', '8'), ('S_EVENT ', 'exhaustive', '1'),
            ('S_EVENT ', 'corrections', '4'), ('S_EVENT ', 'checks', '133'),
            ('S_REQUEST ', 'values', '3ff0000000000000'),
            ('S_REQUEST ', 'bounds', '0000000000000000'),
            ('S_REQUEST ', 'confidence', 'Supported'),
            ('P_STORAGE ', 'eta_entries', '999'), ('P_BEGIN ', 'cap', '16'),
            ('P_REPLAY ', 'budget', '2')]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit(Edited(self.source, prefix, lambda line: replace_field(line, field, value)))


if __name__ == '__main__':
    unittest.main()
