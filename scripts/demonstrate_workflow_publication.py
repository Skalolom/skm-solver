#!/usr/bin/env python3
"""Synthetic workflow with an actual local Git commit and separate terminal evidence."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

import investigation_control as control
import workflow_control as workflow


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def demonstrate(base):
    base = base.resolve()
    base.mkdir()  # Refuse reuse, automatic retry or replacement of old evidence.
    actions = [dict(id=name, stage='publication' if name == 'publication' else 'checking',
                    mode='administrative', command=None, timeout_seconds=20,
                    units=1, depends_on=depends, checks=[])
               for name, depends in [('ordinary', []), ('escalation', []),
                                     ('checking', ['escalation']), ('publication', ['checking'])]]
    plan = dict(name='ticket89-synthetic-publication',
                limits=dict(max_actions=4, max_failures=3, max_units=4, wall_seconds=90), actions=actions)
    save(base/'plan.json', plan)
    root = base/'investigation'
    control.initialize(root, base/'plan.json')
    repository = root/'work'
    # Setup is part of the declared ordinary action; no uncharged fixture Git
    # setup is performed before this reservation.
    setup = """import subprocess
subprocess.run(['git','init','-q'],check=True)
print('synthetic original failure after Git setup',flush=True)
raise SystemExit(7)
"""
    original = workflow.admit(root, 'ordinary', dict(permission=None, work=[sys.executable,'-c',setup]))['token']
    failed = workflow.execute(root, original, 'work', [])
    if failed['outcome'] != 'failed':
        raise ValueError('synthetic original failure was not preserved')
    workflow.complete(root, original, 'failed')
    control.administer(root, 'disposition', original['ordinal'], 'escalated', 'retained original failure; no refund')
    continuation = workflow.admit(root, 'escalation', dict(
        permission=[sys.executable, '-c', "print('synthetic permission granted')"],
        work=[sys.executable, '-c', "print('synthetic escalated work completed')"]),
        escalates=original['ordinal'])['token']
    for phase in ('permission', 'work'):
        receipt = workflow.execute(root, continuation, phase, [])
        if receipt['outcome'] != 'succeeded':
            raise ValueError('synthetic continuation failed')
    workflow.complete(root, continuation, 'succeeded')
    checking = workflow.admit(root, 'checking', dict(permission=None, work=[
        sys.executable, '-c', "print('synthetic checking completed; no mathematical LP evidence')"]))['token']
    workflow.execute(root, checking, 'work', [])
    workflow.complete(root, checking, 'succeeded')
    # Work, Git bookkeeping, stdout/stderr capture, hashing and completion are
    # inside the publication reservation. Terminal evidence lives outside Git.
    commit = """import json,subprocess
subprocess.run(['git','add','snapshot.json'],check=True)
subprocess.run(['git','-c','user.name=Workflow fixture','-c','user.email=fixture@example.invalid',
                '-c','commit.gpgsign=false','commit','-q','-m','Retain synthetic workflow snapshot'],check=True)
head=subprocess.run(['git','rev-parse','HEAD'],check=True,capture_output=True,text=True).stdout.strip()
status=subprocess.run(['git','status','--porcelain','--untracked-files=no'],check=True,capture_output=True,text=True).stdout
print(json.dumps(dict(commit=head,tracked_status=status)))
"""
    commit += f"subprocess.run(['git','bundle','create',{str(base/'publication.bundle')!r},'HEAD'],check=True)\n"
    publication = workflow.admit(root, 'publication', dict(permission=None, work=[sys.executable,'-c',commit]))['token']
    before = workflow.status(root)
    snapshot = repository/'snapshot.json'
    save(snapshot, dict(identity=before['identity'], publication=publication,
                        ledger=before, future_commit_completion='Unavailable (pending)',
                        future_terminal_receipt='Unavailable (pending)'))
    snapshot_hash = digest(snapshot)
    (base/'committed-snapshot.json').write_bytes(snapshot.read_bytes())
    operation = workflow.execute(root, publication, 'work', [])
    if operation['outcome'] != 'succeeded':
        raise ValueError('publication failed; retained reservation must not be retried')
    captured_git = json.loads(Path(operation['captures'][0]['path']).read_text())
    completed = workflow.complete(root, publication, 'succeeded')
    control.administer(root, 'close', value='synthetic demonstration completed; no LP evidence')
    final = workflow.status(root)
    save(base/'final-ledger.json', final)
    # SQLite backup produces a stable closed-ledger file, not a copy made while
    # a transaction is still open. Its hash is bound by the terminal receipt.
    with closing(sqlite3.connect(root/'ledger.sqlite3')) as source, \
            closing(sqlite3.connect(base/'closed-ledger.sqlite3')) as destination:
        source.backup(destination)
    terminal = dict(identity=before['identity'], publication=publication,
                    snapshot_sha256=snapshot_hash, git=captured_git, actual_work=operation,
                    actual_completion=completed, closed=final['closed'],
                    final_ledger_sha256=digest(base/'final-ledger.json'),
                    closed_sqlite_sha256=digest(base/'closed-ledger.sqlite3'),
                    git_bundle_sha256=digest(base/'publication.bundle'),
                    terminal_observed_at=time.time(),
                    terminal_receipt_own_write_completion='Unavailable',
                    simultaneous_peak_memory='Unavailable',
                    interpretation='Snapshot is precommit; only this separate receipt attests observed terminal operations.')
    save(base/'terminal-receipt.json', terminal)
    return terminal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    started = time.time()
    terminal = demonstrate(args.output)
    # The parent session accounting capture observes this return and the terminal
    # receipt file write. Do not pretend this stdout measures its own capture.
    print(json.dumps(dict(outcome='succeeded', identity=terminal['identity'],
                          git=terminal['git'], terminal=str(args.output/'terminal-receipt.json'),
                          observed_started=started, observed_finished=time.time())))


if __name__ == '__main__':
    main()
