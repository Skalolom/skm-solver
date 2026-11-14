"""Ticket 55 regressions at the established emitted-evidence boundary."""
import unittest

from challenge_selected_policy import ROOT, read_lines
from evaluate_sparse_safeguards import fields
from validate_retained_lifecycle import audit_transactions


class TransactionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive = read_lines(ROOT/'docs/benchmarks/selected-changing-basis-v1-2026-11-14.txt.xz')
        cls.lines = [line for line in archive if 'case=r0/order-change/Revised/Combined ' in line]
        cls.rollback = [line for line in archive if 'case=r0/rollback/Revised/Combined ' in line]

    def changed(self, prefix, field, value, condition=lambda row: True):
        lines = self.lines.copy()
        index = next(i for i, line in enumerate(lines)
                     if line.startswith(prefix+' ') and condition(line))
        lines[index] = ' '.join(f'{field}={value}' if word.startswith(field+'=') else word
                                for word in lines[index].split())+'\n'
        return lines

    def test_actual_column_commit_and_wrong_basis_proof(self):
        result = audit_transactions(self.lines)
        self.assertEqual(result['counts']['replace|Accepted'], 4)
        self.assertEqual(result['counts']['solve|Accepted'], 32)
        for prefix, field, value, condition in [
            ('S_COLUMN', 'values', '4000000000000000,3ff0000000000000', lambda _: True),
            ('S_EVENT', 'order', '0,1', lambda row: ' op=0 ' in row),
        ]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_transactions(self.changed(prefix, field, value, condition))

    def test_selected_accuracy_limits_cannot_be_loosened(self):
        for field, value in [('forward_limit', '1e-9'), ('forward_limit', '0'),
                             ('backward_limit', '1e-11'), ('backward_limit', '-1')]:
            with self.subTest(field=field, value=value), self.assertRaises(AssertionError):
                audit_transactions(self.changed('S_SESSION', field, value))

    def test_complete_operation_budgets_and_storage_reject_corruption(self):
        replacement = lambda row: ' kind=replace ' in row
        for prefix, field, value, condition in [
            ('S_EVENT', 'raw', '2', replacement),
            ('S_EVENT', 'refactors', '2', replacement),
            ('S_EVENT', 'lu', '2', replacement),
            ('S_EVENT', 'checks', '133', replacement),
            ('S_EVENT', 'passes', '129', replacement),
            ('S_EVENT', 'orderings', '3', replacement),
            ('S_EVENT', 'raw', '8', lambda row: ' kind=solve ' in row),
            ('S_EVENT', 'corrections', '4', lambda row: ' kind=solve ' in row),
            ('S_EVENT', 'checks', '1', lambda row: ' kind=solve ' in row),
            ('P_STORAGE', 'eta_entries', '999', lambda _: True),
        ]:
            with self.subTest(field=field, value=value), self.assertRaises(AssertionError):
                audit_transactions(self.changed(prefix, field, value, condition))

    def test_rejection_preserves_state_and_allows_both_directions(self):
        result = audit_transactions(self.rollback)
        self.assertGreater(result['counts']['replace|NumericalFailure'], 0)
        for direction in ('Normal', 'Transpose'):
            self.assertGreater(result['continuation_answers']['replace|'+direction], 0)
        original = self.lines
        self.lines = self.rollback
        try:
            for field, value in [('revision', '99'), ('after', '0'), ('order', '1,0')]:
                with self.subTest(field=field), self.assertRaises(AssertionError):
                    audit_transactions(self.changed('S_EVENT', field, value, lambda row:
                        ' kind=replace ' in row and ' outcome=NumericalFailure ' in row))
        finally:
            self.lines = original

    def test_missing_duplicate_and_orphan_transaction_records(self):
        for prefix in ('S_SESSION', 'S_MATRIX', 'S_COLUMN', 'S_EVENT', 'S_REQUEST', 'S_END', 'P_STORAGE'):
            index = next(i for i, line in enumerate(self.lines) if line.startswith(prefix+' '))
            for changed in (self.lines[:index]+self.lines[index+1:], self.lines+[self.lines[index]]):
                with self.subTest(prefix=prefix), self.assertRaises((AssertionError, KeyError)):
                    audit_transactions(changed)
        matrix = next(line for line in self.lines if line.startswith('S_MATRIX '))
        with self.assertRaises(AssertionError):
            audit_transactions(self.lines+[matrix.replace('revision='+fields(matrix)['revision'], 'revision=99')])


if __name__ == '__main__':
    unittest.main()
