"""Regressions at the approved original-model/result seam; no retained replay."""
import unittest
import copy
from typing import Any

from qualified_lp import check, supported_basis_request
from verify_qualified_lp import verify


class QualifiedLPTests(unittest.TestCase):
    def test_rounded_third_is_qualified_without_exact_bound_or_gap(self):
        model = dict(sense='min', offset=0., c=[1.], bounds=[[None, None]],
                     rows=[dict(a=[[0, 3.]], lower=1., upper=1.)], revision='H1')
        packet: dict[str, Any] = dict(claim='Qualified', revision='H1', mapping='Original',
                      x=[1/3], ray=[0.], multipliers={'row:0:equal': -1/3})
        result = check(model, packet)
        self.assertEqual(result['status'], 'OptimalWithinTolerances')
        self.assertIsNone(result['upper'])
        self.assertIsNone(result['gap'])
        result = check(model, packet, tolerances=[0., 1e-7, 1e-7])
        self.assertEqual(result['status'], 'NumericalFailure')

    def test_max_objective_offset_bound_signs_and_gap(self):
        model = dict(sense='max', offset=3., c=[2.], bounds=[[1., 2.]], rows=[], revision='H3')
        packet: dict[str, Any] = dict(claim='Qualified', revision='H3', mapping='Original', x=[2.], ray=[0.],
                      multipliers={'variable:0:lower': 0., 'variable:0:upper': 2.})
        result = check(model, packet)
        self.assertEqual(result['status'], 'OptimalWithinTolerances')
        self.assertEqual((result['lower'], result['upper'], result['gap']), (7., 7., 0.))
        packet['multipliers']['variable:0:upper'] = -2.
        self.assertEqual(check(model, packet)['status'], 'Invalid')

    def test_qualified_kkt_does_not_claim_original_optimality(self):
        model = dict(sense='min', offset=0., c=[2.**-30], bounds=[[None, None]],
                     rows=[], revision='H6')
        packet: dict[str, Any] = dict(claim='Qualified', revision='H6', mapping='Original', x=[0.], ray=[0.],
                      multipliers={})
        result = check(model, packet)
        self.assertEqual(result['status'], 'OptimalWithinTolerances')
        self.assertIsNone(result['lower'])
        self.assertIsNone(result['gap'])
        packet['claim'], packet['ray'] = 'Unbounded', [-1.]
        self.assertEqual(check(model, packet)['status'], 'UnboundedValidated')

    def test_limits_stale_state_and_invalid_confidence_do_not_grant_status(self):
        model = dict(sense='min', offset=0., c=[1.], bounds=[[0., None]], rows=[], revision='r1')
        packet: dict[str, Any] = dict(claim='Qualified', revision='r1', mapping='Original', x=[0.], ray=[0.],
                      multipliers={'variable:0:lower': 1.})
        self.assertEqual(check(model, packet, steps=0)['status'], 'ResourceLimit')
        timed = check(model, packet, seconds=0.)
        self.assertEqual(timed['termination'], 'TimeLimit')
        self.assertIsNone(timed['upper'])
        packet['revision'] = 'r0'
        self.assertEqual(check(model, packet)['status'], 'Invalid')
        packet['revision'] = 'r1'
        packet['declaration'] = {'kind': 'Box', 'coefficient_radii': [[0, 0, -1.]]}
        result = check(model, packet)
        self.assertEqual(result['status'], 'OptimalWithinTolerances')
        self.assertEqual(result['source_confidence'], 'Invalid')

    def test_subnormal_stationarity_and_infeasible_ray_start(self):
        t = 2.**-1074
        model = dict(sense='min', offset=0., c=[1.], bounds=[[None, None]],
                     rows=[dict(a=[[0, 3*t]], lower=t, upper=t)], revision='H2')
        packet: dict[str, Any] = dict(claim='Qualified', revision='H2', mapping='Original', x=[1/3], ray=[0.],
                      multipliers={'row:0:equal': -1.7976931348623157e308})
        self.assertEqual(check(model, packet)['status'], 'NumericalFailure')
        model = dict(sense='min', offset=0., c=[-1.], bounds=[[0., None]], rows=[], revision='H5')
        packet: dict[str, Any] = dict(claim='Unbounded', revision='H5', mapping='Original', x=[-1.], ray=[1.],
                      multipliers={'variable:0:lower': 0.})
        self.assertEqual(check(model, packet)['status'], 'NumericalFailure')

    def test_infeasibility_requires_zero_combined_coefficients(self):
        model = dict(sense='min', offset=0., c=[0.], bounds=[[1., 0.]], rows=[], revision='H4')
        packet: dict[str, Any] = dict(claim='Infeasible', revision='H4', mapping='Original', x=[0.], ray=[0.],
                      multipliers={'variable:0:lower': 1., 'variable:0:upper': 1.})
        self.assertEqual(check(model, packet)['status'], 'InfeasibleValidated')
        packet = copy.deepcopy(packet)
        packet['multipliers']['variable:0:upper'] = 1.+2.**-40
        self.assertEqual(check(model, packet)['status'], 'NumericalFailure')

    def test_independent_boundary_rejects_fabricated_gap_and_bound(self):
        model = dict(sense='min', offset=0., c=[2.**-30], bounds=[[None, None]], rows=[], revision='H6')
        packet: dict[str, Any] = dict(claim='Qualified', revision='H6', mapping='Original', x=[0.], ray=[0.], multipliers={})
        record = dict(model=model, packet=packet)
        result = check(model, packet)
        self.assertTrue(verify(record, result)['verified'])
        corrupt = copy.deepcopy(result)
        corrupt.update(lower=0., gap=0.)
        with self.assertRaises(AssertionError):
            verify(record, corrupt)

    def test_candidate_path_cannot_weaken_supported_basis_request(self):
        self.assertEqual(supported_basis_request(0., 1e-12)['status'], 'Invalid')
        self.assertEqual(supported_basis_request(1e-10, 0.)['status'], 'UnsupportedRequest')


if __name__ == '__main__':
    unittest.main()
