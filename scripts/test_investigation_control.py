"""Controlled fixtures at ticket 76's public evidence-investigation CLI seam."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

CLI = Path(__file__).with_name('investigation_control.py')


class InvestigationControlTests(unittest.TestCase):
    def setUp(self):
        capture = os.environ.get('INVESTIGATION_FIXTURE_OUTPUT')
        if capture:
            self.root = Path(capture).resolve() / self._testMethodName
            self.root.mkdir(parents=True)  # Refuse overwriting fixture evidence.
        else:
            self.temp = tempfile.TemporaryDirectory()
            self.addCleanup(self.temp.cleanup)
            self.root = Path(self.temp.name)
        self.store = self.root / 'investigation'
        self.runners = 0
        def save_ledger():
            if (self.store / 'ledger.sqlite3').exists():
                (self.root / 'final-ledger.json').write_text(json.dumps(self.cli('status', self.store), indent=2))
        self.addCleanup(save_ledger)

    def cli(self, *args, ok=True, clock_step_seconds=None):
        started = time.monotonic_ns()
        command = [sys.executable, str(CLI), *map(str, args)]
        if clock_step_seconds is not None:
            # Mock only the OS clock boundary; run the real public CLI unchanged.
            wrapper = self.root / 'clock-boundary.py'
            wrapper.write_text("import runpy, time\n"
                               "original = time.time\ncalls = 0\n"
                               "def clock():\n    global calls\n    calls += 1\n"
                               f"    return original() + (0 if calls == 1 else {clock_step_seconds!r})\n"
                               "time.time = clock\n"
                               f"runpy.run_path({str(CLI.resolve())!r}, run_name='__main__')\n")
            command = [sys.executable, str(wrapper), *map(str, args)]
        result = subprocess.run(command,
                                capture_output=True, text=True, timeout=15)
        with (self.root / 'cli.jsonl').open('a') as stream:
            stream.write(json.dumps(dict(args=list(map(str, args)), exit_code=result.returncode,
                stdout=result.stdout, stderr=result.stderr, elapsed_ns=time.monotonic_ns() - started)) + '\n')
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return json.loads(result.stdout)

    def action(self, name, code="print('fixture')", **extra):
        return dict(dict(id=name, stage='import', command=[sys.executable, '-c', code],
                    timeout_seconds=2, units=1, depends_on=[],
                    checks=[dict(source='stdout', kind='nonempty')]), **extra)

    def init(self, actions, **limits):
        plan = self.root / 'plan.json'
        plan.write_text(json.dumps(dict(name='controlled-fixture',
            limits=dict(dict(max_actions=10, max_failures=2, max_units=10,
                             wall_seconds=30), **limits), actions=actions)))
        return self.cli('init', self.store, plan)

    def spawn(self, *actions):
        self.runners += 1
        prefix = self.root / f'runner-{self.runners}'
        child = subprocess.Popen([sys.executable, str(CLI), 'sequence', str(self.store),
                                  *actions], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        def cleanup():
            if child.poll() is None:
                child.terminate()
            stdout, stderr = child.communicate(timeout=5)
            prefix.with_suffix('.stdout').write_text(stdout)
            prefix.with_suffix('.stderr').write_text(stderr)
        self.addCleanup(cleanup)
        return child

    def wait_running(self, count):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            state = self.cli('status', self.store)
            if sum(a['state'] == 'running' for a in state['attempts']) == count:
                return state
            time.sleep(0.01)
        self.fail('fixture did not reach running state')

    def test_failure_ceiling_blocks_later_command_in_same_sequence(self):
        marker = self.root / 'forbidden'
        self.init([self.action('bad', 'raise SystemExit(1)'),
                   self.action('later', f"open({str(marker)!r}, 'w').write('started')")],
                  max_failures=1)
        result = self.cli('sequence', self.store, 'bad', 'later', ok=False)
        self.assertEqual([row['outcome'] for row in result['results']], ['failed', 'refused'])
        self.assertFalse(marker.exists())
        ledger = self.cli('status', self.store)
        self.assertEqual(len(ledger['attempts']), 1)
        self.assertEqual(ledger['remaining']['actions'], 9)
        self.assertEqual(ledger['remaining']['failure_slots'], 0)

    def test_overlapping_reservations_have_unique_ordinals_and_hold_allowance(self):
        code = "import time; print('partial', flush=True); time.sleep(1)"
        self.init([self.action('first', code), self.action('second', code)],
                  max_failures=3, max_actions=3)
        first = self.spawn('first')
        self.wait_running(1)
        second = self.spawn('second')
        state = self.wait_running(2)
        self.assertEqual([a['ordinal'] for a in state['attempts']], [1, 2])
        self.assertEqual(state['remaining']['failure_slots'], 1)
        self.cli('run', self.store, 'first', ok=False)
        for child in (first, second):
            child.communicate(timeout=5)
            self.assertEqual(child.returncode, 0)
        state = self.cli('status', self.store)
        self.assertEqual(len(state['attempts']), 2)
        self.assertEqual(state['remaining']['actions'], 1)
        self.assertEqual(state['remaining']['units'], 8)

    def test_interruption_keeps_partial_captures_and_charges_retry(self):
        self.init([self.action('slow', "import time; print('partial', flush=True); "
                               "print('diagnostic', file=__import__('sys').stderr, flush=True); "
                               "time.sleep(30)", timeout_seconds=10)], max_failures=3)
        runner = self.spawn('slow')
        state = self.wait_running(1)
        stdout = self.store / 'captures' / '000001.stdout'
        deadline = time.monotonic() + 5
        while (not stdout.exists() or not stdout.read_bytes()) and time.monotonic() < deadline:
            time.sleep(0.01)
        runner.send_signal(signal.SIGTERM)
        runner.communicate(timeout=5)
        ledger = self.cli('status', self.store)
        self.assertEqual(ledger['attempts'][0]['state'], 'interrupted')
        self.assertIn('partial', stdout.read_text())
        self.assertIn('diagnostic', stdout.with_suffix('.stderr').read_text())
        self.assertEqual(ledger['remaining']['actions'], 9)
        self.assertEqual(ledger['remaining']['failure_slots'], 2)
        with self.assertRaises(ProcessLookupError):
            os.kill(state['attempts'][0]['pid'], 0)

    def test_failed_import_and_extraction_block_dependents(self):
        marker = self.root / 'forbidden'
        self.init([self.action('import', 'raise SystemExit(1)'),
                   self.action('solve', f"open({str(marker)!r}, 'w').write('started')",
                               depends_on=['import']),
                   self.action('extract', 'raise SystemExit(1)'),
                   self.action('search', f"open({str(marker)!r}, 'w').write('started')",
                               depends_on=['extract'])], max_failures=4)
        result = self.cli('sequence', self.store, 'import', 'solve', 'extract', 'search', ok=False)
        self.assertEqual([r['outcome'] for r in result['results']],
                         ['failed', 'refused', 'failed', 'refused'])
        self.assertIn('dependency', result['results'][1]['reason'])
        self.assertFalse(marker.exists())
        self.assertEqual(len(self.cli('status', self.store)['attempts']), 2)

    def test_empty_http_and_unusable_checker_are_semantic_failures(self):
        self.init([self.action('http', 'pass', stage='acquisition'),
                   self.action('checker', 'print(\'{"usable": false}\')', stage='checking',
                               checks=[dict(source='stdout', kind='json', equals={'usable': True})])])
        self.cli('sequence', self.store, 'http', 'checker', ok=False)
        ledger = self.cli('status', self.store)
        self.assertEqual([a['state'] for a in ledger['attempts']], ['failed', 'failed'])
        self.assertEqual([a['exit_code'] for a in ledger['attempts']], [0, 0])
        self.assertEqual(ledger['remaining']['failure_slots'], 0)

    def test_administrative_reservation_retry_dispositions_and_closed_identity(self):
        self.init([self.action('web', command=None, checks=[], mode='administrative', stage='discovery'),
                   self.action('publish', stage='publication')], max_actions=3)
        first = self.cli('admit', self.store, 'web', '--note', 'external discovery reserved')
        self.assertEqual(first['ordinal'], 1)
        state = self.cli('status', self.store)
        self.assertEqual(state['remaining']['failure_slots'], 1)
        self.cli('complete', self.store, 1, '--outcome', 'failed', '--note', 'empty response')
        self.cli('disposition', self.store, 1, '--value', 'discarded', '--note', 'keep failed capture')
        second = self.cli('admit', self.store, 'web', '--note', 'permission escalated retry')
        self.assertEqual(second['ordinal'], 2)
        self.cli('disposition', self.store, 2, '--value', 'escalated', '--note', 'external permission')
        self.cli('complete', self.store, 2, '--outcome', 'succeeded', '--note', 'operator attests useful result')
        self.cli('run', self.store, 'publish')
        self.cli('close', self.store, '--disposition', 'fixture validation only')
        self.cli('run', self.store, 'publish', ok=False)
        self.cli('init', self.store, self.root / 'plan.json', ok=False)
        final = self.cli('status', self.store)
        self.assertEqual([a['ordinal'] for a in final['attempts']], [1, 2, 3])
        self.assertEqual(final['remaining']['actions'], 0)
        self.assertEqual(final['remaining']['units'], 7)
        self.assertEqual(final['remaining']['failure_slots'], 1)
        self.assertEqual(final['attempts'][0]['state'], 'failed')

    def test_administrative_deadline_late_success_stops_all_launches(self):
        marker = self.root / 'forbidden'
        self.init([self.action('review', command=None, checks=[], mode='administrative',
                               timeout_seconds=.2, units=3),
                   self.action('dependent', f"open({str(marker)!r}, 'w').write('started')",
                               depends_on=['review']), self.action('next')], max_failures=5)
        admission = self.cli('admit', self.store, 'review', '--note', 'external work reserved')
        time.sleep(.3)  # Synthetic external work exceeded its reservation deadline.
        late = self.cli('complete', self.store, 1, '--outcome', 'succeeded',
                        '--note', 'late synthetic receipt retained', ok=False)
        self.assertIn('deadline', late['reason'])
        result = self.cli('sequence', self.store, 'dependent', 'next', ok=False)
        self.assertEqual([a['outcome'] for a in result['results']], ['refused', 'refused'])
        self.assertFalse(marker.exists())
        self.cli('admit', self.store, 'review', '--note', 'escalation cannot reset stop', ok=False)
        state = self.cli('status', self.store)
        self.assertEqual(state['timing_contract'], 'reservation-to-completion-v2')
        self.assertEqual(state['attempts'][0]['state'], 'timed_out')
        self.assertEqual(state['attempts'][0]['reserved'], admission['reserved'])
        self.assertEqual(state['attempts'][0]['deadline'], admission['action_deadline'])
        self.assertEqual(state['remaining']['units'], 7)
        self.assertEqual(state['remaining']['failure_slots'], 4)
        self.assertTrue(state['stopped'])
        self.assertTrue(any(e['kind'] == 'late_attestation' and
                            'late synthetic receipt retained' in e['detail'] for e in state['events']))

    def test_administrative_deadline_pending_approval_blocks_publication_and_retry(self):
        marker = self.root / 'forbidden'
        self.init([self.action('approval', command=None, checks=[], mode='administrative',
                               timeout_seconds=.2),
                   self.action('publish', f"open({str(marker)!r}, 'w').write('started')",
                               stage='publication', depends_on=['approval']), self.action('next')],
                  max_failures=5)
        original = self.cli('status', self.store)
        self.cli('admit', self.store, 'approval', '--note', 'waiting for synthetic permission')
        time.sleep(.3)
        # Admission must discover expiry itself, without a preceding status/complete.
        self.cli('run', self.store, 'publish', ok=False)
        state = self.cli('status', self.store)
        self.assertEqual(state['attempts'][0]['state'], 'timed_out')
        self.assertTrue(state['stopped'])
        self.assertEqual(state['plan'], original['plan'])
        self.assertEqual(state['sha256'], original['sha256'])
        self.cli('disposition', self.store, 1, '--value', 'escalated', '--note', 'no added allowance')
        self.cli('admit', self.store, 'approval', '--note', 'retry must be refused', ok=False)
        self.cli('run', self.store, 'next', ok=False)
        self.cli('complete', self.store, 1, '--outcome', 'failed', '--note', 'no external tool started')
        self.cli('complete', self.store, 1, '--outcome', 'succeeded', '--note', 'duplicate', ok=False)
        self.cli('close', self.store, '--disposition', 'synthetic overdue approval stopped')
        final = self.cli('status', self.store)
        self.assertEqual(len(final['attempts']), 1)
        self.assertEqual(final['remaining']['units'], 9)
        self.assertEqual(sum(e['kind'] == 'deadline_observed' for e in final['events']), 1)
        self.assertFalse(marker.exists())

    def test_administrative_deadline_shared_wait_and_timely_path(self):
        self.init([self.action('approval', command=None, checks=[], mode='administrative',
                               timeout_seconds=10), self.action('publish', depends_on=['approval'])],
                  wall_seconds=.5, max_failures=5)
        admission = self.cli('admit', self.store, 'approval', '--note', 'shared deadline caps approval')
        self.assertLessEqual(admission['action_deadline'], time.time() + .5)
        time.sleep(.6)
        self.cli('complete', self.store, 1, '--outcome', 'succeeded', '--note', 'late approval', ok=False)
        self.cli('run', self.store, 'publish', ok=False)
        final = self.cli('status', self.store)
        self.assertEqual(final['remaining']['wall_seconds'], 0)
        self.assertEqual(final['attempts'][0]['state'], 'timed_out')
        self.assertEqual(len(final['attempts']), 1)

        # An independent timely fixture has a distinct identity, not a reset.
        (self.root / 'shared-plan.json').write_bytes((self.root / 'plan.json').read_bytes())
        self.store = self.root / 'timely-investigation'
        self.init([self.action('review', command=None, checks=[], mode='administrative',
                               timeout_seconds=5), self.action('publish', depends_on=['review'])])
        self.cli('admit', self.store, 'review', '--note', 'timely synthetic reservation')
        self.cli('complete', self.store, 1, '--outcome', 'succeeded', '--note', 'timely receipt')
        self.cli('run', self.store, 'publish')
        timely = self.cli('status', self.store)
        self.assertEqual([a['state'] for a in timely['attempts']], ['succeeded', 'succeeded'])
        self.assertIsNone(timely['stopped'])
        self.assertNotEqual(timely['identity'], final['identity'])
        (self.root / 'shared-deadline-ledger.json').write_text(json.dumps(final, indent=2))

    def test_administrative_deadline_conflicting_declarations_are_rejected(self):
        action = self.action('review', command=None, checks=[], mode='administrative')
        plan = dict(name='conflicting-fields', timing_contract='reservation-to-completion-v2',
                    limits=dict(max_actions=3, max_failures=3, max_units=3, wall_seconds=30),
                    actions=[action])
        path = self.root / 'plan.json'
        for field, value in [('approval_wait_seconds', 900), ('work_timeout_seconds', 300)]:
            with self.subTest(field=field):
                action[field] = value
                path.write_text(json.dumps(plan))
                self.cli('init', self.store, path, ok=False)
                self.assertFalse(self.store.exists())
                del action[field]
        plan['timing_contract'] = 'external-work-only'
        path.write_text(json.dumps(plan))
        self.cli('init', self.store, path, ok=False)
        self.assertFalse(self.store.exists())

    def test_administrative_deadline_crossed_during_completion_cannot_succeed(self):
        self.init([self.action('review', command=None, checks=[], mode='administrative',
                               timeout_seconds=.5), self.action('publish', depends_on=['review'])])
        self.cli('admit', self.store, 'review', '--note', 'reservation before clock boundary')
        self.cli('complete', self.store, 1, '--outcome', 'succeeded',
                 '--note', 'deadline crossed while recording completion',
                 clock_step_seconds=1, ok=False)
        self.cli('run', self.store, 'publish', ok=False)
        state = self.cli('status', self.store)
        self.assertEqual(state['attempts'][0]['state'], 'timed_out')
        self.assertGreaterEqual(state['attempts'][0]['completed'], state['attempts'][0]['deadline'])
        self.assertTrue(state['stopped'])
        self.assertEqual(len(state['attempts']), 1)

    def test_deadline_bounds_group_and_blocks_next_launch(self):
        marker = self.root / 'escaped-work'
        descendant = f"import time; time.sleep(.8); open({str(marker)!r}, 'w').write('escaped')"
        parent = f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', {descendant!r}]); print('partial', flush=True); time.sleep(30)"
        self.init([self.action('slow', parent, timeout_seconds=10), self.action('later')],
                  wall_seconds=0.4)
        started = time.monotonic()
        result = self.cli('sequence', self.store, 'slow', 'later', ok=False)
        self.assertLess(time.monotonic() - started, 2)
        self.assertEqual([a['outcome'] for a in result['results']], ['timed_out', 'refused'])
        time.sleep(0.9)
        self.assertFalse(marker.exists())
        ledger = self.cli('status', self.store)
        self.assertEqual(ledger['remaining']['wall_seconds'], 0)
        self.assertEqual(ledger['remaining']['units'], 9)

    def test_action_timeout_is_independent_of_investigation_deadline(self):
        self.init([self.action('slow', "import time; print('partial', flush=True); time.sleep(5)",
                               timeout_seconds=.15)])
        result = self.cli('run', self.store, 'slow', ok=False)
        self.assertEqual(result['results'][0]['outcome'], 'timed_out')
        self.assertGreater(self.cli('status', self.store)['remaining']['wall_seconds'], 20)

    def test_units_action_ceiling_and_failed_retries_never_refund(self):
        self.init([self.action('bad', 'raise SystemExit(1)', units=3),
                   self.action('good')], max_units=6, max_failures=5)
        self.cli('sequence', self.store, 'bad', 'bad', 'good', ok=False)
        ledger = self.cli('status', self.store)
        self.assertEqual([a['ordinal'] for a in ledger['attempts']], [1, 2])
        self.assertEqual(ledger['remaining']['units'], 0)
        self.assertEqual(ledger['remaining']['actions'], 8)
        self.cli('disposition', self.store, 1, '--value', 'corrected', '--note', 'retry is new work')
        self.assertEqual(self.cli('status', self.store)['remaining']['units'], 0)

    def test_rejects_unknown_declared_ceiling(self):
        self.init([self.action('good')])
        plan = json.loads((self.root / 'plan.json').read_text())
        plan['limits']['max_memory_bytes'] = 10000
        (self.root / 'other.json').write_text(json.dumps(plan))
        self.cli('init', self.root / 'other', self.root / 'other.json', ok=False)

    def test_pending_and_failed_new_prerequisite_invalidate_old_success(self):
        self.init([self.action('source', command=None, checks=[], mode='administrative'),
                   self.action('dependent', depends_on=['source'])], max_failures=3)
        self.cli('admit', self.store, 'source', '--note', 'first')
        self.cli('complete', self.store, 1, '--outcome', 'succeeded', '--note', 'operator attest')
        self.cli('admit', self.store, 'source', '--note', 'retry')
        self.cli('run', self.store, 'dependent', ok=False)
        self.cli('complete', self.store, 2, '--outcome', 'failed', '--note', 'failed retry')
        self.cli('run', self.store, 'dependent', ok=False)
        self.cli('admit', self.store, 'source', '--note', 'correction')
        self.cli('complete', self.store, 3, '--outcome', 'succeeded', '--note', 'corrected attest')
        self.cli('run', self.store, 'dependent')
        self.assertEqual(json.loads(self.cli('status', self.store)['attempts'][3]['dependencies']),
                         {'source': 3})

    def test_sigkill_leaves_reservation_charged_even_after_manual_child_cleanup(self):
        self.init([self.action('slow', 'import time; time.sleep(30)', timeout_seconds=10)],
                  max_failures=1)
        runner = self.spawn('slow')
        child_pid = self.wait_running(1)['attempts'][0]['pid']
        runner.kill()
        runner.communicate(timeout=5)
        # SIGKILL cannot be handled by the wrapper. Simulate recorded operator
        # cleanup while the known process-group identity is still current.
        os.killpg(child_pid, signal.SIGKILL)
        self.cli('run', self.store, 'slow', ok=False)
        self.cli('disposition', self.store, 1, '--value', 'interrupted',
                 '--note', 'operator killed original child group after runner SIGKILL')
        self.cli('close', self.store, '--disposition', 'unresolved interrupted reservation retained')
        ledger = self.cli('status', self.store)
        self.assertEqual(ledger['attempts'][0]['state'], 'running')
        self.assertEqual(ledger['remaining']['failure_slots'], 0)
        self.assertEqual(ledger['remaining']['actions'], 9)

    def test_close_cancels_running_group_and_refuses_sequence_tail(self):
        self.init([self.action('slow', 'import time; time.sleep(30)', timeout_seconds=10),
                   self.action('later')])
        runner = self.spawn('slow', 'later')
        self.wait_running(1)
        self.cli('close', self.store, '--disposition', 'cancel fixture')
        output, _ = runner.communicate(timeout=5)
        self.assertEqual([a['outcome'] for a in json.loads(output)['results']],
                         ['interrupted', 'refused'])
        self.assertEqual(len(self.cli('status', self.store)['attempts']), 1)

    def test_stale_files_and_capture_overwrite_are_refused_and_still_charged(self):
        self.init([self.action('write', "open('result.json', 'w').write('{\"valid\":true}')",
                               checks=[dict(source='result.json', kind='json', equals={'valid': True})]),
                   self.action('later')], max_failures=3)
        (self.store / 'work' / 'result.json').write_text('old result')
        self.cli('run', self.store, 'write', ok=False)
        self.assertEqual((self.store / 'work' / 'result.json').read_text(), 'old result')
        (self.store / 'captures' / '000002.stdout').write_text('preserve existing capture')
        self.cli('run', self.store, 'later', ok=False)
        self.assertEqual((self.store / 'captures' / '000002.stdout').read_text(), 'preserve existing capture')
        ledger = self.cli('status', self.store)
        self.assertEqual([a['state'] for a in ledger['attempts']], ['failed', 'failed'])
        self.assertEqual(ledger['remaining']['units'], 8)

    def test_declared_output_ownership_prevents_cross_action_races(self):
        # One action writes a result; another emits none. They must never be
        # admitted to validate the same result during overlapping execution.
        for first, second in [('shared.json', 'shared.json'), ('shared.json', 'SHARED.JSON'),
                              ('directory', 'directory/file'), ('caf\u00e9.json', 'cafe\u0301.json')]:
            with self.subTest(first=first, second=second):
                plan = dict(name='output-race', limits=dict(max_actions=4, max_failures=4,
                            max_units=4, wall_seconds=30), actions=[
                    self.action('writer', "import time; time.sleep(.1); open('shared.json','w').write('{\"valid\":true}')",
                                checks=[dict(source=first, kind='json', equals={'valid': True})]),
                    self.action('nonwriter', 'import time; time.sleep(.2)',
                                checks=[dict(source=second, kind='json', equals={'valid': True})])])
                path = self.root / 'race.json'
                path.write_text(json.dumps(plan))
                self.cli('init', self.store, path, ok=False)
                self.assertFalse(self.store.exists())


if __name__ == '__main__':
    unittest.main()
