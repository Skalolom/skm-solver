import datetime
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

root = Path('/Users/eugenetalygin/repo-self/skm-solver/docs/benchmarks/administrative-deadlines-v1')
label, *command = sys.argv[1:]
before = resource.getrusage(resource.RUSAGE_CHILDREN)
start = time.monotonic()
with (root / (label + '.stdout')).open('x') as out, (root / (label + '.stderr')).open('x') as err:
    result = subprocess.run(command, stdout=out, stderr=err, timeout=360)
after = resource.getrusage(resource.RUSAGE_CHILDREN)
receipt = dict(label=label, argv=command, exit_code=result.returncode,
               completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               elapsed_seconds=time.monotonic()-start,
               child_user_seconds=after.ru_utime-before.ru_utime,
               child_system_seconds=after.ru_stime-before.ru_stime,
               observed_completed_child_maxrss_bytes=after.ru_maxrss * (1 if sys.platform == 'darwin' else 1024))
with (root / 'checks.jsonl').open('a') as stream:
    stream.write(json.dumps(receipt) + '\n')
print(json.dumps(receipt))
print((root / (label + '.stderr')).read_text()[-3000:])
raise SystemExit(result.returncode)
