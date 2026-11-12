#!/usr/bin/env python3
"""Capture the frozen policy; exact references run only in the evaluator."""
import json
import os
import pathlib
import subprocess
import sys
from frozen_wider_policy import ADDITIONS, COMMIT, ROOT, sha, snapshot


def main(output):
    output = pathlib.Path(output).resolve()
    with snapshot() as root:
        environment = dict(os.environ, CARGO_TARGET_DIR=str(ROOT / 'target'))
        subprocess.run([sys.executable, str(root / 'scripts/run_foundation_benchmark.py'),
                        str(output), '--acceptance-challenge'], cwd=root,
                       env=environment, check=True)
        lines = output.read_text().splitlines(keepends=True)
        metadata = json.loads(lines[0].split(' ', 1)[1])
        metadata['frozen_commit'] = COMMIT
        metadata['source_sha256'].update({name: sha((root/name).read_bytes()) for name in ADDITIONS})
        lines[0] = 'METADATA ' + json.dumps(metadata, sort_keys=True) + '\n'
        output.write_text(''.join(lines))


if __name__ == '__main__':
    main(sys.argv[1])
