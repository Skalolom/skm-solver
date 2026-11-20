#!/usr/bin/env python3
"""Independent original-coordinate dyadic KKT checks for ticket-74 candidates.

Imports neither a solver nor the producer. For minimization the raw solver
convention is c - A.T*pi - reduced_cost = 0; upper row pi<=0, lower row
pi>=0. The dual expression is only a bound if all exact obligations hold.
"""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import resource
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Arithmetic:
    def __init__(self):
        self.steps = 0
        self.peak_bits = 0

    def charge(self):
        assert self.steps < 5_000_000, 'shared arithmetic limit'
        self.steps += 1

    def bounded(self, value):
        self.peak_bits = max(self.peak_bits, value.numerator.bit_length(), value.denominator.bit_length())
        assert self.peak_bits <= 65536, 'operand limit'
        return value

    def binary(self, text):
        self.charge()
        number = float.fromhex(text)
        assert number.hex() == text
        return self.bounded(Q(number))

    def add(self, a, b):
        self.charge()
        return self.bounded(a+b)

    def mul(self, a, b):
        self.charge()
        return self.bounded(a*b)

    def le(self, a, b):
        self.charge()
        return a <= b


def check(name, reference, meter):
    start = time.monotonic_ns()
    initial_steps = meter.steps
    model_path, packet_path = OUT / f'{name}-model.json', OUT / f'{name}-{reference}-candidate.json'
    rec, packet = json.loads(model_path.read_text()), json.loads(packet_path.read_text())
    assert packet['model_file_sha256'] == sha(model_path)
    assert packet['decoded_source_sha256'] == sha(OUT / f'{name}.mps')
    assert packet['executable_identity_sha256'] == sha(OUT / 'reference-identity.json')
    assert packet['settings_sha256'] == sha(OUT / f'{name}-{reference}-settings.json')
    assert packet['value_valid'] and packet['dual_valid']
    model = rec['model']
    assert model['sense'] == 'min'
    x, pi, rc = [[meter.binary(v) for v in packet[k]] for k in ('x', 'row_dual', 'reduced_cost')]
    c = [meter.binary(v) for v in model['c']]
    assert len(x) == len(rc) == len(c) == len(model['bounds'])
    assert len(pi) == len(model['rows'])
    # Pre-admit a conservative scalar-slot reservation. Includes source/model,
    # vectors, exact arithmetic temporaries and result residuals, not Python RSS.
    slots = 16*(len(x)+len(pi)+sum(len(r['a']) for r in model['rows'])+1)
    logical_reservation = slots*(2*65536//8+16)
    # The admitted models need much smaller actual operands. Reserve using a
    # fixed 512-bit dyadic workspace; refuse if any operand exceeds it.
    logical_reservation = slots*(2*512//8+16)
    assert logical_reservation <= 128*1024**2
    primal = dual = meter.binary(model['offset'])
    station = c[:]
    violations, sign_violations, complementarity = [], [], []
    activities = []

    def sides(activity, multiplier, lower, upper):
        nonlocal dual
        lo = None if lower is None else meter.binary(lower)
        hi = None if upper is None else meter.binary(upper)
        if lo is not None:
            violations.append(max(Q(0), meter.add(lo, -activity)))
        if hi is not None:
            violations.append(max(Q(0), meter.add(activity, -hi)))
        if lo == hi:
            assert lo is not None
            side = lo
        elif meter.le(Q(0), multiplier):
            if lo is None:
                sign_violations.append(multiplier)
                side = Q(0)
            else:
                side = lo
        else:
            if hi is None:
                sign_violations.append(-multiplier)
                side = Q(0)
            else:
                side = hi
        dual = meter.add(dual, meter.mul(side, multiplier))
        complementarity.append(abs(meter.mul(multiplier, meter.add(activity, -side))))

    for j, value in enumerate(x):
        primal = meter.add(primal, meter.mul(c[j], value))
        station[j] = meter.add(station[j], -rc[j])
        sides(value, rc[j], *model['bounds'][j])
    for row, multiplier in zip(model['rows'], pi):
        activity = Q(0)
        for j, encoded in row['a']:
            coefficient = meter.binary(encoded)
            activity = meter.add(activity, meter.mul(coefficient, x[j]))
            station[j] = meter.add(station[j], -meter.mul(coefficient, multiplier))
        activities.append(activity)
        sides(activity, multiplier, row['lower'], row['upper'])
    violation = max(violations, default=Q(0))
    sign = max(sign_violations, default=Q(0))
    stationarity = max(map(abs, station), default=Q(0))
    gap = meter.add(primal, -dual)
    objective_error = abs(meter.add(primal, -meter.binary(packet['reported_objective'])))
    gap_limit = meter.mul(Q('0.000001'), max(Q(1), abs(primal), abs(dual)))
    exact = dict(primal_feasible=violation == 0, multiplier_signs=sign == 0,
                 stationary=stationarity == 0, zero_gap=gap == 0)
    numerical = dict(primal_feasible=meter.le(violation, Q('0.0000001')),
                     multiplier_signs=meter.le(sign, Q('0.000000001')),
                     stationary=meter.le(stationarity, Q('0.0000001')),
                     objective_agreement=meter.le(objective_error, gap_limit),
                     objective_gap=meter.le(abs(gap), gap_limit))
    assert meter.peak_bits <= 512, 'admitted workspace operand limit'
    return dict(model=name, reference=reference, candidate_sha256=sha(packet_path),
                model_sha256=sha(model_path), checker_sha256=sha(Path(__file__)),
                returned_status=packet['status'],
                status_request='Optimal; finite primal and dual, signs, stationarity, gap obligations checked',
                exact_obligations=exact, numerical_obligations=numerical,
                usable_approximate_optimal_candidate=all(numerical.values()) and packet['status'].lower() == 'optimal',
                exactly_valid_optimal_witness=all(exact.values()),
                primal_objective=str(primal), formal_dual_objective=str(dual), signed_gap=str(gap),
                primal_objective_float=float(primal), formal_dual_objective_float=float(dual),
                max_primal_violation=str(violation), max_sign_violation=str(sign),
                max_stationarity_residual=str(stationarity),
                max_complementarity_residual=str(max(complementarity, default=Q(0))),
                reported_objective_error=str(objective_error),
                reported_row_activity_error=(str(max(abs(meter.add(a, -meter.binary(b))) for a,b in zip(activities, packet['row_activity'])))
                                             if 'row_activity' in packet else 'Unavailable'),
                arithmetic_operations=meter.steps-initial_steps, peak_operand_bits=meter.peak_bits,
                logical_workspace_reservation_bytes=logical_reservation,
                elapsed_ns=time.monotonic_ns()-start,
                observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                source_confidence='Unavailable',
                authority='Numerical evidence only unless every exact obligation passes; no construction/adoption authority')


if __name__ == '__main__':
    meter, results = Arithmetic(), []
    for name in ('afiro', 'adlittle', 'sc50b'):
        for reference in ('highs', 'scip'):
            results.append(check(name, reference, meter))
    (OUT / 'candidate-checks.json').write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps(results, indent=2))
