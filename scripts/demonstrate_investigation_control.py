#!/usr/bin/env python3
"""Reproduce ticket 76's synthetic workflow through the public CLI only."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time

CLI = Path(__file__).with_name('investigation_control.py').resolve()


def demonstrate(output):
    output.mkdir()  # Refuse overwriting an earlier demonstration.
    store = output / 'investigation'
    start = time.monotonic_ns()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    calls = []

    def invoke(*args, outcome=None):
        started = time.monotonic_ns()
        command = [sys.executable, str(CLI), *map(str, args)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=40)
        receipt = dict(argv=command, elapsed_ns=time.monotonic_ns() - started,
                       exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr)
        calls.append(receipt)
        with (output / 'cli.jsonl').open('a') as stream:
            stream.write(json.dumps(receipt, sort_keys=True) + '\n')
        value = json.loads(result.stdout)
        if outcome is not None and value.get('outcome') != outcome:
            raise RuntimeError(f'unexpected outcome: {value}')
        return value

    def action(name, stage, code, depends=(), checks=None):
        return dict(id=name, stage=stage, command=[sys.executable, '-c', code],
                    depends_on=list(depends), units=1, timeout_seconds=3,
                    checks=checks if checks is not None else [dict(source='stdout', kind='nonempty')])

    # These are scheduling controls, never application or reference evidence.
    acquire = "from pathlib import Path; p=Path('acquisition-attempted'); " \
              "print('synthetic source') if p.exists() else p.write_text('empty first response')"
    check = "from pathlib import Path; import json; p=Path('check-attempted'); " \
            "print(json.dumps({'usable': p.exists()})); p.write_text('retry consumes allowance')"
    actions = [dict(id='source-review', stage='discovery', command=None, mode='administrative',
                    checks=[], depends_on=[], units=1, timeout_seconds=3),
               action('discovery', 'discovery', "print('synthetic provenance')", ['source-review']),
               action('acquire', 'acquisition', acquire, ['discovery']),
               action('setup', 'setup', 'pass', ['acquire'], [dict(source='stdout', kind='exit')]),
               action('import-bad', 'import', "raise SystemExit('fixture import failure')", ['setup']),
               action('audit-bad', 'checking', "print('FORBIDDEN')", ['import-bad']),
               action('import-corrected', 'import',
                      "from pathlib import Path; Path('imported.json').write_text('{\"imported\": true}')",
                      ['setup'], [dict(source='imported.json', kind='json', equals={'imported': True})]),
               action('audit', 'checking', "print('synthetic audit')", ['import-corrected']),
               action('reference', 'reference', "print('synthetic candidate')", ['audit']),
               action('check', 'checking', check, ['reference'],
                      [dict(source='stdout', kind='json', equals={'usable': True})]),
               action('publish', 'publication', "print('tooling fixture disposition only')", ['check'])]
    plan = dict(name='ticket-76-synthetic-tooling-validation',
                limits=dict(max_actions=12, max_failures=4, max_units=12, wall_seconds=30), actions=actions)
    (output / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    invoke('init', store, output / 'plan.json', outcome='initialized')
    invoke('admit', store, 'source-review', '--note', 'reserve synthetic external review', outcome='reserved')
    invoke('complete', store, 1, '--outcome', 'succeeded', '--note',
           'synthetic operator attestation; no external evidence acquired', outcome='recorded')
    invoke('sequence', store, 'discovery', 'acquire', outcome='failed')
    invoke('sequence', store, 'acquire', 'setup', 'import-bad', 'audit-bad', outcome='failed')
    invoke('sequence', store, 'import-corrected', 'audit', 'reference', 'check', 'publish', outcome='failed')
    invoke('sequence', store, 'check', 'publish', outcome='succeeded')
    invoke('run', store, 'discovery', outcome='failed')  # No thirteenth attempt admitted.
    ledger = invoke('status', store)
    dispositions = {3: 'discarded', 4: 'escalated', 6: 'corrected', 10: 'discarded'}
    for attempt in ledger['attempts']:
        invoke('disposition', store, attempt['ordinal'], '--value',
               dispositions.get(attempt['ordinal'], 'retained'), '--note',
               'synthetic receipt retained; classification never refunds work', outcome='recorded')
    invoke('close', store, '--disposition', 'tooling workflow demonstrated; no application authority', outcome='recorded')
    invoke('run', store, 'publish', outcome='failed')
    ledger = invoke('status', store)
    (output / 'final-ledger.json').write_text(json.dumps(ledger, indent=2) + '\n')
    if len(ledger['attempts']) != 12 or ledger['remaining']['units'] != 0:
        raise RuntimeError('incorrect final allowance')
    if sum(a['state'] == 'failed' for a in ledger['attempts']) != 3:
        raise RuntimeError('missing failed attempts')
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    files = [p for p in output.rglob('*') if p.is_file()]
    inventory = {str(p.relative_to(output)): dict(encoded_bytes=p.stat().st_size,
                 sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(files)}
    report = dict(scope='synthetic CLI workflow only; excludes development, review and test suites',
                  platform=platform.platform(), python=sys.version, elapsed_ns=time.monotonic_ns() - start,
                  cli_invocations=len(calls), admitted_attempts=12, failed_attempts=3,
                  charged_declared_units=12,
                  child_user_seconds=after.ru_utime - before.ru_utime,
                  child_system_seconds=after.ru_stime - before.ru_stime,
                  observed_completed_children_maxrss_bytes=after.ru_maxrss * (1 if sys.platform == 'darwin' else 1024),
                  observed_simultaneous_process_tree_peak_bytes='Unavailable',
                  enforced_process_memory_limit_bytes='Unavailable',
                  logical_application_payload_bytes='Unavailable (synthetic tooling fixtures)',
                  encoded_regular_file_bytes_excluding_this_report=sum(p.stat().st_size for p in files),
                  source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in [CLI, Path(__file__)]}, files=inventory)
    (output / 'cost.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'files'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    demonstrate(parser.parse_args().output.resolve())
