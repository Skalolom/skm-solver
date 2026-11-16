"""Ticket 63: user-confirmed candidate-to-conclusion evidence CLI seam."""
import json
import hashlib
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLI = ROOT / 'scripts/rational_witness.py'


def third():
    evidence = dict(model=dict(revision='one-third', sense='min', offset='0x0.0p+0',
                          c=['0x1.0000000000000p+0'], bounds=[[None, None]],
                          rows=[dict(a=[[0, '0x1.8000000000000p+1']],
                                     lower='0x1.0000000000000p+0',
                                     upper='0x1.0000000000000p+0')]),
                packet=dict(version='rational-original-model-witness-v1',
                            revision='one-third', confidence='Unknown',
                            claim='Optimal', x=['1/3'], y=['-1/3'], d=['0']))
    evidence['packet']['model_sha256'] = hashlib.sha256(
        json.dumps(evidence['model'], sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return evidence


def bind(evidence):
    evidence['packet']['model_sha256'] = hashlib.sha256(json.dumps(
        evidence['model'], sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return evidence


class WitnessCliTests(unittest.TestCase):
    def invoke(self, evidence, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'input.json'
            path.write_text(json.dumps(evidence))
            return subprocess.run([sys.executable, str(CLI), 'check', str(path), *args],
                                  capture_output=True, text=True, timeout=30)

    def test_nondyadic_nonzero_optimum(self):
        result = self.invoke(third())
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual(answer['status'], 'Optimal')
        self.assertEqual(answer['upper'], '1/3')
        self.assertEqual(answer['lower'], '1/3')
        self.assertEqual(answer['source_confidence'], 'Unavailable')

    def test_infeasible_and_unbounded_free_models(self):
        impossible = third()
        impossible['model']['rows'] = [dict(a=[], lower=None, upper=(-1.).hex())]
        impossible['packet'].update(claim='Infeasible', x=['0'], y=['1'])
        unbounded = third()
        unbounded['model']['rows'] = []
        unbounded['model']['c'] = [(-1.).hex()]
        unbounded['packet'].update(claim='Unbounded', x=['0'], y=[], d=['1'])
        for evidence, status in [(impossible, 'Infeasible'), (unbounded, 'Unbounded')]:
            evidence['packet']['model_sha256'] = hashlib.sha256(json.dumps(
                evidence['model'], sort_keys=True, separators=(',', ':')).encode()).hexdigest()
            result = self.invoke(evidence)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['status'], status)

    def test_mapping_and_malformed_box_are_invalid(self):
        for changes in [dict(mapping='Scaled'), dict(confidence='Box')]:
            evidence = third()
            evidence['packet'].update(changes)
            self.assertEqual(json.loads(self.invoke(evidence).stdout)['status'], 'Invalid')

    def test_crossed_bounds_have_an_exact_infeasibility_certificate(self):
        evidence = third()
        evidence['model']['rows'] = []
        evidence['model']['bounds'] = [[(1.).hex(), (0.).hex()]]
        evidence['packet'].update(claim='Infeasible', x=['0'], y=['1', '1'])
        result = json.loads(self.invoke(bind(evidence)).stdout)
        self.assertEqual(result['status'], 'Infeasible')
        self.assertEqual(result['farkas_margin'], '-1')

    def test_subnormal_needs_an_out_of_binary64_multiplier(self):
        evidence = third()
        t = float.fromhex('0x0.0000000000001p-1022')
        evidence['model']['rows'][0].update(a=[[0, (3*t).hex()]],
                                           lower=t.hex(), upper=t.hex())
        evidence['packet']['y'] = [str(-(2**1074))+'/3']
        answer = json.loads(self.invoke(bind(evidence)).stdout)
        self.assertEqual(answer['status'], 'Optimal')
        self.assertEqual(answer['upper'], '1/3')

    def test_small_residuals_do_not_authorize_status_or_lower_bound(self):
        evidence = third()
        evidence['packet']['x'] = ['6004799503160661/18014398509481984']
        self.assertEqual(json.loads(self.invoke(evidence).stdout)['status'], 'Inconclusive')
        evidence = third()
        evidence['model'].update(rows=[], c=[(2.**-40).hex()])
        evidence['packet'].update(x=['0'], y=[])
        answer = json.loads(self.invoke(bind(evidence)).stdout)
        self.assertEqual(answer['status'], 'Inconclusive')
        self.assertIsNone(answer['lower'])

    def test_binding_confidence_and_shared_budget(self):
        for field in ('c', 'offset', 'bounds', 'revision'):
            evidence = third()
            if field == 'c':
                evidence['model'][field] = [(2.).hex()]
            elif field == 'bounds':
                evidence['model'][field] = [[(0.).hex(), None]]
            else:
                evidence['model'][field] = 'changed'
            self.assertEqual(json.loads(self.invoke(evidence).stdout)['status'], 'Invalid')
        evidence = third()
        evidence['packet']['confidence'] = 'Fixed'
        self.assertEqual(json.loads(self.invoke(evidence).stdout)['source_confidence'], 'FixedConditional')
        evidence['packet'].update(confidence='Box', box=dict(c=[(0.).hex()],
            offset=[(0.).hex()], row_lower=[(0.).hex()], row_upper=[(0.).hex()],
            lower=[(0.).hex()], upper=[(0.).hex()], coefficients=[[0, 0, (0.).hex()]]))
        answer = json.loads(self.invoke(evidence).stdout)
        self.assertEqual(answer['status'], 'Optimal')
        self.assertEqual(answer['source_confidence'], 'Unsupported')
        answer = json.loads(self.invoke(third(), '--steps', '1').stdout)
        self.assertEqual(answer['status'], 'ResourceLimit')
        self.assertLessEqual(answer['ledger']['steps'], 1)

    def test_false_ray_sign_multiplier_and_representation_limit(self):
        evidence = third()
        evidence['packet']['y'] = ['1/3']
        self.assertEqual(json.loads(self.invoke(evidence).stdout)['status'], 'Inconclusive')
        evidence['packet']['x'] = ['1/'+'9'*4934]
        self.assertEqual(json.loads(self.invoke(evidence).stdout)['status'], 'ResourceLimit')
        evidence = third()
        evidence['model']['bounds'] = [[(0.).hex(), None]]
        evidence['model']['rows'] = []
        evidence['packet'].update(claim='Unbounded', x=['0'], y=['0'], d=['-1'])
        answer = json.loads(self.invoke(bind(evidence)).stdout)
        self.assertEqual(answer['status'], 'Inconclusive')
        self.assertFalse(answer['recession'])


if __name__ == '__main__':
    unittest.main()
