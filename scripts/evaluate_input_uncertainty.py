#!/usr/bin/env python3
"""Independent exact-rational whole-box audit of input-uncertainty-v1."""
import collections
import gzip
import hashlib
import itertools
import json
import math
import pathlib
import statistics
import struct
import sys
import time
from fractions import Fraction as F
from evaluate_basis_reliability import backward, error, norm, solve, vector
from evaluate_online_accuracy import check_bound
from evaluate_sparse_safeguards import fields

ROOT=pathlib.Path(__file__).resolve().parents[1]
VERSION='input-uncertainty-v1'
MODELS=['Unknown','Fixed','ZeroBox','RhsOnly','CoefficientsOnly','Joint','IndependentEntry','LargeBox','NegativeRhs','NonfiniteRhs','WrongRhsSize','NegativeCoefficient','WrongCoefficientSize','InfiniteRhs']


def key(row):
    return row['case'],row['direction'],row['pattern'],row['model'],int(row['budget']),int(row['round'])


def floats(encoded):
    return None if encoded=='none' else [struct.unpack('>d',bytes.fromhex(v))[0] for v in encoded.split(',')]


def radius(row):
    n=int(row['n']); matrix=[[F(0)]*n for _ in range(n)]
    if row['coefficients']!='empty':
        seen=set()
        for encoded in row['coefficients'].split(','):
            i,j,v=encoded.split(':');i=int(i);j=int(j)
            assert 0<=i<n and 0<=j<n and (i,j) not in seen
            seen.add((i,j));matrix[i][j]=F.from_float(floats(v)[0])
    return matrix


def audit(lines):
    singles={};cases={};systems={};declarations={};results={};steps=collections.defaultdict(list);details=collections.defaultdict(list); inputs={}
    for line in lines:
        prefix=line.split(' ',1)[0]
        if prefix in ['METADATA','PROCESS_RESOURCE','U_STUDY','U_SUMMARY']:
            assert prefix not in singles, ('duplicate',prefix)
            singles[prefix]=json.loads(line.split(' ',1)[1]) if prefix in ['METADATA','PROCESS_RESOURCE'] else fields(line)
        elif prefix in ['U_CASE','U_SYSTEM','U_DECL','U_RESULT','U_STEP','U_DETAIL']:
            row=fields(line)
            if prefix in ['U_CASE','U_SYSTEM','U_DECL']:
                identity='|'.join([prefix]+[row[k] for k in ['case','direction','pattern','model'] if k in row]);assert identity not in inputs
                inputs[identity]=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
            if prefix=='U_CASE': assert row['case'] not in cases;cases[row['case']]=row
            elif prefix=='U_SYSTEM':
                identity=(row['case'],row['direction'],row['pattern']);assert identity not in systems;systems[identity]=row
            elif prefix=='U_DECL':
                identity=(row['case'],row['direction'],row['pattern'],row['model']);assert identity not in declarations;declarations[identity]=row
            elif prefix=='U_RESULT':
                identity=key(row);assert identity not in results;results[identity]=row
            elif prefix=='U_STEP':steps[key(row)].append(row)
            else:details[key(row)+(row['stage'],)].append(row)
    assert singles.keys()=={'METADATA','PROCESS_RESOURCE','U_STUDY','U_SUMMARY'}, 'missing study evidence'
    metadata=singles['METADATA'];study=singles['U_STUDY'];summary=singles['U_SUMMARY'];resource=singles['PROCESS_RESOURCE']
    assert study=={'version':VERSION,'cases':'12','models':'14','rounds':'4','warmups':'1','precision':'f64','threads':'1','corrections':'3','refactors':'1','raw_bound':'7','sensitivity_raw':'0','backward_limit':'1e-12','supplied_limit':'1e-10','coefficients':'OriginalCoordinates','scope':'WholeDeclaredBox'}, 'changed study contract'
    assert metadata['study']==summary['version']==VERSION and resource['exit_code']==0
    required={str(p.relative_to(ROOT)) for p in ROOT.joinpath('src').rglob('*.rs')}
    required.update(['Cargo.toml','Cargo.lock','scripts/run_foundation_benchmark.py','scripts/evaluate_input_uncertainty.py','scripts/test_input_uncertainty.py','docs/benchmarks/input-uncertainty-fixtures-v1.json','scripts/evaluate_online_accuracy.py','scripts/evaluate_basis_reliability.py','scripts/evaluate_sparse_safeguards.py'])
    assert required<=metadata['source_sha256'].keys(), 'missing source provenance'
    for path,digest in metadata['source_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest, ('source hash mismatch',path)
    assert metadata['build_command']=='cargo build --locked --release' and len(metadata['binary_sha256'])==64
    assert inputs==json.loads((ROOT/'docs/benchmarks/input-uncertainty-fixtures-v1.json').read_text()), 'missing or changed actual inputs'
    assert len(cases)==12
    expected={(name,direction,pattern,model,budget,round_) for name in cases for direction in ['Normal','Transpose'] for pattern in ['Known','Alternate'] for model in MODELS for budget in [0,3] for round_ in range(4)}
    assert results.keys()==expected and int(summary['trials'])==len(expected), 'incomplete result inventory'
    assert steps.keys()<=results.keys() and all(k[:-1] in results and k[-1] in ['Setup','Request'] for k in details)
    signatures={};outcomes=collections.Counter()
    for identity,row in results.items():
        case,direction,pattern,model,budget,round_=identity
        assert row['numeric'] in ['Accepted','NumericalFailure','Unavailable']
        assert row['confidence'] in ['Supported','Unavailable','Invalid','Unsupported']
        assert int(row['initial_raw'])==int(row['initial_exhaustive'])==int(row['exhaustive'])==0
        assert int(row['initial_lu'])<=1 and int(row['raw'])<=budget+4 and int(row['corrections'])<=budget
        assert int(row['refactors'])<=1 and int(row['retry_lu'])<=int(row['refactors'])
        decl=declarations[identity[:4]]
        nnz=0 if decl['kind']!='Box' or decl['coefficients']=='empty' else len(decl['coefficients'].split(','))
        assert 0<=int(row['visits'])<=2*nnz and 0<=int(row['checks'])<=1 and 0<=int(row['inverse_bounds'])<=2
        assert len(steps[identity])==int(row['steps']) and [int(r['step']) for r in steps[identity]]==list(range(int(row['steps'])))
        assert all(r['fresh']=='false' or row['refactors']=='1' for r in steps[identity])
        for stage,field in [('Setup','setup_details'),('Request','details')]:
            records=details[identity+(stage,)]
            assert len(records)==int(row[field]) and [int(r['detail']) for r in records]==list(range(len(records)))
        assert int(row['wall_ns'])>=int(row['total_ns'])>=sum(int(row[f]) for f in ['setup_ns','solve_ns','sensitivity_ns'])
        signature=tuple(row[f] for f in ['numeric','initial_lu','raw','exhaustive','corrections','refactors','retry_lu','steps','candidate','witness','absolute_bounds','weights','contraction','relative_upper','backward_upper'])
        numeric_key=case,direction,pattern,budget
        assert signatures.setdefault(numeric_key,signature)==signature, 'input declaration changed supplied-system acceptance or answer'
        assert (row['candidate']!='none')==(row['numeric']=='Accepted')
        if row['numeric']!='Accepted':assert row['absolute_bounds']==row['weights']==row['witness']=='none'
        if row['confidence']!='Supported':assert row['variation']==row['combined']=='none' and math.isnan(float(row['beta']))
        outcomes[row['confidence']]+=1
    for status in ['Supported','Unavailable','Invalid','Unsupported']:assert int(summary[status.lower()])==outcomes[status]
    return cases,systems,declarations,results,resource


def comparison(matrix,weights):
    diagonal=[abs(matrix[i][i])*weights[i] for i in range(len(matrix))]
    assert all(d>0 for d in diagonal) and all(w>0 for w in weights)
    q=max(sum(abs(a)*weights[j] for j,a in enumerate(row) if i!=j)/diagonal[i] for i,row in enumerate(matrix))
    assert q<1
    return diagonal,q


def requested_matrix(case,direction):
    n=int(case['n']);flat=vector(case['matrix'])
    matrix=[flat[i*n:(i+1)*n] for i in range(n)]
    return matrix if direction=='Normal' else list(map(list,zip(*matrix)))


def verify_nominal(case,system,row):
    matrix=requested_matrix(case,row['direction']);n=len(matrix)
    rhs=vector(system['rhs']);known=vector(system['known']);candidate=vector(row['candidate'])
    if n<=3:
        try: reference=solve(matrix,rhs);category='Point' if norm(reference)<=F.from_float(sys.float_info.max) else 'OutsideF64'
        except StopIteration:reference=None;category='Singular'
    else:reference=None;category='UnavailableGeneralSparse'
    generation_upper=math.nan
    if row['numeric']=='Accepted':
        bounds=check_bound(matrix,rhs,candidate,vector(row['witness']),dict(row,model='Unknown',delta='none',variation='none'))
        assert float(row['relative_upper'])<=1e-10 and float(row['backward_upper'])<=1e-12
        if reference is not None:
            assert all(abs(x-y)<=b for x,y,b in zip(candidate,reference,bounds));assert error(candidate,reference)<=1e-10
        else:category='OriginalEquationBound'
        weights=vector(row['weights']);diagonal,q=comparison(matrix,weights)
        if known is not None:
            residual=[abs(b-sum(a*x for a,x in zip(line,known))) for line,b in zip(matrix,rhs)]
            generation_upper=float(max(weights)*max(v/d for v,d in zip(residual,diagonal))/(1-q)/max(F(1),norm(known)))
    return matrix,rhs,known,reference,category,generation_upper


def verify_confidence(case,system,decl,row):
    """Whole-set theorem check, followed by optional independent corner checks."""
    n=int(case['n']);kind=decl['kind'];accepted=row['numeric']=='Accepted';status=row['confidence']
    if kind=='Unknown':assert status=='Unavailable';return 0
    if kind=='Box':
        delta_float=floats(decl['rhs']);coefficients=radius(decl)
        invalid=len(coefficients)!=n or len(delta_float)!=n or any(not math.isfinite(v) or v<0 for v in delta_float) or any(v<0 for line in coefficients for v in line)
        if invalid:assert status=='Invalid';return 0
        delta=list(map(F.from_float,delta_float))
    else:
        assert kind=='Fixed';coefficients=[[F(0)]*n for _ in range(n)];delta=[F(0)]*n
    if not accepted:assert status=='Unavailable';return 0
    if status=='Unsupported':assert kind=='Box';return 0
    assert status=='Supported'
    matrix=requested_matrix(case,row['direction'])
    if row['direction']=='Transpose':
        coefficients=list(map(list,zip(*coefficients)))
    candidate=vector(row['candidate']);bounds=vector(row['absolute_bounds']);weights=vector(row['weights']);variation=vector(row['variation']);combined=vector(row['combined'])
    assert variation is not None and combined is not None, 'supported confidence has no enclosure'
    assert len(variation)==len(combined)==n and all(v>=0 for v in variation+combined)
    beta=F.from_float(float(row['beta']));assert 0<=beta<1
    diagonal,q=comparison(matrix,weights)
    coupling=[sum(e*w for e,w in zip(line,weights)) for line in coefficients]
    exact_beta=max(v/d for v,d in zip(coupling,diagonal))/(1-q)
    assert beta>=exact_beta, 'invalid perturbation contraction'
    forcing=[d+sum(e*(abs(x)+b) for e,x,b in zip(line,candidate,bounds)) for line,d in zip(coefficients,delta)]
    alpha=max(v/d for v,d in zip(forcing,diagonal))/(1-q)
    assert all(v>=w*alpha/(1-beta) for v,w in zip(variation,weights)), 'invalid whole-box variation bound'
    assert all(c>=b+v for c,b,v in zip(combined,bounds,variation)), 'invalid combined input/solve enclosure'
    if kind=='Fixed':assert beta==0 and all(v==0 for v in variation) and combined==bounds
    corners=0
    if n<=2:
        rhs=vector(system['rhs']);nominal=solve(matrix,rhs)
        entries=[('a',i,j,e) for i,line in enumerate(coefficients) for j,e in enumerate(line) if e]+[('b',i,0,e) for i,e in enumerate(delta) if e]
        for signs in itertools.product([-1,1],repeat=len(entries)):
            perturbed=[line[:] for line in matrix];perturbed_rhs=rhs[:]
            for (kind_,i,j,e),sign in zip(entries,signs):
                if kind_=='a':perturbed[i][j]+=sign*e
                else:perturbed_rhs[i]+=sign*e
            exact=solve(perturbed,perturbed_rhs)
            assert all(abs(x-y)<=v for x,y,v in zip(exact,nominal,variation)), 'corner outside input-variation bound'
            assert all(abs(x-y)<=c for x,y,c in zip(exact,candidate,combined)), 'corner outside combined bound'
            corners+=1
    return corners


def evaluate(lines,emit=False):
    start=time.perf_counter_ns();cases,systems,declarations,results,resource=audit(lines)
    nominal_cache={};confidence_cache={};counts=collections.Counter();numeric=collections.Counter();costs=collections.defaultdict(list);corners=0;max_error=max_upper=max_known=0.
    for identity,row in sorted(results.items()):
        name,direction,pattern,model,budget,round_=identity;system=systems[identity[:3]];case=cases[name];decl=declarations[identity[:4]]
        nominal_key=name,direction,pattern,budget
        if nominal_key not in nominal_cache:nominal_cache[nominal_key]=verify_nominal(case,system,row)
        matrix,rhs,known,reference,category,generation_upper=nominal_cache[nominal_key]
        signature=tuple(row[f] for f in ['numeric','candidate','absolute_bounds','weights','contraction','confidence','beta','variation','combined'])
        confidence_key=identity[:5]+signature
        if confidence_key not in confidence_cache:
            corners+=verify_confidence(case,system,decl,row);confidence_cache[confidence_key]=True
        candidate=vector(row['candidate'])
        if candidate is not None:
            max_upper=max(max_upper,float(row['relative_upper']))
            if reference is not None:max_error=max(max_error,error(candidate,reference))
            if known is not None:max_known=max(max_known,error(candidate,known))
        phase='warmup' if round_==0 else 'measured';counts[phase,row['confidence']]+=1;numeric[phase,row['numeric']]+=1
        costs[name,direction,pattern,model,budget,phase].append(row)
        if emit and round_==1:
            print(f"REFERENCE case={name} direction={direction} pattern={pattern} model={model} budget={budget} numeric={row['numeric']} confidence={row['confidence']} reference={category} supplied_error={error(candidate,reference):.9e} supplied_upper={row['relative_upper']} known_error={error(candidate,known):.9e} rhs_generation_error={error(reference,known):.9e} rhs_generation_upper={generation_upper:.9e} beta={row['beta']} variation={row['variation']}")
    if emit:
        for key_,group in sorted(costs.items()):
            timing=[]
            for field in ['setup_ns','solve_ns','sensitivity_ns','total_ns']:
                values=[int(r[field])/1000 for r in group];timing.append(f"{field[:-3]}_us={statistics.median(values):.6f}[{min(values):.6f},{max(values):.6f}]")
            print('COST '+' '.join(map(str,key_))+' '+' '.join(timing))
        print('CONFIDENCE '+repr(dict(counts)));print('NUMERIC '+repr(dict(numeric)));print('PROCESS_RESOURCE '+json.dumps(resource,sort_keys=True))
        print(f'VERIFIED trials={len(results)} unique_nominal_checks={len(nominal_cache)} unique_confidence_checks={len(confidence_cache)} corner_checks={corners} max_point_error={max_error:.9e} max_supplied_bound={max_upper:.9e} max_known_error={max_known:.9e} reference_total_ns={time.perf_counter_ns()-start}')
    return counts


if __name__=='__main__':
    path=sys.argv[1];opener=gzip.open if path.endswith('.gz') else open
    with opener(path,'rt') as source:evaluate(list(source),emit=True)
