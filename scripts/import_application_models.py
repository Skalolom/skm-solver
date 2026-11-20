#!/usr/bin/env python3
"""Freeze only the three admitted, unextended Netlib MPS inputs for ticket 74.

This whitespace importer deliberately refuses ranges, bounds, integer markers,
duplicate coordinates and multiple RHS/objective rows. It is not a public MPS
parser. The independent auditor uses fixed fields and rational rounding checks.
"""
import gzip
import hashlib
import json
import math
from pathlib import Path
import resource
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'
NAMES = ('afiro', 'adlittle', 'sc50b')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')


def import_model(name):
    start = time.monotonic_ns()
    source = ROOT / f'docs/benchmarks/application-construction-v1/{name}.mps.gz'
    compressed = source.read_bytes()
    with gzip.open(source, 'rb') as stream:
        raw = stream.read(4*1024**2+1)
    assert len(raw) <= 4*1024**2
    rows, columns, entries, rhs = {}, {}, {}, {}
    section = rhs_name = model_name = None
    for line in raw.decode('ascii').splitlines():
        if not line.strip() or line.startswith('*'):
            continue
        fields = line.split()
        if not line.startswith(' '):
            section = fields[0]
            assert section in ('NAME', 'ROWS', 'COLUMNS', 'RHS', 'ENDATA'), section
            if section == 'NAME':
                assert len(fields) == 2
                model_name = fields[1]
            continue
        if section == 'ROWS':
            kind, row = fields
            assert kind in 'NELG' and row not in rows
            rows[row] = kind
        elif section in ('COLUMNS', 'RHS'):
            assert len(fields) in (3, 5) and "'MARKER'" not in fields
            label = fields[0]
            if section == 'COLUMNS':
                columns.setdefault(label, len(columns))
            else:
                assert rhs_name in (None, label), 'multiple RHS vectors'
                rhs_name = label
            for row, text in zip(fields[1::2], fields[2::2]):
                assert row in rows
                value = float(text)
                assert math.isfinite(value) and value != 0
                if section == 'COLUMNS':
                    key = row, columns[label]
                    assert key not in entries
                    entries[key] = value.hex()
                else:
                    assert row not in rhs
                    rhs[row] = value.hex()
        else:
            raise ValueError(section)
    assert section == 'ENDATA' and model_name == name.upper()
    objectives = [r for r, kind in rows.items() if kind == 'N']
    assert len(objectives) == 1 and objectives[0] not in rhs
    objective = objectives[0]
    original_rows = [r for r in rows if r != objective]
    n, m = len(columns), len(original_rows)
    assert 0 < n <= 512 and m <= 1024 and len(entries) <= 8192+n
    zero = 0.0.hex()
    model = dict(revision=sha(raw), sense='min', offset=zero,
                 c=[entries.get((objective, j), zero) for j in range(n)],
                 bounds=[[zero, None] for _ in range(n)], rows=[])
    for row in original_rows:
        b = rhs.get(row, zero)
        kind = rows[row]
        model['rows'].append(dict(a=[[j, entries[row, j]] for j in range(n) if (row, j) in entries],
                                  lower=b if kind in 'EG' else None,
                                  upper=b if kind in 'EL' else None))
    # A payload observation, not a Python heap/RSS or exact-checker bound.
    nnz = sum(len(r['a']) for r in model['rows'])
    logical_bytes = 12*nnz+8*(5*n+2*m+1)
    assert logical_bytes <= 128*1024**2
    record = dict(source=str(source.relative_to(ROOT)), source_gzip_sha256=sha(compressed),
                  source_decoded_sha256=sha(raw), model=model,
                  row_names=original_rows, column_names=list(columns), objective_row=objective,
                  rhs_name=rhs_name, import_script_sha256=sha(Path(__file__).read_bytes()),
                  decimal_rule='Python float: correctly rounded binary64 nearest-even; no scaling',
                  defaults='min per Netlib readme; absent RHS=0; variable bounds=[0,+inf); offset=0',
                  logical_binary_payload_bytes=logical_bytes)
    save(OUT / f'{name}-model.json', record)
    (OUT / f'{name}.mps').write_bytes(raw)
    return dict(name=name, elapsed_ns=time.monotonic_ns()-start, rows=m, columns=n, nonzeros=nnz,
                observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                logical_binary_payload_bytes=logical_bytes)


if __name__ == '__main__':
    assert not any((OUT / f'{n}-model.json').exists() for n in NAMES), 'one import per model'
    receipts = []
    for name in NAMES:
        receipts.append(import_model(name))
        save(OUT / 'imports.json', receipts)
    print(json.dumps(receipts))
