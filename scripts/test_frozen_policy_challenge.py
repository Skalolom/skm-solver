"""Ticket-44 regressions at the confirmed supplied-bit evidence seam."""
import copy
import lzma
import unittest
from fractions import Fraction as Q

from evaluate_frozen_policy_challenge import (
    ROOT, audit_handoff, challenge_blockers, graded_path_point, inventory)
from evaluate_ordering_equilibration import audit
from evaluate_signed_challenge import audit_retained_operation


class ReferenceTests(unittest.TestCase):
    def matrix(self):
        # A permuted, graded three-node signed path. Supplied-coordinate
        # solution [1,2,3]; these RHS literals are worked independently.
        return [{0: Q(-1), 1: Q(1, 2**23)},
                {0: Q(2**20), 2: Q(1, 2**23)},
                {0: Q(2**37), 1: Q(2**20), 2: Q(-1)}]

    def test_original_coordinate_reference_both_directions(self):
        for direction, rhs in [
            ('Normal', [Q(-1)+Q(1, 2**22), Q(2**20)+Q(3, 2**23), Q(2**37+2**21-3)]),
            ('Transpose', [Q(-1+2**21+3*2**37), Q(1, 2**23)+Q(3*2**20), Q(1, 2**22)-3])]:
            with self.subTest(direction=direction):
                self.assertEqual(graded_path_point(self.matrix(), rhs, direction), [Q(1), Q(2), Q(3)])

    def test_false_path_or_direction_cannot_supply_reference(self):
        for field in ('sign', 'grading', 'direction'):
            a = self.matrix()
            if field == 'sign':
                a[0][0] = Q(1)
            if field == 'grading':
                a[0][1] *= 2
            with self.subTest(field=field), self.assertRaises(AssertionError):
                graded_path_point(a, [Q(1)]*3, 'Invalid' if field == 'direction' else 'Normal')


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with lzma.open(ROOT/'docs/benchmarks/reusable-readiness-ordering-v1-2026-11-13.txt.xz', 'rt') as source:
            cls.lines = list(source)
        cls.data, _, cls.results = audit(cls.lines)

    def test_complete_frozen_identity_and_actual_inputs(self):
        import json
        from evaluate_frozen_policy_challenge import MANIFEST
        handoff = audit_handoff(self.data, self.lines)
        self.assertEqual(inventory(self.data, handoff), json.loads(MANIFEST.read_text()))

    def test_false_readiness_without_transcript_check(self):
        data = copy.deepcopy(self.data)
        key = next(k for k, r in data['S_EVENT'].items() if k[1] == 0 and r['outcome'] == 'Accepted')
        data['S_EVENT'][key]['proof_columns'] = 'none'
        with self.assertRaises((AssertionError, ValueError)):
            audit_retained_operation(data)

    def test_changed_original_bits_and_missing_inventory(self):
        for kind in ('matrix', 'rhs', 'missing'):
            data = copy.deepcopy(self.data)
            name = next(iter(data['S_SESSION']))
            if kind == 'matrix':
                data['S_MATRIX'][name]['entries'] = ''
            elif kind == 'rhs':
                data['S_REQUEST'][name, 1]['rhs'] = '0000000000000000'
            else:
                del data['S_SESSION'][name]
            with self.subTest(kind=kind), self.assertRaises(AssertionError):
                audit_handoff(data, self.lines)

    def test_false_blocker_support_or_candidate_is_rejected(self):
        key = next(k for k in self.results if 'connected-n128-w3-natural:' in k[0])
        data = copy.deepcopy(self.data)
        data['D_RESULT'][key]['candidate'] = ','.join(['0000000000000000']*128)
        with self.assertRaises(AssertionError):
            challenge_blockers(data, self.results)
        results = copy.deepcopy(self.results)
        key = next(k for k in results if 'connected-n256-w1-graded:' in k[0])
        results[key]['union'] = 'true'
        with self.assertRaises(AssertionError):
            challenge_blockers(self.data, results)


if __name__ == '__main__':
    unittest.main()
