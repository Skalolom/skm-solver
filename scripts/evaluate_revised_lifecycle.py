#!/usr/bin/env python3
"""Independent supplied-bit lifecycle, permutation and whole-box audit."""
import collections
import gzip
import hashlib
import itertools
import json
import math
import pathlib
import statistics
import sys
import time
from fractions import Fraction as Q
from evaluate_readiness import Matrix, decode, exact_metrics, relative
from evaluate_basis_reliability import norm, solve
from evaluate_sparse_safeguards import fields

ROOT=pathlib.Path(__file__).resolve().parents[1]
VERSION='revised-lifecycle-v1'
DIRECTIONS=['Normal','Transpose']


def cases():
    result={'order-change':(4,0),'ordered-3':(10,0),'off-diagonal':(10,0),'triangular-n8-p0-s0':(10,0),'poisson-n64-p0-s0':(10,0),
            'grcar-n5-p3-s0':(0,0),'hilbert-n8-p0-s0':(0,0),'vandermonde-n8-p4-s0':(0,0),
            'retained-cyclic-cap1':(16,0),'retained-cyclic-cap8':(16,0),'rollback':(5,0),'pivot-recovery':(1,0),
            'unsafe-coefficient':(1,0),'unrepresentable':(1,1),'eta-overflow-normal':(2,1),'eta-overflow-transpose':(2,1),
            'nearby':(0,5),'tight':(0,5),'stagnation':(0,1),'singular':(0,0),'unsupported-rotation':(0,0)}
    for scale in ['MaxNorm','Binary']:
        result[f'cyclic-64-width3-steps32-scale-power0-{scale}-b3']=(32,0)
        for budget in [0,3]:result[f'cyclic-64-width3-steps32-scale-power2-{scale}-b{budget}']=(32,0)
    return result


def schedule():
    sessions={};pairs={}
    for round_ in range(3):
        for case,(updates,specials) in cases().items():
            for mode in ['Baseline','Revised']:
                name=f'r{round_}/{case}/{mode}/chain';ops=[('factor',None,None)]
                def requests(model):ops.extend(('solve',d,model) for d in DIRECTIONS)
                requests('Unknown')
                for step in range(1,updates+1):
                    ops.append(('replace',None,None))
                    if not case.startswith('eta-overflow'):requests('Unknown')
                    if step in [1,4,8,updates]:
                        first=len(ops);requests('Fixed');child=f'{name}/fresh-{step}'
                        sessions[child]=[('factor',None,None)]+[('solve',d,'Fixed') for d in DIRECTIONS]
                        pairs[name,first]=(child,1);pairs[name,first+1]=(child,2)
                        requests('SmallBox');requests('Invalid')
                for _ in range(specials):
                    for d in DIRECTIONS:ops.append(('solve',d,'Unknown'));requests('Fixed')
                for model in ['Fixed','SmallBox','LargeBox','Invalid','Unknown']:requests(model)
                sessions[name]=ops
    return sessions,pairs


def hashed(row,keys):return hashlib.sha256(json.dumps({k:row[k] for k in keys},sort_keys=True).encode()).hexdigest()


def audit(lines, *, contract=None):
    singles={};sessions={};matrices={};events={};requests={};columns={};ends={};pairs={};diag_cases={};diagnostics={}
    steps=collections.defaultdict(list);details=collections.defaultdict(list)
    for line in lines:
        prefix=line.split(' ',1)[0]
        if prefix in ['METADATA','PROCESS_RESOURCE','S_STUDY','S_SUMMARY']:
            assert prefix not in singles,('duplicate',prefix)
            singles[prefix]=json.loads(line.split(' ',1)[1]) if prefix in ['METADATA','PROCESS_RESOURCE'] else fields(line)
        elif prefix.startswith('S_'):
            r={k:sys.intern(v) for k,v in fields(line).items()};name=r['case']
            if prefix in ['S_DETAIL','S_STEP']:
                key=name,int(r['op'])
                if prefix=='S_DETAIL':r['message']=json.loads(line.split(' error=',1)[1])
                (details if prefix=='S_DETAIL' else steps)[key].append(r);continue
            target={'S_SESSION':sessions,'S_MATRIX':matrices,'S_EVENT':events,'S_REQUEST':requests,'S_COLUMN':columns,'S_END':ends,'S_PAIR':pairs,'S_DIAG_CASE':diag_cases,'S_DIAGNOSTIC':diagnostics}[prefix]
            key=name if prefix in ['S_SESSION','S_END','S_DIAG_CASE'] else (name,r['direction']) if prefix=='S_DIAGNOSTIC' else (name,int(r['revision'] if prefix=='S_MATRIX' else r['op']))
            assert key not in target,('duplicate',prefix,key);target[key]=r
    assert singles.keys()=={'METADATA','PROCESS_RESOURCE','S_STUDY','S_SUMMARY'},'missing study evidence'
    study = contract['study'] if contract else dict(version=VERSION,rounds='3',warmups='1',threads='1',precision='f64',cap='8',corrections='3',raw_bound='7',refactors='1',proof_checks='132',proof_passes='128',proof_orderings='2')
    assert singles['S_STUDY']==study
    assert singles['S_SUMMARY']==(contract['summary'] if contract else dict(version=VERSION,cases='27'))
    meta=singles['METADATA'];assert meta['study']==study['version'] and singles['PROCESS_RESOURCE']['exit_code']==0
    required={str(p.relative_to(ROOT)) for p in ROOT.joinpath('src').rglob('*.rs')}
    required.update(['Cargo.toml','Cargo.lock','scripts/run_foundation_benchmark.py','scripts/evaluate_revised_lifecycle.py','scripts/test_revised_lifecycle.py','scripts/evaluate_readiness.py','scripts/evaluate_conditioning_challenge.py','scripts/evaluate_basis_reliability.py','scripts/evaluate_sparse_safeguards.py','docs/benchmarks/revised-lifecycle-fixtures-v1.json'])
    if contract: required.update(contract['sources'])
    assert required<=meta['source_sha256'].keys(),'missing provenance'
    for path,sha in meta['source_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,('source hash mismatch',path)
    assert meta['build_command']=='cargo build --locked --release' and len(meta['binary_sha256'])==64
    expected,expected_pairs=contract['schedule'] if contract else schedule()
    assert sessions.keys()==ends.keys()==expected.keys(),'missing lifecycle session'
    assert events.keys()=={(s,i) for s,ops in expected.items() for i in range(len(ops))},'missing lifecycle event'
    assert requests.keys()=={k for k,r in events.items() if r['kind']=='solve'},'missing request'
    assert columns.keys()=={k for k,r in events.items() if r['kind']=='replace'},'missing column'
    assert matrices.keys()=={(k[0],int(r[f])) for k,r in events.items() for f in ['previous','revision']},'missing actual matrix'
    assert pairs.keys()==expected_pairs.keys(),'missing representation comparison'
    for key,r in pairs.items():assert (r['fresh'],int(r['fresh_op']))==expected_pairs[key]
    assert details.keys()<=events.keys() and steps.keys()<=events.keys()
    assert diag_cases.keys()=={'vandermonde-n6-p4-s0','vandermonde-n8-p4-s0','vandermonde-n8-p8-s0'}
    assert diagnostics.keys()=={(name,d) for name in diag_cases for d in DIRECTIONS},'missing diagnostic control'
    fixture_path=ROOT/(contract['fixture'] if contract else 'docs/benchmarks/revised-lifecycle-fixtures-v1.json')
    opener=gzip.open if fixture_path.suffix=='.gz' else open
    with opener(fixture_path,'rt') as source:fixture=json.load(source)
    assert fixture['version']==study['version']
    for path,sha in fixture['historical_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
    keys={'S_SESSION':['n','cap','budget','forward_limit','backward_limit','broad','zero','rows','columns'], 'S_MATRIX':['n','entries'],
          'S_COLUMN':['position','rows','values'],'S_REQUEST':['direction','model','declaration','radii','delta','rhs','known'],'S_DIAG_CASE':['n','entries','rows','columns'],'S_DIAGNOSTIC':['direction','operational','rhs']}
    inputs={}
    for prefix,records in [('S_SESSION',sessions),('S_MATRIX',matrices),('S_COLUMN',columns),('S_REQUEST',requests),('S_DIAG_CASE',diag_cases),('S_DIAGNOSTIC',diagnostics)]:
        for r in records.values():
            name=r['case'].split('/',1)[1] if r['case'].startswith('r') else r['case']
            key='|'.join([name,prefix,r.get('revision',r.get('op',r.get('direction','')))])
            value=hashed(r,keys[prefix]);assert inputs.setdefault(key,value)==value,'changed actual inputs across repeats'
    assert inputs==fixture['inputs'],'changed actual fixtures'
    signatures={}
    for name,ops in expected.items():
        s=sessions[name];revision=updates=0;accepted=False;previous_proof=None
        case=name.split('/')[1];mode=name.split('/')[2]
        assert s['broad']==s['zero']==str(mode=='Revised').lower()
        if contract:
            contract['session_check'](s,name)
        else:
            assert s['cap']==('1' if case=='retained-cyclic-cap1' else '8')
            assert s['budget']==('0' if case.endswith('-b0') or case=='tight' else '3')
            assert s['forward_limit']==('1e-30' if case=='stagnation' else '1e-10') and s['backward_limit']==('0e0' if case=='tight' else '1e-12')
        assert int(ends[name]['ops'])==len(ops)
        for op,(kind,direction,model) in enumerate(ops):
            key=name,op;r=events[key];status=r['outcome']
            assert r['kind']==kind and status in ['Accepted','NumericalFailure','Unavailable']
            assert status==fixture['outcomes']['|'.join([name.split('/',1)[1],str(op)])],'changed fixture outcome'
            assert int(r['previous'])==revision and int(r['before'])==updates
            assert 0<=int(r['raw'])<=(0 if kind=='factor' else 1 if kind=='replace' else int(s['budget'])+4)
            assert 0<=int(r['corrections'])<=int(s['budget']) and r['exhaustive']=='0'
            assert 0<=int(r['refactors'])<=(0 if kind=='factor' else 1) and 0<=int(r['lu'])<=(1 if kind=='factor' else int(r['refactors']))
            for field,limit in [('orderings',2),('checks',132),('passes',128)]:assert 0<=int(r[field])<=(limit if mode=='Revised' and kind in ['factor','replace'] else 0)
            assert [int(t['step']) for t in steps[key]]==list(range(int(r['steps'])))
            assert [int(t['index']) for t in details[key]]==list(range(int(r['details'])))
            assert int(r['wall_ns'])>=int(r['total_ns'])>=0
            for field in ['proof_ns','check_ns','lu_ns','solve_ns','eta_ns','scaling_ns','recovery_ns','mapping_ns','factor_wall_ns','raw_wall_ns','import_ns','refinement_ns','unscaling_ns']:
                assert field in r and int(r[field])>=0,'missing numerical phase cost'
            assert 0<=int(r['mapping_checks'])<=int(r['raw']) and 0<=int(r['rounded_zeros'])<=int(r['rounded'])
            if kind=='factor':accepted=status=='Accepted'
            else:assert (status=='Unavailable')==(not accepted)
            if kind=='replace' and status=='Accepted':
                old=entry_dict(matrices[name,revision]);column=columns[key];p=int(column['position'])
                old={ij:v for ij,v in old.items() if ij[1]!=p}
                old.update({(int(i),p):v for i,v in zip(column['rows'].split(','),decode(column['values'])) if v!=0});revision+=1
                assert entry_dict(matrices[name,revision])==old,'accepted matrix differs from supplied column'
            assert int(r['revision'])==revision
            proof=tuple(r[f] for f in ['order','proof_rows','proof_columns'])
            if mode=='Revised' and accepted:
                order=list(map(int,r['order'].split(',')));assert sorted(order)==list(range(int(s['n']))),'invalid ordering'
            else:assert proof==('none','none','none')
            if status!='Accepted':assert int(r['after'])==updates and (kind=='factor' or proof==previous_proof),'failure changed usable state'
            if kind=='solve':
                request=requests[key];assert (request['direction'],request['model'])==(direction,model)
                messages=[d['message'] for d in details[key]]
                assert sum(m in ['primary succeeded','witness succeeded'] or m.startswith(('primary failed:','witness failed:')) for m in messages)==int(r['raw']),'missing failed work'
                if status=='Accepted':assert messages[-1]=='original enclosure accepted'
                if mode=='Baseline':assert 'using zero witness enclosure' not in messages
                assert request['declaration']==('Unknown' if model=='Unknown' else 'Fixed' if model=='Fixed' else 'Box')
            updates=int(r['after']);previous_proof=proof
            signature=tuple(r[k] for k in ['kind','outcome','revision','before','after','raw','corrections','refactors','order','proof_rows','proof_columns'])
            if kind=='solve':signature+=tuple(requests[key][k] for k in ['values','witness','bounds','weights','confidence','beta','variation','combined'])
            repeat=name.split('/',1)[1],op;assert signatures.setdefault(repeat,signature)==signature,'non-deterministic decisions'
        assert ends[name]['revision']==str(revision) and ends[name]['updates']==str(updates)
    return singles,sessions,matrices,events,requests,pairs,diag_cases,diagnostics


def entry_dict(row):return {(int(i),int(j)):decode(bits)[0] for i,j,bits in (v.split(':') for v in row['entries'].split(','))}
def permute(v,p):return [v[i] for i in p]
def unpermute(v,p):
    out=[Q(0)]*len(p)
    for i,j in enumerate(p):out[j]=v[i]
    return out
def encoded(v):
    import struct
    return ','.join(struct.pack('>d',float(x)).hex() for x in v)


class ProofAudit:
    def __init__(self,row,event,session):
        self.original=Matrix(row);self.n=self.original.n
        self.order=list(range(self.n)) if event['order']=='none' else list(map(int,event['order'].split(',')))
        reverse={j:i for i,j in enumerate(self.order)}
        ordered=','.join(f'{reverse[int(i)]}:{j}:{b}' for i,j,b in (v.split(':') for v in row['entries'].split(',')))
        self.matrix=Matrix(dict(row,entries=ordered))
        self.weights={d:session['columns' if d=='Normal' else 'rows'] if event['order']=='none' else event['proof_columns' if d=='Normal' else 'proof_rows'] for d in DIRECTIONS}
        self.proofs={d:self.matrix.proof(d,self.weights[d]) for d in DIRECTIONS}
    def inverse(self,v,direction):
        proof=self.proofs[direction];assert proof is not None
        w,diag,q=proof
        if direction=='Normal':v=permute(v,self.order)
        radius=max(abs(x)/d for x,d in zip(v,diag))/(1-q)
        answer=[a*radius for a in w]
        return unpermute(answer,self.order) if direction=='Transpose' else answer
    def nominal(self,request,event,session):
        row=dict(request,absolute_bounds=request['bounds'],requested_limit=session['forward_limit'],delta='none',variation='none')
        if request['values']!='none':assert all(self.proofs.values()),'accepted basis lacks both readiness proofs'
        if request['direction']=='Normal':row['rhs']=encoded(permute(decode(request['rhs']),self.order))
        else:
            for key in ['known','values','witness','absolute_bounds','weights']:
                if row[key]!='none':row[key]=encoded(permute(decode(row[key]),self.order))
        s=dict(session,mode='Supported',columns=self.weights['Normal'],rows=self.weights['Transpose'])
        return exact_metrics(self.matrix,row,s,event['outcome'])


def confidence_audit(proof,request,accepted):
    kind,status=request['declaration'],request['confidence'];n=proof.n
    if kind=='Unknown':assert status=='Unavailable';return 0
    radii={};delta=[Q(0)]*n
    if kind=='Box':
        for entry in request['radii'].split(',') if request['radii'] else []:
            i,j,v=entry.split(':');i,j=int(i),int(j);assert (i,j) not in radii and 0<=i<n and 0<=j<n
            radii[i,j]=decode(v)[0]
        delta=decode(request['delta'])
        if len(delta)!=n or any(x<0 for x in delta) or any(x<0 for x in radii.values()):assert status=='Invalid';return 0
    else:assert kind=='Fixed'
    if not accepted:assert status=='Unavailable';return 0
    if status=='Unsupported':assert kind=='Box';return 0
    assert status=='Supported'
    x,b,w,variation,combined=[decode(request[k]) for k in ['values','bounds','weights','variation','combined']]
    assert len(variation)==len(combined)==n and all(v>=0 for v in variation+combined)
    direction=request['direction'];f={(j,i) if direction=='Transpose' else (i,j):v for (i,j),v in radii.items()}
    coupling=[Q(0)]*n;forcing=delta[:]
    for (i,j),radius in f.items():coupling[i]+=radius*w[j];forcing[i]+=radius*(abs(x[j])+b[j])
    beta=Q.from_float(float(request['beta']));assert 0<=beta<1
    exact_beta=max(v/weight for v,weight in zip(proof.inverse(coupling,direction),w))
    assert beta>=exact_beta,'invalid whole-box nonsingularity bound'
    forced=proof.inverse(forcing,direction)
    assert all(v>=a/(1-beta) for v,a in zip(variation,forced)),'invalid variation enclosure'
    assert all(c>=v+e for c,v,e in zip(combined,variation,b)),'invalid combined enclosure'
    if kind=='Fixed':assert beta==0 and not any(variation) and combined==b
    corners=0
    if n<=2:
        a=[[proof.original.equations(direction).get((i,j),Q(0)) for j in range(n)] for i in range(n)]
        rhs=decode(request['rhs']);nominal=solve(a,rhs)
        changes=[('a',i,j,v) for (i,j),v in f.items() if v]+[('b',i,0,v) for i,v in enumerate(delta) if v]
        for signs in itertools.product([-1,1],repeat=len(changes)):
            perturbed=[row[:] for row in a];r=rhs[:]
            for (kind_,i,j,v),sign in zip(changes,signs):
                if kind_=='a':perturbed[i][j]+=sign*v
                else:r[i]+=sign*v
            exact=solve(perturbed,r)
            assert all(abs(e-v)<=bound for e,v,bound in zip(exact,nominal,variation))
            assert all(abs(e-v)<=bound for e,v,bound in zip(exact,x,combined));corners+=1
    return corners


def evaluate(lines,emit=False, *, auditor=audit, classify=None, observe=None):
    start=time.perf_counter_ns();data=auditor(lines)
    singles,sessions,matrices,events,requests,pairs,diag_cases,diagnostics=data
    counts=collections.Counter();confidence=collections.Counter();references=collections.Counter();work=collections.Counter();costs=collections.defaultdict(list);maxima=collections.defaultdict(float)
    proofs={};checks={};input_checks={};corners=0;reference_ns=0;checking_costs=collections.defaultdict(list)
    for key,event in events.items():
        name,op=key;s=sessions[name]
        phase,mode=classify(name) if classify else ('warmup' if name.startswith('r0/') else 'measured',name.split('/')[2])
        counts[phase,mode,event['kind'],event['outcome']]+=1
        for field in ['raw','checks','passes','orderings','corrections','refactors']:work[mode,event['kind'],field]=max(work[mode,event['kind'],field],int(event[field]))
        costs[phase,mode,name.split('/')[1],event['kind'],event['outcome']].append(int(event['total_ns']))
        for field in ['proof_ns','check_ns','total_ns']:
            checking_costs[phase,mode,event['kind'],event['outcome'],field].append(int(event[field]))
        if key not in requests:continue
        r=requests[key];row=matrices[name,int(event['revision'])];pkey=row['entries'],event['order'],event['proof_rows'],event['proof_columns'],s['rows'],s['columns']
        t=time.perf_counter_ns()
        if pkey not in proofs:proofs[pkey]=ProofAudit(row,event,s)
        proof=proofs[pkey];signature=pkey,tuple((k,v) for k,v in sorted(r.items()) if k not in ['case','op','input_ns']),event['outcome'],s['forward_limit'],s['backward_limit']
        if signature not in checks:checks[signature]=proof.nominal(r,event,s)
        metrics=checks[signature]
        for k in ['supplied_error','supplied_error_upper','known_error','rhs_generation_error','rhs_generation_error_upper','backward_error']:maxima[k]=max(maxima[k],metrics.get(k,0.))
        references[phase,metrics['reference'],metrics['accuracy']]+=1
        accepted=event['outcome']=='Accepted';confidence[phase,mode,r['confidence']]+=1
        checking_costs[phase,mode,'input',r['confidence'],'input_ns'].append(int(r['input_ns']))
        assert (r['values']!='none')==accepted
        if r['confidence']!='Supported':assert r['variation']==r['combined']=='none' and math.isnan(float(r['beta']))
        visits=int(r['visits']);comparisons=int(r['comparisons']);inverse=int(r['inverse_bounds']);nnz=len(r['radii'].split(',')) if r['radii'] not in ['none',''] else 0
        assert 0<=visits<=2*nnz and 0<=comparisons<=1 and 0<=inverse<=2
        assert int(event['wall_ns'])>=int(event['total_ns'])+int(r['input_ns']),'missing checking cost'
        if r['declaration']!='Box':assert visits==comparisons==inverse==0
        for f in ['visits','comparisons','inverse_bounds']:work[mode,'input',f]=max(work[mode,'input',f],int(r[f]))
        if signature not in input_checks:corners+=confidence_audit(proof,r,accepted);input_checks[signature]=True
        reference_ns+=time.perf_counter_ns()-t
        if observe:observe(key,metrics)
    paired=collections.Counter();max_disagreement=Q(0)
    for key,pair in pairs.items():
        other=pair['fresh'],int(pair['fresh_op']);a,b=requests[key],requests[other]
        ea,eb=events[key],events[other]
        assert entry_dict(matrices[key[0],int(ea['revision'])])==entry_dict(matrices[other[0],int(eb['revision'])]),'fresh comparison changed actual basis'
        assert all(a[f]==b[f] for f in ['rhs','direction','model','declaration','delta','radii']),'fresh comparison changed request'
        assert all(sessions[key[0]][f]==sessions[other[0]][f] for f in ['cap','budget','forward_limit','backward_limit','rows','columns','broad','zero'])
        paired[key[0].split('/')[2],ea['outcome'],eb['outcome']]+=1
        if a['values']!='none' and b['values']!='none':
            x,y,ex,ey=[decode(v) for v in [a['values'],b['values'],a['bounds'],b['bounds']]]
            assert all(abs(u-v)<=p+q for u,v,p,q in zip(x,y,ex,ey)),'representations have disjoint error enclosures'
            max_disagreement=max(max_disagreement,relative(x,y))
    diagnostic_counts=collections.Counter();diagnostic_records=[]
    for key,row in diagnostics.items():
        assert row['operational']=='false' and row['exhaustive']=='0' and int(row['raw'])<=2 and row['corrections']=='0' and int(row['refactors'])<=1
        candidate=decode(row['candidate']);m=Matrix(diag_cases[key[0]]);rhs=decode(row['rhs'])
        if candidate is None:diagnostic_counts['UnavailableCandidate']+=1;continue
        reference=m.reference.answer(rhs,key[1]);assert reference is not None
        error=relative(candidate,reference)
        residual=norm([a-b for a,b in zip(m.multiply(candidate,key[1]),rhs)])
        denominator=m.matrix_norm(key[1])*norm(candidate)+norm(rhs)
        backward=residual/denominator if denominator else residual
        category='InaccurateSmallResidual' if error>Q.from_float(1e-10) and backward<=Q.from_float(1e-12) else 'OtherCandidate'
        diagnostic_counts[category]+=1
        diagnostic_records.append(dict(case=key[0],direction=key[1],supplied_error=float(error),backward_error=float(backward),category=category))
    assert diagnostic_counts['InaccurateSmallResidual']>0,'missing inaccurate small-residual control'
    result=dict(version=singles['S_STUDY']['version'],events=len(events),answers=sum(r['values']!='none' for r in requests.values()),sessions=len(sessions),corners=corners,
                counts={'|'.join(k):v for k,v in sorted(counts.items())},confidence={'|'.join(k):v for k,v in sorted(confidence.items())},references={'|'.join(k):v for k,v in sorted(references.items())},
                work={'|'.join(k):v for k,v in sorted(work.items())},maxima=dict(maxima),paired={'|'.join(k):v for k,v in sorted(paired.items())},max_pair_disagreement=float(max_disagreement),diagnostics=dict(diagnostic_counts),
                reference_ns=reference_ns,evaluator_ns=time.perf_counter_ns()-start,operational_process=singles['PROCESS_RESOURCE'])
    result['diagnostic_records']=diagnostic_records
    result['checking_costs']={'|'.join(k):dict(samples=len(v),median_ns=statistics.median(v),min_ns=min(v),max_ns=max(v)) for k,v in sorted(checking_costs.items())}
    if emit:
        print('S_AUDIT '+json.dumps(result,sort_keys=True))
        for key,values in sorted(costs.items()):print('S_COST group='+'|'.join(key)+f' samples={len(values)} median_ns={statistics.median(values)} min_ns={min(values)} max_ns={max(values)}')
    return result


if __name__=='__main__':
    opener=gzip.open if sys.argv[1].endswith('.gz') else open
    with opener(sys.argv[1],'rt') as source:evaluate(list(source),emit=True)
