#!/usr/bin/env python3
"""Finite evidence-investigation admission and receipts (POSIX, stdlib only)."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import time
import unicodedata
import uuid

STAGES = {'discovery', 'acquisition', 'setup', 'import', 'reference', 'checking', 'publication'}
PENDING = {'reserved', 'running'}
TIMING_CONTRACT = 'reservation-to-completion-v2'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def validate_plan(plan):
    if set(plan) - {'timing_contract'} != {'name', 'limits', 'actions'}:
        raise ValueError('declare name, limits, actions and optional timing_contract only')
    if plan.get('timing_contract', TIMING_CONTRACT) != TIMING_CONTRACT:
        raise ValueError('unsupported timing_contract')
    if not isinstance(plan.get('name'), str) or not plan['name'].strip():
        raise ValueError('name must be nonempty')
    limits = plan['limits']
    if set(limits) != {'max_actions', 'max_failures', 'max_units', 'wall_seconds'}:
        raise ValueError('unknown or missing ceiling; only declared supported limits are accepted')
    for key in ('max_actions', 'max_failures', 'max_units', 'wall_seconds'):
        value = limits[key]
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f'{key} must be finite and positive')
        if key != 'wall_seconds' and type(value) is not int:
            raise ValueError(f'{key} must be an integer')
    if not isinstance(plan['actions'], list) or not plan['actions']:
        raise ValueError('declare a nonempty action list')
    seen = set()
    outputs = {}
    for action in plan['actions']:
        required = {'id', 'stage', 'command', 'timeout_seconds', 'units', 'depends_on', 'checks'}
        if set(action) - {'mode'} != required:
            raise ValueError('unknown or missing action fields')
        name = action['id']
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError('action IDs must be unique nonempty strings')
        # A topological declaration keeps dependencies explicit and acyclic.
        if not isinstance(action['depends_on'], list) or any(
                dep not in seen for dep in action['depends_on']):
            raise ValueError('dependencies must name earlier declared actions')
        seen.add(name)
        if action['stage'] not in STAGES:
            raise ValueError('unknown evidence stage')
        if type(action['units']) is not int or action['units'] <= 0:
            raise ValueError('units must be positive integers')
        timeout = action['timeout_seconds']
        if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('timeout_seconds must be finite and positive')
        mode = action.get('mode', 'subprocess')
        if mode == 'administrative':
            if action['command'] is not None or action['checks'] != []:
                raise ValueError('administrative actions use command=null, checks=[]; outcomes are attested')
            continue
        if mode != 'subprocess':
            raise ValueError('unknown admission mode')
        if not isinstance(action['command'], list) or not action['command'] or any(
                not isinstance(arg, str) or not arg for arg in action['command']):
            raise ValueError('command must be a nonempty argv list')
        if not isinstance(action['checks'], list) or not action['checks']:
            raise ValueError('declare at least one output check (or explicit exit-only check)')
        for check in action['checks']:
            if check['kind'] not in {'exit', 'nonempty', 'json'}:
                raise ValueError('unknown output check')
            fields = {'source', 'kind', 'equals'} if check['kind'] == 'json' else {'source', 'kind'}
            if set(check) != fields:
                raise ValueError('unknown or missing output check fields')
            source = check['source']
            if source != 'stdout' and (not source or source == '.' or Path(source).is_absolute()
                                       or '..' in Path(source).parts):
                raise ValueError('output checks must name stdout or a relative work file')
            if check['kind'] == 'exit' and source != 'stdout':
                raise ValueError('exit-only checks must use source=stdout')
            if source != 'stdout':
                # Conservatively disallow filesystem case/Unicode aliases and
                # ancestor paths, so independent actions cannot share output.
                parts = tuple(unicodedata.normalize('NFC', part).casefold()
                              for part in Path(source).parts)
                if not parts:
                    raise ValueError('output must name a work file')
                for previous, owner in outputs.items():
                    overlaps = parts[:len(previous)] == previous or previous[:len(parts)] == parts
                    if overlaps and (owner != name or previous != parts):
                        raise ValueError(f'overlapping declared output ownership: {source}')
                outputs[parts] = name
            if check['kind'] == 'json' and (not isinstance(check['equals'], dict)
                                           or not check['equals']):
                raise ValueError('json check needs nonempty top-level equals fields')


def initialize(root, plan_path):
    if os.name != 'posix':
        raise ValueError('this process-group controller requires POSIX')
    plan = json.loads(plan_path.read_text())
    validate_plan(plan)
    root.mkdir()  # Exclusive creation refuses accidental reuse, including closed stores.
    (root / 'captures').mkdir()
    (root / 'work').mkdir()
    with sqlite3.connect(root / 'ledger.sqlite3') as db:
        db.executescript('''
            CREATE TABLE investigation (identity TEXT, declaration TEXT, sha256 TEXT,
                created REAL, deadline REAL, created_monotonic REAL, deadline_monotonic REAL,
                closed TEXT, timing_contract TEXT, stopped TEXT);
            CREATE TABLE attempts (ordinal INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT, state TEXT, units INTEGER, reserved REAL, started REAL,
                completed REAL, pid INTEGER, exit_code INTEGER, detail TEXT,
                disposition TEXT, dependencies TEXT, reserved_monotonic REAL,
                deadline REAL, deadline_monotonic REAL);
            CREATE TABLE events (ordinal INTEGER PRIMARY KEY AUTOINCREMENT,
                at REAL, attempt INTEGER, kind TEXT, detail TEXT);
        ''')
        now = time.time()
        monotonic = time.monotonic()
        declaration = canonical(plan)
        db.execute('INSERT INTO investigation VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, NULL)',
                   (str(uuid.uuid4()), declaration, hashlib.sha256(declaration.encode()).hexdigest(),
                    now, now + plan['limits']['wall_seconds'], monotonic,
                    monotonic + plan['limits']['wall_seconds'], TIMING_CONTRACT))
    return {'outcome': 'initialized', 'store': str(root)}


@contextmanager
def transaction(root):
    # mode=rw never silently recreates a missing ledger.
    db = sqlite3.connect(f'{(root / "ledger.sqlite3").as_uri()}?mode=rw',
                         uri=True, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN IMMEDIATE')
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def event(db, attempt, kind, detail):
    db.execute('INSERT INTO events(at, attempt, kind, detail) VALUES (?, ?, ?, ?)',
               (time.time(), attempt, kind, canonical(detail)))


def expire_administrative(db, attempt, observed_at, reason):
    # The observation is not an attestation about the external finish time.
    db.execute("""UPDATE attempts SET state='timed_out', completed=?, detail=?,
                  disposition=CASE WHEN disposition='pending' THEN 'retained' ELSE disposition END
                  WHERE ordinal=?""", (observed_at, reason, attempt['ordinal']))
    attempt.update(state='timed_out', completed=observed_at, detail=reason)
    if attempt['disposition'] == 'pending':
        attempt['disposition'] = 'retained'
    event(db, attempt['ordinal'], 'deadline_observed', dict(reason=reason))


def latch_stop(db, reason):
    updated = db.execute('UPDATE investigation SET stopped=? WHERE stopped IS NULL', (reason,))
    if updated.rowcount:
        event(db, None, 'stopped', dict(reason=reason))


def observe_deadlines_and_snapshot(db):
    inv = dict(db.execute('SELECT * FROM investigation').fetchone())
    plan = json.loads(inv.pop('declaration'))
    if hashlib.sha256(canonical(plan).encode()).hexdigest() != inv['sha256']:
        raise ValueError('declaration identity mismatch')
    attempts = [dict(row) for row in db.execute('SELECT * FROM attempts ORDER BY ordinal')]
    limits = plan['limits']
    # Detect a clock/boot epoch change and fail closed rather than extend a deadline.
    now, monotonic = time.time(), time.monotonic()
    clock_changed = abs((now - monotonic) - (inv['created'] - inv['created_monotonic'])) > 1
    wall_remaining = 0 if clock_changed else max(0, min(inv['deadline'] - now,
                                                        inv['deadline_monotonic'] - monotonic))
    if inv.get('timing_contract') == TIMING_CONTRACT:
        reason = 'persisted clock inconsistency' if clock_changed else (
            'investigation deadline reached' if wall_remaining <= 0 else None)
        stop_reason = reason
        administrative = {a['id'] for a in plan['actions'] if a.get('mode') == 'administrative'}
        for attempt in attempts:
            if attempt['action'] in administrative and attempt['state'] in PENDING and (
                    reason or now >= attempt['deadline'] or monotonic >= attempt['deadline_monotonic']):
                detail = reason or 'administrative action deadline reached'
                # Keep reservation/deadlines and admission charges unchanged.
                expire_administrative(db, attempt, now, detail)
                stop_reason = detail
        if stop_reason and inv['stopped'] is None:
            inv['stopped'] = stop_reason
            latch_stop(db, stop_reason)
    pending = sum(row['state'] in PENDING for row in attempts)
    failures = sum(row['state'] not in PENDING | {'succeeded'} for row in attempts)
    return dict(inv, plan=plan, attempts=attempts, observed_at=now, observed_monotonic=monotonic,
                remaining=dict(actions=limits['max_actions'] - len(attempts),
                               units=limits['max_units'] - sum(row['units'] for row in attempts),
                               failure_slots=limits['max_failures'] - failures - pending,
                               wall_seconds=wall_remaining))


def dependencies(state, action):
    resolved = {}
    for dependency in action['depends_on']:
        latest = next((row for row in reversed(state['attempts'])
                       if row['action'] == dependency), None)
        if latest is None or latest['state'] != 'succeeded':
            raise ValueError(f'dependency {dependency} has no latest validated success')
        resolved[dependency] = latest['ordinal']
    return resolved


def reserve(root, action_id, administrative=False, note=None):
    with transaction(root) as db:
        state = observe_deadlines_and_snapshot(db)
        action = next((a for a in state['plan']['actions'] if a['id'] == action_id), None)
        remaining = state['remaining']
        reason = None
        if action is None:
            reason = 'undeclared action'
        elif (action.get('mode', 'subprocess') == 'administrative') != administrative:
            reason = 'use admit for administrative actions and run for subprocesses'
        elif state['closed'] is not None:
            reason = 'investigation closed'
        elif state.get('stopped') is not None:
            reason = state['stopped']
        elif remaining['wall_seconds'] <= 0:
            reason = 'investigation deadline reached'
        elif remaining['actions'] <= 0:
            reason = 'action allowance exhausted'
        elif remaining['failure_slots'] <= 0:
            reason = 'failure allowance exhausted or reserved by pending work'
        elif action['units'] > remaining['units']:
            reason = 'unit allowance exhausted'
        elif any(row['action'] == action_id and row['state'] in PENDING
                 for row in state['attempts']):
            reason = 'action already pending'
        else:
            try:
                resolved = dependencies(state, action)
            except ValueError as exc:
                reason = str(exc)
        if reason:
            event(db, None, 'refused', dict(action=action_id, reason=reason))
            return {'outcome': 'refused', 'action': action_id, 'reason': reason}
        assert action is not None  # The undeclared-action case returned above.
        # Admission is evaluated and timestamped at this transaction's clock observation.
        now, monotonic = state['observed_at'], state['observed_monotonic']
        if state.get('timing_contract') == TIMING_CONTRACT:
            deadline = min(state['deadline'], now + action['timeout_seconds'])
            deadline_monotonic = min(state['deadline_monotonic'], monotonic + action['timeout_seconds'])
            ordinal = db.execute('''INSERT INTO attempts(action, state, units, reserved, dependencies,
                                    disposition, reserved_monotonic, deadline, deadline_monotonic)
                                    VALUES (?, 'reserved', ?, ?, ?, 'pending', ?, ?, ?)''',
                                 (action_id, action['units'], now, canonical(resolved), monotonic,
                                  deadline, deadline_monotonic)).lastrowid
        else:
            deadline, deadline_monotonic = state['deadline'], state['deadline_monotonic']
            ordinal = db.execute('''INSERT INTO attempts(action, state, units, reserved, dependencies, disposition)
                                    VALUES (?, 'reserved', ?, ?, ?, 'pending')''',
                                 (action_id, action['units'], now, canonical(resolved))).lastrowid
        event(db, ordinal, 'reserved', action)
        if administrative:
            event(db, ordinal, 'administrative_admission', dict(note=note))
        return dict(outcome='reserved', ordinal=ordinal, action=action,
                    reserved=now, action_deadline=deadline,
                    deadline=deadline, deadline_monotonic=deadline_monotonic)


def finish(root, ordinal, outcome, detail, exit_code=None):
    with transaction(root) as db:
        state = observe_deadlines_and_snapshot(db)
        attempt = next(a for a in state['attempts'] if a['ordinal'] == ordinal)
        completed, completed_monotonic = time.time(), time.monotonic()
        if outcome == 'succeeded' and state.get('timing_contract') == TIMING_CONTRACT:
            if completed >= attempt['deadline'] or completed_monotonic >= attempt['deadline_monotonic']:
                outcome, detail = 'timed_out', 'action deadline reached before validation completion'
            elif state.get('stopped') or state['closed'] is not None:
                outcome, detail = 'interrupted', 'investigation stopped before validation completion'
        updated = db.execute('''UPDATE attempts SET state=?, completed=?, exit_code=?, detail=?,
                                disposition=CASE WHEN disposition='pending' THEN 'retained' ELSE disposition END
                                WHERE ordinal=? AND state IN ('reserved', 'running')''',
                             (outcome, completed, exit_code, detail, ordinal))
        if updated.rowcount != 1:
            raise ValueError('attempt is absent or already completed')
        event(db, ordinal, 'completed', dict(outcome=outcome, detail=detail, exit_code=exit_code))
    return dict(outcome=outcome, ordinal=ordinal, detail=detail)


def administer(root, operation, ordinal=None, value=None, note=None):
    with transaction(root) as db:
        state = observe_deadlines_and_snapshot(db)
        if operation == 'close':
            if state['closed'] is not None:
                raise ValueError('investigation already closed')
            db.execute('UPDATE investigation SET closed=?', (value,))
            event(db, None, 'closed', dict(disposition=value))
        else:
            attempt = next((a for a in state['attempts'] if a['ordinal'] == ordinal), None)
            if attempt is None:
                raise ValueError('unknown attempt')
            if operation == 'complete':
                action = next(a for a in state['plan']['actions'] if a['id'] == attempt['action'])
                completed, completed_monotonic = time.time(), time.monotonic()
                if action.get('mode') == 'administrative' and attempt['state'] in PENDING \
                        and state.get('timing_contract') == TIMING_CONTRACT and (
                            completed >= attempt['deadline']
                            or completed_monotonic >= attempt['deadline_monotonic']):
                    reason = 'administrative action deadline reached during completion'
                    expire_administrative(db, attempt, completed, reason)
                    latch_stop(db, reason)
                if action.get('mode') == 'administrative' and attempt['state'] == 'timed_out':
                    if db.execute("SELECT 1 FROM events WHERE attempt=? AND kind='late_attestation'",
                                  (ordinal,)).fetchone():
                        raise ValueError('late attestation already recorded')
                    event(db, ordinal, 'late_attestation', dict(value=value, note=note))
                    return dict(outcome='refused' if value == 'succeeded' else 'recorded',
                                ordinal=ordinal, value='timed_out', requested_outcome=value,
                                reason='administrative deadline reached; late receipt retained')
                if action.get('mode') != 'administrative' or attempt['state'] not in PENDING:
                    raise ValueError('only pending administrative actions accept attestations')
                if value == 'succeeded' and (state['closed'] is not None
                                           or state.get('stopped') is not None
                                           or state['remaining']['wall_seconds'] <= 0):
                    raise ValueError('closed/expired administrative work must be failed or interrupted')
                db.execute('''UPDATE attempts SET state=?, completed=?, detail=?,
                              disposition=CASE WHEN disposition='pending' THEN 'retained' ELSE disposition END
                              WHERE ordinal=?''',
                           (value, completed, note, ordinal))
            elif operation == 'disposition':
                db.execute('UPDATE attempts SET disposition=? WHERE ordinal=?', (value, ordinal))
            event(db, ordinal, operation, dict(value=value, note=note))
    return dict(outcome='recorded', operation=operation, ordinal=ordinal, value=value)


def validate_output(root, action, prefix):
    for check in action['checks']:
        if check['kind'] == 'exit':
            continue
        path = prefix.with_suffix('.stdout') if check['source'] == 'stdout' else (
            root / 'work' / check['source'])
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f'empty or absent output: {check["source"]}')
        if check['kind'] == 'json':
            value = json.loads(path.read_text())
            if not isinstance(value, dict) or any(
                    key not in value or canonical(value[key]) != canonical(expected)
                    for key, expected in check['equals'].items()):
                raise ValueError(f'JSON semantic check failed: {check["source"]}')


def kill_group(child):
    try:
        os.killpg(child.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    child.wait()


def run(root, action_id, cancellation):
    if cancellation:
        with transaction(root) as db:
            event(db, None, 'refused', dict(action=action_id, reason='runner interrupted'))
        return dict(outcome='refused', action=action_id, reason='runner interrupted')
    receipt = reserve(root, action_id)
    if receipt['outcome'] == 'refused':
        return receipt
    ordinal, action = receipt['ordinal'], receipt['action']
    prefix = root / 'captures' / f'{ordinal:06d}'
    child = None
    try:
        with prefix.with_suffix('.stdout').open('xb') as stdout, \
                prefix.with_suffix('.stderr').open('xb') as stderr:
            with transaction(root) as db:
                current = observe_deadlines_and_snapshot(db)
                failures = sum(a['state'] not in PENDING | {'succeeded'}
                               for a in current['attempts'])
                if cancellation or current['closed'] is not None or current.get('stopped') is not None \
                        or current['remaining']['wall_seconds'] <= 0 \
                        or time.time() >= receipt['deadline'] \
                        or time.monotonic() >= receipt['deadline_monotonic'] \
                        or failures >= current['plan']['limits']['max_failures']:
                    raise ValueError('stop condition reached between reservation and launch')
                pinned = json.loads(next(a['dependencies'] for a in current['attempts']
                                         if a['ordinal'] == ordinal))
                if dependencies(current, action) != pinned:
                    raise ValueError('dependency changed between reservation and launch')
                for check in action['checks']:
                    if check['source'] != 'stdout' and (root / 'work' / check['source']).exists():
                        raise ValueError(f'refusing stale output: {check["source"]}')
                start = time.monotonic()
                child = subprocess.Popen(action['command'], cwd=root / 'work',
                                         stdout=stdout, stderr=stderr, start_new_session=True)
                db.execute("UPDATE attempts SET state='running', started=?, pid=? WHERE ordinal=?",
                           (time.time(), child.pid, ordinal))
                event(db, ordinal, 'started', dict(pid=child.pid))
            duration = min(action['timeout_seconds'], max(0, receipt['deadline_monotonic'] - start))
            outcome, detail = None, None
            while True:
                if cancellation:
                    outcome, detail = 'interrupted', f'signal {cancellation[0]}'
                elif time.monotonic() - start >= duration or time.time() >= receipt['deadline']:
                    outcome, detail = 'timed_out', 'action timeout or investigation deadline'
                else:
                    # Read without taking the admission write lock. A busy ledger
                    # cannot hold the subprocess past its monotonic timeout.
                    try:
                        with sqlite3.connect(f'{(root / "ledger.sqlite3").as_uri()}?mode=ro',
                                             uri=True, timeout=.01) as reader:
                            reader.row_factory = sqlite3.Row
                            investigation = dict(reader.execute('SELECT * FROM investigation').fetchone())
                            if investigation['closed'] is not None or investigation.get('stopped') is not None:
                                outcome, detail = 'interrupted', 'investigation closed/stopped; group cancelled'
                    except sqlite3.OperationalError:
                        pass  # Retry closure read after checking the duration again.
                if outcome:
                    break
                if child.poll() is not None:
                    break
                time.sleep(0.01)
            # Includes descendants still in the original group after the leader exits.
            kill_group(child)
            code = child.returncode
            child = None
        if outcome:
            return finish(root, ordinal, outcome, detail, code)
        if code == 0:
            try:
                validate_output(root, action, prefix)
            except (OSError, ValueError) as exc:
                return finish(root, ordinal, 'failed', str(exc), code)
        return finish(root, ordinal, 'succeeded' if code == 0 else 'failed',
                      'validated output' if code == 0 else 'process exit', code)
    except (OSError, ValueError) as exc:
        if child is not None:
            kill_group(child)
            child = None
        return finish(root, ordinal, 'failed', str(exc))
    finally:
        # Unexpected database/runtime errors still stop the child. If completion
        # cannot be committed, its pending reservation remains fully charged.
        if child is not None:
            kill_group(child)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='operation', required=True)
    init = commands.add_parser('init')
    init.add_argument('root', type=Path)
    init.add_argument('plan', type=Path)
    for name in ('run', 'sequence', 'status'):
        sub = commands.add_parser(name)
        sub.add_argument('root', type=Path)
        if name != 'status':
            sub.add_argument('actions', nargs='+' if name == 'sequence' else 1)
    admit = commands.add_parser('admit')
    admit.add_argument('root', type=Path)
    admit.add_argument('action')
    admit.add_argument('--note', required=True)
    for name in ('complete', 'disposition', 'close'):
        sub = commands.add_parser(name)
        sub.add_argument('root', type=Path)
        if name == 'close':
            sub.add_argument('--disposition', dest='value', required=True)
        else:
            sub.add_argument('ordinal', type=int)
            sub.add_argument('--note', required=True)
            if name == 'complete':
                sub.add_argument('--outcome', dest='value', required=True,
                                 choices=['succeeded', 'failed', 'interrupted'])
            else:
                sub.add_argument('--value', required=True,
                                 choices=['retained', 'corrected', 'discarded', 'escalated', 'interrupted'])
    args = parser.parse_args()
    args.root = args.root.resolve()
    cancellation = []
    def on_signal(number, _frame):
        if not cancellation:
            cancellation.append(number)
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, on_signal)
    try:
        if args.operation == 'init':
            result = initialize(args.root, args.plan)
        elif args.operation == 'status':
            with transaction(args.root) as db:
                result = observe_deadlines_and_snapshot(db)
                result['events'] = [dict(row) for row in db.execute('SELECT * FROM events ORDER BY ordinal')]
        elif args.operation == 'admit':
            if not args.note.strip():
                raise ValueError('administrative note must be nonempty')
            result = reserve(args.root, args.action, administrative=True, note=args.note)
        elif args.operation in ('complete', 'disposition', 'close'):
            if not args.value.strip() or (hasattr(args, 'note') and not args.note.strip()):
                raise ValueError('disposition and note must be nonempty')
            result = administer(args.root, args.operation, getattr(args, 'ordinal', None),
                                args.value, getattr(args, 'note', None))
        else:
            results = [run(args.root, action, cancellation) for action in args.actions]
            result = dict(results=results, outcome='succeeded' if all(
                row['outcome'] == 'succeeded' for row in results) else 'failed')
        print(canonical(result), flush=True)
        return 1 if result.get('outcome') in {'failed', 'refused'} else 0
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        print(canonical(dict(outcome='refused', reason=str(exc))), flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
