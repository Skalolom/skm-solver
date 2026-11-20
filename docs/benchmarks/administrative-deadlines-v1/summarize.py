"""Summarize this one retained tooling validation, without observing/mutating stores."""
import datetime
import hashlib
import json
from pathlib import Path
import sqlite3

root = Path(__file__).resolve().parent
checks = [json.loads(line) for line in (root / 'checks.jsonl').read_text().splitlines()]
assert all(c['exit_code'] == 0 for c in checks if c['label'] not in {
    'red-late', 'types-1', 'red-completion-boundary'})
stores = []
for path in sorted(root.rglob('ledger.sqlite3')):
    with sqlite3.connect(f'{path.as_uri()}?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        attempts = [dict(row) for row in db.execute('SELECT * FROM attempts ORDER BY ordinal')]
        stores.append(dict(path=str(path.relative_to(root)),
                           attempts=len(attempts), units=sum(a['units'] for a in attempts),
                           outcomes={state: sum(a['state'] == state for a in attempts)
                                     for state in sorted({a['state'] for a in attempts})}))
files = {str(p.relative_to(root)): dict(encoded_bytes=p.stat().st_size,
          sha256=hashlib.sha256(p.read_bytes()).hexdigest())
         for p in sorted(root.rglob('*')) if p.is_file()}
report = dict(
    scope='Ticket 79 only: retained tooling fixtures and enclosing measured development/check commands',
    completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    measured_development_check_launches=len(checks),
    failed_check_launches=sum(c['exit_code'] != 0 for c in checks),
    failed_labels=[c['label'] for c in checks if c['exit_code'] != 0],
    unmeasured_failed_authoring_patch_context_operations=3,
    sum_enclosing_command_elapsed_seconds=sum(c['elapsed_seconds'] for c in checks),
    elapsed_note='Some checks overlapped; summed durations are not investigation elapsed time. Nested receipts not added.',
    child_user_seconds=sum(c['child_user_seconds'] for c in checks),
    child_system_seconds=sum(c['child_system_seconds'] for c in checks),
    observed_completed_child_maxrss_bytes=max(c['observed_completed_child_maxrss_bytes'] for c in checks),
    observed_simultaneous_process_tree_peak_bytes='Unavailable',
    enforced_process_memory_limit_bytes='Unavailable',
    complete_authoring_review_cpu_memory_and_elapsed='Unavailable',
    logical_application_payload_bytes='Unavailable (synthetic tooling only)',
    stores=stores,
    retained_synthetic_admitted_attempts=sum(s['attempts'] for s in stores),
    retained_synthetic_charged_units=sum(s['units'] for s in stores),
    earlier_temporary_development_fixture_attempts=8,
    earlier_temporary_development_fixture_units=14,
    earlier_fixture_note='Red-late: 1 attempt/3 units; green-late: 1/3; green-deadlines: 5/7; red-completion-boundary: 1/1. Ledgers were temporary and are Unavailable; counts reconstructed from the retained test commands/scenarios, never added to a later store.',
    total_synthetic_admitted_attempts=sum(s['attempts'] for s in stores) + 8,
    total_synthetic_charged_units=sum(s['units'] for s in stores) + 14,
    encoded_regular_file_bytes_excluding_this_report=sum(f['encoded_bytes'] for f in files.values()),
    storage_note='Snapshot of capture directory regular-file contents, including scripts/notes. Excludes this report, edited solver-tool source outside directory, Git data, build/cache output and filesystem allocation.',
    files=files)
repo = root.parents[2]
report['final_source_sha256'] = {
    name: hashlib.sha256((repo / name).read_bytes()).hexdigest()
    for name in ('scripts/investigation_control.py', 'scripts/test_investigation_control.py')}
report['unmeasured_publication_operations'] = (
    'This summary, file reads/edits, Git checks/commit and agent review are administrative; '
    'their CPU/RSS and exact counts are Unavailable. No additional synthetic attempt is admitted.')
assert report['measured_development_check_launches'] < 60
assert report['failed_check_launches'] < 20
assert report['total_synthetic_admitted_attempts'] < 100
assert report['encoded_regular_file_bytes_excluding_this_report'] < 33554432
with (root / 'cost.json').open('x') as stream:
    stream.write(json.dumps(report, indent=2) + '\n')
print(json.dumps({key: value for key, value in report.items() if key not in {'files', 'stores'}}, indent=2))
