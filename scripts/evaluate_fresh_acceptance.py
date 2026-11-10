#!/usr/bin/env python3
"""Offline exact-rational checks; no reference arithmetic enters acceptance."""
import collections
import gzip
import hashlib
import json
import math
import pathlib
import statistics
import sys
from fractions import Fraction as F
from evaluate_basis_reliability import backward, error, norm, solve, vector
from evaluate_online_accuracy import check_bound
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'fresh-acceptance-v1'


def identity(row):
    return row['case'], row['direction'], row['pattern'], int(row['budget']), int(row['round'])


def comparison(matrix, weights):
    assert weights is not None and len(weights) == len(matrix) and all(w > 0 for w in weights)
    diagonal = [abs(matrix[i][i])*weights[i] for i in range(len(weights))]
    assert all(d > 0 for d in diagonal), 'zero proof diagonal'
    q = max(sum(abs(v)*weights[j] for j,v in enumerate(row) if j != i)/diagonal[i] for i,row in enumerate(matrix))
    assert q < 1, 'invalid readiness proof'
    return q


def audit(lines, *, version=VERSION, case_count=29, fixture="docs/benchmarks/fresh-acceptance-fixtures-v1.json", patterns=("Known", "Alternate"), extra_sources=()):
    single = {}; cases = {}; systems = {}; results = {}; steps = collections.defaultdict(list); attempts = collections.defaultdict(list)
    for line in lines:
        prefix = line.split(' ',1)[0]
        if prefix in ['METADATA','PROCESS_RESOURCE','F_STUDY','F_SUMMARY']:
            assert prefix not in single, ('duplicate',prefix)
            single[prefix] = json.loads(line.split(' ',1)[1]) if prefix in ['METADATA','PROCESS_RESOURCE'] else fields(line)
        elif prefix in ['F_CASE','F_SYSTEM','F_RESULT','F_STEP','F_ATTEMPT']:
            row=fields(line)
            if prefix=='F_CASE':
                key=row['case']; assert key not in cases; cases[key]=row
            elif prefix=='F_SYSTEM':
                key=(row['case'],row['direction'],row['pattern']); assert key not in systems; systems[key]=row
            elif prefix=='F_RESULT':
                key=identity(row); assert key not in results; results[key]=row
            elif prefix=='F_STEP': steps[identity(row)].append(row)
            else: attempts[identity(row)].append(row)
    assert single.keys() == {'METADATA','PROCESS_RESOURCE','F_STUDY','F_SUMMARY'}, 'missing study evidence'
    metadata=single['METADATA']; study=single['F_STUDY']; summary=single['F_SUMMARY']; resource=single['PROCESS_RESOURCE']
    expected={'version':version,'threads':'1','precision':'f64','passes_per_direction':'32','orderings':'2','checks':'132','raw_bound':'6','corrections':'3','refactors':'1','backward_limit':'1e-12','supplied_limit':'1e-10','rounds':'4','warmups':'1','cases':str(case_count),'operational':'false'}
    assert study == expected, ('unexpected study contract',study)
    assert metadata['study'] == summary['version'] == version and summary['operational']=='false'
    assert resource['exit_code']==0
    required={str(p.relative_to(ROOT)) for p in ROOT.joinpath('src').rglob('*.rs')}
    required.update(['Cargo.toml','Cargo.lock','scripts/run_foundation_benchmark.py','scripts/evaluate_fresh_acceptance.py','scripts/test_fresh_acceptance.py','docs/benchmarks/fresh-acceptance-fixtures-v1.json','scripts/evaluate_online_accuracy.py','scripts/evaluate_basis_reliability.py','scripts/evaluate_sparse_safeguards.py'])
    required.update(extra_sources)
    assert required <= metadata['source_sha256'].keys(), 'missing source provenance'
    for relative,digest in metadata['source_sha256'].items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==digest, ('source hash mismatch',relative)
    assert len(metadata['binary_sha256'])==64 and metadata['build_command']=='cargo build --locked --release'
    fixtures=json.loads((ROOT/fixture).read_text())
    digest=lambda row:hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
    assert {name:digest(row) for name,row in cases.items()}==fixtures['cases'], 'missing or changed actual matrices'
    assert {'|'.join(key):digest(row) for key,row in systems.items()}==fixtures['systems'], 'missing or changed actual RHSs'
    assert len(cases)==int(study['cases'])
    expected_keys={(name,direction,pattern,budget,round_) for name in cases for direction in ['Normal','Transpose'] for pattern in patterns for budget in [0,3] for round_ in range(4)}
    assert results.keys()==expected_keys, 'incomplete result inventory'
    assert steps.keys() <= results.keys() and attempts.keys() <= results.keys()
    assert int(summary['trials'])==len(results)
    for key,row in results.items():
        budget=key[3]
        witness=vector(row['witness'])
        assert row['exhaustive']=='0' and int(row['raw'])<=budget+3 and int(row['corrections'])<=budget
        assert int(row['refactors'])<=1 and int(row['initial_lu'])<=1 and int(row['retry_lu'])<=int(row['refactors'])
        assert 0 <= int(row['orderings'])<=2 and 0 <= int(row['checks'])<=132 and 0 <= int(row['passes'])<=128
        records=steps[key]; attempt_rows=attempts[key]
        assert len(records)==int(row['steps']) and [int(r['step']) for r in records]==list(range(len(records)))
        assert len(attempt_rows)==int(row['attempts'])==(1+int(row['refactors']) if row['initial_lu']=='1' else 0)
        assert [int(r['attempt']) for r in attempt_rows]==list(range(len(attempt_rows)))
        assert all(r['fresh']==str(i==1).lower() for i,r in enumerate(attempt_rows))
        if attempt_rows: assert attempt_rows[-1]['stop']==row['stop']
        assert [int(r['corrections']) for r in records]==sorted(int(r['corrections']) for r in records)
        assert all(int(r['corrections'])<=int(row['corrections']) and (r['fresh']=='false' or row['refactors']=='1') for r in records)
        assert int(row['raw'])>=len(records)+int(witness is not None)
        eligible=[r for r in records if float(r['backward'])<=1e-12]
        selected=min(eligible,key=lambda r:float(r['residual'])) if eligible else None
        assert row['candidate']==(selected['values'] if selected else 'none'), 'candidate used offline selection or changed'
        if row['stop']=='ComputedZero': assert records and float(records[-1]['residual'])==0
        assert int(row['wall_ns'])>=int(row['total_ns'])>=sum(int(row[f]) for f in ['proof_ns','checking_ns','initial_ns','request_ns'])
        if row['proof']=='true':
            n=int(cases[key[0]]['n'])
            assert sorted(map(int,row['order'].split(',')))==list(range(n)), 'invalid row ordering'
    return cases,systems,results,steps,attempts,summary,resource


def evaluate(lines, emit=False, *, auditor=audit, observe=None):
    cases,systems,results,steps,attempts,summary,resource=auditor(lines)
    matrices={}; references={}; outcomes=collections.Counter(); readiness=collections.Counter(); costs=collections.defaultdict(list); max_error=max_backward=max_bound=max_known=0.; references_count=collections.Counter()
    for name,row in cases.items():
        n=int(row['n']); flat=vector(row['matrix']); assert len(flat)==n*n
        matrices[name]=[flat[i*n:(i+1)*n] for i in range(n)]
    for key,row in sorted(results.items()):
        name,direction,pattern,budget,round_=key
        matrix=matrices[name] if direction=='Normal' else list(map(list,zip(*matrices[name])))
        rhs=vector(systems[key[:3]]['rhs']); known=vector(systems[key[:3]]['known']); candidate=vector(row['candidate']); witness=vector(row['witness']); n=len(rhs)
        if row['baseline']=='true':
            comparison(matrices[name],vector(cases[name]['columns']))
            comparison(list(map(list,zip(*matrices[name]))),vector(cases[name]['rows']))
        else: assert row['baseline']=='false'
        if row['proof']=='true':
            order=list(map(int,row['order'].split(','))); assert sorted(order)==list(range(n)), 'invalid row ordering'
            ordered=[matrices[name][i] for i in order]
            comparison(ordered,vector(row['proof_columns'])); comparison(list(map(list,zip(*ordered))),vector(row['proof_rows']))
        else:
            assert row['proof']=='false' and row['order']==row['proof_rows']==row['proof_columns']=='none'
        bounds=None; generation_upper=math.nan
        if row['bounds']!='none':
            assert candidate is not None and row['proof']=='true'
            proof_matrix=ordered if direction=='Normal' else list(map(list,zip(*ordered)))
            proof_rhs=[rhs[i] for i in order] if direction=='Normal' else rhs
            proof_candidate=candidate if direction=='Normal' else [candidate[i] for i in order]
            proof_witness=(witness or [F(0)]*n) if direction=='Normal' else [(witness or [F(0)]*n)[i] for i in order]
            proof_row=dict(row,relative_upper=row['relative'],backward_upper=row['backward'],absolute_bounds=row['bounds'],model='Unknown',delta='none',variation='none')
            if direction=='Transpose':
                proof_row['weights']=','.join(row['weights'].split(',')[i] for i in order)
                proof_row['absolute_bounds']=','.join(row['bounds'].split(',')[i] for i in order)
            expected_weights=row['proof_columns'] if direction=='Normal' else row['proof_rows']
            assert proof_row['weights']==expected_weights
            check_bound(proof_matrix,proof_rhs,proof_candidate,proof_witness,proof_row)
            if known is not None:
                proof_known=known if direction=='Normal' else [known[i] for i in order]
                proof_weights=vector(expected_weights)
                q=comparison(proof_matrix,proof_weights)
                generation_residual=[abs(b-sum(a*x for a,x in zip(line,proof_known))) for line,b in zip(proof_matrix,proof_rhs)]
                radius=max(r/(abs(proof_matrix[i][i])*proof_weights[i]) for i,r in enumerate(generation_residual))/(1-q)
                generation_upper=float(max(proof_weights)*radius/max(F(1),norm(known)))
            bounds=vector(row['bounds'])
        reference_key=key[:3]
        if reference_key not in references:
            if n<=20:
                try: reference=solve(matrix,rhs); category='Point' if norm(reference)<=F.from_float(sys.float_info.max) else 'OutsideF64'
                except StopIteration: reference=None; category='Singular'
            else: reference=None; category='UnavailableGeneralSparse'
            references[reference_key]=reference,category
        reference,category=references[reference_key]
        if candidate is None:
            assert row['outcome']=='Unavailable' and bounds is None
        elif bounds is None:
            assert row['outcome']=='Unsupported'
        else:
            supported=float(row['relative'])<=1e-10 and float(row['backward'])<=1e-12
            assert row['outcome']==('Supported' if supported else 'Rejected')
            if reference is not None:
                assert all(abs(x-y)<=b for x,y,b in zip(candidate,reference,bounds)), 'answer outside original enclosure'
            if supported:
                assert category!='Singular' and category!='OutsideF64'
                max_bound=max(max_bound,float(row['relative'])); max_backward=max(max_backward,backward(matrix,rhs,candidate))
                if reference is not None:
                    supplied=error(candidate,reference); assert supplied<=1e-10 and backward(matrix,rhs,candidate)<=1e-12; max_error=max(max_error,supplied)
                if known is not None: max_known=max(max_known,error(candidate,known))
                if reference is None: category='OriginalEquationBound'
        if observe is not None:
            observe(key, row, matrix, rhs, candidate, reference, category)
        if emit and round_==1:
            print(f"REFERENCE case={name} direction={direction} pattern={pattern} budget={budget} outcome={row['outcome']} reference={category} supplied_error={error(candidate,reference):.9e} supplied_upper={row['relative']} known_error={error(candidate,known):.9e} rhs_generation_error={error(reference,known):.9e} rhs_generation_upper={generation_upper:.9e}")
        phase='warmup' if round_==0 else 'measured'
        outcomes[phase,row['outcome']]+=1; readiness[phase,row['baseline'],row['proof']]+=1; references_count[phase,category]+=1
        costs[name,direction,pattern,budget,phase].append(row)
    for label in ['supported','rejected','unsupported','unavailable']:
        assert int(summary[label])==sum(v for (phase,outcome),v in outcomes.items() if outcome.lower()==label)
    if emit:
        for key,group in sorted(costs.items()):
            timing=[]
            for field in ['proof_ns','initial_ns','request_ns','witness_ns','checking_ns','total_ns']:
                values=[int(row[field])/1000 for row in group]
                timing.append(f"{field[:-3]}_us={statistics.median(values):.6f}[{min(values):.6f},{max(values):.6f}]")
            print('COST '+' '.join(map(str,key))+' '+' '.join(timing))
        print('COUNTS '+repr(dict(outcomes)))
        print('READINESS '+repr(dict(readiness)))
        print('REFERENCES '+repr(dict(references_count)))
        print('PROCESS_RESOURCE '+json.dumps(resource,sort_keys=True))
        print(f'VERIFIED trials={len(results)} max_point_error={max_error:.9e} max_backward={max_backward:.9e} max_supplied_bound={max_bound:.9e} max_known_error={max_known:.9e} operational=false')
    return outcomes


if __name__=='__main__':
    path=sys.argv[1]; opener=gzip.open if path.endswith('.gz') else open
    with opener(path,'rt') as source: evaluate(list(source),emit=True)
