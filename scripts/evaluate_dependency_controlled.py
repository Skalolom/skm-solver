#!/usr/bin/env python3
"""Independent exact-point validation, outside operational energy certification."""
import collections
import hashlib
import json
import lzma
import pathlib
import re
import sys
import time
from fractions import Fraction as Q
from evaluate_basis_reliability import vector, norm
from evaluate_connected_signed import sparse, directed, residual, apply_factors, stable
from evaluate_declined_references import exact_elimination, ResourceLimit
from evaluate_sparse_safeguards import fields

ROOT=pathlib.Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz'
MANIFEST=ROOT/'docs/benchmarks/dependency-controlled-fixtures-v1.json'
VERSION='dependency-controlled-v1'
POLICY='sparse-energy-gershgorin-v1'
UNION='combined-comparison-rounded-energy-v1'


def check_baseline(request, point, backward, limits):
    """Validate all returned baseline bounds against the independent exact point."""
    x=vector(request['values']); bounds=vector(request['bounds'])
    assert point is not None and x is not None and bounds is not None
    assert len(x)==len(bounds)==len(point)
    assert all(bound>=abs(v-w) for bound,v,w in zip(bounds,point,x)), 'false baseline original-coordinate bound'
    relative=norm(bounds)/max(Q(1),norm(x)-norm(bounds))
    assert relative<=Q.from_float(float(request['relative_upper']))<=Q.from_float(limits[0]), 'false baseline relative bound'
    assert 0<=backward<=Q.from_float(float(request['backward_upper']))<=Q.from_float(limits[1]), 'false baseline backward bound'


def check_certificate(a,b,row,point):
    """Check claimed scalar enclosures against exact supplied-bit solution.

    Exact rational Gaussian elimination supplies point; no energy theorem or
    operational numerical factors are used to establish point accuracy.
    """
    x=vector(row['candidate'])
    if row['complete']=='false':
        assert row['signed'] in ('Unsupported','Unavailable')
        return
    assert row['complete']=='true' and x is not None and point is not None
    n=len(a)
    sums=[Q(0)]*n
    for i,r in enumerate(a):
        for j,v in r.items():
            if i==j or (i>j and a[j].get(i)): continue
            term=abs(v+a[j].get(i,Q(0)))/2
            sums[i]+=term; sums[j]+=term
    margin=min(a[i].get(i,Q(0))-sums[i] for i in range(n))
    alpha=Q.from_float(float(row['alpha']))
    assert 0<alpha<=margin, 'invalid energy margin'
    absolute=Q.from_float(float(row['absolute']))
    assert absolute>=norm([v-w for v,w in zip(point,x)])>=0, 'false original-coordinate bound'
    assert Q.from_float(float(row['relative']))>=absolute/max(Q(1),norm(x)-absolute)>=0
    r=residual(a,b,x); denominator=max(sum(map(abs,v.values())) for v in a)*norm(x)+norm(b)
    assert Q.from_float(float(row['backward']))>=(r/denominator if denominator else r)>=0
    supported=float(row['relative'])<=float(row['forward_limit']) and float(row['backward'])<=float(row['backward_limit'])
    assert row['signed']==('Supported' if supported else 'Rejected')


def audit(lines, *, integrity=True, policy_sources=None):
    assert lines, 'missing evidence'
    try: return _audit(lines,integrity=integrity,policy_sources=policy_sources)
    except (KeyError,ValueError,TypeError,IndexError) as error:
        raise AssertionError('malformed/incomplete evidence') from error


def transcript(lines):
    return hashlib.sha256(('\n'.join(stable(s) for s in lines if s.split(' ',1)[0] not in
        {'METADATA','PROCESS_RESOURCE','HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER'})+'\n').encode()).hexdigest()


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def provenance_identity(meta):
    """Source-equivalent commits may replay a capture without weakening its build identity."""
    identity={k:v for k,v in meta.items() if k not in ('timestamp_utc','build_ns')}
    commands=[dict(c) for c in meta['commands']]
    revisions=[c for c in commands if c['command']==['git','rev-parse','HEAD']]
    assert len(revisions)==1, 'missing/duplicate Git revision provenance'
    revision=revisions[0]
    assert revision['exit']==0 and revision['stderr']=='' and re.fullmatch(r'[0-9a-fA-F]{40}',revision['stdout']), 'invalid Git revision provenance'
    revision['stdout']='<source-equivalent revision>'
    identity['commands']=commands
    return identity


def _audit(lines, *, integrity=True, policy_sources=None):
    assert __debug__, 'run without -O'
    singles={'METADATA','PROCESS_RESOURCE','D_STUDY','D_END'}
    case_only={'S_SESSION','S_MATRIX','S_END','D_CONTROL'}
    indexed={'S_DETAIL':'index','S_STEP':'step','K_DETAIL':'index','K_STEP':'index','K_ATTEMPT':'index'}
    allowed=singles|case_only|set(indexed)|{'S_REQUEST','S_EVENT','P_STORAGE','K_WORK','D_RESULT'}
    data=collections.defaultdict(dict)
    for line in lines:
        prefix=line.split(' ',1)[0]
        if prefix in {'HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER'}: continue
        assert prefix in allowed, ('unknown record',prefix)
        row=json.loads(line.split(' ',1)[1]) if prefix in {'METADATA','PROCESS_RESOURCE'} else fields(line)
        if prefix in singles: key=''
        elif prefix in case_only: key=row['case']
        elif prefix in indexed: key=row['case'],int(row['op']),int(row[indexed[prefix]])
        else: key=row['case'],int(row['op'])
        assert key not in data[prefix], ('duplicate',prefix,key)
        data[prefix][key]=row
    assert all(set(data[p])=={''} for p in singles), 'missing study records'
    assert data['D_STUDY']['']==dict(version=VERSION,policy=UNION,signed=POLICY,
        baseline='combined-comparison-rounded-v1',rounds='3',warmups='1',raw_bound='7',
        diagnostic_bound='5',corrections='3',refactors='1',operational='false')
    assert data['D_END']['']==dict(version=VERSION,sessions=str(len(data['S_SESSION'])),requests=str(len(data['S_REQUEST'])))
    resource=data['PROCESS_RESOURCE']['']; assert resource['exit_code']==0
    assert resource['source']=='wait4 exact benchmark child'
    assert set(resource)=={'source','ru_maxrss','ru_maxrss_unit','peak_rss_bytes','user_seconds',
        'system_seconds','minor_faults','major_faults','process_wall_ns','exit_code'}
    assert resource['ru_maxrss_unit'] in ('bytes','KiB')
    assert resource['peak_rss_bytes']==resource['ru_maxrss']*(1 if resource['ru_maxrss_unit']=='bytes' else 1024)
    assert all(resource[k]>=0 for k in resource if k not in ('source','ru_maxrss_unit'))
    meta=data['METADATA']['']; assert meta['study']==VERSION
    build=provenance_identity(meta)
    assert meta['build_command']=='cargo build --locked --release'
    assert meta['numerical_threads']==1 and len(meta['dependency_packages'])>1
    retained_identity=json.loads((ROOT/'docs/benchmarks/connected-challenge-inventory-v1.json').read_text())
    assert meta['retained_archive_sha256']==sha(ARCHIVE)==retained_identity['archive_sha256']
    assert sha(ROOT/'docs/benchmarks/connected-signed-fixtures-v1.json')==retained_identity['fixture_sha256']
    if integrity:
        frozen=json.loads(MANIFEST.read_text())
        assert frozen['version']==VERSION
        assert transcript(lines)==frozen['transcript_sha256'], 'incomplete/altered evidence'
        assert build==provenance_identity(frozen['metadata']), 'changed provenance'
        for path,digest in meta['source_sha256'].items():
            assert sha(ROOT/path)==digest, ('changed source',path)
        for path,digest in frozen['history_sha256'].items(): assert sha(ROOT/path)==digest, ('changed history',path)
    # Check the selected numerical sources against ticket 29. Only
    # historical experimental module declarations were added to safeguards.rs.
    baseline=json.loads((ROOT/'docs/benchmarks/planning-gate-fixtures-v1.json').read_text())
    for path,digest in baseline['policy_sha256'].items():
        content=(ROOT/path).read_bytes() if policy_sources is None else policy_sources[path]
        if path.endswith('safeguards.rs'):
            content=content.replace(b'pub(crate) mod sparse_signed;\n',b'').replace(b'pub(crate) mod connected_signed;\n',b'')
        assert hashlib.sha256(content).hexdigest()==digest, ('changed operational policy',path)
    from run_dependency_controlled import retained, protocol
    old=retained()
    replay_lines=list(protocol(old))
    expected=hashlib.sha256(''.join(replay_lines).encode()).hexdigest()
    assert meta['replay_sha256']==expected, 'changed supplied input protocol'
    name=None; op=0
    for line in replay_lines:
        f=line.split()
        if f[0]=='M':
            name=f[1]; op=0
            session=data['S_SESSION'][name]; matrix=data['S_MATRIX'][name]
            assert [session[k] for k in ('n','rows','columns','budget','forward_limit','backward_limit')]==[f[i] for i in (2,4,5,6,7,8)]
            assert matrix['entries']==f[3]
        elif f[0]=='R':
            op+=1; request=data['S_REQUEST'][name,op]
            assert [request[k] for k in ('direction','rhs','known')]==f[1:]
    rounds=collections.defaultdict(list)
    for line in lines:
        if not line.startswith(('S_','P_','K_','D_RESULT')): continue
        r=fields(line); name=r['case']
        if name.startswith(('r0/','r1/','r2/')):
            rounds[name].append(stable(line).replace('case='+name,'case='+name.split('/',1)[1]))
    normalized={}
    for name,records in rounds.items():
        assert normalized.setdefault(name.split('/',1)[1],records)==records, ('nondeterministic repeated request',name)
    assert data['S_SESSION'].keys()==data['S_MATRIX'].keys()==data['S_END'].keys()
    assert data['D_RESULT'].keys()==data['S_REQUEST'].keys()|{(n,0) for n in data['D_CONTROL']}
    assert len(data['D_CONTROL'])==2 and set(data['D_CONTROL'])==set(old['K_CONTROL'])
    # Every retained supplied bit, outcome, returned value, proof, failed-work
    # counter and detail is compared, rather than matching only family labels.
    for prefix in ('S_SESSION','S_MATRIX','S_REQUEST','S_EVENT','S_END','K_WORK','K_STEP','K_DETAIL','K_ATTEMPT'):
        for key,row in old[prefix].items():
            now=data[prefix][key]
            clean=lambda r:{k:v for k,v in r.items() if not k.endswith('_ns')}
            assert clean(now)==clean(row), ('changed retained request/outcome',prefix,key)
    assert data['K_WORK'].keys()=={k for k,r in data['S_EVENT'].items() if r['kind']=='solve' and r['outcome']=='Unavailable'}
    assert data['S_EVENT'].keys()==data['P_STORAGE'].keys()
    for name,session in data['S_SESSION'].items():
        assert session['rounded_rhs']==session['broad']==session['zero']=='true' and session['cap']=='8'
        assert 0<=int(session['budget'])<=3
        assert 0<=float(session['forward_limit'])<=1e-10 and 0<=float(session['backward_limit'])<=1e-12
        ops=int(data['S_END'][name]['ops'])
        assert {op for s,op in data['S_EVENT'] if s==name}==set(range(ops))
        assert {op for s,op in data['S_REQUEST'] if s==name}==set(range(1,ops))
    for key,event in data['S_EVENT'].items():
        name,op=key; session=data['S_SESSION'][name]
        assert 0<=int(event['raw'])<=7 and 0<=int(event['corrections'])<=int(session['budget'])
        assert 0<=int(event['refactors'])<=1 and 0<=int(event['lu'])<=1 and event['exhaustive']=='0'
        assert 0<=int(event['orderings'])<=2 and 0<=int(event['checks'])<=132 and 0<=int(event['passes'])<=128
        assert int(event['mapping_checks'])<=int(event['raw'])
        for p,f in [('S_DETAIL','details'),('S_STEP','steps')]:
            assert sorted(k[2] for k in data[p] if k[:2]==key)==list(range(int(event[f])))
        if op==0: assert event['kind']=='factor' and event['raw']=='0'
        else: assert event['kind']=='solve'
    # No orphan detail records escape the parent counters.
    for p in indexed:
        parent='S_EVENT' if p.startswith('S_') else 'K_WORK'
        assert all(k[:2] in data[parent] for k in data[p])
    for key,w in data['K_WORK'].items():
        session=data['S_SESSION'][key[0]]; budget=int(session['budget'])
        assert 0<=int(w['raw'])<=budget+2<=5 and 0<=int(w['corrections'])<=budget
        assert all(0<=int(w[f])<=1 for f in ('refactors','lu','initial_lu')) and w['exhaustive']=='0'
        assert 0<=int(w['mapping_checks'])<=int(w['raw'])
        initial=data['S_EVENT'][key[0],0]
        assert initial['raw']==initial['lu']=='0', 'diagnostic restarted operational work'
        for p,f in [('K_STEP','steps'),('K_ATTEMPT','attempts'),('K_DETAIL','details')]:
            assert sorted(k[2] for k in data[p] if k[:2]==key)==list(range(int(w[f])))
    for key,row in data['D_RESULT'].items():
        name,op=key
        control=name in data['D_CONTROL']
        matrix=data['D_CONTROL'][name] if control else data['S_MATRIX'][name]
        n=int(matrix['n'])
        a=control_matrix(matrix) if control else sparse(matrix)
        m=sum(map(len,a)); assert int(row['nnz'])==m
        assert row['signed'] in ('Supported','Rejected','Unsupported','Unavailable')
        assert (row['candidate']=='none')==(row['signed']=='Unavailable')
        assert row['complete'] in ('true','false')
        if not control:
            request=data['S_REQUEST'][key]; event=data['S_EVENT'][key]; s=data['S_SESSION'][name]
            assert row['direction']==request['direction']
            assert row['forward_limit']==s['forward_limit'] and row['backward_limit']==s['backward_limit']
            assert row['baseline']==str(event['outcome']=='Accepted').lower()
            if row['baseline']=='true': assert row['candidate']==request['values']
            elif key in data['K_WORK'] and row['candidate']!='none':
                candidates=[r for k,r in data['K_STEP'].items() if k[:2]==key and float(r['backward'])<=1e-12]
                assert candidates and row['candidate']==min(candidates,key=lambda r:float(r['residual']))['values'], ('invented candidate',key)
            else: assert row['candidate']=='none'
            if key in old['C_RESULT']:
                assert row['candidate']==old['C_RESULT'][key]['candidate'], 'changed retained numerical candidate'
        else:
            assert matrix==old['K_CONTROL'][name]
            assert row['candidate']==old['C_RESULT'][key]['candidate'] and row['baseline']=='false'
        assert row['combined']==('Supported' if row['baseline']=='true' or row['signed']=='Supported' else row['signed'])
        if row['candidate']=='none':
            assert all(row[f]=='0' for f in ('fill_limit','fill','term_limit','terms','heap_peak','heap_limit'))
        else:
            assert int(row['fill_limit'])==m
            assert int(row['term_limit'])==m*(m.bit_length()+16)+24*n+64
            assert int(row['heap_limit'])==24*m+48*n
        assert 0<=int(row['fill'])<=int(row['fill_limit'])
        assert 0<=int(row['terms'])<=int(row['term_limit'])
        assert 0<=int(row['heap_peak'])<=int(row['heap_limit'])
        assert row['backend_fill']=='unavailable'
    for prefix,records in data.items():
        if prefix in {'METADATA','PROCESS_RESOURCE'}: continue
        for row in records.values(): assert all(int(v)>=0 for k,v in row.items() if k.endswith('_ns'))
    # Retained corpora plus every deterministic addition are mandatory, including
    # when transcript checks are disabled to exercise independent budget checks.
    from run_dependency_controlled import additions
    extra_names={line.split()[1] for r in range(3) for line in additions(r) if line.startswith('M ')}
    assert set(data['S_SESSION'])==set(old['S_SESSION'])|extra_names
    return data


def control_matrix(row):
    n=int(row['n']); flat=vector(row['matrix']); assert len(flat)==n*n
    return [{j:flat[i*n+j] for j in range(n) if flat[i*n+j]} for i in range(n)]


def reference_factors(a):
    """Independent exact pivoted sparse LU, computed once per supplied matrix.

    This is offline rational work. It neither calls nor imports the Rust
    energy proof, numerical LU, generating vectors or emitted alpha values.
    """
    n=len(a)
    if n>512: raise ResourceLimit('offline dimension limit')
    rows=[r.copy() for r in a]; order=list(range(n)); updates=0
    for k in range(n):
        pivot=next((i for i in range(k,n) if rows[i].get(k)),None)
        if pivot is None: return None
        rows[k],rows[pivot]=rows[pivot],rows[k]; order[k],order[pivot]=order[pivot],order[k]
        for i in range(k+1,n):
            if not rows[i].get(k): continue
            ratio=rows[i][k]/rows[k][k]; rows[i][k]=ratio
            for j,v in list(rows[k].items()):
                if j<=k: continue
                updates+=1
                if updates>4_000_000: raise ResourceLimit('offline rational update limit')
                value=rows[i].get(j,Q(0))-ratio*v
                if max(value.numerator.bit_length(),value.denominator.bit_length())>262144:
                    raise ResourceLimit('offline rational bit limit')
                if value: rows[i][j]=value
                else: rows[i].pop(j,None)
    return rows,order


def evaluate(lines, *, integrity=True, emit=False):
    start=time.perf_counter_ns(); data=audit(lines,integrity=integrity); audit_ns=time.perf_counter_ns()-start
    counts=collections.Counter(); costs=collections.Counter(); maxima=collections.Counter(); families=collections.Counter()
    matrices={name:sparse(r) for name,r in data['S_MATRIX'].items()}
    matrices.update({name:control_matrix(r) for name,r in data['D_CONTROL'].items()})
    factors={}; points={}; checked=set(); metrics={}
    for key,row in data['D_RESULT'].items():
        t=time.perf_counter_ns(); name,op=key; control=name in data['D_CONTROL']
        request=data['D_CONTROL'][name] if control else data['S_REQUEST'][key]
        a=directed(matrices[name],row['direction']); b=vector(request['rhs']); x=vector(row['candidate'])
        ak=tuple(tuple(sorted(r.items())) for r in a); rk=ak,tuple(b)
        if ak not in factors:
            try: factors[ak]=reference_factors(a)
            except ResourceLimit: factors[ak]='IndeterminateReference'
        if rk not in points:
            lu=factors[ak]
            if lu=='IndeterminateReference': kind,point='IndeterminateReference',None
            elif lu is None:
                singular,null=exact_elimination([[r.get(j,Q(0)) for j in range(len(a))] for r in a],[Q(0)]*len(a))
                assert singular and norm(null)>0 and residual(a,[Q(0)]*len(a),null)==0
                kind,point='Singular',None
            else:
                point=apply_factors(*lu,b)
                assert residual(a,b,point)==0, 'false independent exact point'
                kind='OutsideF64' if norm(point)>Q.from_float(sys.float_info.max) else 'Point'
            points[rk]=kind,point
        kind,point=points[rk]
        accuracy='UnavailableAnswer' if x is None else 'Indeterminate'
        supplied=None
        if x is not None:
            assert len(x)==len(b)
            mk=rk,row['candidate'],row['forward_limit'],row['backward_limit']
            if mk not in metrics:
                r=residual(a,b,x); den=max(sum(map(abs,r.values())) for r in a)*norm(x)+norm(b)
                backward=r/den if den else r
                supplied=None if point is None else norm([v-w for v,w in zip(x,point)])/max(Q(1),norm(point))
                metrics[mk]=supplied,backward
            supplied,backward=metrics[mk]
            if row['baseline']=='true':
                check_baseline(request,point,backward,
                               (float(row['forward_limit']),float(row['backward_limit'])))
            if supplied is not None:
                accuracy='Accurate' if supplied<=Q.from_float(float(row['forward_limit'])) and backward<=Q.from_float(float(row['backward_limit'])) else 'Inaccurate'
            elif backward>Q.from_float(float(row['backward_limit'])): accuracy='Inaccurate'
            ck=mk,tuple((f,row[f]) for f in ('complete','alpha','absolute','relative','backward','signed'))
            if ck not in checked:
                check_certificate(a,b,row,point); checked.add(ck)
        if row['combined']=='Supported':
            assert accuracy=='Accurate', ('unproved or inaccurate supported answer',key,accuracy)
            maxima['supported_point_error']=max(maxima['supported_point_error'],float(supplied))
        if row['signed']=='Supported':
            assert accuracy=='Accurate'
            maxima['energy_point_error']=max(maxima['energy_point_error'],float(supplied))
        if control: assert accuracy=='Inaccurate' and row['combined']!='Supported'
        phase='control' if control else 'warmup' if name.startswith('r0/') else 'measured'
        cohort='additional' if '/energy-' in name else 'retained'
        counts[phase,cohort,row['baseline'],row['signed'],row['combined'],accuracy,kind]+=1
        if kind=='OutsideF64':
            distance=(norm(point)-Q.from_float(sys.float_info.max))/max(Q(1),norm(point))
            counts[phase,'RepresentabilityImpossible' if distance>Q.from_float(float(row['forward_limit'])) else 'ApproximateRepresentabilityUnresolved']+=1
        family=name.split('/',2)[1] if '/' in name else name
        if name.startswith('r1/'):
            families[family,row['signed'],row['combined'],accuracy]+=1
        for f in ('import_ns','generation_ns','construction_ns','checking_ns','proof_ns','recorder_ns','wall_ns'):
            costs[name.split('/',1)[0],f]+=int(row[f])
        for f in ('fill','terms','heap_peak'):
            maxima[f]=max(maxima[f],int(row[f]))
        costs['offline','reference_ns']+=time.perf_counter_ns()-t
        if emit and (name.startswith('r1/') or control):
            print('ANSWER '+json.dumps(dict(case=name,op=op,signed=row['signed'],combined=row['combined'],
                  accuracy=accuracy,reference=kind,point_error=None if supplied is None else str(supplied)),sort_keys=True))
    for (name,op),event in data['S_EVENT'].items():
        for f in ('total_ns','proof_ns','check_ns','scaling_ns','lu_ns','solve_ns','mapping_ns','factor_wall_ns','raw_wall_ns'):
            costs[name.split('/',1)[0],'baseline_'+f]+=int(event[f])
        for f in ('raw','corrections','refactors','checks','passes','orderings'):
            maxima['baseline_'+f]=max(maxima['baseline_'+f],int(event[f]))
    for (name,op),w in data['K_WORK'].items():
        for f in ('numerical_ns','transforms_ns'):
            costs[name.split('/',1)[0],'diagnostic_'+f]+=int(w[f])
    result=dict(version=VERSION,requests=len(data['S_REQUEST']),sessions=len(data['S_SESSION']),
        controls=len(data['D_CONTROL']),counts={'|'.join(k):v for k,v in sorted(counts.items())},
        families={'|'.join(k):v for k,v in sorted(families.items())},maxima=dict(maxima),
        costs={'|'.join(k):v for k,v in sorted(costs.items())},audit_ns=audit_ns,
        evaluator_ns=time.perf_counter_ns()-start,process=data['PROCESS_RESOURCE'][''],false_acceptances=0)
    if emit: print('VERIFIED '+json.dumps(result,sort_keys=True))
    return result


def freeze(lines):
    data=audit(lines,integrity=False)
    history=['docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz',
        'docs/benchmarks/connected-signed-fixtures-v1.json','docs/benchmarks/connected-challenge-inventory-v1.json',
        'docs/benchmarks/planning-gate-fixtures-v1.json','docs/bounded-signed-accuracy.md',
        'docs/sparse-signed-accuracy.md','docs/connected-signed-accuracy.md','docs/connected-signed-planning-gate.md',
        'docs/benchmarks/signed-accuracy-v1-2026-11-11.txt.gz','docs/benchmarks/sparse-signed-v1-2026-11-12.txt.gz']
    MANIFEST.write_text(json.dumps(dict(version=VERSION,transcript_sha256=transcript(lines),
        metadata={k:v for k,v in data['METADATA'][''].items() if k not in ('timestamp_utc','build_ns')},
        history_sha256={p:sha(ROOT/p) for p in history}),sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    assert __debug__, 'run without -O'
    path=sys.argv[1]
    with (lzma.open if path.endswith('.xz') else open)(path,'rt') as source: lines=list(source)
    if '--freeze' in sys.argv[2:]: freeze(lines)
    else: evaluate(lines,emit=True,integrity='--development' not in sys.argv[2:])
