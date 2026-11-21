#!/usr/bin/env python3
"""Narrow, offline evidence CLI for ticket 75; never an operational LP API.

Supported MPS: continuous minimization, one N row/RHS/bound set, E/L/G rows,
LO/UP/FX bounds. No ranges, extensions, markers, duplicate cells or omitted
section terminators. Source bytes are retained; unsupported syntax is refused.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import resource
import sys
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def import_mps(source):
    start = time.monotonic_ns()
    raw = source.read_bytes()
    require(len(raw) <= 4*1024**2, 'input size limit')
    rows, cols, entries, rhs, bounds = {}, {}, {}, {}, {}
    section = name = rhs_name = bound_name = None
    annotation = ''
    seen = []
    for line in raw.decode('ascii').splitlines():
        if not line.strip() or line.startswith('*'):
            continue
        fields = line.split()
        if not line.startswith(' '):
            section = fields[0]
            require(section in ('NAME', 'ROWS', 'COLUMNS', 'RHS', 'BOUNDS', 'ENDATA'),
                    'unsupported MPS section: '+section)
            require(section not in seen, 'duplicate MPS section')
            seen.append(section)
            expected = ['NAME', 'ROWS', 'COLUMNS', 'RHS']
            if len(seen) <= 4:
                require(section == expected[len(seen)-1], 'unsupported section order')
            else:
                require(seen in (expected+['BOUNDS'], expected+['ENDATA'],
                                 expected+['BOUNDS', 'ENDATA']), 'unsupported section order')
            if section == 'NAME':
                require(len(fields) == 2 or fields == ['NAME', 'STANDMPS', '(STANDATA)'],
                        'unsupported NAME metadata')
                name = fields[1]
                annotation = ' '.join(fields[2:])
            else:
                require(len(fields) == 1, 'unsupported header fields')
            continue
        if section == 'ROWS':
            require(len(fields) == 2, 'unsupported ROWS record')
            kind, row = fields
            require(kind in ('N', 'E', 'G', 'L') and row not in rows, 'unsupported/duplicate row')
            rows[row] = kind
        elif section in ('COLUMNS', 'RHS'):
            require(len(fields) in (3, 5) and "'MARKER'" not in fields,
                    'unsupported coefficient record or integer marker')
            label = fields[0]
            if section == 'COLUMNS':
                cols.setdefault(label, len(cols))
            else:
                require(rhs_name in (None, label), 'unsupported multiple RHS sets')
                rhs_name = label
            for row, text in zip(fields[1::2], fields[2::2]):
                require(row in rows, 'unknown row')
                number = float(text)
                require(math.isfinite(number), 'nonfinite coefficient')
                key = (row, cols[label]) if section == 'COLUMNS' else row
                cells = entries if section == 'COLUMNS' else rhs
                require(key not in cells, 'unsupported duplicate coefficient')
                cells[key] = number.hex()
        elif section == 'BOUNDS':
            require(len(fields) == 4 and fields[0] in ('LO', 'UP', 'FX'),
                    'unsupported bound record')
            kind, label, col, text = fields
            require(col in cols and bound_name in (None, label), 'unknown column/multiple bound sets')
            bound_name = label
            require((col, kind) not in bounds and (col, 'FX') not in bounds and
                    (kind != 'FX' or not any(c == col for c, _ in bounds)), 'duplicate/ambiguous bounds')
            value = float(text)
            require(math.isfinite(value), 'nonfinite bound')
            bounds[col, kind] = value.hex()
        else:
            raise ValueError('unsupported record after '+str(section))
    require(section == 'ENDATA', 'missing ENDATA')
    objectives = [row for row in rows if rows[row] == 'N']
    require(len(objectives) == 1, 'unsupported objective count')
    objective = objectives[0]
    require(objective not in rhs, 'unsupported objective RHS/offset')
    row_names = [r for r in rows if r != objective]
    n, m = len(cols), len(row_names)
    require(0 < n <= 2048 and m <= 2048 and len(entries) <= 32768+n, 'model size limit')
    zero = 0.0.hex()
    model = dict(revision=sha(source), sense='min', offset=zero,
                 c=[entries.get((objective, j), zero) for j in range(n)], rows=[], bounds=[])
    for col in cols:
        lo, hi = bounds.get((col, 'LO'), zero), bounds.get((col, 'UP'))
        if (col, 'FX') in bounds:
            lo = hi = bounds[col, 'FX']
        # MPS permits a negative UP with no explicit LO: its default LO is -inf.
        if hi is not None and float.fromhex(hi) < 0 and (col, 'LO') not in bounds and (col, 'FX') not in bounds:
            lo = None
        require(lo is None or hi is None or float.fromhex(lo) <= float.fromhex(hi), 'crossed bounds')
        model['bounds'].append([lo, hi])
    for row in row_names:
        kind, b = rows[row], rhs.get(row, zero)
        model['rows'].append(dict(a=[[j, entries[row, j]] for j in range(n) if (row, j) in entries],
                                  lower=b if kind in ('E', 'G') else None,
                                  upper=b if kind in ('E', 'L') else None))
    nnz = sum(len(r['a']) for r in model['rows'])
    logical = 12*nnz+8*(5*n+2*m+1)
    require(logical <= 16*1024**2, 'logical payload limit')
    return dict(source=source.name, source_decoded_sha256=sha(source), model=model,
                model_name=name, name_annotation=annotation, row_names=row_names, column_names=list(cols),
                objective_row=objective, rhs_name=rhs_name, bound_name=bound_name,
                decimal_rule='Correctly rounded nearest-even binary64, no scaling',
                defaults='Netlib min; absent RHS=0; bounds=[0,+inf) except negative UP default; offset=0',
                importer_sha256=sha(__file__), logical_binary_payload_bytes=logical,
                import_elapsed_ns=time.monotonic_ns()-start,
                observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    imp = commands.add_parser('import')
    imp.add_argument('source', type=Path)
    imp.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.action == 'import':
        require(not args.output.exists(), 'refuse to overwrite an import')
        save(args.output, import_mps(args.source))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, AssertionError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
