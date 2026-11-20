"""Read-only historical compatibility check, plus a synthetic legacy store."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

repo = Path(__file__).resolve().parents[3]
out = Path(__file__).resolve().parent
cli = repo / 'scripts/investigation_control.py'
legacy = Path('/private/tmp/ticket79-legacy.py')
store = out / 'legacy-synthetic'
plan = out / 'legacy-plan.json'
plan.write_text(json.dumps(dict(name='legacy-compatibility-only',
    limits=dict(max_actions=2, max_failures=2, max_units=2, wall_seconds=30),
    actions=[dict(id='review', mode='administrative', stage='discovery', command=None,
                  checks=[], timeout_seconds=.1, units=1, depends_on=[])])))

def call(script, *args):
    result = subprocess.run([sys.executable, str(script), *map(str, args)],
                            capture_output=True, text=True, timeout=5)
    with (out / 'legacy-cli.jsonl').open('a') as stream:
        stream.write(json.dumps(dict(script=str(script), args=list(map(str, args)),
                     exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr)) + '\n')
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)

call(legacy, 'init', store, plan)
call(cli, 'admit', store, 'review', '--note', 'synthetic old contract')
time.sleep(.2)
call(cli, 'complete', store, 1, '--outcome', 'succeeded', '--note', 'legacy semantics only')
final = call(cli, 'status', store)
assert 'timing_contract' not in final
assert final['attempts'][0]['state'] == 'succeeded'
call(cli, 'close', store, '--disposition', 'old semantics preserved; not v2 evidence')
(out / 'legacy-final-ledger.json').write_text(json.dumps(call(cli, 'status', store), indent=2))

historical = repo / 'docs/benchmarks/refinery-application-v1/investigation/ledger.sqlite3'
before = hashlib.sha256(historical.read_bytes()).hexdigest()
state = call(cli, 'status', historical.parent)
assert hashlib.sha256(historical.read_bytes()).hexdigest() == before
assert 'timing_contract' not in state
(out / 'historical-compatibility.json').write_text(json.dumps(dict(
    sha256_before_and_after=before, identity=state['identity'], closed=state['closed'],
    admitted_attempts=len(state['attempts']), timing_contract='legacy; not migrated'), indent=2))
print('Legacy synthetic behavior and unchanged historical ledger verified')
