"""Ticket-70 constructor/verifier boundary regressions."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from evaluate_construction import evaluate
from verify_construction_evaluation import verify


def example():
    h = lambda v: float(v).hex()
    return dict(model=dict(revision='evaluation-worked-1', sense='min', offset=h(5),
        c=list(map(h, [1, 1, 0, -1])),
        rows=[dict(a=[[0, h(3)], [1, h(1)], [2, h(1)]], lower=h(1), upper=h(6))],
        bounds=[[None, h(-1)], [None, h(0)], [h(2), h(2)], [None, None]]),
        requests=[dict(claim=c, confidence='Unknown', mapping='Original')
                  for c in ('Optimal', 'Infeasible')])


class ConstructionEvaluationTests(unittest.TestCase):
    def test_shared_search_constructs_original_farkas(self):
        value = example()
        result = evaluate(value)
        self.assertEqual(result['status'], 'Infeasible')
        self.assertEqual([p['result']['status'] for p in result['attempts']], ['Inconclusive', 'Infeasible'])
        self.assertLess(result['attempts'][1]['allowance'], result['attempts'][0]['allowance'])
        self.assertEqual(verify(dict(input=value, result=result))['status'], 'Infeasible')

    def test_rebound_integer_model_is_unsupported(self):
        from verify_certified_gap import digest
        value = example()
        value['model']['bounds'][0] = [None, None]
        value['model']['bounds'][1] = [(0.).hex(), None]
        value['model']['bounds'][3] = [None, (4.).hex()]
        value['requests'] = value['requests'][:1]
        result = evaluate(value)
        self.assertEqual(result['status'], 'Optimal')
        value['model']['integrality'] = ['Integer']*4
        result['input_sha256'] = digest(value)
        answer = result['attempts'][0]['result']
        answer['model_sha256'] = digest(value['model'])
        packet = answer['certificate']['packet']
        packet['model_sha256'] = digest(value['model'])
        answer['certificate']['normalized_result'].update(
            model_sha256=digest(value['model']), packet_sha256=digest(packet))
        with self.assertRaises(ValueError):
            verify(dict(input=value, result=result))

    def test_fallback_cannot_replenish_tight_budget(self):
        value = example()
        result = evaluate(value, steps=500000)
        self.assertEqual(result['status'], 'ResourceLimit')
        self.assertEqual(len(result['attempts']), 2)
        self.assertLess(result['attempts'][1]['allowance'], 327684)
        self.assertNotIn('certificate', result['attempts'][1]['result'])
        self.assertEqual(verify(dict(input=value, result=result))['authority'], 'None')
        for cap in (0, 327679):
            refused = evaluate(value, steps=cap)
            self.assertEqual(refused['status'], 'ResourceLimit')
            self.assertFalse(refused['attempts'])
            self.assertEqual(verify(dict(input=value, result=refused))['authority'], 'None')

    def test_budget_receipt_and_result_splicing_reject(self):
        value = example()
        result = evaluate(value)
        for section, key, changed in [('attempt', 'allowance', 2000000),
                                      ('attempt', 'target', '68'),
                                      ('ledger', 'steps', 0), ('result', 'scope', 'MILP'),
                                      ('result', 'gap', '0'), ('result', 'status', 'Optimal')]:
            damaged = copy.deepcopy(result)
            target = damaged['attempts'][1] if section == 'attempt' else damaged['ledger'] if section == 'ledger' else damaged
            target[key] = changed
            with self.assertRaises(ValueError):
                verify(dict(input=value, result=damaged))
        damaged = copy.deepcopy(result)
        damaged['attempts'].reverse()
        with self.assertRaises(ValueError):
            verify(dict(input=value, result=damaged))

    def test_public_cli_constructs_after_two_failed_claims(self):
        h = lambda v: float(v).hex()
        value = dict(model=dict(revision='free-cli', sense='min', c=[h(1)], offset=h(3),
            rows=[], bounds=[[None, None]]), requests=[dict(claim=c, confidence='Unknown', mapping='Original')
                for c in ('Optimal', 'Infeasible', 'Unbounded')])
        scripts = pathlib.Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'input.json'
            path.write_text(json.dumps(value))
            process = subprocess.run([sys.executable, str(scripts/'evaluate_construction.py'), str(path)],
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            result = json.loads(process.stdout)
            self.assertEqual(result['status'], 'Unbounded')
            self.assertEqual([a['result']['status'] for a in result['attempts']], ['Inconclusive']*2+['Unbounded'])
            path.write_text(json.dumps(dict(input=value, result=result)))
            process = subprocess.run([sys.executable, str(scripts/'verify_construction_evaluation.py'), str(path)],
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)


if __name__ == '__main__':
    unittest.main()
