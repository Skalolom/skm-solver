"""Ticket 61 regressions through the user-confirmed evidence CLI."""
import copy
import json
import lzma
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLI = ROOT/'scripts/challenge_contract_revision.py'


class CliTests(unittest.TestCase):
    def invoke(self, record, action='packet'):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'packet.json'
            path.write_text(json.dumps(record))
            return subprocess.run([sys.executable, str(CLI), action, str(path)],
                                  capture_output=True, text=True, timeout=30)

    def test_rejects_false_status_without_capture_hashes(self):
        with lzma.open(ROOT/'docs/benchmarks/contract-experiment-v1.json.xz', 'rt') as source:
            evidence = json.load(source)
        self.assertEqual(self.invoke(evidence['controls']['P']).returncode, 0)
        bad = copy.deepcopy(evidence['controls']['N'])
        bad['result']['status'] = 'Optimal'
        result = self.invoke(bad)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('false original-model conclusion', result.stderr)

    def test_rejects_corrupted_reference_bound_state_confidence_and_budget(self):
        with lzma.open(ROOT/'docs/benchmarks/contract-experiment-v1.json.xz', 'rt') as source:
            original = json.load(source)['controls']['P']
        for field, value in [('exact_packet_reference', dict(Optimal=False)),
                             ('result', dict(original['result'], station=[[1., 1.]])),
                             ('result', dict(original['result'], terms=0)),
                             ('packet', dict(original['packet'], revision='stale')),
                             ('packet', dict(original['packet'], confidence='Box'))]:
            bad = copy.deepcopy(original)
            bad[field] = value
            with self.subTest(field=field, value=value):
                self.assertNotEqual(self.invoke(bad).returncode, 0)

    def test_evidence_rejects_missing_case_erased_decline_and_uncharged_partner(self):
        with lzma.open(ROOT/'docs/benchmarks/contract-experiment-v1.json.xz', 'rt') as source:
            original = json.load(source)
        self.assertEqual(self.invoke(original, 'evidence').returncode, 0)
        for field in ('missing_case', 'decline', 'partner_work', 'direction'):
            bad = copy.deepcopy(original)
            if field == 'missing_case':
                bad['requests'].pop()
            elif field == 'decline':
                bad['summary']['original_declines'].pop()
            elif field == 'partner_work':
                item = next(r for r in bad['requests'] if r['status'] == 'Tested')
                item['inherited']['terms'] = 0
                item['combined_terms'] = item['gate']['terms']
            else:
                bad['pairs'][0]['packet']['y'][0] *= -1
            with self.subTest(field=field):
                self.assertNotEqual(self.invoke(bad, 'evidence').returncode, 0)

    def test_costs_reject_hidden_failures_false_memory_and_conserved_overrun(self):
        original = json.loads((ROOT/'docs/benchmarks/contract-experiment-cost-v1.json').read_text())
        self.assertEqual(self.invoke(original, 'costs').returncode, 0)
        for field in ('checking', 'hard_memory', 'overrun', 'decode'):
            bad = copy.deepcopy(original)
            if field == 'checking':
                bad['gate_ns'] = 0
            elif field == 'hard_memory':
                bad['hard_memory_bound'] = 'Enforced'
            elif field == 'overrun':
                for key in ('worker_total_ns', 'supervisor_wall_ns', 'unassigned_worker_ns'):
                    bad[key] += 601_000_000_000
            else:
                for row in bad['decode'].values():
                    row.update(decoded_bytes=0, records_read=0, status='Complete')
            with self.subTest(field=field):
                self.assertNotEqual(self.invoke(bad, 'costs').returncode, 0)


if __name__ == '__main__':
    unittest.main()
