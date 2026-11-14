"""Ticket-50 regressions at the confirmed offline capture-validation seam."""
import pathlib
import unittest

from challenge_selected_policy import ROOT, audit_additions, read_lines


class CaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        path = pathlib.Path(os.environ.get('SELECTED_EVIDENCE', str(ROOT /
            'docs/benchmarks/selected-policy-challenge-additions-v1-2026-11-14.txt.xz')))
        cls.lines = read_lines(path)

    def change(self, prefix, field, value, predicate=lambda row: True, repeated=True):
        from evaluate_sparse_safeguards import fields
        lines = self.lines.copy()
        i = next(i for i, line in enumerate(lines)
                 if line.startswith(prefix+' ') and predicate(fields(line)))
        original = fields(lines[i])
        for j, line in enumerate(lines):
            if not line.startswith(prefix+' '):
                continue
            row = fields(line)
            if j != i and not (repeated and row['case'][3:] == original['case'][3:]
                               and row.get('op') == original.get('op')):
                continue
            lines[j] = ' '.join(f'{field}={value}' if word.startswith(field+'=') else word
                                for word in line.split())+'\n'
        return lines

    def test_hidden_or_exceeded_work_is_rejected_without_hash_authority(self):
        audit_additions(self.lines)
        for prefix, field, value in [('S_EVENT', 'raw', '8'), ('S_EVENT', 'checks', '133'),
                                     ('S_EVENT', 'exhaustive', '1'), ('K_WORK', 'raw', '6')]:
            with self.subTest(field=field, prefix=prefix), self.assertRaises(AssertionError):
                audit_additions(self.change(prefix, field, value))

    def test_changed_failed_operation_between_rounds_is_rejected(self):
        changed = self.change('S_EVENT', 'trigger', 'Invented',
                              lambda r: r['outcome'] == 'NumericalFailure', repeated=False)
        with self.assertRaises(AssertionError):
            audit_additions(changed)

    def test_unknown_confidence_cannot_claim_a_box_contraction(self):
        with self.assertRaises(AssertionError):
            audit_additions(self.change('S_REQUEST', 'beta', '0'))

    def test_false_original_bounds_answers_and_directional_readiness(self):
        zeros = ','.join(['0000000000000000']*19)
        for field in ('values', 'bounds'):
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_additions(self.change('S_REQUEST', field, zeros))
        # Accepted zero-backward sessions have no returned point; their two
        # reusable proofs still need independent mathematical validation.
        with self.assertRaises(AssertionError):
            audit_additions(self.change('S_EVENT', 'proof_columns', zeros,
                lambda r: 'dominant-band:b0:zero-backward/' in r['case'] and r['op'] == '0'))

    def test_research_fill_and_storage_are_separate_charged_budgets(self):
        for field in ('fill', 'terms', 'heap_peak'):
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_additions(self.change('D_RESULT', field, '999999999'))

    def test_missing_duplicate_truncated_and_orphan_records_are_rejected(self):
        suffix = 'dominant-band:b0:nominal/Revised/chain op=1 '
        missing_in_every_round = [line for line in self.lines if not
            (line.startswith('S_REQUEST ') and suffix in line)]
        with self.assertRaises(AssertionError):
            audit_additions(missing_in_every_round)
        for prefix in ('METADATA ', 'PROCESS_RESOURCE ', 'S_SESSION ', 'S_MATRIX ',
                       'S_EVENT ', 'S_REQUEST ', 'S_END ', 'P_STORAGE ', 'K_WORK ', 'D_RESULT '):
            i = next(i for i, line in enumerate(self.lines) if line.startswith(prefix))
            for changed in (self.lines[:i]+self.lines[i+1:], self.lines+[self.lines[i]], self.lines[:i]):
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                    audit_additions(changed)


if __name__ == '__main__':
    unittest.main()
