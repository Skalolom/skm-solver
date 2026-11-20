#!/usr/bin/env python3
"""Audit a proposed sufficient row mapping of independently audited imports.

Exact binary64 rationals, no solver/producer imports. Unmapped rows remain
unresolved. Failed mapping identities reject the proposal; they do not prove
that no other mathematical equivalence exists. Linear combinations are allowed
only for equality rows; inequalities use an identical row in this narrow audit.
"""
import argparse
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path


def require(value, reason):
    if not value:
        raise ValueError(reason)


def row_vector(row):
    value = {j: Q(float.fromhex(v)) for j,v in row['a']}
    require(len(value) == len(row['a']), 'duplicate coordinate')
    return {j:v for j,v in value.items() if v}


def rank(rows):
    pivots = {}
    for row in rows:
        row = dict(row)
        while row:
            column = min(row)
            value = row[column]
            if column not in pivots:
                pivots[column] = {j:v/value for j,v in row.items()}
                break
            for j,v in pivots[column].items():
                row[j] = row.get(j, Q(0)) - value*v
                if not row[j]:
                    del row[j]
    return len(pivots)


def audit(left, right, mapping):
    require(len(mapping) <= 2048, 'mapping size limit')
    for field in ('column_names',):
        require(left[field] == right[field], 'variable order mismatch')
    for field in ('sense', 'offset', 'c', 'bounds'):
        require(left['model'][field] == right['model'][field], field+' mismatch')
    old = dict(zip(left['row_names'], left['model']['rows']))
    new = dict(zip(right['row_names'], right['model']['rows']))
    require(len(old) == len(left['row_names']) and len(new) == len(right['row_names']), 'duplicate row name')
    equality_names = {name for name,row in old.items() if row['lower'] is not None and row['lower'] == row['upper']}
    equalities, identical_inequalities, proved = [], set(), []
    for name, terms in mapping.items():
        require(name in new and 0 < len(terms) <= 2048, 'unknown target/empty/oversize mapping')
        row = new[name]
        require(all(n in old and Q(f) != 0 for n,f in terms), 'unknown source/zero factor')
        if len(terms) == 1 and terms[0][1] == '1' and old[terms[0][0]] == row:
            source = terms[0][0]
            if source in equality_names:
                equalities.append({source:Q(1)})
            else:
                identical_inequalities.add(source)
        else:
            require(row['lower'] is not None and row['lower'] == row['upper'], 'only equality combinations supported')
            coefficients, rhs, combination = {}, Q(0), {}
            for source, factor in terms:
                require(source in equality_names, 'combination includes inequality')
                factor = Q(factor)
                combination[source] = combination.get(source,Q(0)) + factor
                rhs += factor*Q(float.fromhex(old[source]['lower']))
                for j,v in row_vector(old[source]).items():
                    coefficients[j] = coefficients.get(j,Q(0)) + factor*v
            require({j:v for j,v in coefficients.items() if v} == row_vector(row) and
                    rhs == Q(float.fromhex(row['lower'])), 'row mapping identity failed: '+name)
            equalities.append({j:v for j,v in combination.items() if v})
        proved.append(name)
    unresolved = [n for n in new if n not in mapping]
    sufficient = (not unresolved and rank(equalities) == len(equality_names) and
                  identical_inequalities == set(old)-equality_names)
    return dict(proved_rows=proved, unresolved_target_rows=unresolved,
                all_target_rows_proved=not unresolved, mutual_equality_row_span=sufficient,
                sufficient_equivalence_established=sufficient,
                meaning='A sufficient test only; unresolved rows or refusal do not prove mathematical inequivalence')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('left', 'right', 'mapping'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = audit(*[json.loads(path.read_text()) for path in (args.left,args.right,args.mapping)])
    result['identities'] = {name:hashlib.sha256(getattr(args,name).read_bytes()).hexdigest()
                            for name in ('left','right','mapping')}
    result['auditor_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    print(json.dumps(result, sort_keys=True))
