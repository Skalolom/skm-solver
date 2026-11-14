"""Ticket-54 regressions at the retained capture-validation boundary."""
import copy
import json
import unittest

from challenge_selected_policy import ROOT, read_lines
from freeze_retained_readiness import PREDECESSOR, SELECTED, audit_reuse, verify_selection


class ReuseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = read_lines(ROOT/'docs/benchmarks/selected-policy-challenge-ordering-v1-2026-11-14.txt.xz')

    def test_retained_initializations_include_zero_forward_refusals(self):
        result = audit_reuse(self.lines)
        self.assertEqual(result['sessions'], 1275)
        self.assertEqual(result['requests'], 8718)
        self.assertEqual(result['counts']['accepted_initializations'], 621)
        self.assertEqual(result['counts']['refused_initializations'], 654)
        self.assertEqual(result['counts']['accepted_initializations_without_answer'], 30)
        self.assertGreater(result['counts']['answers_after_failed_request'], 0)

    def test_changed_proofs_search_work_and_numerical_budgets_are_rejected(self):
        index = next(i for i, line in enumerate(self.lines)
                     if line.startswith('S_EVENT ') and ' op=1 ' in line and 'outcome=Accepted' in line)
        for field, value in [('order', '0'), ('proof_rows', '0000000000000000'),
                             ('proof_columns', '0000000000000000'), ('checks', '1'),
                             ('passes', '1'), ('orderings', '1'), ('raw', '8'),
                             ('corrections', '4'), ('refactors', '2'), ('revision', '1')]:
            changed = self.lines.copy()
            changed[index] = ' '.join(f'{field}={value}' if word.startswith(field+'=') else word
                                      for word in changed[index].split())+'\n'
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_reuse(changed)

    def test_missing_duplicate_and_refused_session_state_are_rejected(self):
        for prefix in ('S_SESSION ', 'S_MATRIX ', 'S_EVENT ', 'S_REQUEST ', 'S_END ', 'P_STORAGE '):
            index = next(i for i, line in enumerate(self.lines) if line.startswith(prefix))
            for changed in (self.lines[:index]+self.lines[index+1:], self.lines+[self.lines[index]]):
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                    audit_reuse(changed)
        index = next(i for i, line in enumerate(self.lines)
                     if line.startswith('P_STORAGE ') and 'stored=false' in line)
        changed = self.lines.copy()
        changed[index] = changed[index].replace('stored=false', 'stored=true')
        with self.assertRaises(AssertionError):
            audit_reuse(changed)


class SelectionTests(unittest.TestCase):
    def test_negative_selection_cannot_hide_adoption_losses_or_gate_changes(self):
        selected = json.loads((ROOT/SELECTED).read_text())
        predecessor = json.loads((ROOT/PREDECESSOR).read_text())
        self.assertTrue(all(not v for v in verify_selection(selected, predecessor).values()))
        for field, value in [('selected_policy', 'sparse-polynomial-signed-action-v1'),
                             ('operational_additions', 1), ('operational_losses', 1),
                             ('lp_engine_planning', True), ('source_changes', ['changed']),
                             ('numerical_corrections', ['added recovery']),
                             ('integration_affected_inputs', ['unreplayed']),
                             ('binary_sha256', 'changed')]:
            changed = copy.deepcopy(predecessor)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                verify_selection(selected, changed)


if __name__ == '__main__':
    unittest.main()
