"""Retain final repository validation captures; no application evidence work."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
COMMANDS = {
    'python-full': [sys.executable, '-m', 'unittest', 'discover', '-s', 'scripts', '-p', 'test_*.py'],
    'cargo-full': ['cargo', 'test', '--locked'],
    'cargo-fmt': ['cargo', 'fmt', '--check'],
    'cargo-clippy': ['cargo', 'clippy', '--locked', '--all-targets'],
}

if __name__ == '__main__':
    name = sys.argv[1]
    command = COMMANDS[name]
    capture = sys.argv[2] if len(sys.argv) == 3 else name
    if Path(capture).name != capture:
        raise ValueError('capture must be a plain filename')
    started = time.monotonic_ns()
    with (OUT / (capture + '.stdout')).open('xb') as out, (OUT / (capture + '.stderr')).open('xb') as err:
        result = subprocess.run(['/usr/bin/time', '-l', *command], cwd=ROOT,
                                stdout=out, stderr=err, timeout=600)
    receipt = dict(command=command, exit_code=result.returncode,
                   elapsed_ns=time.monotonic_ns()-started,
                   resource_observations=capture + '.stderr',
                   scope='Repository validation only; nested timings are not added twice')
    with (OUT / (capture + '.json')).open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    print(json.dumps(receipt), flush=True)
    raise SystemExit(result.returncode)
