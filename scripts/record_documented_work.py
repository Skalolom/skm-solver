#!/usr/bin/env python3
"""Record bounded ticket-75 subprocess work, including failed attempts."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import time

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('category')
    parser.add_argument('label')
    parser.add_argument('--timeout', type=float, default=60)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command and command[0] == '--':
        command = command[1:]
    prefix = args.output / args.label
    receipt = dict(category=args.category, label=args.label, command=command,
                   started_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   timeout_seconds=args.timeout)
    start = time.monotonic_ns()
    with prefix.with_suffix('.stdout').open('xb') as stdout, prefix.with_suffix('.stderr').open('xb') as stderr:
        child = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            receipt['exit_code'] = child.wait(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            child.wait()
            receipt['exit_code'] = 'Timeout'
    receipt['elapsed_ns'] = time.monotonic_ns()-start
    with (args.output / 'work.jsonl').open('a') as stream:
        stream.write(json.dumps(receipt)+'\n')
    print(json.dumps(receipt), flush=True)
    raise SystemExit(0 if receipt['exit_code'] == 0 else 1)
