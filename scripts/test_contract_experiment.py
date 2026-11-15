"""Ticket 60 regressions at the agreed public evidence-validator boundary."""
import copy
import unittest

from evaluate_contract_experiment import validate_packet, validate_inventory, validate_ratio, validate_bound_packet, validate_summary, validate_annotations, validate_costs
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

    def test_public_annotations_cannot_upgrade_support_or_invent_a_unique_ratio(self):
        evidence = dict(requests=[dict(status='Tested', operational_supported=False,
                        source_confidence='Unknown/Unavailable; nominal diagnostics only')],
                        ratio_control=dict(step='0', leaving=[0, 1], authority='offline rational bound ratios'))
        validate_annotations(evidence)
        for field, value in [('operational_supported', True), ('source_confidence', 'Box/Supported')]:
            bad = copy.deepcopy(evidence)
            bad['requests'][0][field] = value
            with self.assertRaises(AssertionError):
                validate_annotations(bad)
        bad = copy.deepcopy(evidence)
        bad['ratio_control']['leaving'] = [0]
        with self.assertRaises(AssertionError):
            validate_annotations(bad)

    def test_rejects_false_cost_counts_timing_and_hard_memory_claims(self):
        costs = dict(worker_total_ns=10, supervisor_wall_ns=12, decode={'archive': dict(elapsed_ns=1)},
                     reference_basis_ns=1, reference_gate_validation_ns=1, gate_ns=1,
                     output_write_ns=1, unassigned_worker_ns=5,
                     numerical_new_counts=dict(solves=0, factors=0, corrections=0, inverse_proofs=0),
                     proposal_fill_entries=0, eta_payload_bytes=0, backend_lu_fill_bytes='Unavailable',
                     hard_memory_bound='Unavailable: sampling cannot exclude transient over-limit allocations',
                     worker_peak_rss_bytes=100, sampled_worker_rss_bytes=90, rss_samples=1,
                     sample_interval_seconds=.05, output_bytes=20,
                     enforcement='sampled resident memory, not a hard instantaneous allocation limit')
        validate_costs(costs)
        overrun = dict(costs)
        for field in ('worker_total_ns', 'unassigned_worker_ns', 'supervisor_wall_ns'):
            overrun[field] += 601_000_000_000
        with self.assertRaises(AssertionError):
            validate_costs(overrun)
        for field, value in [('gate_ns', -1), ('worker_total_ns', 9), ('supervisor_wall_ns', 9),
                             ('hard_memory_bound', 'Enforced'), ('eta_payload_bytes', 1),
                             ('numerical_new_counts', dict(solves=1, factors=0, corrections=0, inverse_proofs=0))]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                validate_costs(dict(costs, **{field: value}))


if __name__ == '__main__':
    unittest.main()
