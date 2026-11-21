#!/usr/bin/env python3
"""Independent offline decimal/binary64 audit and checks for ticket 88.

No solver or model producer is imported. This evidence CLI admits only the
continuous, single-objective Netlib MPS subset needed by AFIRO, without BOUNDS
or RANGES. Other structure and status witnesses are explicitly refused.
"""
import argparse
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import resource
import time

from audit_documented_application import audit as audit_nominal
from check_application_candidates import Arithmetic


TOLERANCES = {'primal': '1/10000000', 'stationarity': '1/10000000',
              'sign': '1/1000000000', 'objective': '1/1000000'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def audit(directory, name):
    source, frozen = directory / (name+'.mps'), directory / (name+'-model.json')
    require(source.stat().st_size <= 4*1024**2, 'source size limit')
    result = audit_nominal(source, frozen)
    # Separate fixed-field extraction preserves the exact decimal problem;
    # the reused independent auditor proves every nominal rounding cell/map.
    kinds, columns, cells, rhs, tokens = {}, [], {}, {}, []
    section = None
    headers = []
    for lineno, line in enumerate(source.read_text(encoding='ascii').splitlines(), 1):
        if not line.strip() or line.startswith('*'):
            continue
        if line[0] != ' ':
            section = line.split()[0]
            headers.append(section)
            require(headers == ['NAME', 'ROWS', 'COLUMNS', 'RHS', 'ENDATA'][:len(headers)],
                    'unsupported source structure/order')
            continue
        if section == 'ROWS':
            kinds[line[4:12].strip()] = line[1:3].strip()
            continue
        require(section in ('COLUMNS', 'RHS'), 'unsupported source data')
        label = line[4:12].strip()
        if section == 'COLUMNS' and label not in columns:
            columns.append(label)
        for row, text in ((line[14:22].strip(), line[24:36].strip()),
                          (line[39:47].strip(), line[49:61].strip())):
            if not row:
                continue
            exact = Q(text)
            require(max(exact.numerator.bit_length(), exact.denominator.bit_length()) <= 512,
                    'decimal operand limit')
            tokens.append(dict(line=lineno, section=section, label=label, row=row,
                               token=text, rational=str(exact)))
            if section == 'COLUMNS':
                cells[row, label] = str(exact)
            else:
                rhs[row] = str(exact)
    require(headers == ['NAME', 'ROWS', 'COLUMNS', 'RHS', 'ENDATA'], 'incomplete source')
    objective, = [r for r, k in kinds.items() if k == 'N']
    rows = [r for r in kinds if r != objective]
    require(0 < len(columns) <= 2048 and len(rows) <= 2048 and len(cells) <= 40000,
            'decimal model size limit')
    decimal_rows = []
    decimal = dict(sense='min', offset='0',
                   c=[cells.get((objective, c), '0') for c in columns],
                   bounds=[['0', None] for _ in columns], rows=decimal_rows)
    for r in rows:
        decimal_rows.append(dict(
            a=[[j, cells[r, c]] for j, c in enumerate(columns) if (r, c) in cells],
            lower=rhs.get(r, '0') if kinds[r] in ('E', 'G') else None,
            upper=rhs.get(r, '0') if kinds[r] in ('E', 'L') else None))
    request = dict(source_sha256=sha(source), model_sha256=sha(frozen),
                   sense='min', status='Optimal', tolerances=TOLERANCES,
                   arithmetic='Exact rational evaluation of source decimals and nominal binary64; no clipping',
                   mathematical_version='Complete saved MPS bytes, with Netlib minimization/defaults')
    result.update(decimal_model=decimal, source_numeric_tokens=tokens,
                  row_names=rows, column_names=columns, row_kinds=[kinds[r] for r in rows],
                  request=request, request_sha256=hashlib.sha256(canonical(request).encode()).hexdigest(),
                  exact_decimal_model_sha256=hashlib.sha256(canonical(decimal).encode()).hexdigest(),
                  checker_sha256=sha(Path(__file__)),
                  source_confidence='Byte-defined archived mathematical input; upstream/business equivalence not asserted')
    return result


def read_json(path):
    require(path.stat().st_size <= 16*1024**2, 'JSON size limit')
    return json.loads(path.read_text())


def evaluate(model, packet, row_names, column_names, decimal, meter):
    initial_steps = meter.steps

    def number(text):
        if not decimal:
            return meter.binary(text)
        meter.charge()
        return meter.bounded(Q(text))

    x, pi, rc = [[meter.binary(v) for v in packet[k]]
                 for k in ('x', 'row_dual', 'reduced_cost')]
    c = [number(v) for v in model['c']]
    require(len(x) == len(rc) == len(c) == len(model['bounds']) == len(column_names),
            'candidate column dimension')
    require(len(pi) == len(model['rows']) == len(row_names), 'candidate row dimension')
    require(model['sense'] == 'min', 'unsupported objective sense')
    primal = dual = number(model['offset'])
    station = [meter.add(cost, -reduced) for cost, reduced in zip(c, rc)]
    sides = []

    def check_sides(kind, label, activity, multiplier, lower, upper):
        nonlocal dual
        lo = None if lower is None else number(lower)
        hi = None if upper is None else number(upper)
        lower_violation = None if lo is None else max(Q(0), meter.add(lo, -activity))
        upper_violation = None if hi is None else max(Q(0), meter.add(activity, -hi))
        side = lo if multiplier >= 0 else hi
        sign_violation = abs(multiplier) if side is None else Q(0)
        if lo is not None and lo == hi:
            side = lo  # Equality/fixed multipliers are unrestricted.
            sign_violation = Q(0)
        contribution = meter.mul(multiplier, side if side is not None else Q(0))
        dual = meter.add(dual, contribution)
        complementarity = (None if side is None and multiplier != 0 else
                           abs(meter.mul(multiplier, meter.add(activity, -(side or Q(0))))))
        sides.append(dict(kind=kind, name=label, activity=activity, lower=lo, upper=hi,
                          multiplier=multiplier, lower_violation=lower_violation,
                          upper_violation=upper_violation, sign_violation=sign_violation,
                          selected_side=side, formal_dual_contribution=contribution,
                          complementarity_residual=complementarity))

    for label, value, cost, reduced, bounds in zip(column_names, x, c, rc, model['bounds']):
        primal = meter.add(primal, meter.mul(cost, value))
        check_sides('variable', label, value, reduced, *bounds)
    activities = []
    for label, row, multiplier in zip(row_names, model['rows'], pi):
        activity = Q(0)
        for j, text in row['a']:
            coefficient = number(text)
            activity = meter.add(activity, meter.mul(coefficient, x[j]))
            station[j] = meter.add(station[j], -meter.mul(coefficient, multiplier))
        activities.append(activity)
        check_sides('row', label, activity, multiplier, row['lower'], row['upper'])
    violation = max((s[k] or Q(0) for s in sides
                     for k in ('lower_violation', 'upper_violation')), default=Q(0))
    sign = max((s['sign_violation'] for s in sides), default=Q(0))
    residual = max(map(abs, station), default=Q(0))
    gap = meter.add(primal, -dual)
    objective_error = abs(meter.add(primal, -meter.binary(packet['reported_objective'])))
    exact = dict(primal_feasible=violation == 0, multiplier_signs=sign == 0,
                 stationary=residual == 0, zero_gap=gap == 0)
    numerical = dict(primal_feasible=violation <= Q(TOLERANCES['primal']),
                     multiplier_signs=sign <= Q(TOLERANCES['sign']),
                     stationary=residual <= Q(TOLERANCES['stationarity']),
                     objective_agreement=objective_error <= Q(TOLERANCES['objective']),
                     objective_gap=abs(gap) <= Q(TOLERANCES['objective']))
    activity_error = 'Unavailable'
    if 'row_activity' in packet:
        require(len(packet['row_activity']) == len(activities), 'candidate activity dimension')
        activity_error = str(max(abs(meter.add(a, -meter.binary(b)))
                                 for a, b in zip(activities, packet['row_activity'])))
        numerical['row_activity_agreement'] = Q(activity_error) <= Q(TOLERANCES['primal'])
    require(meter.peak_bits <= 512, 'admitted exact workspace operand limit')
    return dict(primal_objective=str(primal), formal_dual_objective=str(dual),
                signed_objective_difference=str(gap), reported_objective_error=str(objective_error),
                max_primal_violation=str(violation), max_sign_violation=str(sign),
                max_stationarity_residual=str(residual), reported_row_activity_error=activity_error,
                stationarity=[str(v) for v in station],
                original_sides=[{k: None if v is None else str(v) if isinstance(v, Q) else v
                                 for k, v in s.items()} for s in sides],
                exact_obligations=exact, numerical_obligations=numerical,
                usable_approximate_optimal_candidate=all(numerical.values()),
                exactly_valid_optimal_witness=all(exact.values()),
                arithmetic_operations=meter.steps-initial_steps, peak_operand_bits=meter.peak_bits)


def check(directory, name, reference):
    saved_audit = read_json(directory / (name+'-audit.json'))
    # Re-audit the source instead of trusting an editable saved decimal model.
    fresh = audit(directory, name)
    for key in ('decimal_model', 'source_numeric_tokens', 'request', 'request_sha256',
                'exact_decimal_model_sha256', 'row_names', 'column_names', 'row_kinds',
                'model_sha256', 'source_sha256', 'auditor_sha256', 'checker_sha256'):
        require(saved_audit[key] == fresh[key], 'saved audit identity mismatch: '+key)
    packet_path = directory / (name+'-'+reference+'-candidate.json')
    packet = read_json(packet_path)
    bindings = dict(model_file_sha256=directory / (name+'-model.json'),
                    decoded_source_sha256=directory / (name+'.mps'),
                    executable_identity_sha256=directory / 'reference-identity.json',
                    settings_sha256=directory / (name+'-'+reference+'-settings.json'),
                    runner_sha256=Path(__file__).with_name('run_documented_references.py'),
                    reused_highs_runner_sha256=Path(__file__).with_name('run_application_references.py'))
    for key, path in bindings.items():
        require(packet[key] == sha(path), 'candidate identity mismatch: '+key)
    require(packet['status'].lower() == 'optimal',
            'Unavailable: non-Optimal status needs a contradiction or feasible-start/ray checker')
    require(packet['value_valid'] is True and packet['dual_valid'] is True,
            'Unavailable: original-coordinate primal and dual vectors required')
    meter = Arithmetic()
    nominal = read_json(directory / (name+'-model.json'))['model']
    binary_result = evaluate(nominal, packet, fresh['row_names'], fresh['column_names'], False, meter)
    decimal_result = evaluate(fresh['decimal_model'], packet, fresh['row_names'],
                              fresh['column_names'], True, meter)
    return dict(reference=reference, returned_status=packet['status'],
                source_sha256=fresh['source_sha256'], model_sha256=fresh['model_sha256'],
                request_sha256=fresh['request_sha256'], audit_sha256=sha(directory / (name+'-audit.json')),
                candidate_sha256=sha(packet_path), checker_sha256=sha(Path(__file__)),
                nominal_binary64=binary_result, source_decimal=decimal_result,
                usable_approximate_optimal_candidate=(binary_result['usable_approximate_optimal_candidate'] and
                                                       decimal_result['usable_approximate_optimal_candidate']),
                exactly_valid_original_decimal_witness=decimal_result['exactly_valid_optimal_witness'],
                certified_original_LP_gap=('0' if decimal_result['exactly_valid_optimal_witness'] else 'Unavailable'),
                multiplier_mapping='min: c-A^T*pi-rc=0; positive selects lower, negative upper; equality unrestricted',
                tolerances=TOLERANCES, arithmetic_operations=meter.steps,
                authority='Offline reference candidate checks; no owned construction or basis-answer evidence')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('audit', 'check'))
    parser.add_argument('directory', type=Path)
    parser.add_argument('name')
    parser.add_argument('output', type=Path)
    parser.add_argument('--reference', choices=('highs', 'scip'))
    args = parser.parse_args()
    require(Path(args.name).name == args.name, 'plain model name required')
    require(not args.output.exists(), 'refuse to overwrite evidence')
    start = time.monotonic_ns()
    if args.action == 'check':
        require(args.reference is not None, 'reference required for check')
        result = check(args.directory, args.name, args.reference)
    else:
        result = audit(args.directory, args.name)
    result.update(total_elapsed_ns=time.monotonic_ns()-start,
                  observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({k: result[k] for k in ('audit', 'request_sha256',
                      'usable_approximate_optimal_candidate') if k in result}))
    if result.get('usable_approximate_optimal_candidate') is False:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
