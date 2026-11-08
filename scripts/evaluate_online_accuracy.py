#!/usr/bin/env python3
"""Offline exact supplied-bit audit of the restricted online-accuracy-v1 path."""

import collections
import contextlib
import gzip
import hashlib
import io
import json
import math
import pathlib
import statistics
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
from evaluate_basis_reliability import backward, error, solve, vector
from evaluate_strong_recovery import main as validate_baseline, system_key, trial_key
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]


def identity(row):
    return trial_key(row) + (row['model'],)


def norm(values):
    return max(map(abs, values), default=F(0))


def check_bound(matrix, rhs, candidate, witness, row):
    """Exact-rational audit of the comparison theorem and rounding margins."""
    weights = vector(row['weights']); bounds = vector(row['absolute_bounds'])
    assert len(weights) == len(bounds) == len(rhs)
    assert all(w > 0 for w in weights) and all(v >= 0 for v in bounds)
    diagonal = [abs(matrix[i][i]) * weights[i] for i in range(len(rhs))]
    assert all(v > 0 for v in diagonal)
    q = max(sum(abs(v)*weights[j] for j,v in enumerate(line) if j != i)/diagonal[i]
            for i,line in enumerate(matrix))
    assert 0 <= q <= F.from_float(float(row['contraction'])) < 1
    # The witness is an arbitrary vector. Its own solve accuracy is not assumed.
    remainder = [b-sum(a*(x+w) for a,x,w in zip(line,candidate,witness))
                 for line,b in zip(matrix,rhs)]
    radius = max(abs(r)/d for r,d in zip(remainder,diagonal))/(1-q)
    assert all(bound >= abs(w)+weight*radius for bound,w,weight in zip(bounds,witness,weights)), 'invalid online absolute bound'
    relative = norm(bounds)/max(F(1), norm(candidate)-norm(bounds))
    assert F.from_float(float(row['relative_upper'])) >= relative
    residual = [b-sum(a*x for a,x in zip(line,candidate)) for line,b in zip(matrix,rhs)]
    denominator = max(sum(map(abs,line)) for line in matrix)*norm(candidate)+norm(rhs)
    exact_backward = norm(residual)/denominator if denominator else norm(residual)
    assert F.from_float(float(row['backward_upper'])) >= exact_backward
    delta = vector(row['delta']); variation = vector(row['variation'])
    if delta is None:
        assert variation is None and row['model'] == 'Unknown'
    else:
        assert len(delta) == len(variation) == len(rhs) and all(v >= 0 for v in delta)
        if row['model'] == 'Fixed': assert all(v == 0 for v in delta)
        if row['model'] == 'RhsBox':
            expected = [math.nextafter(sys.float_info.epsilon*abs(float(v)), math.inf) for v in rhs]
            assert delta == [F.from_float(v) for v in expected]
        radius = max(d/diag for d,diag in zip(delta,diagonal))/(1-q)
        assert all(v >= w*radius for v,w in zip(variation,weights)), 'invalid RHS-box variation bound'
    return bounds


def main(path):
    # Reuse the complete unchanged ticket-12 corpus/reference/retry audit.
    with contextlib.redirect_stdout(io.StringIO()) as baseline:
        validate_baseline(path)
    print('BASELINE ' + baseline.getvalue().splitlines()[-1])
    opener = gzip.open if path.endswith('.gz') else open
    systems = {}; results = {}; steps = collections.defaultdict(list); attempts = collections.defaultdict(list)
    baseline_trials = set(); metadata = study = summary = resource = None
    with opener(path, 'rt') as source:
        for line in source:
            if line.startswith('METADATA '): metadata = json.loads(line[len('METADATA '):])
            elif line.startswith('PROCESS_RESOURCE '): resource = json.loads(line[len('PROCESS_RESOURCE '):])
            elif line.startswith('SYSTEM '):
                row=fields(line); systems[system_key(row)] = row
            elif line.startswith('DIAGNOSTIC '): baseline_trials.add(trial_key(fields(line)))
            elif line.startswith('ONLINE_STUDY '):
                assert study is None; study=fields(line)
            elif line.startswith('ONLINE_SUMMARY '):
                assert summary is None; summary=fields(line)
            elif line.startswith('ONLINE_RESULT '):
                row=fields(line); key=identity(row); assert key not in results; results[key]=row
            elif line.startswith('ONLINE_STEP '):
                row=fields(line); steps[identity(row)].append(row)
            elif line.startswith('ONLINE_ATTEMPT '):
                row=fields(line); attempts[identity(row)].append(row)
    assert metadata is not None and study is not None and summary is not None and resource is not None
    assert metadata['study'] == study['version'] == summary['study'] == 'online-accuracy-v1'
    assert study['precision']=='f64' and study['threads']=='1'
    assert study['backward_limit']=='1e-12' and study['supplied_limit']=='1e-10'
    assert study['coefficients'] == 'Fixed' and study['rhs_models'] == 'Unknown,Fixed,RhsBox'
    assert study['raw_solve_bound'] == '6' and study['corrections'] == '3' and study['refactor_limit'] == '1'
    for relative,digest in metadata['source_sha256'].items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() == digest, ('source hash mismatch',relative)
    assert resource['exit_code'] == 1 and summary['operational_promoted'] == 'false'
    assert results.keys() == {key+(model,) for key in baseline_trials for model in ['Unknown','Fixed','RhsBox']}, 'incomplete online corpus'
    assert steps.keys() <= results.keys() and attempts.keys() <= results.keys()
    references = {}
    for key,row in systems.items():
        n=int(row['n']); flat=vector(row['matrix']); rhs=vector(row['rhs']); known=vector(row['known'])
        matrix=[flat[i*n:(i+1)*n] for i in range(n)]
        if row['direction']=='Transpose': matrix=list(map(list,zip(*matrix)))
        try: reference=solve(matrix,rhs)
        except StopIteration: reference=None
        references[key]=matrix,rhs,known,reference
    outcomes=collections.Counter(); accurate=collections.Counter(); costs=collections.defaultdict(list); model_signatures={}
    for key,row in sorted(results.items()):
        matrix,rhs,known,reference=references[system_key(row)]; budget=int(row['budget'])
        candidate=vector(row['candidate']); witness=vector(row['witness'])
        delta=vector(row['delta'])
        if row['model']=='Unknown': assert delta is None
        else:
            expected=[F(0)]*len(rhs) if row['model']=='Fixed' else [F.from_float(math.nextafter(sys.float_info.epsilon*abs(float(v)),math.inf)) for v in rhs]
            assert delta==expected, 'missing or incorrect perturbation model'
        if row['stop']=='ComputedZero': assert steps[key] and float(steps[key][-1]['residual'])==0
        assert row['operational']=='false' and row['exhaustive_solves']=='0'
        assert int(row['raw_solves']) <= budget+3 and int(row['corrections']) <= budget
        assert int(row['refactors']) <= 1 and int(row['initial_lu_count']) <= 1
        assert int(row['lu_count']) <= int(row['refactors'])
        assert int(row['total_ns']) >= int(row['initial_ns'])+int(row['request_ns'])+int(row['checking_ns'])
        records=steps[key]; attempt_rows=attempts[key]
        assert int(row['raw_solves']) >= len(records)+int(witness is not None)
        assert len(records)==int(row['steps']) and [int(r['step']) for r in records]==list(range(len(records)))
        assert len(attempt_rows)==int(row['attempts'])==(1+int(row['refactors']) if row['initial_lu_count']=='1' else 0)
        assert [int(r['attempt']) for r in attempt_rows]==list(range(len(attempt_rows)))
        assert all(r['fresh']==str(i==1).lower() for i,r in enumerate(attempt_rows))
        if attempt_rows: assert attempt_rows[-1]['stop']==row['stop']
        correction_counts=[int(r['corrections']) for r in records]
        assert correction_counts==sorted(correction_counts) and all(v<=int(row['corrections']) for v in correction_counts)
        for record in records:
            values=vector(record['values']); assert reference is not None and len(values)==len(rhs)
            assert record['fresh']=='false' or row['refactors']=='1'
            print('STEP_REFERENCE '+' '.join(f'{k}={row[k]}' for k in ['case','checkpoint','direction','scaling','budget','model'])+
                  f" step={record['step']} supplied_error={error(values,reference):.9e} generating_error={error(values,known):.9e} exact_backward={backward(matrix,rhs,values):.9e}")
        eligible=[r for r in records if float(r['backward'])<=1e-12]
        selected=min(eligible,key=lambda r:float(r['residual'])) if eligible else None
        assert row['candidate']==(selected['values'] if selected else 'none'), 'candidate used offline selection'
        signature=(row['candidate'],row['witness'],row['outcome'],row['relative_upper'],row['backward_upper'],row['absolute_bounds'],row['weights'],row['contraction'])
        assert model_signatures.setdefault(trial_key(row),signature)==signature, 'uncertainty model changed supplied-system answer'
        status=row['outcome']; outcomes[status]+=1
        if candidate is None:
            assert status=='Unavailable' and witness is None and row['absolute_bounds']=='none'
        else:
            assert reference is not None and len(candidate)==len(rhs)
            supplied=error(candidate,reference); generating=error(candidate,known); back=backward(matrix,rhs,candidate)
            accurate['accurate' if supplied<=1e-10 and back<=1e-12 else 'inaccurate']+=1
            if status in ['Supported','Rejected']:
                assert witness is None or len(witness)==len(rhs)
                bounds=check_bound(matrix,rhs,candidate,witness or [F(0)]*len(rhs),row)
                assert all(abs(value-exact)<=bound for value,exact,bound in zip(candidate,reference,bounds))
                supported=float(row['relative_upper'])<=1e-10 and float(row['backward_upper'])<=1e-12
                assert supported==(status=='Supported')
                if supported: assert supplied<=1e-10 and back<=1e-12
            else: assert status=='Unsupported' and row['absolute_bounds']=='none'
            print('CANDIDATE_REFERENCE '+' '.join(f'{k}={row[k]}' for k in ['case','checkpoint','direction','scaling','budget','model','outcome'])+
                  f" supplied_error={supplied:.9e} generating_error={generating:.9e} rhs_generation_error={error(reference,known):.9e} exact_backward={back:.9e} relative_upper={row['relative_upper']} backward_upper={row['backward_upper']}")
        costs[row['case'],row['direction'],row['scaling'],budget,row['model'],status].append(row)
    assert int(summary['trials'])==len(results)
    for label in ['supported','rejected','unsupported','unavailable']: assert int(summary[label])==outcomes[label.title()]
    for key,group in sorted(costs.items()):
        timing=[]
        for field in ['initial_ns','request_ns','witness_ns','checking_ns','total_ns']:
            values=[int(row[field])/1000 for row in group]
            timing.append(f"{field[:-3]}_us={statistics.median(values):.6f}[{min(values):.6f},{max(values):.6f}]")
        print('COST '+' '.join(f'{k}={v}' for k,v in zip(['case','direction','scaling','budget','model','outcome'],key))+f' samples={len(group)} '+' '.join(timing))
    print('PROCESS_RESOURCE '+json.dumps(resource,sort_keys=True))
    print('VERIFIED '+f"systems={len(systems)} online_trials={len(results)} supported={outcomes['Supported']} rejected={outcomes['Rejected']} unsupported={outcomes['Unsupported']} unavailable={outcomes['Unavailable']} candidate_accurate={accurate['accurate']} candidate_inaccurate={accurate['inaccurate']} operational_promoted=false")


if __name__ == '__main__':
    main(sys.argv[1])
