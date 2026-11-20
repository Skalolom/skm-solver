#!/usr/bin/env python3
"""Offline, exact-decimal STANDGUB mapping audit; not an operational importer.

Compare independent Netlib C/Fortran expansions, the marker-stripped screen,
and explicit GUB rows. An identity failure is diagnostic, not inequivalence.
Reject syntax outside the retained continuous, single-set MPS subset.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import resource
import time
from typing import TypedDict


class Group(TypedDict):
    marker_column: str
    members: list[str]
    rhs: str
    explicit_row: str


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_mps(path, carriage_control=False):
    raw = path.read_bytes()
    require(len(raw) <= 4 * 1024**2, 'source size limit')
    rows, columns, cells, rhs, bounds = {}, [], {}, {}, {}
    headers, rhs_names, bound_names = [], set(), set()
    section = None
    for original in raw.decode('ascii').splitlines():
        if carriage_control:
            require(original.startswith(' '), 'missing Fortran carriage control')
            original = original[1:]
        line = original.rstrip()
        if not line or line.startswith('*'):
            continue
        fields = line.split()
        if not line.startswith(' '):
            section = fields[0]
            require(section not in headers, 'duplicate section')
            headers.append(section)
            require(headers in [
                ['NAME', 'ROWS', 'COLUMNS', 'RHS', 'BOUNDS', 'ENDATA'][:len(headers)],
                ['NAME', 'ROWS', 'COLUMNS', 'RHS', 'ENDATA']], 'unsupported section order')
            require((section == 'NAME' and len(fields) in (2, 3)) or
                    (section != 'NAME' and len(fields) == 1), 'unsupported header fields')
            if section == 'NAME':
                require(len(fields) == 2 or fields[2] == '(STANDATA)', 'unsupported NAME metadata')
            continue
        if section == 'ROWS':
            require(len(fields) == 2 and fields[0] in ('N', 'E', 'L', 'G'), 'unsupported row')
            kind, name = fields
            require(name not in rows, 'duplicate row')
            rows[name] = kind
        elif section in ('COLUMNS', 'RHS'):
            require(len(fields) in (3, 5), 'unsupported coefficient record')
            label = fields[0]
            if section == 'COLUMNS':
                if label not in columns:
                    columns.append(label)
            else:
                rhs_names.add(label)
            for row, text in zip(fields[1::2], fields[2::2]):
                require(row in rows, 'unknown row or unsupported marker')
                value = Fraction(text)
                key = (row, label) if section == 'COLUMNS' else row
                destination = cells if section == 'COLUMNS' else rhs
                require(key not in destination, 'duplicate coefficient')
                destination[key] = value
        elif section == 'BOUNDS':
            require(len(fields) == 4 and fields[0] in ('UP', 'LO', 'FX'), 'unsupported bound')
            kind, label, column, text = fields
            require(column in columns and (column, kind) not in bounds, 'unknown column/duplicate bound')
            bound_names.add(label)
            bounds[column, kind] = Fraction(text)
        else:
            raise ValueError('unsupported data after ' + str(section))
    require(section == 'ENDATA' and len(rhs_names) <= 1 and len(bound_names) <= 1,
            'incomplete input or multiple sets')
    require(len(rows) <= 2048 and len(columns) <= 2048 and len(cells) <= 32768,
            'model size limit')
    require(sum(kind == 'N' for kind in rows.values()) == 1, 'objective count')
    require(not any(row in rhs for row, kind in rows.items() if kind == 'N'), 'objective offset unsupported')
    require(all("'" not in name or name in ("'EGROUP'", "'ENDX'") for name in rows),
            'unsupported quoted row')
    for column in columns:
        require((column, 'FX') not in bounds or not any((column, k) in bounds for k in ('UP', 'LO')),
                'conflicting bounds')
    return dict(rows=rows, columns=columns, cells=cells, rhs=rhs, bounds=bounds)


def variable_sides(model, column):
    bounds = model['bounds']
    if (column, 'FX') in bounds:
        value = bounds[column, 'FX']
        return value, value
    upper = bounds.get((column, 'UP'))
    lower = bounds.get((column, 'LO'), None if upper is not None and upper < 0 else Fraction(0))
    require(lower is None or upper is None or lower <= upper, 'crossed bounds')
    return lower, upper


def audit(c_source, fortran_source, screen_source, explicit_source):
    started = time.monotonic_ns()
    marker, alternate, screen, explicit = [read_mps(path, carriage_control=i == 1)
                                         for i, path in enumerate((c_source, fortran_source,
                                                                   screen_source, explicit_source))]
    require(marker == alternate, 'decoder fields differ')
    require(marker['rows'].get("'EGROUP'") == marker['rows'].get("'ENDX'") == 'E',
            'missing equality markers')
    require(not any(row in marker['rhs'] for row in ("'EGROUP'", "'ENDX'")), 'marker RHS unsupported')
    groups: list[Group] = []
    current: Group | None = None
    end_column = None
    marker_columns = set()
    for column in marker['columns']:
        entries = {row: value for (row, col), value in marker['cells'].items() if col == column}
        if "'EGROUP'" in entries:
            require(end_column is None and set(entries) == {"'EGROUP'"}, 'mixed/late group marker')
            require(not any(col == column for col, kind in marker['bounds']), 'bounded marker column')
            require(current is None or current['members'], 'empty group')
            current = {'marker_column': column, 'members': [],
                       'rhs': str(entries["'EGROUP'"]), 'explicit_row': column}
            groups.append(current)
            marker_columns.add(column)
        elif "'ENDX'" in entries:
            require(current is not None and current['members'] and end_column is None and
                    entries == {"'ENDX'": Fraction(0)}, 'unsupported ENDX marker')
            require(not any(col == column for col, kind in marker['bounds']), 'bounded ENDX column')
            end_column, current = column, None
            marker_columns.add(column)
        elif current is not None:
            require(variable_sides(marker, column)[0] is not None and variable_sides(marker, column)[0] >= 0,
                    'group variable lacks nonnegative lower bound')
            current['members'].append(column)
    require(groups and end_column is not None, 'unterminated groups')
    ordinary_rows = {row: kind for row, kind in marker['rows'].items() if "'" not in row}
    ordinary_columns = [column for column in marker['columns'] if column not in marker_columns]
    ordinary_cells = {key: value for key, value in marker['cells'].items()
                      if key[0] in ordinary_rows and key[1] not in marker_columns}
    stripped = dict(rows=ordinary_rows, columns=ordinary_columns, cells=ordinary_cells,
                    rhs=marker['rhs'], bounds=marker['bounds'])
    require(stripped == screen, 'marker-stripped fields differ from STANDATA')
    require(ordinary_columns == explicit['columns'], 'explicit variable order mismatch')
    require(marker['bounds'] == explicit['bounds'], 'explicit bound records differ')
    require(all(variable_sides(marker, col) == variable_sides(explicit, col) for col in ordinary_columns),
            'explicit default bounds differ')
    require({row: kind for row, kind in explicit['rows'].items() if row in ordinary_rows} == ordinary_rows,
            'common row types differ')
    added_rows = {row for row in explicit['rows'] if row not in ordinary_rows}
    require(added_rows == {group['explicit_row'] for group in groups}, 'unexpected added/missing rows')
    for group in groups:
        row = group['explicit_row']
        require(explicit['rows'][row] == 'E', 'group is not an explicit equality')
        require(explicit['rhs'].get(row, Fraction(0)) == Fraction(group['rhs']), 'group RHS mismatch')
        require({col: value for (r, col), value in explicit['cells'].items() if r == row} ==
                {col: Fraction(1) for col in group['members']}, 'group member/coefficient mismatch')
    require({row: value for row, value in explicit['rhs'].items() if row in ordinary_rows} == marker['rhs'],
            'common RHS records differ')
    differences = []
    keys = set(ordinary_cells) | {key for key in explicit['cells'] if key[0] in ordinary_rows}
    for row, column in sorted(keys):
        left = ordinary_cells.get((row, column), Fraction(0))
        right = explicit['cells'].get((row, column), Fraction(0))
        if left != right:
            differences.append(dict(row=row, column=column, marker=str(left), explicit=str(right)))
    objective = next(row for row, kind in ordinary_rows.items() if kind == 'N')
    return dict(decoder_fields_equal=True, marker_stripped_equals_standata=True,
                groups=groups, end_marker_column=end_column, common_coefficient_differences=differences,
                explicit_identity_established=not differences,
                interpretation='Each EGROUP column declares the RHS for the following columns up to the next marker; ENDX closes the groups. Explicit equality membership/RHS independently checked against STANDMPS, not inferred from dimensions.',
                semantics_limit='This validates the distributed explicit-row interpretation; it does not recover unavailable corporate/paper-era input or prove another mapping impossible.',
                objective_row=objective, objective_sense='min', objective_offset='0',
                row_map=[dict(source=row, explicit=row) for row in ordinary_rows],
                variable_map=[dict(source_index=i, name=col, explicit_index=ordinary_columns.index(col)
                                   if col in ordinary_columns else None)
                              for i, col in enumerate(marker['columns'])],
                original_rows=len(marker['rows']), original_columns=len(marker['columns']),
                decoded_exact_decimal_cells=len(marker['cells']),
                input_identities={str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                                  for path in (c_source, fortran_source, screen_source, explicit_source)},
                auditor_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                elapsed_ns=time.monotonic_ns()-started,
                observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('c_source', 'fortran_source', 'screen_source', 'explicit_source', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = audit(args.c_source, args.fortran_source, args.screen_source, args.explicit_source)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps(dict(decoder_fields_equal=result['decoder_fields_equal'],
                          explicit_identity_established=result['explicit_identity_established'])))


if __name__ == '__main__':
    main()
