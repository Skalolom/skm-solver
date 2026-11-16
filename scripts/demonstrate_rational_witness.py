#!/usr/bin/env python3
"""Reproduce ticket 63's small worked packets and pinned authority inventory.

This is a demonstration, not ticket 64's retained-obstruction experiment.
The second, offline checker uses direct Fraction sums and independently expands
constraints. It imports no arithmetic or canonicalization from the new gate.
"""
import argparse
import copy
import hashlib
import json
import lzma
import pathlib
import platform
import resource
import sys
import time
from fractions import Fraction as Q

from contract_probe_gate import controls
from rational_witness import LIMITS, VERSION, Ledger, check, digest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = 'bca08590576638a8902c8fc6846913a04049444b'


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        while block := source.read(1024*1024):
            value.update(block)
    return value.hexdigest()


def preflight():
    """Stream actual corpus archives under new, explicitly offline decode caps."""
    result = {}
    for name in ['ordering-equilibration-v1-2026-11-13.txt.xz',
                 'signed-sparse-action-v1-2026-11-14.jsonl.xz',
                 'signed-lu-defect-challenge-v1-2026-11-14.jsonl.xz',
                 'sparse-action-challenge-v1-2026-11-14.jsonl.xz']:
        path = ROOT/'docs/benchmarks'/name
        count = size = maximum = 0
        before = time.perf_counter_ns()
        with lzma.open(path, 'rb') as source:
            while line := source.readline(16*1024**2+1):
                count += 1
                size += len(line)
                maximum = max(maximum, len(line))
                if count > 150000 or size > 512*1024**2 or maximum > 16*1024**2:
                    raise ValueError(('new offline decode limit', name, count, size, maximum))
        result[str(path.relative_to(ROOT))] = dict(records=count, decoded_bytes=size,
            maximum_line_bytes=maximum, elapsed_ns=time.perf_counter_ns()-before,
            sha256=sha(path), status='Complete')
    return result


def bind(record):
    record['packet']['model_sha256'] = digest(record['model'])
    return record


def original_controls():
    result, costs = {}, {}
    for name, (model, packet) in controls().items():
        ledger = Ledger(LIMITS['steps'])
        rows = [dict(a=[[j, a.hex()] for j, a in row['a']],
                     lower=row['b'].hex() if row['sense'] == 'eq' else None,
                     upper=row['b'].hex()) for row in model['rows']]
        new_model = dict(c=[v.hex() for v in model['c']], offset=model['offset'].hex(),
                         sense='min', revision=model['revision'], rows=rows,
                         bounds=[[None, None] for _ in model['c']])
        new_packet = dict(version=VERSION, revision=model['revision'], confidence='Unknown',
                          claim=packet['claim'], mapping='Original',
                          **{k: [str(ledger.binary64(v.hex())) for v in packet[k]]
                             for k in ('x', 'y', 'd')})
        result['original-'+name] = bind(dict(model=new_model, packet=new_packet,
            private_candidate=copy.deepcopy(packet), construction='exact encoding of supplied binary64 point'))
        costs['original-'+name] = dict(steps=ledger.steps, peak_bits=ledger.peak_bits)
    return result, costs


def reference(record):
    """Offline independent direct substitution, not a bounded operational gate."""
    model, packet = record['model'], record['packet']
    n = len(model['c'])
    scalar = lambda text: Q(float.fromhex(text))
    equations, inequalities = [], []
    # Independent dense assembly is restricted to this tiny reference corpus.
    for row in model['rows']:
        a = [Q(0)]*n
        for j, value in row['a']:
            a[j] = scalar(value)
        lo, hi = row['lower'], row['upper']
        if lo is not None and lo == hi:
            equations.append((a, scalar(hi)))
        else:
            if hi is not None:
                inequalities.append((a, scalar(hi)))
            if lo is not None:
                inequalities.append(([-v for v in a], -scalar(lo)))
    for j, (lo, hi) in enumerate(model['bounds']):
        a = [Q(int(i == j)) for i in range(n)]
        if lo is not None and lo == hi:
            equations.append((a, scalar(hi)))
        else:
            if hi is not None:
                inequalities.append((a, scalar(hi)))
            if lo is not None:
                inequalities.append(([-v for v in a], -scalar(lo)))
    # Recover witness multipliers by independent original-side traversal order.
    ordered = []
    for row in model['rows'] + [dict(a=[[j, (1.).hex()]], lower=b[0], upper=b[1])
                                for j, b in enumerate(model['bounds'])]:
        lo, hi = row['lower'], row['upper']
        if lo is not None and lo == hi:
            ordered.append(('eq', equations.pop(0)))
        else:
            for side in (hi, lo):
                if side is not None:
                    ordered.append(('le', inequalities.pop(0)))
    x, y, d = [[Q(v) for v in packet[k]] for k in ('x', 'y', 'd')]
    dot = lambda a, b: sum((v*w for v, w in zip(a, b)), Q(0))
    feasible = all(dot(a, x) == b if s == 'eq' else dot(a, x) <= b
                   for s, (a, b) in ordered)
    signs = all(s == 'eq' or v >= 0 for (s, _), v in zip(ordered, y))
    c = list(map(scalar, model['c']))
    station = [sum((a[j]*v for (_, (a, _)), v in zip(ordered, y)), Q(0))
               for j in range(n)]
    margin = sum((b*v for (_, (_, b)), v in zip(ordered, y)), Q(0))
    upper = scalar(model['offset']) + dot(c, x)
    lower = scalar(model['offset']) - margin
    return dict(Optimal=feasible and signs and station == [-v for v in c] and upper == lower,
                Gap=feasible and signs and station == [-v for v in c]
                    and upper-lower <= Q(packet.get('gap_limit', '0')),
                Infeasible=signs and station == [Q(0)]*n and margin < 0,
                Unbounded=feasible and dot(c, d) < 0 and all(
                    dot(a, d) == 0 if s == 'eq' else dot(a, d) <= 0
                    for s, (a, _) in ordered), upper=str(upper), lower=str(lower))


def cases():
    records, construction = original_controls()
    for old, name in [('original-N', 'rational-third'),
                      ('original-subnormal-N', 'rational-subnormal-third')]:
        record = copy.deepcopy(records[old])
        ledger = Ledger(LIMITS['steps']-construction[old]['steps'])
        row = record['model']['rows'][0]
        a = ledger.binary64(row['a'][0][1])
        b = ledger.binary64(row['upper'])
        c = ledger.binary64(record['model']['c'][0])
        x = ledger.op('/', b, a)
        ledger.charge()  # sign change
        y = -ledger.op('/', c, a)
        record['packet'].update(x=[str(x)], y=[str(y)])
        record['construction'] = 'exact scalar divisions b/a and -c/a; no numerical solve'
        records[name] = bind(record)
        construction[name] = dict(steps=ledger.steps+construction[old]['steps'],
                                 peak_bits=max(ledger.peak_bits, construction[old]['peak_bits']))
    # Small stationarity residual on a free variable supplies no finite lower bound.
    record = copy.deepcopy(records['original-D'])
    record['packet'].update(claim='Optimal', d=['0'])
    records['small-free-stationarity'] = record
    construction['small-free-stationarity'] = construction['original-D'].copy()
    # Small infeasibility residual on a claimed point is not exact feasibility.
    record = copy.deepcopy(records['original-zero-equality'])
    record['packet'].update(claim='Optimal', y=['0'])
    records['small-primal-residual'] = record
    construction['small-primal-residual'] = construction['original-zero-equality'].copy()
    # A fixed variable is handled by one equality with a free multiplier.
    record = copy.deepcopy(records['rational-third'])
    record['model'].update(rows=[], bounds=[[(2.).hex(), (2.).hex()]])
    record['packet'].update(x=['2'], y=['-1'])
    records['fixed-variable'] = bind(record)
    construction['fixed-variable'] = construction['rational-third'].copy()
    # Finite one-sided bound yields a nonzero exact primal/dual gap.
    record = copy.deepcopy(records['fixed-variable'])
    record['model']['bounds'] = [[(0.).hex(), None]]
    record['packet'].update(claim='Gap', x=['1'], y=['1'], gap_limit='1')
    records['bounded-gap'] = bind(record)
    construction['bounded-gap'] = construction['fixed-variable'].copy()
    return records, construction


def run():
    start = time.perf_counter_ns()
    decoding = preflight()
    records, construction = cases()
    output = {}
    for name, record in records.items():
        cost = construction.get(name, dict(steps=0, peak_bits=0))
        before = time.perf_counter_ns()
        result = check(record, steps=LIMITS['steps']-cost['steps'])
        gate_ns = time.perf_counter_ns()-before
        before = time.perf_counter_ns()
        exact = reference(record)
        reference_ns = time.perf_counter_ns()-before
        if result['status'] in ('Optimal', 'Gap', 'Infeasible', 'Unbounded'):
            if not exact[result['status']]:
                raise ValueError(('false conclusion', name))
        output[name] = dict(input=record, result=result, offline_reference=exact,
                            construction=cost, checking_ns=gate_ns, reference_ns=reference_ns,
                            combined_steps=cost['steps']+result['ledger']['steps'])
    disposition_path = ROOT/'docs/benchmarks/certification-disposition-v1.json'
    disposition = json.loads(disposition_path.read_text())
    authorities = dict(disposition['authority_sha256'])
    authorities['docs/benchmarks/certification-disposition-v1.json'] = sha(disposition_path)
    authorities['docs/certification-architectural-disposition.md'] = sha(
        ROOT/'docs/certification-architectural-disposition.md')
    # Pin recursively to the actual raw-input archives, not just summary counts.
    for name in ['docs/benchmarks/contract-revision-challenge-frozen-v1.json',
                 'docs/benchmarks/contract-experiment-frozen-v1.json',
                 'docs/benchmarks/alternative-certification-contract-v1.json']:
        frozen = json.loads((ROOT/name).read_text())
        authorities.update(frozen.get('authority_sha256', {}))
    for name, expected in authorities.items():
        if sha(ROOT/name) != expected:
            raise ValueError(('historical authority changed', name))
    sources = ['scripts/rational_witness.py', 'scripts/demonstrate_rational_witness.py',
               'scripts/test_rational_witness.py', 'docs/rational-witness-contract.md']
    return dict(version=VERSION, review_base=BASE, limits=LIMITS, cases=output, decoding=decoding,
                authority_sha256=authorities,
                source_sha256={p: sha(ROOT/p) for p in sources},
                replay_authorities=disposition['replay_authorities'],
                additional_request_identities=disposition['additional_request_identities'],
                original_declines_resolved=[], operational_additions=0, operational_losses=0,
                python=sys.version, platform=platform.platform(), executable_sha256=sha(pathlib.Path(sys.executable)),
                elapsed_before_serialization_ns=time.perf_counter_ns()-start,
                os_high_water_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                rss_units='bytes on macOS; KiB on Linux', hard_memory='Unavailable',
                backend_fill='Unavailable', differential='Unavailable',
                scope='18 tiny static controls; zero retained requests replayed; no integration or adoption')


def main():
    start = time.perf_counter_ns()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=pathlib.Path)
    args = parser.parse_args()
    evidence = run()
    before = time.perf_counter_ns()
    args.output.write_text(json.dumps(evidence, indent=2, sort_keys=True)+'\n')
    output_ns = time.perf_counter_ns()-before
    elapsed = time.perf_counter_ns()-start
    # Separate sidecar avoids a circular capture hash. Includes serialization,
    # writing and hash work within the named boundaries; own write excluded.
    costs = dict(evidence_sha256=sha(args.output), output_write_ns=output_ns,
                 enclosing_before_cost_sidecar_ns=elapsed,
                 before_serialization_ns=evidence['elapsed_before_serialization_ns'],
                 exact_construction_steps=sum(v['construction']['steps'] for v in evidence['cases'].values()),
                 exact_checking_steps=sum(v['result']['ledger']['steps'] for v in evidence['cases'].values()),
                 os_high_water_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 rss_units=evidence['rss_units'],
                 numerical_work=0, inherited_candidate_production='Not measured; tiny supplied controls only',
                 boundary='imports and cost-sidecar hash/write excluded; includes decode, construction, offline references, checking, authority hashes, JSON serialization and evidence write',
                 hard_memory='Unavailable', backend_fill='Unavailable')
    costs['unassigned_ns'] = elapsed-output_ns-sum(
        v['checking_ns']+v['reference_ns'] for v in evidence['cases'].values())-sum(
        v['elapsed_ns'] for v in evidence['decoding'].values())
    args.output.with_suffix('.cost.json').write_text(json.dumps(costs, indent=2, sort_keys=True)+'\n')


if __name__ == '__main__':
    main()
