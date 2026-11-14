"""Ticket 56 independent-reference and emitted-evidence regressions."""
import unittest
import os
import pathlib
import copy
import json

from challenge_retained_policy import EXTRA, audit_extra, check_point, verify_lifecycle_handoff
from challenge_selected_policy import ROOT, read_lines
from freeze_retained_readiness import FROZEN
from evaluate_sparse_safeguards import fields


class ReferenceTests(unittest.TestCase):
    def test_actual_directed_system_and_tighter_limits(self):
        a = [{1: 2.}, {0: 1., 1: -1.}]
        for direction, b in [('Normal', [6., -2.]), ('Transpose', [3., -1.])]:
            result = check_point(a, b, direction, [1., 3.], (1e-10, 1e-12), supported=True)
            self.assertEqual(result['point'], ['1', '3'])
            self.assertEqual(result['forward_error'], '0')
            with self.assertRaises(AssertionError):
                check_point(a, b, direction, [1., 2.], (1e-10, 1e-12), supported=True)
            with self.assertRaises(AssertionError):
                check_point(a, b, direction, [1.+2.**-40, 3.], (1e-10, 0.), supported=True)


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = read_lines(pathlib.Path(os.environ.get('RETAINED_POLICY_EVIDENCE', EXTRA)))

    def change(self, prefix, field, value, predicate=lambda row: True):
        lines = self.lines.copy()
        index = next(i for i, line in enumerate(lines)
                     if line.startswith(prefix+' ') and predicate(fields(line)))
        lines[index] = ' '.join(f'{field}={value}' if word.startswith(field+'=') else word
                                for word in lines[index].split())+'\n'
        return lines

    def test_discarded_diagnostic_solves_cannot_be_hidden(self):
        with self.assertRaises(AssertionError):
            audit_extra(self.change('K_WORK', 'raw', '0', lambda row: int(row['steps']) > 0))

    def test_changed_platform_is_rejected(self):
        changed = self.lines.copy()
        metadata = json.loads(changed[0].split(' ', 1)[1])
        metadata['platform'] = 'different platform'
        changed[0] = 'T56_METADATA '+json.dumps(metadata)+'\n'
        with self.assertRaises(AssertionError):
            audit_extra(changed)

    def test_readiness_of_sessions_without_answers_and_false_bounds(self):
        zeros = ','.join(['0000000000000000']*73)
        for prefix, field, value, predicate in [
            ('S_EVENT', 'proof_columns', zeros, lambda r: 'asymmetric-arrow-n73:b0:zero-backward/' in r['case'] and r['op'] == '0'),
            ('S_REQUEST', 'bounds', zeros, lambda r: 'asymmetric-arrow-n73:b0:nominal/' in r['case'] and r['op'] == '1'),
            ('S_REQUEST', 'beta', '0', lambda _: True),
        ]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_extra(self.change(prefix, field, value, predicate))

    def test_shared_failed_work_and_separate_research_budgets(self):
        for prefix, field, value in [('S_EVENT', 'raw', '8'), ('S_EVENT', 'corrections', '4'),
                                     ('S_EVENT', 'refactors', '2'), ('S_EVENT', 'checks', '133'),
                                     ('S_EVENT', 'exhaustive', '1'), ('K_WORK', 'raw', '6'),
                                     ('D_RESULT', 'fill', '9999999'), ('D_RESULT', 'terms', '9999999'),
                                     ('D_RESULT', 'heap_peak', '9999999')]:
            with self.subTest(prefix=prefix, field=field), self.assertRaises(AssertionError):
                audit_extra(self.change(prefix, field, value))

    def test_missing_duplicate_and_orphan_evidence(self):
        for prefix in ('T56_METADATA ', 'T56_PROCESS ', 'S_SESSION ', 'S_MATRIX ', 'S_EVENT ',
                       'S_REQUEST ', 'S_END ', 'P_STORAGE ', 'K_WORK ', 'K_STEP ', 'D_RESULT '):
            index = next(i for i, line in enumerate(self.lines) if line.startswith(prefix))
            for changed in (self.lines[:index]+self.lines[index+1:], self.lines+[self.lines[index]]):
                with self.subTest(prefix=prefix), self.assertRaises((AssertionError, KeyError)):
                    audit_extra(changed)


class HandoffTests(unittest.TestCase):
    def test_every_difference_category_and_all_affected_inputs_remain_explicit(self):
        handoff = json.loads((ROOT/'docs/benchmarks/retained-changing-basis-replay-v1.json').read_text())
        frozen = json.loads(FROZEN.read_text())
        verify_lifecycle_handoff(handoff, frozen)
        for field, value in [('differences_from_ticket54', {}), ('affected_original_cases', ['unreplayed']),
                             ('numerical_corrections', ['changed']), ('operational_additions', 1),
                             ('lp_engine_planning', True), ('binary_sha256', 'different')]:
            changed = copy.deepcopy(handoff)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                verify_lifecycle_handoff(changed, frozen)


if __name__ == '__main__':
    unittest.main()
