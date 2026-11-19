"""Ticket 65: public packet and evidence seams confirmed by the user."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from test_rational_witness import third

ROOT = pathlib.Path(__file__).resolve().parents[1]


class IndependentPacketTests(unittest.TestCase):
    def invoke(self, value, action='packet'):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'input.json'
            path.write_text(json.dumps(value))
            return subprocess.run([sys.executable, str(ROOT/'scripts/challenge_replacement.py'),
                                   action, str(path)], capture_output=True, text=True, timeout=30)

    def test_independently_rejects_a_false_nonzero_conclusion(self):
        # Expected bounds follow directly from 3*x=1, min x.
        value = third()
        value['result'] = dict(status='Optimal', source_confidence='Unavailable',
                               upper='1/3', lower='1/3', gap='0')
        result = self.invoke(value)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['upper'], '1/3')
        value['packet']['x'] = ['6004799503160661/18014398509481984']
        self.assertNotEqual(self.invoke(value).returncode, 0)

    def test_rejects_direction_binding_sign_bound_and_confidence_corruption(self):
        value = third()
        value['result'] = dict(status='Optimal', source_confidence='Unavailable',
                               upper='1/3', lower='1/3', gap='0')
        for section, key, replacement in [
                ('packet', 'y', ['1/3']), ('packet', 'mapping', 'Scaled'),
                ('packet', 'revision', 'old'), ('packet', 'model_sha256', '0'*64),
                ('result', 'lower', '0'), ('result', 'source_confidence', 'WholeBox')]:
            damaged = copy.deepcopy(value)
            damaged[section][key] = replacement
            self.assertNotEqual(self.invoke(damaged).returncode, 0)

    def test_complete_costs_cannot_erase_work_or_detach_measurements(self):
        import lzma
        with lzma.open(ROOT/'docs/benchmarks/replacement-experiment-v2.json.xz', 'rt') as source:
            evidence = json.load(source)
        value = dict(evidence=evidence,
                     cost=json.loads((ROOT/'docs/benchmarks/replacement-experiment-v2-cost.json').read_text()),
                     attempts=[json.loads(line) for line in
                               (ROOT/'docs/benchmarks/replacement-experiment-v2-attempts.jsonl').read_text().splitlines()],
                     failed=json.loads((ROOT/'docs/benchmarks/replacement-experiment-v1-cost.json').read_text()))
        result = self.invoke(value, 'costs')
        self.assertEqual(result.returncode, 0, result.stderr)
        for key in ('inherited_terms', 'new_exact_steps', 'combined_enclosing_ns', 'created_fill_entries'):
            damaged = copy.deepcopy(value)
            damaged['cost'][key] -= 1
            self.assertNotEqual(self.invoke(damaged, 'costs').returncode, 0)
        value['evidence']['records'][0]['reference_ns'] += 1
        self.assertNotEqual(self.invoke(value, 'costs').returncode, 0)

    def test_public_checker_refuses_corruptions_and_respects_exact_limits(self):
        result = self.invoke({}, 'probes')
        self.assertEqual(result.returncode, 0, result.stderr)
        probes = json.loads(result.stdout)
        by_name = {p['name']: p for p in probes}
        self.assertEqual(by_name['one-step-short']['result']['status'], 'ResourceLimit')
        self.assertEqual(by_name['exact-checking-budget']['result']['status'], 'Optimal')
        self.assertEqual(by_name['subnormal-flushed']['result']['status'], 'Inconclusive')
        self.assertGreaterEqual(len(probes), 25)

    def test_published_feasibility_diagnostic_must_match_original_equations(self):
        value = third()
        value['packet']['x'] = ['6004799503160661/18014398509481984']
        value['result'] = dict(status='Inconclusive', source_confidence='Unavailable',
                               upper=None, lower='1/3', gap=None, primal_feasible=True)
        self.assertNotEqual(self.invoke(value).returncode, 0)


if __name__ == '__main__':
    unittest.main()
