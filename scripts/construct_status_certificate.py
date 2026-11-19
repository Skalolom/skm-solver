#!/usr/bin/env python3
"""Bounded ticket-69 LP status research constructor; no operational solver API."""
import argparse
import copy
import itertools
import json
import pathlib
import time
from fractions import Fraction as Q

import certified_gap as gap

VERSION = 'bounded-status-construction-v1'
LIMITS = dict(input_bytes=1024**2, n=6, rows=12, nonzeros=72, sides=24,
              attempts=1024, rank_reductions=3, steps=2_000_000, bits=16384,
              packet_bytes=512*1024, result_bytes=1024**2, payload_bytes=32*1024**2)
# Conservative block reservation precedes all encoding, hashing and rational
# formatting, including failed attempts and the inherited checker's encoding.
# These are logical reservations, not claims about CPU instruction counts.
SERIALIZATION_STEPS = 4+(12*LIMITS['input_bytes']+8*LIMITS['packet_bytes']+
                        4*LIMITS['result_bytes']+63)//64


class Budget(gap.Ledger):
    def __init__(self, steps):
        super().__init__(steps)
        self.attempts = self.singular = self.rank_reductions = self.checks = 0
        self.workspace_slots = 0
        self.serialization_steps = 0
        self.phases = {}

    def snapshot(self):
        return dict(steps=self.steps, limit=self.limit, peak_bits=self.peak_bits,
                    control_reserved_steps=64,
                    scalar_slots=self.scalar_slots, logical_payload_bytes=4112*self.scalar_slots,
                    dense_workspace_slots=self.workspace_slots, basis_attempts=self.attempts,
                    singular_attempts=self.singular, rank_reductions=self.rank_reductions,
                    final_checks=self.checks, numerical_solves=0, phase_end_steps=self.phases.copy(),
                    serialization_reserved_steps=self.serialization_steps,
                    backend_fill='Unavailable', hard_memory='Unavailable')


def eliminate(a, b, work):
    """Exact RREF, including RHS; None means inconsistent auxiliary equations."""
    rows, columns = len(b), len(a[0]) if a else 0
    work.charge(rows*(columns+1))
    matrix = [row[:] + [rhs] for row, rhs in zip(a, b)]
    rank, pivots = 0, []
    for j in range(columns):
        work.charge(rows-rank)
        pivot = next((i for i in range(rank, rows) if matrix[i][j] != 0), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        divisor = matrix[rank][j]
        matrix[rank] = [work.op('/', v, divisor) for v in matrix[rank]]
        for i in range(rows):
            work.charge()
            if i == rank or matrix[i][j] == 0:
                continue
            factor = matrix[i][j]
            matrix[i] = [work.op('+', u, -work.op('*', factor, v))
                         for u, v in zip(matrix[i], matrix[rank])]
        pivots.append(j)
        rank += 1
        if rank == rows:
            break
    work.charge(rows-rank)
    if any(row[-1] != 0 for row in matrix[rank:]):
        return None
    return matrix[:rank], pivots


def conic(a, b, columns, work):
    """Find E*z=b,z>=0 using one shared finite basic-column search prefix."""
    work.rank_reductions += 1
    if work.rank_reductions > LIMITS['rank_reductions']:
        raise gap.Limit('rank reduction limit')
    reduced = eliminate(a, b, work)
    if reduced is None:
        return None
    matrix, _ = reduced
    rank = len(matrix)
    if rank == 0:
        work.charge(columns)
        return [Q(0)]*columns
    for active in itertools.combinations(range(columns), rank):
        if work.attempts == LIMITS['attempts']:
            return None
        work.attempts += 1
        work.charge(rank*(rank+1))
        solved = eliminate([[row[j] for j in active] for row in matrix],
                           [row[-1] for row in matrix], work)
        if solved is None or len(solved[1]) != rank:
            work.singular += 1
            continue
        values = [row[-1] for row in solved[0]]
        work.charge(rank)
        if any(v < 0 for v in values):
            continue
        work.charge(columns)
        answer = [Q(0)]*columns
        for j, v in zip(active, values):
            answer[j] = v
        return answer
    return None


def prepare(value, work):
    model, request = value['model'], value['request']
    gap.require(set(value) == {'model', 'request'}, 'model/request inputs only')
    gap.require(set(model) == {'revision', 'sense', 'c', 'offset', 'rows', 'bounds'}, 'LP model fields')
    gap.require(set(request) == ({'claim', 'confidence', 'mapping', 'box'} if
                request['confidence'] == 'Box' else {'claim', 'confidence', 'mapping'}), 'request fields')
    gap.require(request['claim'] in ('Infeasible', 'Unbounded'), 'construction claim')
    gap.require(request['mapping'] == 'Original', 'unsupported adapter')
    gap.require(model['sense'] in ('min', 'max'), 'objective sense')
    n, rows = len(model['c']), model['rows']
    z = sum(len(row['a']) for row in rows)
    if not 0 < n <= LIMITS['n'] or len(rows) > LIMITS['rows'] or z > LIMITS['nonzeros']:
        raise gap.Limit('construction dimensions')
    gap.require(len(model['bounds']) == n, 'bound dimensions')
    box_entries = len(request['box']['coefficients']) if request['confidence'] == 'Box' else 0
    # Reserve expanded sides, largest augmented auxiliary system, RREF/candidate
    # copies, split vectors and final checker live storage before allocation.
    s = min(2*(len(rows)+n), LIMITS['sides'])
    work.workspace_slots = 3*(s+1)*(2*n+s+2)+3*(s+1)**2
    work.scalar_slots = work.workspace_slots+16*(n+len(rows)+z+box_entries+1)+128
    if work.scalar_slots*4112 > LIMITS['payload_bytes']:
        raise gap.Limit('construction logical payload')
    work.charge(work.scalar_slots)
    count = 0
    for lo, hi in [(r['lower'], r['upper']) for r in rows]+model['bounds']:
        lower = None if lo is None else work.binary64(lo)
        upper = None if hi is None else work.binary64(hi)
        count += 1 if lower is not None and lower == upper else (lo is not None)+(hi is not None)
    if count > LIMITS['sides']:
        raise gap.Limit('expanded sides')
    canonical = copy.deepcopy(model)
    # Validate original hex representations before exact sign normalization.
    for text in model['c']+[model['offset']]:
        work.binary64(text)
    if model['sense'] == 'max':
        canonical['c'] = [(-float.fromhex(v)).hex() for v in model['c']]
        canonical['offset'] = (-float.fromhex(model['offset'])).hex()
    canonical['sense'] = 'min'
    packet = dict(version=gap.VERSION, model_sha256=gap.digest(canonical), revision=model['revision'],
                  claim=request['claim'], confidence=request['confidence'], mapping='Original',
                  x=['0']*n, d=['0']*n, y=['0']*count)
    if request['confidence'] == 'Box':
        packet['box'] = request['box']
    reservation = work.scalar_slots
    c, _, sides, _ = gap.decode(canonical, packet, work)
    work.scalar_slots = reservation
    work.charge(count*n)
    dense = [[Q(0)]*n for _ in sides]
    for row, (entries, _, _) in zip(dense, sides):
        for j, v in entries:
            work.charge()
            row[j] = v
    work.phases['preparation'] = work.steps
    return canonical, packet, c, sides, dense


def farkas(sides, dense, n, work):
    # A free equality multiplier y=y_plus-y_minus. Keep this exact mapping
    # explicit so the final original-side check need not trust the reduction.
    mapping = [(i, sign) for i, side in enumerate(sides)
               for sign in ((1, -1) if side[2] else (1,))]
    work.charge((n+1)*len(mapping))
    a = [[sign*dense[i][j] for i, sign in mapping] for j in range(n)]
    a.append([sign*sides[i][1] for i, sign in mapping])
    answer = conic(a, [Q(0)]*n+[Q(-1)], len(mapping), work)
    if answer is None:
        return None
    y = [Q(0)]*len(sides)
    for (i, sign), v in zip(mapping, answer):
        y[i] = work.op('+', y[i], sign*v)
    return y


def point_or_ray(sides, dense, c, ray, work):
    n = len(c)
    slack_count = sum(not side[2] for side in sides)
    columns = 2*n+slack_count
    work.charge((len(sides)+1)*(columns+1))
    a, b, slack = [], [], 2*n
    for row, (_, rhs, equality) in zip(dense, sides):
        expanded = row+[-v for v in row]+[Q(0)]*slack_count
        if not equality:
            expanded[slack] = Q(1)
            slack += 1
        a.append(expanded)
        b.append(Q(0) if ray else rhs)
    if ray:
        a.append(c+[-v for v in c]+[Q(0)]*slack_count)
        b.append(Q(-1))
    answer = conic(a, b, columns, work)
    if answer is None:
        return None
    return [work.op('+', answer[j], -answer[n+j]) for j in range(n)]


def construct(value, *, steps=LIMITS['steps']):
    gap.require(type(steps) is int and 0 <= steps <= LIMITS['steps'], 'step allowance')
    work, start = Budget(steps), time.monotonic_ns()
    result = dict(version=VERSION, status='Invalid', scope='LP', lower=None, upper=None,
                  gap=None, source_confidence='Unavailable')
    try:
        work.charge(SERIALIZATION_STEPS)
        work.serialization_steps = SERIALIZATION_STEPS
        raw = json.dumps(value, sort_keys=True)
        if len(raw.encode()) > LIMITS['input_bytes']:
            raise gap.Limit('input bytes')
        result.update(model_sha256=gap.digest(value['model']), request_sha256=gap.digest(value['request']))
        canonical, packet, c, sides, dense = prepare(value, work)
        result.update(status='Inconclusive', reason='no certificate in shared finite search prefix')
        if packet['claim'] == 'Infeasible':
            y = farkas(sides, dense, len(c), work)
            found = y is not None
            if found:
                packet['y'] = list(map(str, y))
            work.phases['farkas_search'] = work.steps
        else:
            x = point_or_ray(sides, dense, c, False, work)
            work.phases['feasible_start_search'] = work.steps
            d = point_or_ray(sides, dense, c, True, work) if x is not None else None
            work.phases['recession_search'] = work.steps
            found = x is not None and d is not None
            if found:
                packet.update(x=list(map(str, x)), d=list(map(str, d)))
        if found:
            work.charge(len(c)+len(sides))
            if len(json.dumps(packet).encode()) > LIMITS['packet_bytes']:
                raise gap.Limit('packet bytes')
            work.checks += 1
            checked = gap.check(dict(model=canonical, packet=packet), steps=work.limit-work.steps)
            work.charge(checked['ledger']['steps'])
            work.peak_bits = max(work.peak_bits, checked['ledger'].get('peak_bits', 0))
            if checked['status'] == 'ResourceLimit':
                raise gap.Limit('shared final checking allowance')
            gap.require(checked['status'] == packet['claim'], 'reconstructed candidate failed original checking')
            result.update(status=checked['status'], source_confidence=checked['source_confidence'],
                          certificate=dict(packet=packet, normalized_result=checked))
            result.pop('reason', None)
        work.phases['checking'] = work.steps
        # Leave room for ledger/elapsed fields attached after error handling.
        if len(json.dumps(result).encode())+4096 > LIMITS['result_bytes']:
            raise gap.Limit('result bytes')
        work.charge(4)
    except gap.Limit as error:
        result.update(status='ResourceLimit', reason=str(error), source_confidence='Unavailable')
        result.pop('certificate', None)
    except (ValueError, KeyError, TypeError, OverflowError, ZeroDivisionError) as error:
        result.update(status='Invalid', reason=str(error), source_confidence='Unavailable')
        result.pop('certificate', None)
    result['ledger'] = work.snapshot()
    result['elapsed_ns'] = time.monotonic_ns()-start
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=pathlib.Path)
    parser.add_argument('--steps', type=int, default=LIMITS['steps'])
    args = parser.parse_args()
    with args.path.open('rb') as stream:
        raw = stream.read(LIMITS['input_bytes']+1)
    gap.require(len(raw) <= LIMITS['input_bytes'], 'input bytes')
    def unique(pairs):
        value = {}
        for key, item in pairs:
            gap.require(key not in value, 'duplicate key')
            value[key] = item
        return value
    print(json.dumps(construct(json.loads(raw, object_pairs_hook=unique), steps=args.steps), sort_keys=True))


if __name__ == '__main__':
    main()
