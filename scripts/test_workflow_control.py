"""Synthetic public CLI regressions for prospective escalation and publication."""
import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

import investigation_control as control
import workflow_control as workflow

CLI = Path(__file__).with_name('workflow_control.py').resolve()


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        retained = os.environ.get('WORKFLOW_FIXTURE_OUTPUT')
        if retained:
            self.base = Path(retained).resolve() / self._testMethodName
            self.base.mkdir(parents=True)
        else:
            temporary = tempfile.TemporaryDirectory()
            self.addCleanup(temporary.cleanup)
            self.base = Path(temporary.name)
        self.root = self.base / 'investigation'
        self.calls = 0
        self.addCleanup(self.save_status)

    def save_status(self):
        if self.root.exists():
            (self.base / 'final-ledger.json').write_text(json.dumps(workflow.status(self.root), indent=2)+'\n')

    def init(self, *, timeout=20, failures=5, actions=15, wall=60):
        def action(name, depends=()):
            return dict(id=name, stage='publication' if name == 'publish' else 'checking',
                        mode='administrative', command=None, timeout_seconds=timeout,
                        units=1, depends_on=list(depends), checks=[])
        plan = dict(name='ticket89-synthetic', limits=dict(max_actions=actions,
                    max_failures=failures, max_units=20, wall_seconds=wall),
                    actions=[action('ordinary'), action('continuation'),
                             action('check', ['continuation']), action('publish', ['check'])])
        path = self.base / 'plan.json'
        path.write_text(json.dumps(plan))
        control.initialize(self.root, path)

    def cli(self, operation, ok=True, **options):
        args = [sys.executable, str(CLI), operation, str(self.root)]
        self.calls += 1
        for key, value in options.items():
            flag = '--'+key.replace('_','-')
            if isinstance(value, dict):
                path = self.base / f'{self.calls}-{key}.json'
                path.write_text(json.dumps(value))
                value = path
            args += [flag, str(value)]
        result = subprocess.run(args, capture_output=True, text=True, timeout=25)
        with (self.base / 'cli.jsonl').open('a') as stream:
            stream.write(json.dumps(dict(args=args, code=result.returncode,
                                        stdout=result.stdout, stderr=result.stderr))+'\n')
        self.assertEqual(result.returncode == 0, ok, result.stdout+result.stderr)
        return json.loads(result.stdout)

    def request(self, permission=None, work=None):
        return dict(permission=permission, work=work or [sys.executable,'-c',"print('synthetic work')"])

    def admit(self, action='ordinary', request=None, **options):
        return self.cli('admit', action=action, request=request or self.request(), **options)['token']

    def succeed(self, action):
        token = self.admit(action)
        self.cli('execute', token=token, phase='work')
        self.cli('complete', token=token)
        return token

    def test_success_requires_capture_bound_to_actual_operation(self):
        self.init()
        token = self.admit()
        operation = self.cli('start', token=token, phase='work')
        result = self.cli('receipt', operation_receipt=operation, ok=False)
        self.assertIn('capture', result['reason'])
        self.cli('complete', token=token, ok=False)

    def test_expired_gate_retains_first_stop_observation(self):
        self.init(timeout=.2)
        token = self.admit()
        time.sleep(.25)
        self.cli('start', token=token, phase='work', ok=False)
        refused_at = time.time()
        time.sleep(.05)
        state = self.cli('status')
        self.assertLessEqual(state['attempts'][0]['completed'], refused_at)
        self.assertIsNotNone(state['stopped'])

    def test_expired_missing_capture_preserves_stop_observation(self):
        self.init(timeout=.3)
        token = self.admit()
        operation = self.cli('start', token=token, phase='work')
        time.sleep(.35)
        self.cli('receipt', operation_receipt=operation, capture=self.base/'missing.stdout', ok=False)
        refused_at = time.time()
        time.sleep(.05)
        state = self.cli('status')
        self.assertLessEqual(state['attempts'][0]['completed'], refused_at)
        self.assertIsNotNone(state['stopped'])

    def test_changed_capture_cannot_certify_publication(self):
        self.init()
        token = self.admit()
        result = self.cli('execute', token=token, phase='work')
        Path(result['captures'][0]['path']).write_text('replaced after capture')
        refusal = self.cli('complete', token=token, ok=False)
        self.assertIn('capture', refusal['reason'])

    def test_timely_ordinary_and_separately_admitted_escalation_publish(self):
        self.init()
        ordinary = self.admit(request=self.request(work=[sys.executable,'-c','raise SystemExit(7)']))
        self.cli('execute', token=ordinary, phase='work', ok=False)
        self.cli('complete', token=ordinary, outcome='failed', ok=False)
        permission_marker = self.root / 'work' / 'permission-started'
        permission = [sys.executable, '-c', "from pathlib import Path; Path('permission-started').touch()"]
        token = self.admit('continuation', self.request(permission=permission), escalates=ordinary['ordinal'])
        self.assertFalse(permission_marker.exists())
        self.assertNotEqual(ordinary['ordinal'], token['ordinal'])
        self.cli('execute', token=token, phase='work', ok=False)
        self.cli('execute', token=token, phase='permission')
        self.cli('execute', token=token, phase='work')
        self.cli('complete', token=token)
        for action in ('check', 'publish'):
            following = self.admit(action)
            self.cli('execute', token=following, phase='work')
            self.cli('complete', token=following)
        state = self.cli('status')
        self.assertEqual([a['state'] for a in state['attempts']],
                         ['failed', 'succeeded', 'succeeded', 'succeeded'])
        self.assertEqual(state['remaining']['units'], 16)
        self.assertEqual(state['remaining']['actions'], 11)
        admission = next(e for e in state['events'] if e['kind'] == 'workflow_admission'
                         and e['attempt'] == token['ordinal'])
        permission_start = next(e for e in state['events'] if e['kind'] == 'phase_started'
                                and e['attempt'] == token['ordinal'])
        self.assertLess(admission['ordinal'], permission_start['ordinal'])

    def test_missing_admission_and_stale_tokens_start_no_worker(self):
        self.init()
        marker = self.root / 'work' / 'forbidden'
        reservation = control.reserve(self.root, 'ordinary', True, 'earlier command reservation only')
        identity = self.cli('status')['identity']
        missing = dict(identity=identity, ordinal=reservation['ordinal'], nonce='not-admitted')
        self.cli('execute', token=missing, phase='permission', ok=False)
        self.cli('execute', token=missing, phase='work', ok=False)
        control.administer(self.root, 'complete', reservation['ordinal'], 'failed', 'original failure')
        request = self.request(permission=[sys.executable, '-c', f"open({str(marker)!r},'w').write('started')"])
        token = self.admit('continuation', request, escalates=reservation['ordinal'])
        wrong = dict(token, nonce='wrong-attempt')
        self.cli('execute', token=wrong, phase='permission', ok=False)
        self.cli('complete', token=token, outcome='interrupted', ok=False)
        self.cli('execute', token=token, phase='permission', ok=False)
        self.assertFalse(marker.exists())
        state = self.cli('status')
        self.assertFalse(any(e['kind'] == 'phase_started' for e in state['events']))
        self.assertEqual(len(state['attempts']), 2)

    def test_pending_failed_and_changed_prerequisites_refuse_work(self):
        self.init()
        continuation = self.admit('continuation')
        self.cli('admit', action='check', request=self.request(), ok=False)
        self.cli('complete', token=continuation, outcome='failed', ok=False)
        self.cli('admit', action='check', request=self.request(), ok=False)
        self.succeed('continuation')
        marker = self.root / 'work' / 'forbidden'
        check = self.admit('check', self.request(work=[sys.executable, '-c',
                                   f"open({str(marker)!r},'w').write('started')"]))
        newer = self.admit('continuation')
        self.cli('execute', token=check, phase='work', ok=False)
        self.cli('complete', token=newer, outcome='failed', ok=False)
        self.cli('execute', token=check, phase='work', ok=False)
        self.succeed('continuation')
        self.cli('execute', token=check, phase='work', ok=False)
        self.cli('admit', action='publish', request=self.request(), ok=False)
        self.assertFalse(marker.exists())

    def test_concurrent_pending_failures_and_spent_failures_remain_charged(self):
        self.init(failures=1)
        pending = self.admit()
        refused = self.cli('admit', action='continuation', request=self.request(), ok=False)
        self.assertIn('failure', refused['reason'])
        state = self.cli('status')
        self.assertEqual(state['remaining']['failure_slots'], 0)
        self.cli('complete', token=pending, outcome='failed', ok=False)
        self.cli('admit', action='continuation', request=self.request(), escalates=pending['ordinal'], ok=False)
        self.assertEqual(self.cli('status')['remaining']['failure_slots'], 0)

    def test_action_exhaustion_and_closed_store_refuse_continuations(self):
        self.init(actions=1)
        ordinary = self.succeed('ordinary')
        self.cli('admit', action='continuation', request=self.request(), ok=False)
        control.administer(self.root, 'close', value='synthetic closed')
        self.cli('admit', action='continuation', request=self.request(), ok=False)
        self.cli('execute', token=ordinary, phase='work', ok=False)
        self.assertEqual(len(self.cli('status')['attempts']), 1)

    def test_late_operator_receipt_cannot_unlock_publication(self):
        self.init(timeout=10, wall=.5)
        token = self.admit('continuation')
        operation = self.cli('start', token=token, phase='work')
        capture = self.base / 'external.stdout'
        capture.write_text('synthetic external tool output')
        time.sleep(.55)
        late = self.cli('receipt', operation_receipt=operation, capture=capture, ok=False)
        self.assertEqual(late['outcome'], 'refused')
        self.cli('complete', token=token, ok=False)
        self.cli('admit', action='check', request=self.request(), ok=False)
        self.cli('admit', action='publish', request=self.request(), ok=False)
        state = self.cli('status')
        self.assertEqual(state['attempts'][0]['state'], 'timed_out')
        self.assertEqual(state['remaining']['units'], 19)
        self.assertTrue(any(e['kind'] == 'late_phase_receipt' for e in state['events']))

    def test_external_receipt_requires_matching_attempt_and_actual_capture(self):
        self.init()
        token = self.admit()
        operation = self.cli('start', token=token, phase='work')
        capture = self.base / 'operator.stdout'
        capture.write_text('synthetic operator tool result')
        wrong = dict(operation, token=dict(token, nonce='another-attempt'))
        self.cli('receipt', operation_receipt=wrong, capture=capture, ok=False)
        receipt = self.cli('receipt', operation_receipt=operation, capture=capture)
        self.assertEqual(receipt['measurement'], 'operator-attested')
        self.assertEqual(receipt['work_finished_at'], 'Unavailable')
        self.cli('receipt', operation_receipt=operation, capture=capture, ok=False)
        self.cli('complete', token=token)

    def test_failed_permission_never_starts_external_work(self):
        self.init()
        marker = self.root / 'work' / 'forbidden'
        token = self.admit(request=self.request(permission=[sys.executable,'-c','raise SystemExit(3)'],
                          work=[sys.executable,'-c',f"open({str(marker)!r},'w').write('started')"]))
        self.cli('execute', token=token, phase='permission', ok=False)
        self.cli('execute', token=token, phase='work', ok=False)
        self.cli('complete', token=token, ok=False)
        self.assertFalse(marker.exists())

    def test_terminal_publication_binds_actual_git_and_closed_ledger(self):
        output = self.base/'publication'
        demo = CLI.with_name('demonstrate_workflow_publication.py')
        result = subprocess.run([sys.executable, str(demo), str(output)],
                                capture_output=True, text=True, timeout=30)
        (self.base/'demo.stdout').write_text(result.stdout)
        (self.base/'demo.stderr').write_text(result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr)
        terminal = json.loads((output/'terminal-receipt.json').read_text())
        snapshot = json.loads((output/'committed-snapshot.json').read_text())
        final = json.loads((output/'final-ledger.json').read_text())
        self.assertEqual(snapshot['ledger']['attempts'][-1]['state'], 'reserved')
        self.assertEqual(final['attempts'][-1]['state'], 'succeeded')
        self.assertIsNotNone(final['closed'])
        self.assertLess(terminal['actual_work']['work_finished_at'], terminal['actual_completion']['completed'])
        self.assertLess(terminal['actual_work']['captured_at'], terminal['actual_completion']['completed'])
        self.assertEqual(terminal['git']['tracked_status'], '')
        self.assertEqual(terminal['final_ledger_sha256'], hashlib.sha256((output/'final-ledger.json').read_bytes()).hexdigest())
        show = subprocess.run(['git', '-C', str(output/'investigation/work'), 'show',
                               terminal['git']['commit']+':snapshot.json'],
                              capture_output=True, check=True)
        self.assertEqual(hashlib.sha256(show.stdout).hexdigest(), terminal['snapshot_sha256'])
        self.assertEqual(terminal['git_bundle_sha256'], hashlib.sha256((output/'publication.bundle').read_bytes()).hexdigest())
        self.assertEqual(final['remaining']['actions'], 0)
        self.assertEqual(final['remaining']['units'], 0)


if __name__ == '__main__':
    unittest.main()
