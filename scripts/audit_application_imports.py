#!/usr/bin/env python3
"""Independent fixed-field MPS audit; does not import the model producer.

Compare every source coordinate/default with the frozen model and prove decimal
rounding lies in the binary64 rounding cell using exact rational midpoints.
This proves equivalence to the saved source, not the source's operational truth.
"""
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import resource
import struct
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'


def rounding_check(decimal, encoded):
    exact = Fraction(decimal)
    number = float.fromhex(encoded)
    assert math.isfinite(number) and number.hex() == encoded
    # Adjacent floats are found by bit stepping: this auditor runs on 3.14.
    low, high = math.nextafter(number, -math.inf), math.nextafter(number, math.inf)
    even = struct.unpack('>Q', struct.pack('>d', number))[0] % 2 == 0
    lo = (Fraction(low)+Fraction(number))/2
    hi = (Fraction(high)+Fraction(number))/2
    assert lo < exact < hi or (even and exact in (lo, hi)), (decimal, encoded)


def audit(name):
    start = time.monotonic_ns()
    rec = json.loads((OUT / f'{name}-model.json').read_text())
    source = ROOT / rec['source']
    raw = gzip.decompress(source.read_bytes())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == rec['source_gzip_sha256']
    assert hashlib.sha256(raw).hexdigest() == rec['source_decoded_sha256'] == rec['model']['revision']
    types, cols, coeff, rhs = {}, [], {}, {}
    section = None
    rhs_labels = set()
    for line in raw.decode('ascii').splitlines():
        if not line.strip() or line[0] == '*':
            continue
        if line[0] != ' ':
            section = line[:14].strip().split()[0]
            assert section in ('NAME', 'ROWS', 'COLUMNS', 'RHS', 'ENDATA')
            continue
        if section == 'ROWS':
            kind, row = line[1:3].strip(), line[4:12].strip()
            assert row not in types and kind in ('N', 'E', 'G', 'L')
            types[row] = kind
        else:
            assert section in ('COLUMNS', 'RHS')
            label = line[4:12].strip()
            if section == 'COLUMNS' and label not in cols:
                cols.append(label)
            if section == 'RHS':
                rhs_labels.add(label)
            for row, text in ((line[14:22].strip(), line[24:36].strip()),
                              (line[39:47].strip(), line[49:61].strip())):
                if not row:
                    assert not text
                    continue
                assert row in types and text
                if section == 'COLUMNS':
                    assert (row, label) not in coeff
                    coeff[row, label] = text
                else:
                    assert row not in rhs
                    rhs[row] = text
    assert section == 'ENDATA' and rhs_labels == {rec['rhs_name']}
    objective, = [r for r in types if types[r] == 'N']
    rows = [r for r in types if types[r] != 'N']
    assert objective == rec['objective_row'] and rows == rec['row_names'] and cols == rec['column_names']
    model = rec['model']
    assert model['sense'] == 'min' and model['offset'] == '0x0.0p+0'
    assert len(model['rows']) == len(rows) and len(model['c']) == len(cols)
    assert model['bounds'] == [['0x0.0p+0', None] for _ in cols]
    assert objective not in rhs
    checked = 0
    for j, col in enumerate(cols):
        rounding_check(coeff.get((objective, col), '0'), model['c'][j])
        checked += 1
    for row, frozen in zip(rows, model['rows']):
        entries = dict(frozen['a'])
        assert len(entries) == len(frozen['a'])
        assert set(entries) == {j for j, col in enumerate(cols) if (row, col) in coeff}
        for j, value in entries.items():
            rounding_check(coeff[row, cols[j]], value)
            checked += 1
        for side in ('lower', 'upper'):
            present = types[row] == 'E' or (side == 'lower' and types[row] == 'G') or (side == 'upper' and types[row] == 'L')
            if present:
                rounding_check(rhs.get(row, '0'), frozen[side])
                checked += 1
            else:
                assert frozen[side] is None
    return dict(name=name, audit='Passed', decimal_rounding_cells_checked=checked,
                complete_coefficients_bounds_objective_order=True,
                source_confidence='Unavailable; saved-source equivalence only',
                elapsed_ns=time.monotonic_ns()-start,
                observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                auditor_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


if __name__ == '__main__':
    result = [audit(name) for name in ('afiro', 'adlittle', 'sc50b')]
    (OUT / 'import-audits.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))
