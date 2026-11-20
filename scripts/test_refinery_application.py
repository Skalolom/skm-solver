"""User-confirmed evidence CLI seam; synthetic mathematics only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RefineryRelationshipTests(unittest.TestCase):
    def invoke(self, left, right, mapping):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, value in [('left',left), ('right',right), ('mapping',mapping)]:
                (root / (name+'.json')).write_text(json.dumps(value))
            return subprocess.run([sys.executable,
                str(Path(__file__).with_name('audit_refinery_relationship.py')),
                str(root/'left.json'), str(root/'right.json'), str(root/'mapping.json')],
                text=True, capture_output=True, timeout=10)

    def test_equality_mapping_accepts_algebraically_equivalent_rows(self):
        # a: x+y=3, b: y=1. a-2b: x-y=1 is equivalent when b is kept.
        # Identical named rows are sufficient, but not necessary.
        h = lambda n: float(n).hex()
        left = dict(column_names=['x', 'y'], row_names=['a', 'b'],
                    model=dict(sense='min', offset=h(0), c=[h(1), h(0)],
                    bounds=[[h(0), None], [h(0), None]], rows=[
                        dict(a=[[0,h(1)],[1,h(1)]], lower=h(3), upper=h(3)),
                        dict(a=[[1,h(1)]], lower=h(1), upper=h(1))]))
        right = json.loads(json.dumps(left))
        right['model']['rows'][0] = dict(a=[[0,h(1)],[1,h(-1)]], lower=h(1), upper=h(1))
        result = self.invoke(left, right, {'a':[['a','1'],['b','-2']], 'b':[['b','1']]})
        self.assertEqual(result.returncode, 0, result.stderr)
        audit = json.loads(result.stdout)
        self.assertTrue(audit['all_target_rows_proved'])
        self.assertTrue(audit['mutual_equality_row_span'])

    def test_mapping_rejects_wrong_coefficient_and_missing_bound(self):
        h = lambda n: float(n).hex()
        left = dict(column_names=['x'], row_names=['a'],
                    model=dict(sense='min', offset=h(0), c=[h(1)],
                    bounds=[[h(0),None]], rows=[dict(a=[[0,h(1)]],lower=h(1),upper=h(1))]))
        right = json.loads(json.dumps(left))
        right['model']['rows'][0]['a'][0][1] = h(-1)
        result = self.invoke(left, right, {'a':[['a','1']]})
        self.assertNotEqual(result.returncode,0)
        self.assertIn('row mapping identity failed',result.stderr)
        right = json.loads(json.dumps(left))
        right['model']['bounds'][0][0] = None
        result = self.invoke(left, right, {'a':[['a','1']]})
        self.assertNotEqual(result.returncode,0)
        self.assertIn('bounds mismatch',result.stderr)

    def test_one_way_row_map_does_not_prove_equivalence(self):
        h = lambda n: float(n).hex()
        left = dict(column_names=['x','y'], row_names=['a','b'],
                    model=dict(sense='min', offset=h(0), c=[h(0),h(0)],
                    bounds=[[h(0),None],[h(0),None]], rows=[
                        dict(a=[[0,h(1)]],lower=h(1),upper=h(1)),
                        dict(a=[[1,h(1)]],lower=h(2),upper=h(2))]))
        right = json.loads(json.dumps(left))
        right['model']['rows'][1] = right['model']['rows'][0]
        result = self.invoke(left, right, {'a':[['a','1']], 'b':[['a','1']]})
        self.assertEqual(result.returncode,0,result.stderr)
        audit = json.loads(result.stdout)
        self.assertTrue(audit['all_target_rows_proved'])
        self.assertFalse(audit['sufficient_equivalence_established'])


if __name__ == '__main__':
    unittest.main()
