"""Checks at the integrated capture/evaluator seam approved by the user."""
import os
import unittest
from evaluate_readiness import Matrix, exact_metrics, Corpus, trial_schedule, validate_trial_inventory


class ReadinessInventoryTests(unittest.TestCase):
    def test_missing_and_duplicated_repeated_trials_are_rejected(self):
        schedule = trial_schedule()
        self.assertEqual(len(schedule), 28)
        self.assertEqual([r['cap'] for r in schedule[:4]], [1, 4, 8, 16])
        self.assertEqual([r['cap'] for r in schedule[4:8]], [4, 8, 16, 1])
        self.assertEqual(sum(r['phase'] == 'warmup' for r in schedule), 8)
        validate_trial_inventory(schedule)
        with self.assertRaises(AssertionError): validate_trial_inventory(schedule[:-1])
        with self.assertRaises(AssertionError): validate_trial_inventory(schedule+[schedule[0]])


@unittest.skipUnless(os.environ.get('READINESS_EVIDENCE'), 'provide READINESS_EVIDENCE capture')
class ReadinessEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines=[];inside=False
        with open(os.environ['READINESS_EVIDENCE']) as source:
            for line in source:
                if line.startswith('READINESS_BEGIN '):inside=True;continue
                if line.startswith('READINESS_END '):break
                if inside:cls.lines.append(line)

    def test_missing_actual_matrix_is_rejected(self):
        index=next(i for i,l in enumerate(self.lines) if l.startswith('R_MATRIX '))
        with self.assertRaises(AssertionError):Corpus(self.lines[:index]+self.lines[index+1:])

    def test_missing_diagnostics_and_outcomes_are_rejected(self):
        for prefix in ['R_SESSION','R_EVENT','R_REQUEST','R_COLUMN','R_END','R_STEP','R_SEARCH','R_DETAIL','R_ROUNDING','R_SETUP']:
            with self.subTest(prefix=prefix):
                index=next(i for i,l in enumerate(self.lines) if l.startswith(prefix+' '))
                with self.assertRaises(AssertionError):Corpus(self.lines[:index]+self.lines[index+1:])
        event=next(l for l in self.lines if l.startswith('R_EVENT '))
        with self.assertRaises(AssertionError):Corpus(self.lines+[event])

    def test_exhaustive_operational_probe_and_excess_work_are_rejected(self):
        index=next(i for i,l in enumerate(self.lines) if l.startswith('R_EVENT ') and 'mode=Supported' in l)
        for change in ['raw=1','exhaustive=1','corrections=4','refactors=2']:
            with self.subTest(change=change):
                field=change.split('=')[0]
                row=' '.join(change if w.startswith(field+'=') else w for w in self.lines[index].split())+'\n'
                with self.assertRaises(AssertionError):Corpus(self.lines[:index]+[row]+self.lines[index+1:])

    def test_corrupted_answer_and_sensitivity_are_rejected(self):
        corpus=Corpus(self.lines)
        key=next(k for k,r in corpus.requests.items() if r['mode']=='Supported' and r['pattern']=='RhsBox' and r['values']!='none')
        request=corpus.requests[key];event=corpus.events[key];session=corpus.sessions[key[:2]]
        matrix=Matrix(corpus.matrices[key[:2]+(int(event['revision']),)])
        self.assertEqual(exact_metrics(matrix,request,session,'Accepted')['accuracy'],'Verified')
        for field in ['values','variation']:
            with self.subTest(field=field):
                bad=dict(request);bad[field]=','.join(['0000000000000000']*int(session['n']))
                with self.assertRaises(AssertionError):exact_metrics(matrix,bad,session,'Accepted')


if __name__ == '__main__': unittest.main()
