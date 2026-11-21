#!/usr/bin/env python3
"""Attempt-bound permission/work mediation over investigation_control's v2 ledgers.

Only calls through this CLI are mediated. External operations remain attestations.
"""
import argparse
from contextlib import ExitStack, closing, contextmanager
import hashlib
import json
from pathlib import Path
import signal
import sqlite3
import subprocess
import time
import uuid

import investigation_control as control


@contextmanager
def gate_transaction(root):
    """Persist observed stops/refusals even when the requested operation fails."""
    failure = None
    with control.transaction(root) as db:
        try:
            yield db
        except (ValueError, OSError, KeyError, TypeError) as exc:
            control.event(db, None, 'workflow_refused', dict(reason=str(exc)))
            failure = exc
    if failure is not None:
        raise failure


def status(root):
    with control.transaction(root) as db:
        state = control.observe_deadlines_and_snapshot(db)
        state['events'] = [dict(row) for row in db.execute('SELECT * FROM events ORDER BY ordinal')]
        return state


def admit(root, action_id, request, escalates=None):
    if set(request) != {'permission', 'work'}:
        raise ValueError('declare permission and work argv (permission may be null)')
    for phase, argv in request.items():
        if phase == 'permission' and argv is None:
            continue
        if not isinstance(argv, list) or not argv or any(not isinstance(s, str) or not s for s in argv):
            raise ValueError('operations must be nonempty argv lists')
    # Validate the escalation origin before spending a new admission. No old
    # reservation is reused, no old outcome/charge is edited.
    if escalates is not None:
        state = status(root)
        origin = next((a for a in state['attempts'] if a['ordinal'] == escalates), None)
        if origin is None or origin['state'] not in {'failed', 'interrupted'}:
            raise ValueError('escalation requires an actual failed/interrupted origin')
    receipt = control.reserve(root, action_id, administrative=True,
                              note='prospective workflow admission')
    if receipt['outcome'] == 'refused':
        return receipt
    with control.transaction(root) as db:
        state = control.observe_deadlines_and_snapshot(db)
        token = dict(identity=state['identity'], ordinal=receipt['ordinal'], nonce=str(uuid.uuid4()))
        control.event(db, receipt['ordinal'], 'workflow_admission',
                      dict(token=token, request=request, escalates=escalates))
    return dict(outcome='admitted', token=token, reservation=receipt)


def context(db, token):
    if not isinstance(token, dict) or set(token) != {'identity', 'ordinal', 'nonce'}:
        raise ValueError('provide the complete attempt-bound admission token')
    state = control.observe_deadlines_and_snapshot(db)
    if state['closed'] is not None or state.get('stopped') is not None:
        raise ValueError('investigation closed or stopped')
    if state['remaining']['wall_seconds'] <= 0:
        raise ValueError('shared deadline reached')
    if token.get('identity') != state['identity']:
        raise ValueError('wrong investigation identity')
    attempt = next((a for a in state['attempts'] if a['ordinal'] == token.get('ordinal')), None)
    if attempt is None or attempt['state'] not in control.PENDING:
        raise ValueError('missing, stale or completed admission')
    rows = [dict(row) for row in db.execute('SELECT * FROM events WHERE attempt=? ORDER BY ordinal',
                                           (attempt['ordinal'],))]
    admission = next((json.loads(e['detail']) for e in rows if e['kind'] == 'workflow_admission'), None)
    if admission is None or admission['token'] != token:
        raise ValueError('missing or mismatched attempt-bound workflow admission')
    latest = next(a for a in reversed(state['attempts']) if a['action'] == attempt['action'])
    if latest['ordinal'] != attempt['ordinal']:
        raise ValueError('stale admission')
    action = next(a for a in state['plan']['actions'] if a['id'] == attempt['action'])
    if control.dependencies(state, action) != json.loads(attempt['dependencies']):
        raise ValueError('prerequisite changed since admission')
    if time.time() >= attempt['deadline'] or time.monotonic() >= attempt['deadline_monotonic']:
        raise ValueError('action deadline reached')
    return state, attempt, rows, admission


def phase_ready(rows, admission, phase):
    if phase not in {'permission', 'work'} or admission['request'][phase] is None:
        raise ValueError('phase is not declared')
    if any(e['kind'] == 'phase_started' and json.loads(e['detail'])['phase'] == phase for e in rows):
        raise ValueError('phase already started; no automatic retries')
    if phase == 'work' and admission['request']['permission'] is not None:
        permission = [json.loads(e['detail']) for e in rows if e['kind'] == 'phase_completed'
                      and json.loads(e['detail'])['phase'] == 'permission']
        if not permission or permission[-1]['outcome'] != 'succeeded':
            raise ValueError('permission has no timely successful receipt')


def start(root, token, phase, launch=None):
    with gate_transaction(root) as db:
        _, attempt, rows, admission = context(db, token)
        phase_ready(rows, admission, phase)
        operation = dict(token=token, phase=phase, operation_id=str(uuid.uuid4()),
                         started=time.time(), started_monotonic=time.monotonic(),
                         command=admission['request'][phase])
        # Mediated launch happens under the same lock as the final gate. For
        # operator tools, this event is only a prospective authorization receipt.
        if launch is not None:
            launch(operation['command'])
        control.event(db, token['ordinal'], 'phase_started', operation)
        return dict(operation, deadline=attempt['deadline'],
                    deadline_monotonic=attempt['deadline_monotonic'])


def record(root, operation, outcome, captures, measurement='operator-attested',
           work_finished_at='Unavailable'):
    if outcome not in {'succeeded', 'failed', 'interrupted'}:
        raise ValueError('unsupported receipt outcome')
    if not captures:
        raise ValueError('at least one actual capture is required')
    token = operation['token']
    with gate_transaction(root) as db:
        state = control.observe_deadlines_and_snapshot(db)
        rows = [dict(row) for row in db.execute('SELECT * FROM events WHERE attempt=? ORDER BY ordinal',
                                               (token['ordinal'],))]
        started = next((json.loads(e['detail']) for e in rows if e['kind'] == 'phase_started'
                        and json.loads(e['detail'])['operation_id'] == operation['operation_id']), None)
        if started is None or any(started.get(k) != operation.get(k) for k in started):
            raise ValueError('receipt does not bind the actual admitted operation')
        if any(e['kind'] in {'phase_completed', 'late_phase_receipt'} and
               json.loads(e['detail'])['operation_id'] == operation['operation_id'] for e in rows):
            raise ValueError('operation receipt already recorded')
        hashes = []
        for name in captures:
            path = Path(name).resolve()
            hashes.append(dict(path=str(path), bytes=path.stat().st_size,
                               sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        receipt = dict(started, outcome=outcome, captured_at=time.time(), captures=hashes,
                       measurement=measurement, work_finished_at=work_finished_at,
                       peak_memory='Unavailable')
        # Late evidence remains evidence, never timely dependency success.
        try:
            context(db, token)
        except ValueError as exc:
            receipt.update(outcome='refused', requested_outcome=outcome, reason=str(exc))
            control.event(db, token['ordinal'], 'late_phase_receipt', receipt)
            return receipt
        control.event(db, token['ordinal'], 'phase_completed', receipt)
        return receipt


def execute(root, token, phase, cancellation):
    child = None
    prefix = root / 'captures' / f"{token['ordinal']:06d}-{phase}"
    try:
        with ExitStack() as stack:
            def launch(command):
                nonlocal child
                if cancellation:
                    raise ValueError('runner interrupted before launch')
                out = stack.enter_context(prefix.with_suffix('.stdout').open('xb'))
                err = stack.enter_context(prefix.with_suffix('.stderr').open('xb'))
                child = subprocess.Popen(command, cwd=root / 'work', stdout=out, stderr=err,
                                         start_new_session=True)
            operation = start(root, token, phase, launch)
            outcome = 'succeeded'
            while child is not None and child.poll() is None:
                if cancellation or time.time() >= operation['deadline'] or time.monotonic() >= operation['deadline_monotonic']:
                    outcome = 'interrupted'
                    break
                try:
                    with closing(sqlite3.connect(f'{(root / "ledger.sqlite3").as_uri()}?mode=ro', uri=True,
                                                 timeout=.01)) as reader:
                        closed, stopped = reader.execute('SELECT closed, stopped FROM investigation').fetchone()
                except sqlite3.OperationalError:
                    continue  # Check deadlines again before another closure read.
                if closed is not None or stopped is not None:
                    outcome = 'interrupted'
                    break
                time.sleep(.01)
            assert child is not None
            control.kill_group(child)
            work_finished_at = time.time()
            if child.returncode != 0 and outcome == 'succeeded':
                outcome = 'failed'
            child = None
        return record(root, operation, outcome,
                      [str(prefix.with_suffix('.stdout')), str(prefix.with_suffix('.stderr'))],
                      measurement='mediated-subprocess', work_finished_at=work_finished_at)
    finally:
        if child is not None:
            control.kill_group(child)


def complete(root, token, outcome):
    if outcome not in {'succeeded', 'failed', 'interrupted'}:
        raise ValueError('unsupported completion outcome')
    with gate_transaction(root) as db:
        _, attempt, rows, _ = context(db, token)
        if outcome == 'succeeded':
            work = [json.loads(e['detail']) for e in rows if e['kind'] == 'phase_completed'
                    and json.loads(e['detail'])['phase'] == 'work']
            if not work or work[-1]['outcome'] != 'succeeded':
                raise ValueError('actual work and capture receipts required before completion')
            for captured in work[-1]['captures']:
                path = Path(captured['path'])
                if (not path.is_file() or path.stat().st_size != captured['bytes']
                        or hashlib.sha256(path.read_bytes()).hexdigest() != captured['sha256']):
                    raise ValueError('capture changed before completion')
        # Save the exact clock checked here; do not attest a future commit/receipt.
        completed, monotonic = time.time(), time.monotonic()
        if completed >= attempt['deadline'] or monotonic >= attempt['deadline_monotonic']:
            raise ValueError('deadline reached during completion')
        db.execute("UPDATE attempts SET state=?, completed=?, disposition='retained' WHERE ordinal=?",
                   (outcome, completed, token['ordinal']))
        control.event(db, token['ordinal'], 'workflow_completed', dict(outcome=outcome, completed=completed))
    return dict(outcome=outcome, ordinal=token['ordinal'], completed=completed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['admit', 'execute', 'start', 'receipt', 'complete', 'status'])
    parser.add_argument('root', type=Path)
    parser.add_argument('--action')
    parser.add_argument('--request', type=Path)
    parser.add_argument('--escalates', type=int)
    parser.add_argument('--token', type=Path)
    parser.add_argument('--phase', choices=['permission', 'work'])
    parser.add_argument('--operation-receipt', type=Path)
    parser.add_argument('--capture', action='append', default=[])
    parser.add_argument('--outcome', choices=['succeeded', 'failed', 'interrupted'], default='succeeded')
    args = parser.parse_args()
    required = {'admit': ['action', 'request'], 'execute': ['token', 'phase'],
                'start': ['token', 'phase'], 'receipt': ['operation_receipt'],
                'complete': ['token'], 'status': []}
    for field in required[args.operation]:
        if getattr(args, field) is None:
            parser.error(f'{args.operation} requires --{field.replace("_", "-")}')
    root = args.root.resolve()
    cancellation = []
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, lambda number, frame: cancellation.append(number))
    try:
        token = json.loads(args.token.read_text()) if args.token else None
        if args.operation == 'admit':
            result = admit(root, args.action, json.loads(args.request.read_text()), args.escalates)
        elif args.operation == 'status':
            result = status(root)
        elif args.operation == 'execute':
            result = execute(root, token, args.phase, cancellation)
        elif args.operation == 'start':
            result = start(root, token, args.phase)
        elif args.operation == 'receipt':
            result = record(root, json.loads(args.operation_receipt.read_text()), args.outcome, args.capture)
        else:
            result = complete(root, token, args.outcome)
        print(control.canonical(result))
        return 1 if result.get('outcome') in {'refused', 'failed', 'interrupted'} else 0
    except (OSError, ValueError, KeyError, TypeError, StopIteration, sqlite3.Error) as exc:
        print(control.canonical(dict(outcome='refused', reason=str(exc))))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
