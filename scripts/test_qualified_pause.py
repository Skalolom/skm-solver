"""Synthetic wrapper cancellation, not numerical or application evidence."""
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parent


class PauseTests(unittest.TestCase):
    def setUp(self):
        retained = os.environ.get('QUALIFIED_PAUSE_FIXTURE_OUTPUT')
        if retained:
            parent = pathlib.Path(retained).resolve()
            parent.mkdir(parents=True, exist_ok=True)
            self.root = pathlib.Path(tempfile.mkdtemp(prefix=self._testMethodName+'-', dir=parent))
        else:
            temporary = tempfile.TemporaryDirectory(prefix='qualified-pause-')
            self.addCleanup(temporary.cleanup)
            self.root = pathlib.Path(temporary.name)
        self.store = self.root/'investigation'
        self.prefix = self.root/'worker'

    def cli(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPTS/'investigation_control.py'),
                                 *map(str, args)], capture_output=True, text=True, timeout=10)
        with (self.root/'cli.jsonl').open('a') as output:
            output.write(json.dumps(dict(args=list(map(str, args)), returncode=result.returncode,
                                         stdout=result.stdout, stderr=result.stderr))+'\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def initialize(self):
        plan = dict(name='synthetic-pause-'+self.root.name,
                    limits=dict(max_actions=3, max_units=9, max_failures=3, wall_seconds=60),
                    actions=[dict(id='worker', stage='setup', mode='administrative', command=None,
                                  checks=[], depends_on=[], timeout_seconds=30, units=3)])
        path = self.root/'plan.json'
        path.write_text(json.dumps(plan))
        self.cli('init', self.store, path)

        def close_fixture():
            if self.cli('status', self.store)['closed'] is None:
                self.cli('close', self.store, '--disposition', 'owned synthetic fixture cleanup')
            state = self.cli('status', self.store)
            (self.root/'final-ledger.json').write_text(json.dumps(state, indent=2)+'\n')
        self.addCleanup(close_fixture)

    def command(self, code):
        return [sys.executable, str(SCRIPTS/'capture_qualified_work.py'), str(self.prefix),
                '--investigation', str(self.store), '--seconds', '20', '--',
                sys.executable, '-u', '-c', code]

    def test_interrupt_preserves_partial_capture_and_stops_worker(self):
        self.initialize()
        admission = self.cli('admit', self.store, 'worker', '--note', 'synthetic cancellation worker')
        prefix = self.prefix
        command = self.command(f'import sys; sys.path.insert(0, {str(SCRIPTS)!r}); '
                               'from qualified_budget import invocation; invocation("synthetic-pause"); '
                               'import os, time; '
                               'print(os.environ["QUALIFIED_EVAL_JOURNAL"], flush=True); '
                               'print("partial checkpoint", flush=True); time.sleep(15)')
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        def cleanup():
            if process.poll() is None:
                process.terminate()
            stdout, stderr = process.communicate(timeout=5)
            (self.root/'wrapper.stdout').write_text(stdout)
            (self.root/'wrapper.stderr').write_text(stderr)
        self.addCleanup(cleanup)
        assert process.stdout is not None
        announcement = json.loads(process.stdout.readline())
        (self.root/'announcement.json').write_text(json.dumps(announcement)+'\n')
        # Observe actual worker output before interruption; no guessed delay.
        deadline = time.monotonic()+5
        while b'partial checkpoint' not in pathlib.Path(str(prefix)+'.stdout').read_bytes():
            if time.monotonic() >= deadline:
                process.terminate()
                self.fail('worker never reached its partial checkpoint')
            time.sleep(.01)
        process.send_signal(signal.SIGTERM)
        stdout, stderr = process.communicate(timeout=5)
        self.assertEqual(process.returncode, 130, (stdout, stderr))
        receipt = json.loads(pathlib.Path(str(prefix)+'.receipt.json').read_text())
        self.assertIn('SIGTERM', receipt['interrupted'])
        self.assertEqual(receipt['admission_ordinal'], admission['ordinal'])
        self.assertIn(b'partial checkpoint', pathlib.Path(str(prefix)+'.stdout').read_bytes())
        self.assertIn(str(self.store/'invocations.jsonl'), pathlib.Path(str(prefix)+'.stdout').read_text())
        with self.assertRaises(ProcessLookupError):
            os.kill(announcement['child_pid'], 0)
        self.cli('complete', self.store, admission['ordinal'], '--outcome', 'interrupted',
                 '--note', 'SIGTERM receipt and direct-child cleanup observed')
        state = self.cli('status', self.store)
        self.assertEqual(receipt['investigation_identity'], state['identity'])
        journal = [json.loads(line) for line in (self.store/'invocations.jsonl').read_text().splitlines()]
        self.assertEqual([row['kind'] for row in journal], ['synthetic-pause'])
        self.assertEqual(state['attempts'][0]['state'], 'interrupted')
        self.assertEqual(state['remaining']['actions'], 2)
        self.assertEqual(state['remaining']['units'], 6)
        self.assertEqual(state['remaining']['failure_slots'], 2)

    def assert_refused(self, command):
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        (self.root/'refused.stdout').write_text(result.stdout)
        (self.root/'refused.stderr').write_text(result.stderr)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root/'forbidden').exists())
        self.assertFalse(pathlib.Path(str(self.prefix)+'.stdout').exists())
        self.assertFalse(pathlib.Path(str(self.prefix)+'.receipt.json').exists())
        return result

    def marker_command(self):
        return self.command(f'open({str(self.root/"forbidden")!r}, "w").write("launched")')

    def test_missing_explicit_store_refuses_before_worker_launch(self):
        command = self.marker_command()
        index = command.index('--investigation')
        del command[index:index+2]
        result = self.assert_refused(command)
        self.assertIn('--investigation', result.stderr)

    def test_missing_ledger_refuses_before_worker_launch(self):
        self.assert_refused(self.marker_command())
        self.assertFalse(self.store.exists())

    def test_missing_admission_refuses_before_worker_launch(self):
        self.initialize()
        result = self.assert_refused(self.marker_command())
        self.assertIn('no unique live administrative admission', result.stderr)
        self.assertEqual(self.cli('status', self.store)['attempts'], [])

    def test_closed_admission_refuses_before_worker_launch(self):
        self.initialize()
        self.cli('admit', self.store, 'worker', '--note', 'synthetic admission before closure')
        self.cli('close', self.store, '--disposition', 'synthetic closed fixture')
        result = self.assert_refused(self.marker_command())
        self.assertIn('no unique live administrative admission', result.stderr)
        state = self.cli('status', self.store)
        self.assertIsNotNone(state['closed'])
        self.assertEqual(len(state['attempts']), 1)
        self.assertEqual(state['remaining']['actions'], 2)
        self.assertEqual(state['remaining']['units'], 6)


if __name__ == '__main__':
    unittest.main()
