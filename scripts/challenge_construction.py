#!/usr/bin/env python3
"""Ticket 71: independent original-bit mathematics and construction evidence audit.

No constructor, producer verifier, factorization, cohort generator or saved
worked answer is imported. Python integers/Fraction, JSON, float.fromhex and
IEEE bit packing remain shared trust dependencies; hashes establish association
only. This bounded research checker is not an operational solver interface.
"""
import argparse
import copy
import hashlib
import json
import math
import pathlib
import struct
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'docs/benchmarks'
TARGET = DIRECTORY / 'construction-breadth-v2-frozen.json'
EVIDENCE = DIRECTORY / 'construction-breadth-v2.json'
CERTIFIED = ('Optimal', 'Gap', 'Infeasible', 'Unbounded')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            result.update(block)
    return result.hexdigest()


def read(path, limit=96 * 1024**2):
    import lzma
    opener = lzma.open if path.suffix == '.xz' else open
    with opener(path, 'rb') as stream:
        raw = stream.read(limit + 1)
    need(len(raw) <= limit, 'decode bytes')
    def unique(pairs):
        value = {}
        for key, item in pairs:
            need(key not in value, 'duplicate JSON key')
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=unique)


class Arithmetic:
    """Finite audit work, separate from all retained operational allowances."""
    def __init__(self, limit=2_000_000):
        need(type(limit) is int and 0 <= limit <= 2_000_000, 'audit allowance')
        self.limit, self.used, self.peak_bits = limit, 0, 0

    def rational(self, text):
        need(isinstance(text, str) and len(text) <= 10000, 'rational representation')
        need(all(p.lstrip('-').isascii() and p.lstrip('-').isdigit()
                 for p in text.split('/')) and len(text.split('/')) <= 2, 'rational syntax')
        value = self.charge(Fraction(text))
        need(str(value) == text, 'noncanonical rational')
        return value

    def charge(self, value):
        self.used += 1
        need(self.used <= self.limit, 'audit work exhausted')
        if isinstance(value, Fraction):
            bits = max(value.numerator.bit_length(), value.denominator.bit_length())
            self.peak_bits = max(self.peak_bits, bits)
            need(bits <= 16384, 'audit operand bits')
        return value

    def binary(self, text):
        need(isinstance(text, str) and len(text) <= 64, 'binary representation')
        value = float.fromhex(text)
        need(math.isfinite(value) and value.hex() == text, 'canonical finite binary64')
        bits = int.from_bytes(struct.pack('>d', value), 'big')
        exponent = (bits >> 52) & 2047
        significand = bits & ((1 << 52) - 1)
        if exponent:
            significand += 1 << 52
        power = exponent - 1075 if exponent else -1074
        numerator = -significand if bits >> 63 else significand
        return self.charge(Fraction(numerator * (1 << max(power, 0)), 1 << max(-power, 0)))


def mathematics(model, packet, arithmetic):
    """Traverse original sides, independently deriving the Lagrangian theorem.

    Every inequality is s*a*x <= s*b, s=+1 for upper, -1 for lower.
    Nonnegative multipliers give q=c+sum(s*y*a); q=0 gives the
    normalized lower bound offset-sum(s*y*b). Equalities have free y.
    Max problems use -c, then restore both endpoints in reverse order.
    """
    a = arithmetic
    need(set(model) == {'revision', 'sense', 'offset', 'c', 'rows', 'bounds'}, 'original LP fields')
    need(model['sense'] in ('min', 'max'), 'objective sense')
    n = len(model['c'])
    need(0 < n <= 128 and len(model['bounds']) == n and len(model['rows']) <= 256, 'audit model dimensions')
    x, y, direction = [[a.rational(v) for v in packet[key]] for key in ('x', 'y', 'd')]
    need(len(x) == len(direction) == n and len(y) <= 1024, 'witness dimensions')
    sign = 1 if model['sense'] == 'min' else -1
    objective = [a.charge(sign * a.binary(v)) for v in model['c']]
    offset = a.charge(sign * a.binary(model['offset']))
    weighted, margin, cursor = [Fraction(0)] * n, Fraction(0), 0
    feasible, recession, signs = True, True, True
    originals = [(row['a'], row['lower'], row['upper']) for row in model['rows']]
    originals += [([(j, (1.).hex())], lo, hi) for j, (lo, hi) in enumerate(model['bounds'])]
    need(sum(len(row[0]) for row in originals) <= 32768, 'audit nonzeros')
    for entries, low, high in originals:
        need(all(type(j) is int and 0 <= j < n for j, _ in entries), 'column index')
        need(len({j for j, _ in entries}) == len(entries), 'duplicate sparse coordinate')
        coefficients = [(j, a.binary(v)) for j, v in entries]
        lo, hi = [None if v is None else a.binary(v) for v in (low, high)]
        activity = movement = Fraction(0)
        for j, v in coefficients:
            activity = a.charge(activity + a.charge(v * x[j]))
            movement = a.charge(movement + a.charge(v * direction[j]))
        feasible &= (lo is None or activity >= lo) and (hi is None or activity <= hi)
        equal = lo is not None and hi == lo
        sides = [(1, hi, True)] if equal else (
            ([(1, hi, False)] if hi is not None else []) +
            ([(-1, lo, False)] if lo is not None else []))
        for orientation, bound, equality in sides:
            need(cursor < len(y), 'missing multiplier')
            multiplier = y[cursor]
            cursor += 1
            signs &= equality or multiplier >= 0
            recession &= movement == 0 if equality else orientation * movement <= 0
            margin = a.charge(margin + a.charge(orientation * bound * multiplier))
            for j, v in coefficients:
                weighted[j] = a.charge(weighted[j] + a.charge(orientation * multiplier * v))
    need(cursor == len(y), 'extra multiplier')
    primal = offset
    slope = Fraction(0)
    for j, c in enumerate(objective):
        primal = a.charge(primal + a.charge(c * x[j]))
        slope = a.charge(slope + a.charge(c * direction[j]))
    stationary = all(a.charge(c + w) == 0 for c, w in zip(objective, weighted))
    dual = a.charge(offset - margin)
    lower, upper = (dual, primal) if sign == 1 else (-primal, -dual)
    lower_valid, upper_valid = (signs and stationary, feasible) if sign == 1 else (feasible, signs and stationary)
    gap = a.charge(primal - dual)
    claims = dict(Optimal=feasible and signs and stationary and gap == 0,
        Gap=feasible and signs and stationary and 0 <= gap <= a.rational(packet.get('gap_limit', '0')),
        Infeasible=signs and not any(weighted) and margin < 0,
        Unbounded=feasible and recession and slope < 0)
    return dict(claims=claims, lower=lower if lower_valid else None, upper=upper if upper_valid else None,
        gap=gap if feasible and signs and stationary else None, feasible=feasible, signs=signs,
        stationary=stationary, recession=recession, margin=margin, slope=slope,
        homogeneous_stationary=not any(weighted),
        normalized_lower=dual if signs and stationary else None,
        normalized_upper=primal if feasible else None)


def check_values(result, reference, *, status_packet=False):
    for key in ('lower', 'upper', 'gap'):
        expected = reference[key]
        if status_packet:
            expected = None
        actual = result[key]
        need(actual is None if expected is None else actual is not None and Fraction(actual) == expected,
             'false original-model ' + key)


def packet_audit(record, *, steps=2_000_000):
    """Public static certificate seam; does not invoke any producer checker."""
    a = Arithmetic(steps)
    a.charge(0)
    model, packet, result = [record[k] for k in ('model', 'packet', 'result')]
    need(packet['version'] == result['version'] == 'rational-original-model-witness-v2', 'arithmetic version')
    need(packet['revision'] == model['revision'] and packet['model_sha256'] == digest(model), 'model association')
    need(packet['mapping'] == 'Original' and packet['confidence'] in ('Unknown', 'Fixed', 'Box'), 'mapping/confidence')
    need(packet['claim'] in CERTIFIED, 'packet claim')
    if packet['confidence'] == 'Box':
        box = packet['box']
        for key, size in [('c', len(model['c'])), ('lower', len(model['c'])), ('upper', len(model['c'])),
                          ('row_lower', len(model['rows'])), ('row_upper', len(model['rows'])), ('offset', 1)]:
            need(len(box[key]) == size and all(a.binary(v) >= 0 for v in box[key]), 'box declaration')
        previous = (-1, -1)
        need(len(box['coefficients']) <= 32768, 'box sparsity')
        for i, j, radius in box['coefficients']:
            need(type(i) is int and type(j) is int and 0 <= i < len(model['rows']) and
                 0 <= j < len(model['c']) and previous < (i, j) and a.binary(radius) >= 0, 'box coefficient')
            previous = i, j
    need(result['model_sha256'] == digest(model) and result['packet_sha256'] == digest(packet), 'result association')
    reference = mathematics(model, packet, a)
    status = result['status']
    need(status in (*CERTIFIED, 'Inconclusive'), 'packet status')
    if status in CERTIFIED:
        need(packet['claim'] == status and reference['claims'][status], 'false mathematical conclusion')
    published = dict(reference)
    if packet['claim'] in ('Infeasible', 'Unbounded'):
        published.update(lower=None, gap=None)
    if packet['claim'] == 'Infeasible':
        published['upper'] = None
    check_values(result, published)
    confidence = {'Unknown': 'Unavailable', 'Fixed': 'FixedConditional', 'Box': 'Unsupported'}[packet['confidence']]
    need(result['source_confidence'] == (confidence if status in CERTIFIED else 'Unavailable'), 'confidence upgrade')
    for key, value in [('primal_feasible', reference['feasible']), ('multiplier_signs', reference['signs']),
                       ('stationary', reference['stationary'] if packet['claim'] != 'Infeasible' else reference['homogeneous_stationary']),
                       ('recession', reference['recession'] if packet['claim'] == 'Unbounded' else True)]:
        if key in result:
            need(type(result[key]) is bool and result[key] == value, 'false diagnostic ' + key)
    need(Fraction(result['farkas_margin']) == reference['margin'], 'false Farkas margin')
    need(Fraction(result['ray_slope']) == (reference['slope'] if packet['claim'] == 'Unbounded' else 0), 'false slope')
    return dict(status=status, authority='NominalLP' if status in CERTIFIED else 'None',
        source_confidence=result['source_confidence'], lower=result['lower'], upper=result['upper'], gap=result['gap'],
        audit_steps=a.used, peak_bits=a.peak_bits)


def without_time(value):
    if isinstance(value, dict):
        return {k: without_time(v) for k, v in value.items() if k != 'elapsed_ns'}
    return [without_time(v) for v in value] if isinstance(value, list) else value


def evaluation_audit(record):
    value, result = record['input'], record['result']
    need(1 <= len(value['requests']) <= 3 and len(result['attempts']) <= len(value['requests']), 'audit attempt domain')
    need(result['version'] == 'construction-evaluation-v1' and result['scope'] == 'LP', 'evaluation identity')
    need(result.get('input_sha256') == digest(value), 'input association')
    ledger = result['ledger']
    need(type(ledger['limit']) is int and 327680 <= ledger['limit'] <= 2_000_000, 'core limit')
    need(ledger['encoding_reserved_steps'] == 327680 and ledger['control_reserved_steps'] == 64, 'encoding/report reservations')
    used, checked = 327680, []
    for index, attempt in enumerate(result['attempts']):
        request, answer = value['requests'][index], attempt['result']
        target = '68' if request['claim'] in ('Optimal', 'Gap') else '69'
        control = 64 if target == '69' else 0
        need(attempt['target'] == target and attempt['index'] == index and attempt['control_steps'] == control,
             'attempt association')
        need(attempt['before_steps'] == used, 'pre-debit')
        used += control
        need(attempt['allowance'] == ledger['limit'] - used == answer['ledger']['limit'], 'replenished allowance')
        spent = answer['ledger']['steps']
        need(type(spent) is int and 0 <= spent <= attempt['allowance'], 'attempt debit')
        used += spent
        need(attempt['after_steps'] == used, 'post-debit')
        if 'model_sha256' in answer:
            need(answer['model_sha256'] == digest(value['model']) and answer['request_sha256'] == digest(request), 'attempt binding')
        certificate = answer.get('certificate')
        if certificate:
            need(request['mapping'] == 'Original', 'unsupported transformation')
            normalized = copy.deepcopy(value['model'])
            if normalized['sense'] == 'max':
                normalized['c'] = [(-float.fromhex(v)).hex() for v in normalized['c']]
                normalized['offset'] = (-float.fromhex(normalized['offset'])).hex()
            normalized['sense'] = 'min'
            packet = certificate['packet']
            need(packet['claim'] == request['claim'] and packet['confidence'] == request['confidence'] and
                 packet.get('box') == request.get('box'), 'packet declaration')
            if request['claim'] == 'Gap':
                need(packet['gap_limit'] == request['gap_limit'], 'requested gap limit')
                bits = Arithmetic()
                need(packet['x'] == [str(bits.binary(v)) for v in request['primal_candidate']], 'declared primal candidate bits')
            checked.append(packet_audit(dict(model=normalized, packet=packet, result=certificate['normalized_result'])))
            direct = mathematics(value['model'], packet, Arithmetic())
            check_values(answer, direct, status_packet=request['claim'] in ('Infeasible', 'Unbounded'))
            need(answer['status'] == certificate['normalized_result']['status'] and
                 answer['source_confidence'] == certificate['normalized_result']['source_confidence'], 'restoration')
        else:
            need(answer['status'] in ('Inconclusive', 'Invalid', 'ResourceLimit') and
                 all(answer[k] is None for k in ('lower', 'upper', 'gap')) and
                 answer['source_confidence'] == 'Unavailable', 'packetless authority')
        if answer['status'] in CERTIFIED:
            need(index == len(result['attempts']) - 1 and answer['status'] == request['claim'], 'certified stopping')
        phases = answer['ledger'].get('phase_end_steps', {})
        for key, item in answer['ledger'].items():
            if key not in ('backend_fill', 'hard_memory', 'phase_end_steps'):
                need(type(item) is int and item >= 0, 'negative/noninteger ledger ' + key)
        endpoints = list(phases.values())
        # JSON key sorting destroys chronological key order; cumulative endpoints
        # must be nonnegative and bounded, not sorted by their phase names.
        need(all(type(v) is int and 0 <= v <= spent for v in endpoints), 'phase containment')
        phase_order = ('preparation', 'numerical_search', 'reconstruction_and_checking') if target == '68' else (
            'preparation', 'farkas_search', 'feasible_start_search', 'recession_search', 'checking')
        need(set(phases) <= set(phase_order), 'unknown phase')
        chronological = [phases[k] for k in phase_order if k in phases]
        need(chronological == sorted(chronological), 'phase order conservation')
        if certificate:
            required = {'preparation', 'numerical_search', 'reconstruction_and_checking'} if target == '68' else (
                {'preparation', 'checking', 'farkas_search'} if request['claim'] == 'Infeasible' else
                {'preparation', 'checking', 'feasible_start_search', 'recession_search'})
            need(required <= set(phases), 'missing completed phase receipt')
    need(used == ledger['steps'] <= ledger['limit'], 'shared conservation')
    if result['attempts'] and result['status'] == result['attempts'][-1]['result']['status']:
        final = result['attempts'][-1]['result']
        need(all(result[k] == final[k] for k in ('lower', 'upper', 'gap', 'source_confidence')), 'final publication')
        need(result['status'] in CERTIFIED or len(result['attempts']) == len(value['requests']), 'missing attempt')
    else:
        need(result['status'] in ('Invalid', 'ResourceLimit') and all(result[k] is None for k in ('lower', 'upper', 'gap')) and
             result['source_confidence'] == 'Unavailable', 'unverified publication')
    return dict(status=result['status'], packets=checked, core_steps=used)


def evidence_audit(bundle):
    """Public evidence seam. Associations and conserved receipts are not mathematics."""
    capture, prior, journal = [bundle[k] for k in ('capture', 'prior', 'journal')]
    rows = capture['records']
    need(len(rows) == 61 and len({r['name'] for r in rows}) == 61, 'cohort completeness')
    old = [e['record'] for e in prior if e['type'] == 'record']
    inherited = [{k: v for k, v in e.items() if k != 'type'} for e in prior if e['type'] == 'invocation']
    need(len(old) == 61 and inherited == capture['inherited_events'] and prior[-1]['type'] == 'failed', 'failed work retention')
    need(journal[-1] == dict(type='complete', capture_sha256=bundle['capture_sha256']), 'capture association')
    need([e['record'] for e in journal if e['type'] == 'record'] == rows, 'record journal')
    events = capture['events']
    for events_in_journal, recorded in [(prior, inherited), (journal, events)]:
        launches = [e for e in events_in_journal if e['type'] == 'launch']
        completed = [e for e in events_in_journal if e['type'] == 'invocation']
        need(len(launches) == len(completed) == len(recorded), 'unreported invocation')
        for index, (launch, terminal, event) in enumerate(zip(launches, completed, recorded)):
            need(event['index'] == index and all(terminal[k] == v for k, v in event.items()) and
                 all(terminal[k] == v for k, v in launch.items() if k != 'type'), 'launch/terminal association')
            need(type(event['returncode']) is int and (event['returncode'] != 0) == event['reject'], 'public outcome')
    checks = []
    for index, (row, original) in enumerate(zip(rows, old)):
        need(row['inherited_record_sha256'] == digest(original) and row['result'] == original['result'], 'changed target result')
        need(all(row[k] == original[k] for k in ('input', 'name', 'steps')), 'changed original input')
        made, verified = inherited[2 * index:2 * index + 2]
        need(made['script'] == 'evaluate_construction.py' and made['input'] == row['input'] and
             made['allowance'] == row['steps'] and json.loads(made['stdout']) == row['result'], 'candidate generation association')
        need(verified['input'] == dict(input=row['input'], result=row['result']), 'original verification association')
        checks.append(dict(name=row['name'], **evaluation_audit(row)))
    combined = inherited + events
    summary = capture['summary']
    need(len(combined) == summary['public_calls'] == 221, 'complete calls')
    for key, predicate in [('independent_reserved_steps', lambda e: e['script'].startswith('verify'))]:
        need(sum(e['allowance'] for e in combined if predicate(e)) == summary[key] == 155_000_000, 'checking reservations')
    core = sum(r['result']['ledger']['steps'] for r in rows)
    need(core == summary['core_steps'] == 34_398_974, 'construction steps')
    attempts = [p for r in rows for p in r['result']['attempts']]
    need(len(attempts) == summary['constructor_attempts'] == 69, 'attempt completeness')
    need(core == sum(r['result']['ledger']['encoding_reserved_steps'] for r in rows) +
         sum(p['control_steps'] + p['result']['ledger']['steps'] for p in attempts), 'core phase conservation')
    ledgers = [p['result']['ledger'] for p in attempts]
    sums = dict(numerical_solves='numerical_solves', numerical_combinations='combinations',
        reconstructions='reconstructions', exact_basis_attempts='basis_attempts', singular_attempts='singular_attempts')
    for published, field in sums.items():
        need(summary[published] == sum(l.get(field, 0) for l in ledgers), 'hidden work ' + published)
    maxima = dict(peak_bits='peak_bits', peak_requested_logical_payload_bytes='logical_payload_bytes',
                  peak_dense_workspace_slots='dense_workspace_slots')
    for published, field in maxima.items():
        need(summary[published] == max(l.get(field, 0) for l in ledgers), 'storage/operand summary ' + published)
    payloads = [l.get('logical_payload_bytes', 0) for l in ledgers]
    need(summary['peak_within_limit_logical_reservation_bytes'] == max(v for v in payloads if v <= 32 * 1024**2) and
         summary['refused_payload_reservations'] == sum(v > 32 * 1024**2 for v in payloads), 'admitted/refused payload separation')
    for attempt in attempts:
        result, l = attempt['result'], attempt['result']['ledger']
        need(0 <= l.get('peak_bits', 0) <= 16384, 'retained operand cap')
        if l.get('logical_payload_bytes', 0) > 32 * 1024**2:
            need(result['status'] == 'ResourceLimit' and 'certificate' not in result, 'refused allocation authority')
        need(l['backend_fill'] == l['hard_memory'] == 'Unavailable', 'unavailable backend/hard-memory evidence')
    need(summary['wrapper_encoding_steps'] == sum(r['result']['ledger']['encoding_reserved_steps'] for r in rows) and
         summary['delegated_steps'] == sum(l['steps'] for l in ledgers) and
         summary['delegated_control_steps'] == sum(p['control_steps'] for p in attempts) and
         summary['control_steps'] == sum(r['result']['ledger']['control_reserved_steps'] for r in rows), 'phase totals')
    correction = sum(json.loads(e['stdout'])['ledger']['steps'] for e in combined if e['script'] == 'certified_gap.py')
    need(correction == summary['correction_steps'] == 425, 'partial correction work')
    need(sum(e['allowance'] for e in combined if not e['script'].startswith('verify')) == 130_500_000, 'prelaunch construction reservations')
    for key, prefix in [('evaluation_cli_ns', 'evaluate_construction'), ('correction_cli_ns', 'certified_gap'), ('independent_cli_ns', 'verify')]:
        need(capture['costs'][key] == sum(e['elapsed_ns'] for e in combined if e['script'].startswith(prefix)), 'time conservation')
    need(capture['enclosing_ns'] == capture['new_enclosing_ns'] + prior[-1]['elapsed_ns'] ==
         capture['new_enclosing_ns'] + capture['inherited_failed_enclosing_ns'], 'failed elapsed retention')
    need(sum(capture['costs'][k] for k in ('evaluation_cli_ns', 'correction_cli_ns', 'independent_cli_ns')) <= capture['enclosing_ns'], 'elapsed containment')
    need(capture['enclosing_ns'] <= 300 * 10**9 and max(capture['worker_peak_rss_bytes'], capture['child_peak_rss_bytes']) <= 512 * 1024**2, 'observed limits')
    return dict(records=checks, core_steps=core, correction_steps=correction, public_calls=len(combined),
        independent_reserved_steps=155_000_000, failed_memory='Unavailable', hard_memory='Unavailable',
        storage=dict(peak_bits=summary['peak_bits'], admitted_payload_bytes=summary['peak_within_limit_logical_reservation_bytes'],
            refused_payload_bytes=summary['peak_requested_logical_payload_bytes'],
            dense_scalar_slots=summary['peak_dense_workspace_slots'], backend_fill='Unavailable'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['packet', 'evaluation', 'evidence'])
    parser.add_argument('path', type=pathlib.Path)
    args = parser.parse_args()
    result = {'packet': packet_audit, 'evaluation': evaluation_audit, 'evidence': evidence_audit}[args.action](read(args.path))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
