#!/usr/bin/env python3
"""Ticket 74 bounded transport, including failed requests; not solver code."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'


def fetch(url, name):
    journal = OUT / 'transport.jsonl'
    previous = [json.loads(s) for s in journal.read_text().splitlines()] if journal.exists() else []
    used = sum(r['bytes_received'] for r in previous)
    assert len(previous) < 16 and used < 128 * 1024**2, 'transport allowance'
    receipt = dict(url=url, name=name, started_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   bytes_received=0, attempt=len(previous)+1)
    start = time.monotonic_ns()
    payload = bytearray()
    try:
        with urllib.request.urlopen(url, timeout=60) as stream:
            receipt['status'] = stream.status
            while chunk := stream.read(min(65536, 128*1024**2-used-len(payload)+1)):
                payload.extend(chunk)
                if used + len(payload) > 128*1024**2 or time.monotonic_ns()-start > 60e9:
                    raise RuntimeError('shared byte or request time allowance')
        receipt['sha256'] = hashlib.sha256(payload).hexdigest()
        (OUT / name).write_bytes(payload)
    except Exception as error:
        receipt['error'] = repr(error)
        if payload:
            (OUT / (name + '.partial')).write_bytes(payload)
    finally:
        receipt['bytes_received'] = len(payload)
        receipt['elapsed_ns'] = time.monotonic_ns()-start
        with journal.open('a') as stream:
            stream.write(json.dumps(receipt, sort_keys=True)+'\n')
        print(json.dumps(receipt))
    return 'error' not in receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?')
    parser.add_argument('name', nargs='?')
    parser.add_argument('--artifacts', action='store_true')
    args = parser.parse_args()
    if args.artifacts:
        for artifact in json.loads((OUT / 'artifacts.json').read_text()):
            if not fetch(artifact['url'], artifact['filename']):
                raise SystemExit(1)
            raw = (OUT / artifact['filename']).read_bytes()
            assert len(raw) == artifact['size']
            assert hashlib.sha256(raw).hexdigest() == artifact['digests']['sha256']
    else:
        assert args.url and args.name
        raise SystemExit(0 if fetch(args.url, args.name) else 1)
