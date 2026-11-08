#!/usr/bin/env python3
"""Independent original-coordinate audit of numerical-readiness-v1."""


def trial_schedule():
    return [dict(id=4*round+order, phase='warmup' if round < 2 else 'measured',
                 repeat=round if round < 2 else round-2, cap=[1,4,8,16][(round+order)%4],
                 reverse=bool(round%2)) for round in range(7) for order in range(4)]


def validate_trial_inventory(trials):
    assert trials == trial_schedule(), 'missing, duplicated or reordered integrated trial'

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
import tempfile
import time
from fractions import Fraction as Q

sys.dont_write_bytecode = True
from evaluate_basis_reliability import vector, norm, solve
from evaluate_conditioning_challenge import Reference, expected_cases, EPSILON, FORWARD
from evaluate_foundation_benchmark import foundation_v3_manifest
from evaluate_lifecycle import CORE, SMALL, sequence
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'numerical-readiness-v1'
PHASES = ['input_ns','wall_ns','total_ns','lu_ns','lu_solve_ns','eta_ns','eta_build_ns',
          'import_ns','scaling_ns','unscaling_ns','original_check_ns','basis_check_ns',
          'condition_ns','exhaustive_ns','refinement_ns','recovery_ns','mapping_ns']


def expected_sessions(diagnostics=False):
    if diagnostics:
        expected = {}
        for case in [CORE[0],CORE[2]]:
            for cp in [0,1,4,32]:
                for scale in ['None','MaxNorm','Binary']:
                    for direction in ['Normal','Transpose']:
                        for budget in [0,3]:
                            for model in ['Unknown','Fixed','RhsBox']:
                                expected[f'online/{case}/cp{cp}/{scale}-{direction}-b{budget}-{model}','Supported'] = 2
        for case in ['stagnation','zero-residual','unrepresentable','singular']:
            for direction in ['Normal','Transpose']:
                for budget in [0,3]:
                    for model in ['Unknown','Fixed','RhsBox']:
                        expected[f'online/{case}/cp0/Manual-{direction}-b{budget}-{model}','Supported'] = 2
        return expected
    expected = {('base/'+case,'Supported' if mode=='Operational' else mode): count
                for (case,mode),count in foundation_v3_manifest().items()}
    for case in CORE+SMALL:
        for scale in (['MaxNorm','Binary'] if case in CORE else ['Binary'] if case=='zero-budget' else ['Manual']):
            expected[f'lifecycle/{case}/{scale}','Supported'] = len(sequence(case))
    expected.update({('challenge/'+case,mode):9 for case in expected_cases() for mode in ['Supported','Legacy','Exhaustive']})
    return expected


def check_work(row, session, request=None):
    mode,kind,n=session['mode'],row['kind'],int(session['n'])
    budget=int(request['requested_budget']) if request is not None else int(session['budget'])
    assert 0<=int(row['corrections'])<=budget and 0<=int(row['refactors'])<=(0 if kind=='factor' else 1)
    assert 0<=int(row['lu_count'])<=(1 if kind=='factor' else int(row['refactors']))
    bound=(0 if kind=='factor' else 1 if kind=='replace' else budget+4) if mode=='Supported' else (
        (70 if kind=='factor' else 141 if kind=='replace' else 77) if mode=='Legacy' else
        (2*n+4 if kind=='factor' else 4*n+9 if kind=='replace' else 2*n+11))
    assert 0<=int(row['raw'])<=bound,'raw work bound exceeded'
    if mode!='Exhaustive':assert row['exhaustive']=='0','operational exhaustive unit probing'
    else:assert 0<=int(row['exhaustive'])<=(4*n if kind=='replace' else 2*n)


class Corpus:
    def __init__(self, lines, diagnostics=False):
        self.sessions={};self.matrices={};self.events={};self.requests={};self.columns={};self.ends={}
        self.steps=collections.defaultdict(list);self.searches={};self.details=collections.defaultdict(list);self.rounding={};self.setups={}
        for line in lines:
            prefix=line.split(' ',1)[0]
            if prefix not in ['R_SESSION','R_MATRIX','R_EVENT','R_REQUEST','R_COLUMN','R_END','R_STEP','R_SEARCH','R_DETAIL','R_ROUNDING','R_SETUP','SETUP']:continue
            r=fields(line)
            if prefix in ['R_SETUP','SETUP']:
                case=('base/' if prefix=='SETUP' else '')+r['case']
                assert case not in self.setups,'duplicate setup';self.setups[case]=r;continue
            pair=r['case'],r['mode']
            if prefix=='R_SESSION':target,key=self.sessions,pair
            elif prefix=='R_END':target,key=self.ends,pair
            elif prefix=='R_MATRIX':target,key=self.matrices,pair+(int(r['revision']),)
            else:
                key=pair+(int(r['op']),)
                if prefix in ['R_STEP','R_DETAIL']:
                    (self.steps if prefix=='R_STEP' else self.details)[key].append(r);continue
                if prefix=='R_SEARCH':target,key=self.searches,key+(r['direction'],)
                else:target={'R_EVENT':self.events,'R_REQUEST':self.requests,'R_COLUMN':self.columns,'R_ROUNDING':self.rounding}[prefix]
            assert key not in target,f'duplicate {prefix}';target[key]=r
        expected=expected_sessions(diagnostics)
        assert self.sessions.keys()==expected.keys(),'missing or extra integrated sessions/family'
        assert self.ends.keys()==self.sessions.keys(),'missing session end'
        assert self.events.keys()=={pair+(op,) for pair,count in expected.items() for op in range(count)},'missing or extra operations'
        assert self.matrices.keys()=={(r['case'],r['mode'],int(r[field])) for r in self.events.values() for field in ['previous','revision']},'missing or extra actual matrices'
        assert self.requests.keys()=={k for k,r in self.events.items() if r['kind']=='solve'},'missing RHS/returned-answer evidence'
        assert self.columns.keys()=={k for k,r in self.events.items() if r['kind']=='replace'},'missing candidate columns'
        assert self.searches.keys()=={k+(d,) for k in self.events for d in ['Normal','Transpose']},'missing search diagnostics'
        assert self.steps.keys()<=self.events.keys() and self.details.keys()<=self.events.keys()
        assert self.rounding.keys()=={k for k,r in self.events.items() if int(r['components'])>0},'missing answer-rounding evidence'
        for pair,count in expected.items():assert int(self.ends[pair]['ops'])==count
        for key,r in self.events.items():
            check_work(r,self.sessions[key[:2]],self.requests.get(key))
            steps=self.steps[key];details=self.details[key]
            assert len(steps)==int(r['steps']) and [int(s['step']) for s in steps]==list(range(len(steps))),'incomplete steps'
            assert len(details)==int(r['details']) and [int(s['index']) for s in details]==list(range(len(details))),'incomplete failure details'
        if not diagnostics:
            setup_expected={'base/'+c for c in ['permuted-3']+[f'cyclic-{n}-width{w}-steps{k}-scale-power{p}' for n,w,k,p in [(16,3,8,0),(64,3,32,0),(128,3,64,0),(64,9,32,0),(64,3,32,1),(64,3,32,2)]]}
            setup_expected.update(c for c,m in expected if c.startswith('base/sparse-') or c.startswith('challenge/'))
            setup_expected.update(f'lifecycle/{case}/{scale}' for case in CORE for scale in ['MaxNorm','Binary'])
            assert setup_expected==self.setups.keys(),'missing or extra input/scaling setup'


SCALARS={}
def decode(encoded):
    if encoded=='none':return None
    if encoded=='':return []
    values=[]
    for bits in encoded.split(','):
        if bits not in SCALARS:SCALARS[bits]=vector(bits)[0]
        values.append(SCALARS[bits])
    return values


class Matrix:
    def __init__(self,row):
        self.n=int(row['n']);self.entries={};self.kind='Finite';self.reference=None
        for encoded in row['entries'].split(','):
            i,j,bits=encoded.split(':');i,j=int(i),int(j)
            assert 0<=i<self.n and 0<=j<self.n and (i,j) not in self.entries
            try:v=decode(bits)[0]
            except ValueError:v=None;self.kind='NonfiniteInput'
            assert v!=0
            self.entries[i,j]=v
        self.transposed={(j,i):a for (i,j),a in self.entries.items()}
        if self.kind=='Finite' and (self.n<=20 or row['case'].startswith(('challenge/poisson-','challenge/drift-'))):
            family=row['case'].split('/')[1].split('-n')[0] if row['case'].startswith('challenge/') else 'small'
            self.reference=Reference(dict(row,family=family))
            self.kind=self.reference.kind
        self.identity=hashlib.sha256(repr(sorted(self.entries.items())).encode()).hexdigest()
        self.proofs={}

    def equations(self,direction):return self.entries if direction=='Normal' else self.transposed
    def multiply(self,values,direction):
        out=[Q(0)]*self.n
        for (i,j),a in self.equations(direction).items():out[i]+=a*values[j]
        return out
    def matrix_norm(self,direction):
        out=[Q(0)]*self.n
        for (i,_),a in self.equations(direction).items():out[i]+=abs(a)
        return max(out)
    def proof(self,direction,encoded_weights):
        key=direction,encoded_weights
        if key not in self.proofs:
            weights=decode(encoded_weights)
            assert weights is not None and len(weights)==self.n and all(w>0 for w in weights),'invalid comparison weights'
            diagonal=[Q(0)]*self.n;off=[Q(0)]*self.n
            for (i,j),a in self.equations(direction).items():
                if i==j:diagonal[i]=abs(a)*weights[j]
                else:off[i]+=abs(a)*weights[j]
            if any(d<=0 for d in diagonal):result=None
            else:
                q=max(a/d for a,d in zip(off,diagonal))
                result=(weights,diagonal,q) if q<1 else None
            self.proofs[key]=result
        return self.proofs[key]


def relative(a,b):return norm([v-w for v,w in zip(a,b)])/max(Q(1),norm(b))

def exact_metrics(matrix,request,session,status):
    """Every returned answer faces original exact equations; no LU oracle."""
    n=matrix.n;direction=request['direction']
    if matrix.kind=='NonfiniteInput':
        assert status!='Accepted';return dict(reference='NonfiniteInput',accuracy='NoReturnedAnswer')
    try:rhs,known,values=[decode(request[k]) for k in ['rhs','known','values']]
    except ValueError:
        assert status!='Accepted';return dict(reference='NonfiniteRhs',accuracy='NoReturnedAnswer')
    assert len(rhs)==n and (known is None or len(known)==n) and (values is None or len(values)==n)
    assert (values is not None)==(status=='Accepted'),'returned values/outcome mismatch'
    reference=matrix.reference.answer(rhs,direction) if matrix.reference is not None else None
    reference_kind=matrix.kind if matrix.reference is not None else 'OriginalEquationBound'
    if reference is not None and norm(reference)>Q.from_float(sys.float_info.max):reference_kind='OutsideF64'
    result=dict(reference=reference_kind,accuracy='NoReturnedAnswer')
    weights=session['columns'] if direction=='Normal' else session['rows']
    proof=matrix.proof(direction,weights) if weights!='none' and matrix.kind!='Singular' else None
    if known is not None:
        generation_residual=[a-b for a,b in zip(matrix.multiply(known,direction),rhs)]
        result['rhs_generation_residual']=float(norm(generation_residual))
        if reference is not None:result['rhs_generation_error']=float(relative(reference,known))
        elif proof is not None:
            w,diag,q=proof
            radius=max(abs(r)/d for r,d in zip(generation_residual,diag))/(1-q)
            result['rhs_generation_error_upper']=float(norm([a*radius for a in w])/max(Q(1),norm(known)))
    if values is None:
        if matrix.reference is None and proof is None:result['reference']='UnavailableGeneralSparse'
        assert all(request[k]=='none' for k in ['witness','absolute_bounds','weights','variation'])
        return result
    residual=[b-a for a,b in zip(matrix.multiply(values,direction),rhs)]
    denominator=matrix.matrix_norm(direction)*norm(values)+norm(rhs)
    backward=norm(residual)/denominator if denominator else norm(residual)
    assert backward<=Q.from_float(float(session['backward_limit'])),'inaccurate original backward error'
    result['backward_error']=float(backward)
    if known is not None:result['known_error']=float(relative(values,known))
    if session['mode']=='Supported':
        witness,bounds,online_weights=[decode(request[k]) for k in ['witness','absolute_bounds','weights']]
        assert all(v is not None and len(v)==n for v in [witness,bounds,online_weights])
        assert all(b>=0 for b in bounds)
        proof=matrix.proof(direction,request['weights']);assert proof is not None,'unsupported online dominance'
        w,diag,q=proof
        assert online_weights==decode(weights),'wrong directional online weights'
        assert q<=Q.from_float(float(request['contraction']))<1
        remainder=[b-a for a,b in zip(matrix.multiply([x+y for x,y in zip(values,witness)],direction),rhs)]
        radius=max(abs(r)/d for r,d in zip(remainder,diag))/(1-q)
        exact_bounds=[abs(v)+weight*radius for v,weight in zip(witness,w)]
        assert all(b>=e for b,e in zip(bounds,exact_bounds)),'invalid absolute online enclosure'
        forward=norm(bounds)/max(Q(1),norm(values)-norm(bounds))
        assert forward<=Q.from_float(float(request['relative_upper']))<=Q.from_float(float(session['forward_limit']))
        assert backward<=Q.from_float(float(request['backward_upper']))<=Q.from_float(float(session['backward_limit']))
        delta,variation=decode(request['delta']),decode(request['variation'])
        if delta is None:assert variation is None
        else:
            assert variation is not None and len(delta)==len(variation)==n and all(d>=0 for d in delta)
            radius=max(d/a for d,a in zip(delta,diag))/(1-q)
            assert all(v>=weight*radius for v,weight in zip(variation,w)),'invalid sensitivity bound'
            result['sensitivity_upper']=float(norm(variation))
        if reference is not None:assert all(abs(x-y)<=b for x,y,b in zip(values,reference,bounds))
        result['online_relative_upper']=float(request['relative_upper'])
    elif reference is None:
        assert proof is not None,'returned answer lacks independent supplied-system evidence'
        w,diag,q=proof
        radius=max(abs(r)/d for r,d in zip(residual,diag))/(1-q)
        error_bound=norm([weight*radius for weight in w])
        forward=error_bound/max(Q(1),norm(values)-error_bound)
        assert forward<=Q.from_float(float(request['requested_limit'])),'large original-equation accuracy bound unavailable'
        result['supplied_error_upper']=float(forward)
    if reference is not None:
        supplied=relative(values,reference)
        assert supplied<=Q.from_float(float(request['requested_limit'])),'inaccurate supplied-system answer'
        result['supplied_error']=float(supplied)
    elif session['mode']=='Supported':result['supplied_error_upper']=float(forward)
    result['accuracy']='Verified'
    return result

class Audit:
    def __init__(self, output=print):
        self.output=output;self.matrices={};self.matrix_encodings={};self.metrics={}
        self.counts=collections.Counter();self.references=collections.Counter();self.maxima=collections.defaultdict(float)
        self.samples=[];self.signatures={};self.gates=collections.Counter();self.max_work=collections.Counter()
        self.reference_ns=0;self.candidate_counts=collections.Counter();self.condition_cache={}

    def matrix(self,row):
        # Canonical bits are also checked across modes and caps, never just model names.
        encoded=row['n'],row['entries']
        if encoded not in self.matrix_encodings:
            start=time.perf_counter_ns();matrix=Matrix(row);self.reference_ns+=time.perf_counter_ns()-start
            self.matrix_encodings[encoded]=self.matrices.setdefault(matrix.identity,matrix)
        return self.matrix_encodings[encoded]

    def trial(self,header,lines,diagnostics=False):
        corpus=Corpus(lines,diagnostics);used=set();phase=header['phase'];trial=header['id']
        cap=header['cap'];counts=collections.Counter();comparisons={}
        for pair,session in corpus.sessions.items():
            name,mode=pair;n=int(session['n']);revision=updates=0;available=False
            assert int(session['cap'])==(8 if diagnostics else cap)
            initial=self.matrix(corpus.matrices[pair+(0,)])
            assert initial.n==n
            assert 0<float(session['forward_limit'])<=1e-10 and 0<=float(session['backward_limit'])<=1e-12
            assert 0<=int(session['budget'])<=3
            if mode=='Supported' and initial.kind not in ['NonfiniteInput','Singular'] and session['rows']!='none':
                # Factor acceptance requires both sufficient comparison checks.
                for direction,weights in [('Normal',session['columns']),('Transpose',session['rows'])]:
                    proof=initial.proof(direction,weights)
                    if corpus.events[pair+(0,)]['outcome']=='Accepted':assert proof is not None
            group=[];signature=[]
            for op in range(int(corpus.ends[pair]['ops'])):
                key=pair+(op,);r=corpus.events[key];status=r['outcome'];kind=r['kind']
                assert kind in ['factor','replace','solve'] and (kind=='factor')==(op==0)
                assert status in ['Accepted','NumericalFailure','Unavailable']
                assert int(r['previous'])==revision and int(r['before'])==updates,'unreported basis-state transition'
                current=self.matrix(corpus.matrices[pair+(revision,)]);proposed=None
                if kind=='replace' and status=='Accepted':
                    column=corpus.columns[key];rows=[] if column['rows']=='' else list(map(int,column['rows'].split(',')));values=decode(column['values']);position=int(column['position'])
                    assert len(rows)==len(values) and rows==sorted(set(rows)) and all(0<=i<n for i in rows) and 0<=position<n
                    proposed={k:v for k,v in current.entries.items() if k[1]!=position}
                    proposed.update({(i,position):v for i,v in zip(rows,values) if v})
                    revision+=1
                    candidate=self.matrix(corpus.matrices[pair+(revision,)])
                    assert candidate.entries==proposed,'candidate acceptance changed actual columns'
                    current=candidate
                assert int(r['revision'])==revision
                used.add(pair+(revision,))
                check_work(r,session,corpus.requests.get(key))
                if not op:available=status=='Accepted'
                elif not available:assert status=='Unavailable'
                if status=='Unavailable':assert all(r[f]=='0' for f in ['raw','corrections','refactors','lu_count','total_ns'])
                if status=='Accepted':updates=0 if kind=='factor' or r['refactors']=='1' else updates+1 if kind=='replace' else updates
                elif mode!='Supported' and kind=='solve' and r['lu_count']=='1':updates=0
                assert int(r['after'])==updates,'failed operation changed accepted eta state'
                assert (r['stored']=='true')==available
                if available:
                    assert int(r['nnz'])==len(current.entries)
                    assert int(r['original_bytes'])>=24*n+16*len(current.entries)
                    assert int(r['scaled_bytes'])>=24*n+16*len(current.entries)
                    assert int(r['eta_entries'])==updates*n and int(r['eta_payload_bytes'])==8*updates*n
                else:assert all(r[f]=='0' for f in ['original_bytes','scaled_bytes','nnz','eta_entries','eta_payload_bytes'])
                for f in PHASES:assert int(r[f])>=0
                assert int(r['wall_ns'])>=int(r['total_ns']) and int(r['scaling_ns'])>=int(r['unscaling_ns'])
                for direction in ['Normal','Transpose']:
                    encoded=corpus.searches[key+(direction,)]['values'];search=[] if not encoded else list(map(float,encoded.split(',')))
                    assert len(search)<=(8 if mode=='Legacy' and kind=='replace' else 4 if mode=='Legacy' else 0)
                    assert all(v>0 and math.isfinite(v) for v in search)
                for step in corpus.steps[key]:assert step['fresh']=='false' or r['refactors']=='1'
                if int(r['components']):
                    example=corpus.rounding[key]
                    scaled,factor,mapped=[decode(example[k])[0] for k in ['scaled','factor','mapped']]
                    assert Q.from_float(float(scaled)*float(factor))==mapped
                counts[mode,kind,status]+=1;self.counts[phase,mode,kind,status]+=1
                self.max_work[mode,kind]=max(self.max_work[mode,kind],int(r['raw']))
                if kind=='solve':
                    req=corpus.requests[key]
                    assert req['direction']==r['direction']
                    identity=(current.identity,mode,req['rhs'],req['known'],req['values'],req['witness'],req['absolute_bounds'],req['weights'],req['delta'],req['variation'],req['relative_upper'],req['backward_upper'],req['contraction'],req['requested_limit'],req['direction'],session['forward_limit'],session['backward_limit'])
                    if identity not in self.metrics:
                        start=time.perf_counter_ns();self.metrics[identity]=exact_metrics(current,req,session,status);self.reference_ns+=time.perf_counter_ns()-start
                    metrics=self.metrics[identity]
                    self.references[phase,mode,metrics['reference']]+=1
                    assert metrics['accuracy']=='Verified' if status=='Accepted' else metrics['accuracy']=='NoReturnedAnswer'
                    for field,value in metrics.items():
                        if isinstance(value,float):self.maxima[phase,mode,field]=max(self.maxima[phase,mode,field],value)
                    self.output(f"REFERENCE trial={trial} phase={phase} case={name} mode={mode} op={op} outcome={status} "+' '.join(f'{k}={v}' for k,v in metrics.items()))
                    signature.append((kind,r['direction'],current.identity,req['rhs'],req['known'],req['delta'],req['requested_limit'],req['requested_budget']))
                else:
                    signature.append((kind,current.identity,tuple(corpus.columns[key][f] for f in ['position','rows','values']) if kind=='replace' else ''))
                group.append(r)
            assert int(corpus.ends[pair]['revision'])==revision and int(corpus.ends[pair]['updates'])==updates
            complete=all(r['outcome']=='Accepted' for r in group)
            if complete:
                previous=self.signatures.setdefault(pair,signature)
                assert signature==previous,'complete cap paths have different actual basis/RHS sequences'
            comparisons[pair]=signature
            sample=dict(trial=trial,phase=phase,repeat=header['repeat'],cap=cap,case=name,mode=mode,complete=complete,
                        events=len(group),accepted=sum(r['outcome']=='Accepted' for r in group),
                        failures=sum(r['outcome']=='NumericalFailure' for r in group),unavailable=sum(r['outcome']=='Unavailable' for r in group),
                        corrections=sum(int(r['corrections']) for r in group),refactors=sum(int(r['refactors']) for r in group))
            sample.update({f:sum(int(r[f]) for r in group) for f in PHASES})
            sample.update({f:max(int(r[f]) for r in group) for f in ['original_bytes','scaled_bytes','eta_payload_bytes']})
            self.samples.append(sample)
            if name.startswith('challenge/'):
                ref=initial.reference
                if ref is not None and ref.conditions is not None:
                    exceeded=max(ref.conditions)*EPSILON>FORWARD
                    category=('AboveHistoricalGate' if exceeded else 'BelowHistoricalGate') if mode=='Supported' else ('MissedGate' if exceeded and available else 'CorrectRejection' if exceeded else 'Agreement' if available else 'ConservativeRejection')
                else:category='NoOrdinaryReference'
                self.gates[phase,mode,category,available]+=1
                if name=='challenge/signed-dense-n12-p350-s0':
                    self.output(f"RETAINED_MISS trial={trial} phase={phase} mode={mode} category={category} accepted={available} verified_answers={sum(r['kind']=='solve' and r['outcome']=='Accepted' for r in group)}")
        assert corpus.matrices.keys()==used,'missing or unused actual matrices'
        if not diagnostics:
            assert next(iter(corpus.sessions))[1]==('Exhaustive' if header['reverse'] else 'Supported'),'unexpected mode order'
            # Compare modes only if the complete actual inputs really match.
            for (name,mode),signature in comparisons.items():
                other='Exhaustive' if mode=='Supported' else 'Supported'
                if (name,other) in comparisons and all(corpus.events[(name,m,op)]['outcome']=='Accepted' for m in [mode,other] for op in range(len(signature))):
                    # Column records include mode tags; actual matrix/RHS components are decisive.
                    assert signature==comparisons[name,other],'paired complete modes received different actual requests'
        self.output('TRIAL_VERIFIED '+json.dumps(dict(header, sessions=len(corpus.sessions),events=len(corpus.events),returned_answers=sum(r['kind']=='solve' and r['outcome']=='Accepted' for r in corpus.events.values())),sort_keys=True))
        return corpus


def normalized_diagnostics(lines):
    import re
    return hashlib.sha256(''.join(re.sub(r'\b[a-z_]+_ns=\d+', '', l) for l in lines if not l.startswith('R_')).encode()).hexdigest()


def validate_diagnostics(lines,metadata,check_sources=True):
    from evaluate_online_accuracy import main as validate
    meta=dict(metadata,study='online-accuracy-v1')
    if not check_sources:meta['source_sha256']={}
    body=[l for l in lines if not l.startswith('R_')]
    with tempfile.TemporaryDirectory(prefix='readiness-reference-') as directory:
        path=pathlib.Path(directory)/'online.txt'
        path.write_text('METADATA '+json.dumps(meta)+'\n'+''.join(body)+'PROCESS_RESOURCE '+json.dumps(dict(exit_code=1))+'\n')
        report=io.StringIO()
        with contextlib.redirect_stdout(report):validate(str(path))
    return report.getvalue()


def spread(values):return dict(min=min(values),median=statistics.median(values),max=max(values))


def evaluate(path,output=print,check_sources=True):
    start=time.perf_counter_ns();audit=Audit(output)
    metadata=study=ending=resource=None;host={};headers=[];diagnostics=[];chunk=None;lines=[];diagnostic_signature=None
    diagnostic_counts=collections.Counter();trial_times=[];diagnostic_times=[]
    with (gzip.open if str(path).endswith('.gz') else open)(path,'rt') as source:
        for line in source:
            prefix=line.split(' ',1)[0]
            if prefix=='METADATA':
                assert metadata is None;metadata=json.loads(line[len(prefix)+1:])
                assert metadata['study']==VERSION
                required={str(p.relative_to(ROOT)) for p in (ROOT/'src').rglob('*.rs')}
                required.update(['Cargo.toml','Cargo.lock','scripts/run_foundation_benchmark.py','scripts/evaluate_readiness.py','scripts/test_readiness.py','scripts/evaluate_online_accuracy.py','scripts/evaluate_strong_recovery.py','scripts/evaluate_basis_reliability.py','docs/benchmarks/independent-conditioning-fixtures-v1.json'])
                assert required<=metadata['source_sha256'].keys(),'incomplete numerical/evaluation provenance'
                assert len(metadata['binary_sha256'])==64
                if check_sources:
                    for p,digest in metadata['source_sha256'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==digest,p
                continue
            if prefix=='READINESS_STUDY':
                assert study is None;study=fields(line)
                expected=dict(version=VERSION,warmups='2',repeats='5',caps='1,4,8,16',threads='1',precision='f64',faer='0.24.4',backward_limit='1e-12',forward_limit='1e-10',corrections='3')
                assert study==expected,'changed study policy/schedule';continue
            if prefix=='READINESS_BEGIN':
                assert metadata and study,'missing study provenance/header'
                assert chunk is None
                r=fields(line);chunk={k:(v=='true' if k=='reverse' else int(v) if k in ['id','repeat','cap'] else v) for k,v in r.items()}
                headers.append(chunk);assert headers==trial_schedule()[:len(headers)],'incorrect cap/phase/mode order'
                lines=[];continue
            if prefix=='DIAGNOSTICS_BEGIN':
                assert metadata and study,'missing study provenance/header'
                assert chunk is None;r=fields(line);round=int(r['round']);assert round==len(diagnostics)
                chunk=dict(id='diagnostics-'+str(round),phase='warmup' if round<2 else 'measured',repeat=round if round<2 else round-2,cap=8,reverse=False)
                diagnostics.append(round);lines=[];continue
            if prefix in ['READINESS_END','DIAGNOSTICS_END']:
                assert chunk is not None
                r=fields(line);elapsed=int(r['elapsed_ns']);assert elapsed>0
                diagnostic=prefix=='DIAGNOSTICS_END'
                assert (str(chunk['id']).startswith('diagnostics-'))==diagnostic
                if diagnostic:
                    assert int(r['round'])==diagnostics[-1]
                    signature=normalized_diagnostics(lines)
                    if diagnostic_signature is None:
                        before=time.perf_counter_ns();report=validate_diagnostics(lines,metadata,check_sources);audit.reference_ns+=time.perf_counter_ns()-before
                        for row in report.splitlines():output('DIAGNOSTIC_REFERENCE '+row)
                        diagnostic_signature=signature
                    else:assert signature==diagnostic_signature,'repeated diagnostic input/candidate/reference evidence changed or truncated'
                    for l in lines:
                        if l.startswith('ONLINE_RESULT '):diagnostic_counts[chunk['phase'],fields(l)['outcome']]+=1
                    diagnostic_times.append(dict(chunk,elapsed_ns=elapsed))
                else:assert int(r['id'])==chunk['id'];trial_times.append(dict(chunk,elapsed_ns=elapsed))
                corpus=audit.trial(chunk,lines,diagnostic)
                assert sum(int(e['wall_ns']) for e in corpus.events.values())<=elapsed
                chunk=None;lines=[];continue
            if chunk is not None:lines.append(line);continue
            if prefix=='READINESS_END_STUDY':assert ending is None;ending=fields(line)
            elif prefix=='PROCESS_RESOURCE':assert resource is None;resource=json.loads(line[len(prefix)+1:])
            elif prefix in ['HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER']:
                assert prefix not in host;host[prefix]=json.loads(line[len(prefix)+1:])
    assert metadata and study and ending and resource and chunk is None,'missing/truncated study evidence'
    validate_trial_inventory(headers)
    assert diagnostics==list(range(7)) and ending['version']==VERSION and ending['trials']=='28' and ending['diagnostics']=='7'
    assert resource['exit_code']==1 and resource['process_wall_ns']>=int(ending['elapsed_ns'])>0
    if sys.platform=='darwin':assert host.keys()=={'HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER'},'missing host-memory snapshots'
    for r in host.values():assert 'exit' in r and 'stdout' in r and 'stderr' in r
    # Each case/policy/cap has two warm-ups and five measured observations.
    groups=collections.defaultdict(list)
    for sample in audit.samples:groups[sample['case'],sample['mode'],sample['cap'],sample['phase']].append(sample)
    for key,samples in sorted(groups.items()):
        name,mode,cap,phase=key
        expected=2 if phase=='warmup' else 5
        assert len(samples)==expected,'missing repeated case sample'
        assert {s['repeat'] for s in samples}==set(range(expected))
        complete=all(s['complete'] for s in samples)
        fields_out=dict(case=name,mode=mode,cap=cap,phase=phase,samples=len(samples),complete=complete,
                        events=sum(s['events'] for s in samples),accepted=sum(s['accepted'] for s in samples),
                        failures=sum(s['failures'] for s in samples),unavailable=sum(s['unavailable'] for s in samples),
                        corrections=sum(s['corrections'] for s in samples),refactors=sum(s['refactors'] for s in samples))
        fields_out.update({f:spread([s[f] for s in samples]) for f in PHASES})
        fields_out.update({f:max(s[f] for s in samples) for f in ['original_bytes','scaled_bytes','eta_payload_bytes']})
        output('SAMPLE_SPREAD '+json.dumps(fields_out,sort_keys=True))
    # Only wholly completed, identically supplied sequences enter a cap comparison.
    eligible={}
    measured=collections.defaultdict(dict)
    for (name,mode,cap,phase),samples in groups.items():
        if phase=='measured':measured[name,mode][cap]=samples
    for (name,mode),by_cap in sorted(measured.items()):
        if name.startswith('online/'):continue
        comparable=set(by_cap)=={1,4,8,16} and all(s['complete'] for samples in by_cap.values() for s in samples)
        if comparable:
            eligible[name+':'+mode]={str(cap):spread([s['wall_ns'] for s in samples]) for cap,samples in sorted(by_cap.items())}
            output('CAP_COMPARISON '+json.dumps(dict(case=name,mode=mode,caps=eligible[name+':'+mode]),sort_keys=True))
    counts={':'.join(k):v for k,v in sorted(audit.counts.items())}
    reference_counts={':'.join(k):v for k,v in sorted(audit.references.items())}
    maxima={':'.join(k):v for k,v in sorted(audit.maxima.items())}
    gates={':'.join(map(str,k)):v for k,v in sorted(audit.gates.items())}
    result=dict(version=VERSION,trials=len(headers),diagnostics=len(diagnostics),outcomes=counts,references=reference_counts,maxima=maxima,
                conditioning=gates,diagnostic_candidates={':'.join(k):v for k,v in sorted(diagnostic_counts.items())},
                max_raw={':'.join(k):v for k,v in sorted(audit.max_work.items())},unique_matrices=len(audit.matrices),unique_answer_audits=len(audit.metrics),
                cap_comparison_cases=len(eligible),verdict='RetainFaerProvisionally',lp_engine_planning=False,
                blockers=['Restricted two-direction matrix class excludes retained bases',
                          'Legacy heuristic conditioning gate still has an independent missed rejection',
                          'Input sensitivity covers only fixed coefficients and declared RHS boxes',
                          'Subnormal and strong-scale availability is policy- and request-dependent'])
    output('VERIFIED '+json.dumps(result,sort_keys=True))
    output('TRIAL_ELAPSED '+json.dumps(trial_times,sort_keys=True))
    output('DIAGNOSTIC_ELAPSED '+json.dumps(diagnostic_times,sort_keys=True))
    output('PROCESS_RESOURCE '+json.dumps(resource,sort_keys=True))
    output('HOST_MEMORY '+json.dumps(host,sort_keys=True))
    offline=dict(reference_ns=audit.reference_ns,total_evaluator_ns=time.perf_counter_ns()-start)
    try:
        import resource as resources
        rss=resources.getrusage(resources.RUSAGE_SELF).ru_maxrss
        offline['peak_rss_bytes']=int(rss if sys.platform=='darwin' else rss*1024)
        offline['peak_rss_boundary']='whole Python evaluator, references, caches, parsing and output'
    except (ImportError,AttributeError):offline['peak_rss_bytes']=None
    output('OFFLINE_COST '+json.dumps(offline,sort_keys=True))
    return result


if __name__=='__main__':
    assert __debug__,'run without -O'
    evaluate(sys.argv[1])
