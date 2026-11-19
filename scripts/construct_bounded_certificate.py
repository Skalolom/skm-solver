#!/usr/bin/env python3
"""Bounded active-set research constructor; no production basis/LP API."""
import argparse
import itertools
import json
import math
import pathlib
import time
from fractions import Fraction as Q

import certified_gap as gap

VERSION = 'bounded-active-set-v1'
LIMITS = dict(input_bytes=1024**2, n=12, rows=24, nonzeros=288, sides=64,
              combinations=256, reconstructions=16, steps=2_000_000,
              bits=16384, payload_bytes=32*1024**2)


class Budget(gap.Ledger):
    def __init__(self, steps):
        super().__init__(steps)
        self.combinations = self.reconstructions = self.numeric_solves = 0
        self.workspace_slots = 0
        self.phases = {}

    def phase(self, name):
        self.phases[name] = self.steps

    def snapshot(self):
        return dict(steps=self.steps, limit=self.limit, peak_bits=self.peak_bits,
                    scalar_slots=self.scalar_slots, logical_payload_bytes=self.scalar_slots*4112,
                    combinations=self.combinations, reconstructions=self.reconstructions,
                    numerical_solves=self.numeric_solves, phase_end_steps=self.phases.copy(),
                    dense_workspace_slots=self.workspace_slots,
                    backend_fill='Unavailable', hard_memory='Unavailable')


def solve(a, b, work, exact):
    """Partial-pivot elimination; every attempted solve shares the same budget."""
    n = len(b)
    work.charge(n*(n+1))
    matrix = [row[:] + [rhs] for row, rhs in zip(a, b)]
    scale = max((abs(v) for row in a for v in row), default=0)
    work.charge(n*n)
    for j in range(n):
        work.charge(n-j)
        pivot = max(range(j, n), key=lambda i: abs(matrix[i][j]))
        if matrix[pivot][j] == 0 or (not exact and abs(matrix[pivot][j]) <= scale*1e-12):
            return None
        matrix[j], matrix[pivot] = matrix[pivot], matrix[j]
        for i in range(j+1, n):
            ratio = work.op('/', matrix[i][j], matrix[j][j]) if exact else numeric('/', matrix[i][j], matrix[j][j], work)
            for k in range(j, n+1):
                if exact:
                    matrix[i][k] = work.op('+', matrix[i][k], -work.op('*', ratio, matrix[j][k]))
                else:
                    matrix[i][k] = numeric('-', matrix[i][k], numeric('*', ratio, matrix[j][k], work), work)
    x = [Q(0) if exact else 0.]*n
    for i in reversed(range(n)):
        rhs = matrix[i][n]
        for j in range(i+1, n):
            rhs = work.op('+', rhs, -work.op('*', matrix[i][j], x[j])) if exact else numeric('-', rhs, numeric('*', matrix[i][j], x[j], work), work)
        x[i] = work.op('/', rhs, matrix[i][i]) if exact else numeric('/', rhs, matrix[i][i], work)
    return x


def numeric(kind, a, b, work):
    work.charge()
    value = {'+': lambda: a+b, '-': lambda: a-b, '*': lambda: a*b, '/': lambda: a/b}[kind]()
    if not math.isfinite(value):
        raise ArithmeticError('nonfinite numerical candidate')
    return value


def prepare(value, work):
    m, request = value['model'], value['request']
    gap.require(request['mapping'] == 'Original', 'unsupported mapping adapter')
    gap.require(request['claim'] in ('Optimal', 'Gap'), 'unsupported construction claim')
    gap.require(m['sense'] in ('min', 'max'), 'objective sense')
    gap.require(isinstance(m['revision'], str), 'revision')
    n = len(m['c'])
    z = sum(len(row['a']) for row in m['rows'])
    if not 0 < n <= LIMITS['n'] or len(m['rows']) > LIMITS['rows'] or z > LIMITS['nonzeros']:
        raise gap.Limit('construction dimensions')
    gap.require(len(m['bounds']) == n, 'bound dimensions')
    # Reserve all candidate sets, expanded dense sides, two exact workspaces,
    # and the old checker's independent live storage before allocation.
    box_entries = len(request['box']['coefficients']) if request['confidence'] == 'Box' else 0
    work.workspace_slots = 2*n*(n+1)
    reservation = 16*(n+len(m['rows'])+z+box_entries+1)+64*(n+1)+256*(3*n+1)+work.workspace_slots
    work.scalar_slots = reservation
    if work.scalar_slots*4112 > LIMITS['payload_bytes']:
        raise gap.Limit('construction logical payload')
    work.charge(work.scalar_slots)
    canonical = json.loads(json.dumps(m))
    if m['sense'] == 'max':
        canonical['c'] = [(-float.fromhex(v)).hex() for v in m['c']]
        canonical['offset'] = (-float.fromhex(m['offset'])).hex()
    canonical['sense'] = 'min'
    # Validate original numbers even for max: canonicalization must not turn
    # a noncanonical supplied representation into valid original input.
    for text in m['c']+[m['offset']]:
        work.binary64(text)
    # Ticket 67 decoder checks declarations, sides and original exact bits.
    count = 0
    for lo, hi in [(r['lower'], r['upper']) for r in m['rows']]+m['bounds']:
        lower = None if lo is None else work.binary64(lo)
        upper = None if hi is None else work.binary64(hi)
        count += 1 if lower is not None and lower == upper else (lo is not None)+(hi is not None)
    if count > LIMITS['sides']:
        raise gap.Limit('expanded sides')
    packet = dict(version=gap.VERSION, model_sha256=gap.digest(canonical), revision=m['revision'],
                  mapping='Original', confidence=request['confidence'], claim=request['claim'],
                  x=['0']*n, y=['0']*count, d=['0']*n)
    if request['confidence'] == 'Box':
        packet['box'] = request['box']
    if request['claim'] == 'Gap':
        packet['gap_limit'] = request['gap_limit']
        gap.require(len(request['primal_candidate']) == n, 'primal candidate dimensions')
        packet['x'] = [str(work.binary64(v)) for v in request['primal_candidate']]
        gap.require(work.rational(request['gap_limit']) >= 0, 'negative gap limit')
    c, offset, constraints, _ = gap.decode(canonical, packet, work)
    work.scalar_slots = reservation
    dense = [[Q(0)]*n for _ in constraints]
    for row, (entries, _, _) in zip(dense, constraints):
        for j, v in entries:
            work.charge()
            row[j] = v
    work.phase('preparation')
    return canonical, packet, c, offset, constraints, dense


def construct(value, *, steps=LIMITS['steps']):
    gap.require(type(steps) is int and 0 <= steps <= LIMITS['steps'], 'step allowance')
    work = Budget(steps)
    start = time.monotonic_ns()
    output = dict(version=VERSION, status='Invalid', lower=None, upper=None, gap=None,
                  source_confidence='Unavailable')
    try:
        raw = json.dumps(value, sort_keys=True)
        if len(raw.encode()) > LIMITS['input_bytes']:
            raise gap.Limit('input bytes')
        work.charge(4+(len(raw)+63)//64)
        output.update(model_sha256=gap.digest(value['model']), request_sha256=gap.digest(value['request']))
        canonical, packet, c, offset, sides, a = prepare(value, work)
        n = len(c)
        work.charge(len(a)*(n+1)+n)
        af = [[float(v) for v in row] for row in a]
        bf = [float(side[1]) for side in sides]
        cf = [float(v) for v in c]
        candidates = []
        for active in itertools.islice(itertools.combinations(range(len(sides)), n), LIMITS['combinations']):
            work.combinations += 1
            work.charge(n*(n+1))
            matrix = [af[i] for i in active]
            rhs = [bf[i] for i in active]
            try:
                work.numeric_solves += 1
                x = solve(matrix, rhs, work, False)
                if x is None:
                    continue
                work.numeric_solves += 1
                y = solve([list(v) for v in zip(*matrix)], [-v for v in cf], work, False)
                if y is None:
                    continue
                # Numerical filters select candidates only; they prove nothing.
                feasible = True
                for row, bound, side in zip(af, bf, sides):
                    activity = 0.
                    for u, v in zip(row, x):
                        activity = numeric('+', activity, numeric('*', u, v, work), work)
                    work.charge()
                    feasible &= abs(activity-bound) <= 1e-7 if side[2] else activity <= bound+1e-7
                work.charge(n)
                if feasible and all(sides[i][2] or v >= -1e-7 for i, v in zip(active, y)):
                    objective = 0.
                    for u, v in zip(cf, x):
                        objective = numeric('+', objective, numeric('*', u, v, work), work)
                    candidates.append((objective, active, [v.hex() for v in x], [v.hex() for v in y]))
            except (ArithmeticError, OverflowError):
                continue
        work.charge(max(1, len(candidates)**2))  # conservative finite sorting reservation
        candidates.sort()
        work.phase('numerical_search')
        output['status'] = 'Inconclusive'
        output['reason'] = 'no exactly checked candidate in finite search prefix'
        last = None
        for _, active, numeric_x, numeric_y in candidates[:LIMITS['reconstructions']]:
            work.reconstructions += 1
            x = solve([a[i] for i in active], [sides[i][1] for i in active], work, True)
            y = solve([list(v) for v in zip(*(a[i] for i in active))], [-v for v in c], work, True)
            if x is None or y is None:
                continue
            packet['y'] = ['0']*len(sides)
            for i, v in zip(active, y):
                packet['y'][i] = str(v)
            if packet['claim'] == 'Optimal':
                packet['x'] = list(map(str, x))
            work.charge(n+len(sides)+(len(json.dumps(packet))+63)//64)
            checked = gap.check(dict(model=canonical, packet=packet), steps=work.limit-work.steps)
            work.charge(checked['ledger']['steps'])
            work.peak_bits = max(work.peak_bits, checked['ledger'].get('peak_bits', 0))
            if checked['status'] == 'ResourceLimit':
                raise gap.Limit('shared final checking allowance')
            if checked['status'] == 'Invalid':
                raise ValueError(checked['reason'])
            last = dict(packet=json.loads(json.dumps(packet)), normalized_result=checked,
                        active=list(active), numerical_x=numeric_x, numerical_y=numeric_y)
            if checked['status'] in ('Optimal', 'Gap'):
                break
        work.phase('reconstruction_and_checking')
        if last is not None:
            output['certificate'] = last
            checked = last['normalized_result']
            output['status'] = checked['status']
            output['source_confidence'] = checked['source_confidence']
            lower, upper = checked['lower'], checked['upper']
            if value['model']['sense'] == 'max':
                lower, upper = (str(-Q(upper)) if upper is not None else None,
                                str(-Q(lower)) if lower is not None else None)
            output.update(lower=lower, upper=upper, gap=checked['gap'])
            if output['status'] in ('Optimal', 'Gap'):
                output.pop('reason', None)
        work.charge(4+(len(json.dumps(output))+63)//64)
    except gap.Limit as error:
        output.update(status='ResourceLimit', reason=str(error), lower=None, upper=None, gap=None,
                      source_confidence='Unavailable')
        output.pop('certificate', None)
    except (ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as error:
        output.update(status='Invalid', reason=str(error), lower=None, upper=None, gap=None,
                      source_confidence='Unavailable')
        output.pop('certificate', None)
    output['ledger'] = work.snapshot()
    output['elapsed_ns'] = time.monotonic_ns()-start
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=LIMITS['steps'])
    args = parser.parse_args()
    with args.path.open('rb') as stream:
        raw = stream.read(LIMITS['input_bytes']+1)
    gap.require(len(raw) <= LIMITS['input_bytes'], 'input byte cap')
    def unique(pairs):
        result = {}
        for key, value in pairs:
            gap.require(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    print(json.dumps(construct(json.loads(raw, object_pairs_hook=unique), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
