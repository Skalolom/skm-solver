#!/usr/bin/env python3
"""Ticket 64 bounded constructor, deliberately separate from offline references.

Only square equality probes with free variables are constructed here. Two
first-nonzero-pivot sparse eliminations share one exact allowance with the
ticket-63 checker. No numerical search, factors, inverse or reference fallback.
"""
import argparse
import json
import pathlib
from fractions import Fraction as Q

from rational_witness import LIMITS, VERSION, Ledger, Limit, check, digest, load, require

LIVE_ENTRIES = 262144
SCALAR_BYTES = 4112


class Construction(Ledger):
    def __init__(self, steps):
        super().__init__(steps)
        self.peak_entries = 0
        self.peak_fill_entries = 0
        self.eliminations = 0
        self.created_fill_entries = 0
        self.payload_bytes = 0
        self.requested_base_payload_bytes = 0
        self.requested_entries = 0

    def entries(self, count, original):
        self.requested_entries = max(self.requested_entries, count)
        if count > LIVE_ENTRIES or self.payload_bytes+count*SCALAR_BYTES > LIMITS['payload_bytes']:
            raise Limit('live elimination entry/payload limit')
        self.peak_entries = max(self.peak_entries, count)
        self.peak_fill_entries = max(self.peak_fill_entries, count-original, 0)

    def report(self):
        return dict(steps=self.steps, limit=self.limit, peak_bits=self.peak_bits,
                    peak_entries=self.peak_entries, peak_fill_entries=self.peak_fill_entries,
                    created_fill_entries=self.created_fill_entries, requested_entries=self.requested_entries,
                    eliminations=self.eliminations, base_payload_bytes=self.payload_bytes,
                    requested_base_payload_bytes=self.requested_base_payload_bytes,
                    peak_payload_bytes=self.payload_bytes+self.peak_entries*SCALAR_BYTES)


def eliminate(a, b, work):
    """Owned sparse Gaussian elimination, first nonzero row, no reordering retry."""
    work.eliminations += 1
    require(work.eliminations <= 2, 'construction elimination count')
    n = len(a)
    original = live = sum(map(len, a))
    work.entries(live, original)
    work.charge(live+n)  # owned row/RHS copy
    rows, rhs = [row.copy() for row in a], b[:]
    for j in range(n):
        pivot = None
        for i in range(j, n):
            if work.op('==', rows[i].get(j, Q(0)), Q(0)) is False:
                pivot = i
                break
        if pivot is None:
            return None
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rhs[j], rhs[pivot] = rhs[pivot], rhs[j]
        for i in range(j+1, n):
            if work.op('==', rows[i].get(j, Q(0)), Q(0)):
                continue
            ratio = work.op('/', rows[i].pop(j), rows[j][j])
            live -= 1
            for col, value in rows[j].items():
                if col <= j:
                    continue
                value = work.op('+', rows[i].get(col, Q(0)),
                                -work.op('*', ratio, value))
                work.charge()  # exact zero test before sparse insertion/removal
                if value:
                    if col not in rows[i]:
                        work.entries(live+1, original)  # reserve before insertion
                        live += 1
                        work.created_fill_entries += 1
                    rows[i][col] = value
                elif col in rows[i]:
                    del rows[i][col]
                    live -= 1
            rhs[i] = work.op('+', rhs[i], -work.op('*', ratio, rhs[j]))
    point = [Q(0)]*n
    for j in reversed(range(n)):
        value = rhs[j]
        for col, coefficient in rows[j].items():
            if col > j:
                value = work.op('+', value, -work.op('*', coefficient, point[col]))
        point[j] = work.op('/', value, rows[j][j])
    return point


def construct(model, *, steps=LIMITS['steps']):
    """Return the entire attempt, retaining consumed work on every refusal."""
    require(type(steps) is int and 0 <= steps <= LIMITS['steps'], 'step allowance')
    work = Construction(steps)
    record = dict(model=model, packet=None, result=None, status='Invalid')
    try:
        n, rows = len(model['c']), model['rows']
        z = sum(len(row['a']) for row in rows)
        require(0 < n <= LIMITS['n'] and len(rows) == n, 'square probe required')
        require(z <= LIMITS['nonzeros'] and model['sense'] == 'min', 'probe dimensions/sense')
        require(model['bounds'] == [[None, None] for _ in range(n)], 'free probe variables')
        require(all(row['lower'] == row['upper'] and row['lower'] is not None for row in rows),
                'equality probe required')
        # Original model, both orientations, two owned eliminations, vectors,
        # serialization and checker canonical copies; fill is reserved on top.
        work.requested_base_payload_bytes = 16*(2*n+z+1)*SCALAR_BYTES
        if work.requested_base_payload_bytes > LIMITS['payload_bytes']:
            raise Limit('construction base payload reservation')
        work.payload_bytes = work.requested_base_payload_bytes
        work.charge(16*(2*n+z+1))
        a, b = [], []
        for row in rows:
            coefficients, previous = {}, -1
            for j, text in row['a']:
                work.charge()
                require(type(j) is int and previous < j < n, 'column mapping/order')
                v = work.binary64(text)
                require(v != 0, 'explicit zero')
                coefficients[j] = v
                previous = j
            a.append(coefficients)
            b.append(work.binary64(row['upper']))
        c = [work.binary64(v) for v in model['c']]
        work.binary64(model['offset'])
        x = eliminate(a, b, work)
        if x is None:
            record.update(status='SingularConstruction', reason='no nonsingular-basis witness constructed')
        else:
            work.charge(z+n)  # transpose and exact objective negation
            transpose = [{} for _ in range(n)]
            for i, row in enumerate(a):
                for j, value in row.items():
                    transpose[j][i] = value
            y = eliminate(transpose, [-v for v in c], work)
            require(y is not None, 'transpose rank mismatch')
            work.charge(3*n)  # rational formatting and zero ray construction
            packet = dict(version=VERSION, revision=model['revision'], model_sha256=digest(model),
                          mapping='Original', confidence='Unknown', claim='Optimal',
                          x=list(map(str, x)), y=list(map(str, y)), d=['0']*n)
            record['packet'] = packet
            record['result'] = check(record, steps=steps-work.steps)
            record['status'] = record['result']['status']
    except Limit as error:
        record.update(status='ResourceLimit', reason=str(error))
    except (KeyError, ValueError, TypeError, ZeroDivisionError) as error:
        record.update(status='Invalid', reason=str(error))
    record['construction'] = work.report()
    record['combined_steps'] = work.steps+(record['result']['ledger']['steps'] if record['result'] else 0)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=LIMITS['steps'])
    args = parser.parse_args()
    print(json.dumps(construct(load(args.path), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
