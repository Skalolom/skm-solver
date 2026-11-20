"""Ticket 71 regressions at the two user-confirmed public audit CLI seams."""
import copy
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'docs/benchmarks'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def worked_packet():
    # 1 <= 3x <= 2, min x. The original lower row proves x >= 1/3;
    # exact x=1/3 attains it. There is no finite variable bound.
    h = lambda v: float(v).hex()
    model = dict(revision='independent-test', sense='min', offset=h(0), c=[h(1)],
                 rows=[dict(a=[[0, h(3)]], lower=h(1), upper=h(2))], bounds=[[None, None]])
    packet = dict(version='rational-original-model-witness-v2', revision=model['revision'],
        model_sha256=digest(model), mapping='Original', confidence='Unknown', claim='Optimal',
        x=['1/3'], y=['0', '1/3'], d=['0'])
    result = dict(version=packet['version'], status='Optimal', model_sha256=digest(model),
        packet_sha256=digest(packet), lower='1/3', upper='1/3', gap='0',
        source_confidence='Unavailable', primal_feasible=True, stationary=True,
        multiplier_signs=True, recession=True, farkas_margin='-1/3', ray_slope='0')
    return dict(model=model, packet=packet, result=result)


def saved_evidence():
    capture = DIRECTORY / 'construction-breadth-v2.json'
    return dict(capture=json.loads(capture.read_text()), capture_sha256=hashlib.sha256(capture.read_bytes()).hexdigest(),
        prior=[json.loads(v) for v in (DIRECTORY / 'construction-breadth-v1-journal.jsonl').read_text().splitlines()],
        journal=[json.loads(v) for v in (DIRECTORY / 'construction-breadth-v2-journal.jsonl').read_text().splitlines()])


def rebind_record(value, index):
    """Preserve saved receipt associations so corruptions reach the audit."""
    row = value['capture']['records'][index]
    original = [e['record'] for e in value['prior'] if e['type'] == 'record'][index]
    original.update(input=copy.deepcopy(row['input']), result=copy.deepcopy(row['result']))
    row['inherited_record_sha256'] = digest(original)
    for collection in (value['prior'], value['capture']['inherited_events']):
        for event in collection:
            if event.get('index') == 2 * index and event.get('script') == 'evaluate_construction.py':
                event['input'] = copy.deepcopy(row['input'])
                if 'stdout' in event:
                    event['stdout'] = json.dumps(row['result'])
            if event.get('index') == 2 * index + 1 and event.get('script') == 'verify_construction_evaluation.py':
                event['input'] = dict(input=copy.deepcopy(row['input']), result=copy.deepcopy(row['result']))
    [e for e in value['journal'] if e['type'] == 'record'][index]['record'] = copy.deepcopy(row)


class ConstructionChallengeTests(unittest.TestCase):
    def invoke(self, action, value):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'input.json'
            path.write_text(json.dumps(value))
            return subprocess.run([sys.executable, str(ROOT / 'scripts/challenge_construction.py'), action, str(path)],
                                  capture_output=True, text=True, timeout=20)

    def test_original_third_and_rebound_false_primal(self):
        value = worked_packet()
        result = self.invoke('packet', value)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['lower'], '1/3')
        value['packet']['x'] = ['0']
        value['result']['packet_sha256'] = digest(value['packet'])
        self.assertNotEqual(self.invoke('packet', value).returncode, 0)

    def test_uncertified_gap_requires_feasible_primal(self):
        value = worked_packet()
        # Largest binary64 below 1/3, supplied as its exact rational bits.
        value['packet']['x'] = ['6004799503160661/18014398509481984']
        value['result'].update(status='Inconclusive', primal_feasible=False, upper=None, gap=None,
                               packet_sha256=digest(value['packet']))
        result = self.invoke('packet', value)
        self.assertEqual(result.returncode, 0, result.stderr)
        value['result']['gap'] = '0'
        self.assertNotEqual(self.invoke('packet', value).returncode, 0)

    def test_inconclusive_can_retain_two_certified_endpoints(self):
        value = worked_packet()
        value['packet']['x'] = ['1/2']
        value['result'].update(status='Inconclusive', upper='1/2', gap='1/6',
                               packet_sha256=digest(value['packet']))
        result = self.invoke('packet', value)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['authority'], 'None')

    def test_inconclusive_farkas_packet_publishes_no_primal_bound(self):
        value = worked_packet()
        value['packet'].update(claim='Infeasible', y=['0', '0'])
        value['result'].update(status='Inconclusive', lower=None, upper=None, gap=None,
            farkas_margin='0', packet_sha256=digest(value['packet']))
        result = self.invoke('packet', value)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_confidence_and_rational_corruptions_reject(self):
        value = worked_packet()
        for key, replacement in [('source_confidence', 'BoxCertified'), ('lower', '0')]:
            damaged = copy.deepcopy(value)
            damaged['result'][key] = replacement
            self.assertNotEqual(self.invoke('packet', damaged).returncode, 0)
        for replacement in ('nan', '1/0', '2/6'):
            damaged = copy.deepcopy(value)
            damaged['packet']['x'] = [replacement]
            damaged['result']['packet_sha256'] = digest(damaged['packet'])
            self.assertNotEqual(self.invoke('packet', damaged).returncode, 0)

    def test_box_requires_an_actual_declaration(self):
        value = worked_packet()
        value['packet']['confidence'] = 'Box'
        value['result'].update(source_confidence='Unsupported', packet_sha256=digest(value['packet']))
        self.assertNotEqual(self.invoke('packet', value).returncode, 0)

    def test_original_evidence_and_omitted_failed_work(self):
        value = saved_evidence()
        result = self.invoke('evidence', value)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['core_steps'], 34_398_974)
        value['capture']['inherited_events'].pop()
        self.assertNotEqual(self.invoke('evidence', value).returncode, 0)

    def test_operand_storage_summary_cannot_hide_actual_work(self):
        value = saved_evidence()
        value['capture']['summary']['peak_bits'] = 0
        self.assertNotEqual(self.invoke('evidence', value).returncode, 0)

    def test_reversed_phase_accounting_rejects_even_after_rebinding(self):
        value = saved_evidence()
        # Preserve every hash/stdout association to reach phase accounting.
        row = value['capture']['records'][0]
        ledger = row['result']['attempts'][0]['result']['ledger']
        ledger['phase_end_steps']['preparation'] = ledger['steps']
        rebind_record(value, 0)
        self.assertNotEqual(self.invoke('evidence', value).returncode, 0)

    def test_missing_phases_and_negative_storage_reject(self):
        for damage in ('missing-phases', 'negative-storage'):
            value = saved_evidence()
            ledger = value['capture']['records'][0]['result']['attempts'][0]['result']['ledger']
            if damage == 'missing-phases':
                ledger['phase_end_steps'] = {}
            else:
                ledger['scalar_slots'] = -1
            rebind_record(value, 0)
            self.assertNotEqual(self.invoke('evidence', value).returncode, 0)

    def test_gap_uses_the_declared_limit_and_primal_candidate(self):
        for key, replacement in [('gap_limit', '0'), ('primal_candidate', [(1.).hex(), (0.).hex(), (2.).hex(), (4.).hex()])]:
            value = saved_evidence()
            row = value['capture']['records'][1]
            request = row['input']['requests'][0]
            request[key] = replacement
            row['result']['input_sha256'] = digest(row['input'])
            row['result']['attempts'][0]['result']['request_sha256'] = digest(request)
            rebind_record(value, 1)
            self.assertNotEqual(self.invoke('evidence', value).returncode, 0)


if __name__ == '__main__':
    unittest.main()
