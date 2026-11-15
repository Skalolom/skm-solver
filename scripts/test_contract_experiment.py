"""Ticket 60 regressions at the agreed public evidence-validator boundary."""
import copy
import unittest

from evaluate_contract_experiment import validate_packet, validate_inventory, validate_ratio, validate_bound_packet, validate_summary
from contract_probe_gate import controls, gate


class EvidenceTests(unittest.TestCase):
    def test_rejects_false_zero_equality_even_with_rounded_zero_residual(self):
        model, packet = controls()['N']
        result = gate(model, packet)
        self.assertIn(result['status'], ('Inconclusive', 'ResourceLimit'))
        validate_packet(model, packet, result)
        changed = copy.deepcopy(result)
        changed['status'] = 'Optimal'
        with self.assertRaises(AssertionError):
            validate_packet(model, packet, changed)

    def test_rejects_missing_duplicate_identity_and_undercharged_work(self):
        row = dict(identity='original', inherited=dict(terms=100), gate=dict(terms=7),
                   combined_terms=107)
        validate_inventory([row], {'original': dict(terms=100)})
        for records in ([], [row, row], [dict(row, identity='changed')],
                        [dict(row, combined_terms=7)]):
            with self.subTest(records=records), self.assertRaises(AssertionError):
                validate_inventory(records, {'original': dict(terms=100)})

    def test_preserves_failed_budget_and_declarations(self):
        model, packet = controls()['P']
        for cap in (0, 40, 100):
            result = gate(model, packet, term_limit=cap)
            self.assertEqual(result['status'], 'ResourceLimit')
            validate_packet(model, packet, result, term_limit=cap)
            for field in ('terms', 'limit', 'slots_reserved'):
                bad = dict(result, **{field: result[field]+1})
                with self.subTest(cap=cap, field=field), self.assertRaises(AssertionError):
                    validate_packet(model, packet, bad, term_limit=cap)
        for field, value, status in [('revision', 'stale', 'Invalid'),
                                     ('confidence', 'Box', 'UnsupportedConfidence')]:
            changed = dict(packet, **{field: value})
            result = gate(model, changed)
            self.assertEqual(result['status'], status)
            validate_packet(model, changed, result)

    def test_rejects_direction_sign_missing_start_and_ratio_tie_claims(self):
        for name, field, value in [('P', 'y', [-1.]), ('U', 'd', [-1.]),
                                   ('U', 'x', [-1.])]:
            model, packet = controls()[name]
            changed = dict(packet, **{field: value})
            result = gate(model, changed)
            self.assertNotEqual(result['status'], packet['claim'])
            validate_packet(model, changed, result)
            with self.assertRaises(AssertionError):
                validate_packet(model, changed, dict(result, status=packet['claim']))
        model, packet = controls()['degenerate']
        validate_ratio(model, packet['x'], [-1.], dict(step='0', leaving=[0, 1]))
        for claim in (dict(step='1', leaving=[0]), dict(step='0', leaving=[0])):
            with self.assertRaises(AssertionError):
                validate_ratio(model, packet['x'], [-1.], claim)

    def test_rejects_changed_objective_omitted_bound_and_stale_packet(self):
        model, packet = controls()['P']
        record = dict(model=model, packet=packet, result=gate(model, packet))
        validate_bound_packet(record, model, packet)
        corruptions = []
        for change in ({'c': [-1.]}, {'rows': [], 'r': 0, 'z': 0}):
            bad = copy.deepcopy(record)
            bad['model'].update(change)
            corruptions.append(bad)
        bad = copy.deepcopy(record)
        bad['packet']['revision'] = 'stale'
        corruptions.append(bad)
        for bad in corruptions:
            with self.assertRaises(AssertionError):
                validate_bound_packet(bad, model, packet)

    def test_rejects_false_totals_and_erased_historical_declines(self):
        expected = dict(requested=2, tested=1, unavailable=1, original_declines=[{'identity': 'old'}])
        validate_summary(expected, expected)
        for changed in (dict(expected, tested=2), dict(expected, original_declines=[])):
            with self.assertRaises(AssertionError):
                validate_summary(changed, expected)


if __name__ == '__main__':
    unittest.main()
