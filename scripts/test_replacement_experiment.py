"""Ticket 64 regressions at the user-confirmed public evidence CLI boundary."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from test_rational_witness import third
from rational_witness import check
from replacement_witness import construct

ROOT = pathlib.Path(__file__).resolve().parents[1]


class EvidenceCliTests(unittest.TestCase):
    def invoke(self, value, action='packet'):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'packet.json'
            path.write_text(json.dumps(value))
            return subprocess.run([sys.executable, str(ROOT/'scripts/evaluate_replacement.py'),
                                   action, str(path)], capture_output=True, text=True, timeout=30)

    def packet(self):
        value = third()
        value['result'] = check(value)
        return value

    def test_checks_mathematics_before_accepting_a_capture(self):
        value = self.packet()
        result = self.invoke(value)
        self.assertEqual(result.returncode, 0, result.stderr)
        value['packet']['x'] = ['6004799503160661/18014398509481984']
        self.assertNotEqual(self.invoke(value).returncode, 0)

    def test_construction_and_checking_share_a_complete_allowance(self):
        value = construct(third()['model'])
        self.assertEqual(value['packet']['x'], ['1/3'])
        self.assertEqual(value['packet']['y'], ['-1/3'])
        self.assertEqual(self.invoke(value, 'attempt').returncode, 0)
        value['combined_steps'] -= 1
        self.assertNotEqual(self.invoke(value, 'attempt').returncode, 0)

    def test_retained_inventory_cannot_erase_or_duplicate_an_obligation(self):
        plan = json.loads((ROOT/'docs/benchmarks/alternative-certification-contract-v1.json').read_text())
        demo = json.loads((ROOT/'docs/benchmarks/rational-witness-demonstration-v1.json').read_text())
        value = dict(planned=plan['probe_requests'], additional=demo['additional_request_identities'],
                     declines=plan['original_declines'])
        result = self.invoke(value, 'inventory')
        self.assertEqual(result.returncode, 0, result.stderr)
        for field in value:
            damaged = copy.deepcopy(value)
            damaged[field][-1] = damaged[field][0]
            self.assertNotEqual(self.invoke(damaged, 'inventory').returncode, 0)

    def test_binding_bounds_mapping_revision_and_confidence_corruptions(self):
        for field, value in [('revision', 'stale'), ('mapping', 'Scaled'),
                             ('model_sha256', '0'*64)]:
            damaged = self.packet()
            damaged['packet'][field] = value
            self.assertNotEqual(self.invoke(damaged).returncode, 0)
        for key, value in [('lower', '0'), ('source_confidence', 'WholeBox'), ('gap', '1')]:
            damaged = self.packet()
            damaged['result'][key] = value
            self.assertNotEqual(self.invoke(damaged).returncode, 0)

    def test_zero_budget_preserves_a_refusal_and_cannot_replenish(self):
        value = construct(third()['model'], steps=0)
        self.assertEqual(value['status'], 'ResourceLimit')
        self.assertIsNone(value['packet'])
        self.assertEqual(self.invoke(value, 'attempt').returncode, 0)
        value['construction']['limit'] = 2000000
        self.assertNotEqual(self.invoke(value, 'attempt').returncode, 0)

    def test_singular_construction_is_not_an_lp_classification(self):
        model = third()['model']
        model['rows'][0]['a'] = []
        value = construct(model)
        self.assertEqual(value['status'], 'SingularConstruction')
        self.assertEqual(self.invoke(value, 'attempt').returncode, 0)
        value['status'] = 'Infeasible'
        self.assertNotEqual(self.invoke(value, 'attempt').returncode, 0)

    def test_constructor_fill_and_failed_phase_costs_cannot_be_erased(self):
        model = third()['model']
        model.update(c=[(1.).hex()]*3, bounds=[[None, None]]*3,
            rows=[dict(a=[[0, (1.).hex()], [2, (1.).hex()]], lower=(1.).hex(), upper=(1.).hex()),
                  dict(a=[[0, (1.).hex()], [1, (1.).hex()]], lower=(1.).hex(), upper=(1.).hex()),
                  dict(a=[[1, (1.).hex()], [2, (2.).hex()]], lower=(1.).hex(), upper=(1.).hex())])
        value = construct(model)
        self.assertEqual(value['status'], 'Optimal')
        self.assertEqual(self.invoke(value, 'attempt').returncode, 0)
        value['construction']['eliminations'] = 1
        self.assertNotEqual(self.invoke(value, 'attempt').returncode, 0)

    def test_json_matrix_key_types_do_not_change_original_input_identity(self):
        value = dict(current=dict(matrix=[{0: 1., 2: 2., 10: 3.}]),
                     archived=dict(matrix=[{'0': 1., '2': 2., '10': 3.}]))
        result = self.invoke(value, 'association')
        self.assertEqual(result.returncode, 0, result.stderr)
        value['archived']['matrix'][0]['10'] = 4.
        self.assertNotEqual(self.invoke(value, 'association').returncode, 0)


if __name__ == '__main__':
    unittest.main()
