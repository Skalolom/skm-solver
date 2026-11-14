"""Ticket 57 regressions at the user-confirmed lifecycle evidence seam."""
import json
import unittest

from assess_retained_costs import costs
from challenge_selected_policy import ROOT, read_lines
from evaluate_sparse_safeguards import fields


class CompleteCostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = read_lines(ROOT/'docs/benchmarks/selected-changing-basis-v1-2026-11-14.txt.xz')

    def test_confidence_time_is_inside_complete_request_wall(self):
        changed = self.lines.copy()
        index = next(i for i, line in enumerate(changed) if line.startswith('S_REQUEST '))
        row = fields(changed[index])
        event = next(fields(line) for line in changed if line.startswith('S_EVENT ')
                     and fields(line)['case'] == row['case'] and fields(line)['op'] == row['op'])
        changed[index] = changed[index].replace('input_ns='+row['input_ns'],
                                               'input_ns='+str(int(event['wall_ns'])+1))
        with self.assertRaises(AssertionError):
            costs(changed)

    def test_complete_cohorts_include_failed_work_and_recorded_payload(self):
        result = costs(self.lines)
        self.assertEqual(result['transactions']['events'], 31488)
        self.assertEqual(result['counts']['r1|Combined|cap8']['solve|NumericalFailure'], 1092)
        self.assertEqual(result['counts']['r1|Combined|cap8']['solve|Unavailable'], 72)
        self.assertEqual(result['counts']['r1|Combined|cap1']['solve|Unavailable'], 0)
        failed_raw = sum(v['raw'] for k, v in result['work_totals'].items()
                         if k.endswith('|NumericalFailure'))
        self.assertEqual(failed_raw, 24174)
        self.assertEqual(result['observed_storage_maxima']['simultaneous_recorded_bytes'], 172464)
        self.assertEqual(result['process_resource']['peak_rss_bytes'], 13844480)
        self.assertEqual(result['unassigned_process_wall_ns'], 1844877050)
        self.assertEqual(result['diagnostic_costs']['count'], 6)

    def test_failed_operations_cannot_be_dropped_or_duplicated(self):
        index = next(i for i, line in enumerate(self.lines)
                     if line.startswith('S_EVENT ') and 'outcome=NumericalFailure' in line)
        for changed in (self.lines[:index]+self.lines[index+1:], self.lines+[self.lines[index]]):
            with self.subTest(records=len(changed)), self.assertRaises((AssertionError, KeyError)):
                costs(changed)

    def test_timing_and_process_resource_corruption(self):
        for prefix, field, value in [('S_EVENT ', 'wall_ns', '-1'),
                                     ('S_SESSION ', 'cap', '4')]:
            changed = self.lines.copy()
            index = next(i for i, line in enumerate(changed) if line.startswith(prefix))
            original = fields(changed[index])[field]
            changed[index] = changed[index].replace(field+'='+original, field+'='+value)
            with self.subTest(field=field), self.assertRaises(AssertionError):
                costs(changed)
        index = next(i for i, line in enumerate(self.lines) if line.startswith('PROCESS_RESOURCE '))
        for field, value in [('peak_rss_bytes', 0), ('process_wall_ns', 1), ('exit_code', 1)]:
            changed = self.lines.copy()
            resource = json.loads(changed[index].split(' ', 1)[1])
            resource[field] = value
            changed[index] = 'PROCESS_RESOURCE '+json.dumps(resource)+'\n'
            with self.subTest(field=field), self.assertRaises(AssertionError):
                costs(changed)


if __name__ == '__main__':
    unittest.main()
