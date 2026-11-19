"""Ticket 67 public checker/verifier seams; expectations use worked LPs."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from test_rational_witness import third

sys.set_int_max_str_digits(10000)

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'rational-original-model-witness-v2'


class CertifiedGapTests(unittest.TestCase):
    def invoke(self, script, value, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'input.json'
            path.write_text(json.dumps(value))
            return subprocess.run([sys.executable, str(ROOT/'scripts'/script),
                                   'check', str(path), *args],
                                  capture_output=True, text=True, timeout=30)

    def produce(self, value, *args):
        process = self.invoke('certified_gap.py', value, *args)
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)

    def verify(self, value):
        return self.invoke('verify_certified_gap.py', value)

    def test_infeasible_rounded_point_has_no_certified_gap(self):
        value = third()
        value['packet']['version'] = VERSION
        value['packet']['x'] = ['6004799503160661/18014398509481984']
        value['result'] = self.produce(value)
        self.assertEqual(value['result']['status'], 'Inconclusive')
        self.assertIsNone(value['result']['upper'])
        self.assertEqual(value['result']['lower'], '1/3')
        self.assertIsNone(value['result']['gap'])
        verified = self.verify(value)
        self.assertEqual(verified.returncode, 0)
        self.assertIsNone(json.loads(verified.stdout)['gap'])
        for gap in ('-1/54043195528445952', '0'):
            damaged = copy.deepcopy(value)
            damaged['result']['gap'] = gap
            self.assertNotEqual(self.verify(damaged).returncode, 0)

    def test_positive_zero_and_above_limit_gaps_and_missing_lower(self):
        from test_rational_witness import bind
        # min x, x>=0: x=1 and multiplier 1 give [0,1]; x=0 closes it.
        for point, limit, status, gap in [('1', '1', 'Gap', '1'),
                                           ('0', '0', 'Gap', '0'),
                                           ('1', '0', 'Inconclusive', '1')]:
            value = third()
            value['model'].update(rows=[], bounds=[[(0.).hex(), None]])
            value['packet'].update(version=VERSION, claim='Gap', x=[point],
                                   y=['1'], gap_limit=limit)
            bind(value)
            value['result'] = self.produce(value)
            self.assertEqual(value['result']['status'], status)
            self.assertEqual(value['result']['gap'], gap)
            self.assertEqual(self.verify(value).returncode, 0)
        # Tiny free-variable stationarity residual supplies no lower bound.
        value = third()
        value['model'].update(rows=[], c=[(2.**-40).hex()])
        value['packet'].update(version=VERSION, x=['0'], y=[])
        bind(value)
        value['result'] = self.produce(value)
        self.assertEqual(value['result']['upper'], '0')
        self.assertIsNone(value['result']['lower'])
        self.assertIsNone(value['result']['gap'])
        self.assertEqual(value['result']['status'], 'Inconclusive')
        self.assertEqual(self.verify(value).returncode, 0)

    def test_both_bounds_missing_and_invalid_multiplier_sign(self):
        from test_rational_witness import bind
        value = third()
        value['packet'].update(version=VERSION, x=['1/4'], y=['1/3'])
        value['result'] = self.produce(value)
        self.assertEqual(value['result']['status'], 'Inconclusive')
        for key in ('upper', 'lower', 'gap'):
            self.assertIsNone(value['result'][key])
        self.assertEqual(self.verify(value).returncode, 0)
        value['model'].update(rows=[], bounds=[[(0.).hex(), None]])
        value['packet'].update(x=['1'], y=['-1'], claim='Gap', gap_limit='2')
        bind(value)
        value['result'] = self.produce(value)
        self.assertFalse(value['result']['multiplier_signs'])
        self.assertIsNone(value['result']['lower'])
        self.assertIsNone(value['result']['gap'])
        self.assertEqual(self.verify(value).returncode, 0)

    def test_stale_bindings_confidence_diagnostics_and_omitted_bounds(self):
        value = third()
        value['packet']['version'] = VERSION
        value['result'] = self.produce(value)
        self.assertEqual(self.verify(value).returncode, 0)
        for section, key, replacement in [
                ('packet', 'revision', 'old'), ('packet', 'mapping', 'Scaled'),
                ('packet', 'model_sha256', '0'*64), ('packet', 'confidence', 'Fixed'),
                ('model', 'offset', (1.).hex()), ('result', 'source_confidence', 'WholeBox'),
                ('result', 'packet_sha256', '0'*64), ('result', 'primal_feasible', False),
                ('result', 'upper', None), ('result', 'lower', None), ('result', 'gap', None)]:
            damaged = copy.deepcopy(value)
            damaged[section][key] = replacement
            self.assertNotEqual(self.verify(damaged).returncode, 0, (section, key))
        for key in ('upper', 'lower', 'gap'):
            damaged = copy.deepcopy(value)
            del damaged['result'][key]
            self.assertNotEqual(self.verify(damaged).returncode, 0)

    def test_confidence_and_exact_budget_boundaries(self):
        value = third()
        value['packet'].update(version=VERSION, confidence='Fixed')
        value['result'] = self.produce(value)
        self.assertEqual(value['result']['source_confidence'], 'FixedConditional')
        self.assertEqual(self.verify(value).returncode, 0)
        steps = value['result']['ledger']['steps']
        self.assertEqual(self.produce(value, '--steps', str(steps))['status'], 'Optimal')
        short = self.produce(value, '--steps', str(steps-1))
        self.assertEqual(short['status'], 'ResourceLimit')
        self.assertIsNone(short.get('gap'))
        value['packet'].update(confidence='Box', box=dict(c=[(0.).hex()],
            offset=[(0.).hex()], row_lower=[(0.).hex()], row_upper=[(0.).hex()],
            lower=[(0.).hex()], upper=[(0.).hex()], coefficients=[[0, 0, (0.).hex()]]))
        value['result'] = self.produce(value)
        self.assertEqual(value['result']['source_confidence'], 'Unsupported')
        self.assertEqual(self.verify(value).returncode, 0)
        # A stale or malformed declaration cannot acquire even nominal status.
        import hashlib
        del value['packet']['box']
        value['result']['packet_sha256'] = hashlib.sha256(json.dumps(
            value['packet'], sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.assertNotEqual(self.verify(value).returncode, 0)

    def test_unused_large_ray_does_not_reject_an_optimum(self):
        value = third()
        value['packet'].update(version=VERSION, d=[str(2**16383)], gap_limit='irrelevant')
        value['result'] = self.produce(value)
        self.assertEqual(value['result']['status'], 'Optimal')
        self.assertEqual(self.verify(value).returncode, 0)

    def test_malformed_vector_is_rejected_with_small_verification_allowance(self):
        value = third()
        value['packet']['version'] = VERSION
        value['result'] = self.produce(value)
        value['packet']['d'] = ['0']*10000
        result = self.invoke('verify_certified_gap.py', value, '--steps', '384')
        self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
