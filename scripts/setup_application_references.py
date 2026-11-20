#!/usr/bin/env python3
"""Install the frozen ticket-74 wheel set offline in one isolated environment."""
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'
ENV = Path('/private/tmp/skm-ticket74-reference-env')


if __name__ == '__main__':
    assert not ENV.exists(), 'one environment, no overwrite/retry'
    wheels = json.loads((OUT / 'artifacts.json').read_text())
    for wheel in wheels:
        assert hashlib.sha256((OUT / wheel['filename']).read_bytes()).hexdigest() == wheel['digests']['sha256']
    commands = [
        ['/usr/bin/python3', '-m', 'venv', '--without-pip', str(ENV)],
        ['uv', '--no-cache', 'pip', 'install', '--python', str(ENV / 'bin/python'),
         '--no-index', '--no-deps', *[str(OUT / w['filename']) for w in wheels]],
    ]
    journal = OUT / 'setup.jsonl'
    for command in commands:
        start = time.monotonic_ns()
        result = subprocess.run(command, capture_output=True, timeout=180)
        receipt = dict(command=command, elapsed_ns=time.monotonic_ns()-start,
                       exit_code=result.returncode, stdout=result.stdout.decode(), stderr=result.stderr.decode())
        with journal.open('a') as stream:
            stream.write(json.dumps(receipt)+'\n')
        print(json.dumps(receipt))
        if result.returncode:
            raise SystemExit(result.returncode)
