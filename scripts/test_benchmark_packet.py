"""Public CLI regressions for independent mathematical benchmark packets."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent


class BenchmarkPacketTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        # Hand-worked LP: min -0.1*x, x <= 3, x >= 0. Optimum -0.3.
        self.source = self.root / 'worked.mps'
        self.source.write_text(
            'NAME          WORKED\nROWS\n N  COST\n L  LIMIT\nCOLUMNS\n'
            '    X         COST      -0.1           LIMIT     1\n'
            'RHS\n    RHS1      LIMIT     3\nENDATA\n')
        result = subprocess.run([sys.executable, str(SCRIPTS / 'documented_application.py'),
                                 'import', str(self.source), str(self.root / 'worked-model.json')],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / 'check_benchmark_packet.py'),
                               *map(str, args)], capture_output=True, text=True, timeout=10)

    def test_audit_retains_exact_decimal_model_beside_nominal_bits(self):
        output = self.root / 'worked-audit.json'
        result = self.cli('audit', self.root, 'worked', output)
        self.assertEqual(result.returncode, 0, result.stderr)
        audit = json.loads(output.read_text())
        self.assertEqual(audit['decimal_model']['c'], ['-1/10'])
        self.assertEqual(audit['decimal_model']['rows'][0]['upper'], '3')
        self.assertEqual(audit['decimal_model']['bounds'], [['0', None]])
        self.assertIn('-0.1', [cell['token'] for cell in audit['source_numeric_tokens']])

    def candidate(self):
        result = self.cli('audit', self.root, 'worked', self.root / 'worked-audit.json')
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ('reference-identity.json', 'worked-highs-settings.json'):
            (self.root / name).write_text('{}')
        digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
        packet = dict(status='Optimal', value_valid=True, dual_valid=True,
                      x=[float(3).hex()], row_dual=[float(-0.1).hex()],
                      reduced_cost=[float(0).hex()], reported_objective=float(-0.3).hex(),
                      model_file_sha256=digest(self.root / 'worked-model.json'),
                      decoded_source_sha256=digest(self.source),
                      executable_identity_sha256=digest(self.root / 'reference-identity.json'),
                      settings_sha256=digest(self.root / 'worked-highs-settings.json'),
                      runner_sha256=digest(SCRIPTS / 'run_documented_references.py'),
                      reused_highs_runner_sha256=digest(SCRIPTS / 'run_application_references.py'))
        path = self.root / 'worked-highs-candidate.json'
        path.write_text(json.dumps(packet))
        return path, packet

    def test_check_distinguishes_decimal_from_nominal_exact_witness(self):
        self.candidate()
        output = self.root / 'checked.json'
        result = self.cli('check', self.root, 'worked', output, '--reference', 'highs')
        self.assertEqual(result.returncode, 0, result.stderr)
        checked = json.loads(output.read_text())
        self.assertTrue(checked['usable_approximate_optimal_candidate'])
        self.assertTrue(checked['nominal_binary64']['exactly_valid_optimal_witness'])
        self.assertFalse(checked['source_decimal']['exactly_valid_optimal_witness'])
        self.assertEqual(checked['source_decimal']['primal_objective'], '-3/10')
        self.assertEqual(checked['source_decimal']['max_stationarity_residual'],
                         '1/180143985094819840')

    def test_check_refuses_wrong_original_bound_multiplier_without_clipping(self):
        path, packet = self.candidate()
        # Same primal optimum and stationarity, but a negative multiplier on
        # x >= 0 cannot replace the missing upper-bound multiplier of x <= 3.
        packet.update(row_dual=[float(0).hex()], reduced_cost=[float(-0.1).hex()])
        path.write_text(json.dumps(packet))
        output = self.root / 'refused.json'
        result = self.cli('check', self.root, 'worked', output, '--reference', 'highs')
        self.assertNotEqual(result.returncode, 0, result.stdout)
        checked = json.loads(output.read_text())
        self.assertFalse(checked['usable_approximate_optimal_candidate'])
        self.assertEqual(checked['source_decimal']['original_sides'][0]['multiplier'],
                         '-3602879701896397/36028797018963968')
        self.assertEqual(checked['certified_original_LP_gap'], 'Unavailable')

    def test_check_refuses_model_substitution_after_audit(self):
        self.candidate()
        model_path = self.root / 'worked-model.json'
        model = json.loads(model_path.read_text())
        model['model']['rows'][0]['upper'] = float(4).hex()
        model_path.write_text(json.dumps(model))
        output = self.root / 'substituted.json'
        result = self.cli('check', self.root, 'worked', output, '--reference', 'highs')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
