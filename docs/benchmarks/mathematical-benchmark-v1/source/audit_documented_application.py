#!/usr/bin/env python3
"""Independent fixed-field source audit, including all bounds and defaults.

Imports no producer or solver. Decimal rationals must lie in the supplied
binary64 rounding cell, including the nearest-even midpoint rule.
"""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import resource
import struct
import time


def audit(source, frozen):
    start = time.monotonic_ns()
    record = json.loads(frozen.read_text())
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == record['source_decoded_sha256'] == record['model']['revision']
    kinds, columns, coefficients, rhs, bound_records = {}, [], {}, {}, {}
    section = None
    rhs_sets, bound_sets = set(), set()
    for line in raw.decode('ascii').splitlines():
        if not line.strip() or line.startswith('*'):
            continue
        if line[0] != ' ':
            section = line[:14].strip().split()[0]
            assert section in ('NAME', 'ROWS', 'COLUMNS', 'RHS', 'BOUNDS', 'ENDATA')
            if section == 'NAME':
                assert line[14:22].strip() == record['model_name']
                assert line[22:].strip() == record.get('name_annotation', '')
                assert line[22:].strip() in ('', '(STANDATA)')
            continue
        if section == 'ROWS':
            kind, label = line[1:3].strip(), line[4:12].strip()
            assert kind in ('N', 'E', 'L', 'G') and label not in kinds
            kinds[label] = kind
        elif section == 'BOUNDS':
            kind, label, col, text = (line[1:3].strip(), line[4:12].strip(),
                                      line[14:22].strip(), line[24:36].strip())
            assert kind in ('LO', 'UP', 'FX') and col in columns and text
            assert not line[36:].strip() and (col, kind) not in bound_records
            bound_records[col, kind] = text
            bound_sets.add(label)
        else:
            assert section in ('COLUMNS', 'RHS')
            label = line[4:12].strip()
            if section == 'COLUMNS' and label not in columns:
                columns.append(label)
            if section == 'RHS':
                rhs_sets.add(label)
            assert not line[61:].strip()
            for row, text in ((line[14:22].strip(), line[24:36].strip()),
                              (line[39:47].strip(), line[49:61].strip())):
                if not row:
                    assert not text
                    continue
                assert row in kinds and text
                if section == 'COLUMNS':
                    assert (row, label) not in coefficients
                    coefficients[row, label] = text
                else:
                    assert row not in rhs
                    rhs[row] = text
    assert section == 'ENDATA'
    objective, = [r for r in kinds if kinds[r] == 'N']
    rows = [r for r in kinds if r != objective]
    assert rows == record['row_names'] and columns == record['column_names']
    assert objective == record['objective_row'] and objective not in rhs
    assert rhs_sets == ({record['rhs_name']} if record['rhs_name'] is not None else set())
    assert bound_sets == ({record['bound_name']} if record['bound_name'] is not None else set())
    model = record['model']
    assert model['sense'] == 'min' and model['offset'] == 0.0.hex()
    assert len(model['c']) == len(model['bounds']) == len(columns)
    assert len(model['rows']) == len(rows)
    checked = 0

    def cell(text, encoded):
        nonlocal checked
        value, exact = float.fromhex(encoded), Fraction(text)
        assert math.isfinite(value) and value.hex() == encoded
        left = (Fraction(math.nextafter(value, -math.inf))+Fraction(value))/2
        right = (Fraction(math.nextafter(value, math.inf))+Fraction(value))/2
        even = struct.unpack('>Q', struct.pack('>d', value))[0] % 2 == 0
        assert left < exact < right or (even and exact in (left, right)), (text, encoded)
        checked += 1

    for j, col in enumerate(columns):
        cell(coefficients.get((objective, col), '0'), model['c'][j])
        low, high = bound_records.get((col, 'LO'), '0'), bound_records.get((col, 'UP'))
        if (col, 'FX') in bound_records:
            assert not any((col, k) in bound_records for k in ('LO', 'UP'))
            low = high = bound_records[col, 'FX']
        elif high is not None and Fraction(high) < 0 and (col, 'LO') not in bound_records:
            low = None
        for text, encoded in zip((low, high), model['bounds'][j]):
            if text is None:
                assert encoded is None
            else:
                cell(text, encoded)
    for name, row in zip(rows, model['rows']):
        cells = dict(row['a'])
        assert len(cells) == len(row['a'])
        assert set(cells) == {j for j, col in enumerate(columns) if (name, col) in coefficients}
        for j, value in cells.items():
            cell(coefficients[name, columns[j]], value)
        for side, present in [('lower', kinds[name] in ('E', 'G')),
                              ('upper', kinds[name] in ('E', 'L'))]:
            if present:
                cell(rhs.get(name, '0'), row[side])
            else:
                assert row[side] is None
    return dict(audit='Passed', original_coefficients_bounds_objective_order=True,
                rounding_cells_checked=checked, source_sha256=hashlib.sha256(raw).hexdigest(),
                model_sha256=hashlib.sha256(frozen.read_bytes()).hexdigest(),
                auditor_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                elapsed_ns=time.monotonic_ns()-start,
                observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                source_confidence='Unavailable; source equivalence is not operational truth')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('model', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = audit(args.source, args.model)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps(result))
