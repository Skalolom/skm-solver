#!/usr/bin/env python3
"""Ticket 75 bounded transport; ticket 74's transport journal stays immutable."""
import argparse
from pathlib import Path

import acquire_application_evidence as transport

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('name')
    args = parser.parse_args()
    transport.OUT = Path(__file__).resolve().parents[1] / 'docs/benchmarks/documented-application-v1'
    if Path(args.name).name != args.name or (transport.OUT / args.name).exists():
        parser.error('plain filename required; existing capture cannot be overwritten')
    raise SystemExit(0 if transport.fetch(args.url, args.name) else 1)
