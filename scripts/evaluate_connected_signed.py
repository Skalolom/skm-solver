#!/usr/bin/env python3
"""Offline exact supplied-bit verification of connected-interval-lu-v1."""
import collections
import gzip
import hashlib
import json
import math
import pathlib
import sys
import time
from fractions import Fraction as Q
from evaluate_basis_reliability import vector, norm
from evaluate_sparse_safeguards import fields
from evaluate_revised_lifecycle import ProofAudit, hashed
from evaluate_adopted_lifecycle import INPUT_KEYS
from evaluate_declined_references import exact_elimination, ResourceLimit
from evaluate_acceptance_challenge import digest as content_digest

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURE = ROOT/'docs/benchmarks/connected-signed-fixtures-v1.json'
BASELINE = 'docs/benchmarks/planning-gate-fixtures-v1.json'
VERSION = 'connected-signed-v1'
BUILD_KEYS = ('binary_sha256','build_command','release_profile','environment','platform','machine','python')
DEPENDENCIES = ('evaluate_revised_lifecycle.py','evaluate_adopted_lifecycle.py',
                'evaluate_acceptance_challenge.py','evaluate_fresh_acceptance.py',
                'evaluate_tiny_rhs.py','evaluate_readiness.py')
STUDY = dict(version=VERSION, policy='combined-comparison-rounded-interval-lu-v1',
             signed='connected-interval-lu-v1', baseline='combined-comparison-rounded-v1',
             rounds='3', warmups='1', raw_bound='7', corrections='3',
             refactors='1', proof_checks='132', proof_passes='128', proof_orderings='2', operational='false')
SINGLES = {'METADATA','PROCESS_RESOURCE','K_STUDY','K_SUMMARY'}
ALLOWED = SINGLES | {'HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER','S_SESSION','S_MATRIX','S_REQUEST',
    'S_EVENT','S_DETAIL','S_STEP','S_END','P_STORAGE','K_WORK','K_DETAIL','K_STEP','K_ATTEMPT',
    'C_RESULT','K_REPLAY','K_CONTROL','K_INVALID','K_CASE'}


def sha(path): return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def stable(line):
    header, sep, error = line.rstrip().partition(' error=')
    return ' '.join(w for w in header.split() if not w.split('=',1)[0].endswith('_ns'))+sep+error


def transcript(lines):
    return hashlib.sha256(('\n'.join(stable(s) for s in lines if s.split(' ',1)[0] not in
        SINGLES | {'HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER'})+'\n').encode()).hexdigest()


def inventory(lines):
    data = collections.defaultdict(dict)
    for line in lines:
        prefix = line.split(' ',1)[0]
        assert prefix in ALLOWED, ('unknown record', prefix)
        if prefix.startswith('HOST_MEMORY_'): continue
        row = json.loads(line.split(' ',1)[1]) if prefix in {'METADATA','PROCESS_RESOURCE'} else fields(line)
        if prefix in SINGLES: key = ''
        elif prefix in {'S_SESSION','S_MATRIX','S_END','K_CONTROL','K_INVALID','K_CASE'}: key = row['case']
        elif prefix in {'S_DETAIL','S_STEP','K_DETAIL','K_STEP','K_ATTEMPT'}:
            key = row['case'], int(row['op']), int(row.get('index',row.get('step','0')))
        else: key = row['case'], int(row['op'])
        assert key not in data[prefix], ('duplicate record',prefix,key)
        data[prefix][key] = row
    return data


def sparse(row):
    n = int(row['n']); a = [{} for _ in range(n)]
    for item in row['entries'].split(','):
        if not item: continue
        i,j,b = item.split(':'); i,j = int(i),int(j)
        assert 0 <= i < n and 0 <= j < n and j not in a[i]
        a[i][j] = vector(b)[0]
    return a


def directed(a,direction):
    if direction == 'Normal': return a
    assert direction == 'Transpose'
    out = [{} for _ in a]
    for i,row in enumerate(a):
        for j,v in row.items(): out[j][i] = v
    return out


def residual(a,b,x): return norm([v-sum((w*x[j] for j,w in row.items()),Q(0)) for row,v in zip(a,b)])


def intervals(text):
    return [tuple(vector(v.replace(':',','))) for v in text.split(',')] if text else []


def exact_factors(a, order):
    # Independent exact, sparse no-pivot LU of P*A. No f64 arithmetic.
    n=len(a); rows=[a[i].copy() for i in order]; updates=0
    for k in range(n):
        assert rows[k].get(k), 'singular claimed factorization'
        for i in range(k+1,n):
            if not rows[i].get(k): continue
            ratio=rows[i][k]/rows[k][k]; rows[i][k]=ratio
            for j,v in list(rows[k].items()):
                if j<=k: continue
                updates+=1
                if updates>4_000_000: raise ResourceLimit('independent factor work limit')
                value=rows[i].get(j,Q(0))-ratio*v
                if max(value.numerator.bit_length(),value.denominator.bit_length())>262144:
                    raise ResourceLimit('independent fraction limit')
                if value: rows[i][j]=value
                else: rows[i].pop(j,None)
    return rows


def apply_factors(lu, order, b):
    x=[b[i] for i in order]
    for i,row in enumerate(lu):
        x[i]-=sum((v*x[j] for j,v in row.items() if j<i),Q(0))
    for i in reversed(range(len(x))):
        x[i]=(x[i]-sum((v*x[j] for j,v in lu[i].items() if j>i),Q(0)))/lu[i][i]
    return x


def certificate(a,b,row,cache):
    n=len(a); x=vector(row['candidate'])
    assert x is None or len(x)==n
    if row['complete']=='false':
        assert row['signed'] in ('Unsupported','Unavailable')
        return None
    assert row['complete']=='true' and x is not None
    order=list(map(int,row['order'].split(','))); assert sorted(order)==list(range(n))
    key=tuple(tuple(sorted(r.items())) for r in a),row['order'],row['factors']
    if key not in cache:
        lu=exact_factors(a,order)
        bounds=[{} for _ in a]
        for entry in row['factors'].split(','):
            i,j,lo,hi=entry.split(':'); i,j=int(i),int(j)
            assert 0<=i<n and 0<=j<n and j not in bounds[i]
            bounds[i][j]=tuple(vector(lo+','+hi))
        for i,(values,enclosures) in enumerate(zip(lu,bounds)):
            assert values.keys() <= enclosures.keys(), 'missing exact factor entry'
            for j,(lo,hi) in enclosures.items():
                assert lo <= values.get(j,Q(0)) <= hi, 'invalid signed elimination enclosure'
                if i==j: assert lo>0 or hi<0, 'unproved pivot'
        cache[key]=lu
    lu=cache[key]
    point=apply_factors(lu,order,b)
    assert residual(a,b,point)==0, 'invalid independent point'
    if row['signed']=='Unsupported': return point
    assert row['signed'] in ('Supported','Rejected')
    enclosures=intervals(row['enclosure']); assert len(enclosures)==n
    assert all(lo<=v-w<=hi for (lo,hi),v,w in zip(enclosures,point,x)), 'invalid original error enclosure'
    absolute=Q.from_float(float(row['absolute']))
    assert absolute>=max(max(abs(lo),abs(hi)) for lo,hi in enclosures)>=norm([v-w for v,w in zip(x,point)])
    assert Q.from_float(float(row['relative']))>=absolute/max(Q(1),norm(x)-absolute)>=0
    r=residual(a,b,x); denominator=max(sum(map(abs,v.values())) for v in a)*norm(x)+norm(b)
    assert Q.from_float(float(row['backward'])) >= (r/denominator if denominator else r)>=0
    accepted=float(row['relative'])<=float(row['forward_limit']) and float(row['backward'])<=float(row['backward_limit'])
    assert row['signed']==('Supported' if accepted else 'Rejected')
    return point


def audit(lines, *, freezing=False):
    try:
        return audit_records(lines,freezing=freezing)
    except (KeyError,ValueError,TypeError,IndexError) as error:
        raise AssertionError('malformed or incomplete evidence') from error


def audit_records(lines, *, freezing=False):
    assert __debug__, 'run without -O'
    assert lines, 'missing evidence'
    data = inventory(lines)
    assert all(set(data[p]) == {''} for p in SINGLES), 'missing study evidence'
    assert data['K_STUDY'][''] == STUDY
    assert data['K_SUMMARY'][''] == dict(version=VERSION,rounds='3')
    assert data['PROCESS_RESOURCE']['']['exit_code'] == 0
    resource = data['PROCESS_RESOURCE']['']
    if resource['source'] == 'wait4 exact benchmark child':
        assert resource.keys() == {'source','ru_maxrss','ru_maxrss_unit','peak_rss_bytes','user_seconds','system_seconds','minor_faults','major_faults','process_wall_ns','exit_code'}
        assert all(resource[k]>=0 for k in ('ru_maxrss','user_seconds','system_seconds','minor_faults','major_faults','process_wall_ns'))
        if resource['ru_maxrss_unit'] in ('bytes','KiB'):
            assert resource['peak_rss_bytes'] == resource['ru_maxrss']*(1 if resource['ru_maxrss_unit']=='bytes' else 1024)
        else: assert resource['ru_maxrss_unit']=='platform-dependent' and resource['peak_rss_bytes'] is None
    else:
        assert resource == dict(source='unavailable',peak_rss_bytes=None,process_wall_ns=resource['process_wall_ns'],exit_code=0)
    meta = data['METADATA']['']; assert meta['study'] == VERSION
    required = {str(p.relative_to(ROOT)) for p in (ROOT/'src').rglob('*.rs')}
    required |= {'Cargo.toml','Cargo.lock','scripts/run_foundation_benchmark.py',
        'scripts/evaluate_connected_signed.py','scripts/test_connected_signed.py','scripts/evaluate_declined_references.py',str(FIXTURE.relative_to(ROOT))}
    required.update('scripts/'+p for p in DEPENDENCIES)
    assert required <= meta['source_sha256'].keys()
    for path,digest in meta['source_sha256'].items():
        if freezing and path == str(FIXTURE.relative_to(ROOT)): continue
        assert sha(path) == digest, ('changed source',path)
    assert meta['build_command'] == 'cargo build --locked --release' and len(meta['binary_sha256']) == 64
    frozen = json.loads(FIXTURE.read_text())
    if not freezing:
        assert frozen['version'] == VERSION and frozen['transcript_sha256'] == transcript(lines), 'changed/incomplete evidence'
        assert {k:meta[k] for k in BUILD_KEYS} == frozen['build_identity'], 'changed build identity'
        assert meta['commands'][:2] == frozen['toolchain'], 'changed toolchain provenance'
        assert {k:v for k,v in meta['source_sha256'].items() if k!=str(FIXTURE.relative_to(ROOT))} == frozen['source_sha256'], 'incomplete or altered source provenance'
        for path,digest in frozen['history_sha256'].items(): assert sha(path) == digest, ('history changed',path)
    old = json.loads((ROOT/BASELINE).read_text())
    for path,digest in old['policy_sha256'].items():
        content = (ROOT/path).read_bytes()
        if path.endswith('safeguards.rs'): content = content.replace(b'pub(crate) mod sparse_signed;\n',b'').replace(b'pub(crate) mod connected_signed;\n',b'')
        assert hashlib.sha256(content).hexdigest() == digest, ('baseline policy changed',path)
    assert data['S_SESSION'].keys() == data['S_MATRIX'].keys() == data['S_END'].keys()
    assert data['C_RESULT'].keys() == data['S_REQUEST'].keys() | {(n,0) for n in data['K_CONTROL']}
    assert data['K_REPLAY'].keys() == {k for k in data['S_REQUEST'] if '/control:' not in k[0]}
    expected_historical = {k for k in old['outcomes'] if k.startswith(('challenge:','development:'))}
    observed_historical = set()
    for prefix in ('S_SESSION','S_MATRIX','S_REQUEST'):
        for key,row in data[prefix].items():
            name = row['case'].split('/',1)[1]
            if not name.startswith(('challenge:','development:')): continue
            suffix = row.get('revision',row.get('op',row.get('direction','')))
            ident = '|'.join([name,prefix,suffix])
            assert hashed(row,INPUT_KEYS[prefix]) == old['inputs'][ident], ('baseline input differs',ident)
    for key,event in data['S_EVENT'].items():
        name,op = key; session = data['S_SESSION'][name]
        normalized = name.split('/',1)[1]; historical = normalized.startswith(('challenge:','development:'))
        if historical:
            ident = normalized+'|'+str(op); observed_historical.add(ident)
            assert event['outcome'] == old['outcomes'][ident], ('baseline outcome differs',ident)
        assert int(event['raw']) <= 7 and int(event['corrections']) <= int(session['budget']) <= 3
        assert int(event['refactors']) <= 1 and event['exhaustive'] == '0'
        assert int(event['checks']) <= 132 and int(event['passes']) <= 128 and int(event['orderings']) <= 2
        for p,field,index in [('S_DETAIL','details','index'),('S_STEP','steps','step')]:
            assert sorted(k[2] for k in data[p] if k[:2]==key) == list(range(int(event[field])))
    assert observed_historical == expected_historical, 'missing baseline replay'
    signed24 = json.loads((ROOT/'docs/benchmarks/signed-accuracy-fixtures-v1.json').read_text())
    old_cases = set(); old_systems = set()
    for key,replay in data['K_REPLAY'].items():
        name,op = key; dataset = replay['dataset']
        prefix = 'development' if dataset.startswith('development') else dataset
        original = prefix+'/'+replay['source']
        if original not in signed24['cases']: continue
        c = dict(data['K_CASE'][name],case=original)
        assert content_digest(c) == signed24['cases'][original], 'changed ticket-24 matrix or scaling bits'
        request = data['S_REQUEST'][key]
        system = dict(case=original,direction=request['direction'],pattern=replay['pattern'],rhs=request['rhs'],known=request['known'])
        ident = '|'.join([original,request['direction'],replay['pattern']])
        assert content_digest(system) == signed24['systems'][ident], 'changed ticket-24 RHS bits'
        old_cases.add(original); old_systems.add(ident)
    assert old_cases == signed24['cases'].keys() and old_systems == signed24['systems'].keys(), 'incomplete ticket-24 corpus replay'
    assert data['K_CASE'].keys() == {name for name in data['S_SESSION'] if '/control:' not in name}
    for name,session in data['S_SESSION'].items():
        ops = int(data['S_END'][name]['ops'])
        assert {op for s,op in data['S_EVENT'] if s==name} == set(range(ops))
        assert session['rounded_rhs'] == session['broad'] == session['zero'] == 'true' and session['cap'] == '8'
        assert 0 <= float(session['forward_limit']) <= 1e-10 and 0 <= float(session['backward_limit']) <= 1e-12
    for key,row in data['C_RESULT'].items():
        name,op = key
        if name in data['K_CONTROL']: continue
        session = data['S_SESSION'][name]; request = data['S_REQUEST'][key]; event = data['S_EVENT'][key]
        a = sparse(data['S_MATRIX'][name]); n = len(a); nnz = sum(map(len,a))
        assert row['direction'] == request['direction']
        assert int(row['nnz']) == nnz
        assert row['baseline'] == str(event['outcome']=='Accepted').lower()
        if row['baseline']=='true': assert row['candidate'] == request['values']
        assert row['forward_limit'] == session['forward_limit'] and row['backward_limit'] == session['backward_limit']
        assert row['combined'] == ('Supported' if row['baseline']=='true' or row['signed']=='Supported' else row['signed'])
        if row['candidate'] != 'none':
            assert int(row['fill_limit']) == 8*nnz+16*n
            assert int(row['term_limit']) == 32*n*int(row['fill_limit'])+32*nnz
        else:
            assert row['fill_limit'] == row['term_limit'] == '0'
        assert 0 <= int(row['fill']) <= int(row['fill_limit'])
        assert 0 <= int(row['terms']) <= int(row['term_limit'])
        assert 0 <= int(row['heap_peak']) <= 24*int(row['fill_limit'])+96*n
        assert row['backend_fill'] == 'unavailable'
        assert (key in data['K_WORK']) == (event['outcome']=='Unavailable')
        if key in data['K_WORK']:
            w = data['K_WORK'][key]
            assert int(w['raw']) <= int(session['budget'])+2 and int(w['corrections']) <= int(session['budget'])
            assert int(w['refactors']) <= 1 and int(w['lu']) <= 1 and int(w['initial_lu']) <= 1 and w['exhaustive']=='0'
            assert int(w['mapping_checks']) <= int(w['raw'])
            assert data['S_EVENT'][name,0]['raw'] == data['S_EVENT'][name,0]['lu'] == '0'
            for p,f in [('K_STEP','steps'),('K_ATTEMPT','attempts'),('K_DETAIL','details')]:
                assert sorted(k[2] for k in data[p] if k[:2]==key) == list(range(int(w[f])))
            candidates = [r for k,r in data['K_STEP'].items() if k[:2]==key and float(r['backward']) <= 1e-12]
            if row['candidate']!='none':
                assert candidates and row['candidate'] == min(candidates,key=lambda r:float(r['residual']))['values'], 'invented diagnostic candidate'
        else:
            assert not any(k[:2]==key for p in ('K_STEP','K_ATTEMPT','K_DETAIL') for k in data[p])
        assert (row['candidate']=='none') == (row['signed']=='Unavailable')
    assert len(data['K_INVALID']) == len(data['K_CONTROL']) == 2
    assert all(r['rejected']=='true' and r['raw']=='0' for r in data['K_INVALID'].values())
    for prefix,records in data.items():
        for row in records.values():
            if prefix in {'METADATA','PROCESS_RESOURCE'}: continue
            assert all(int(v)>=0 for k,v in row.items() if k.endswith('_ns'))
    # The complete ticket-30 supplied inputs and selected-baseline results are
    # frozen independently of this study's new transcript, including extensions.
    current={}
    for line in lines:
        prefix=line.split(' ',1)[0]
        if prefix in {'S_SESSION','S_MATRIX','S_REQUEST','S_EVENT','S_END','K_CASE','K_CONTROL','K_INVALID','K_REPLAY'}:
            r=fields(line)
            key=(prefix,r['case'],r.get('op',r.get('revision','')))
            current[key]=stable(line)
    with gzip.open(ROOT/'docs/benchmarks/sparse-signed-v1-2026-11-12.txt.gz','rt') as old_capture:
        for line in old_capture:
            prefix=line.split(' ',1)[0]
            if prefix not in {'S_SESSION','S_MATRIX','S_REQUEST','S_EVENT','S_END','K_CASE','K_CONTROL','K_INVALID','K_REPLAY'}: continue
            r=fields(line); key=(prefix,r['case'],r.get('op',r.get('revision','')))
            assert current.get(key)==stable(line), ('changed retained baseline input/outcome',key)
    extension_names={f'{family}-n{n}' for n in (96,128) for family in
                     ('saddle','orthogonal','skew-path','graded-cycle','permuted-rotation')}
    extension_names.update(f'connected-n{n}-w{w}-{o}' for n in (16,31,32,33,37,64,96,128,256,512)
                           for w in ((1,) if n>128 else (1,3)) for o in ('natural','independent','graded'))
    assert {r['source'] for r in data['K_REPLAY'].values() if r['dataset']=='extension'}==extension_names
    # Diagnostic controls obey exactly the same proof limits as other requests.
    for name,r in data['K_CONTROL'].items():
        n=int(r['n']); flat=vector(r['matrix']); m=sum(v!=0 for v in flat)
        row=data['C_RESULT'][name,0]
        assert int(row['nnz'])==m
        assert int(row['fill_limit'])==8*m+16*n
        assert int(row['term_limit'])==32*n*int(row['fill_limit'])+32*m
        assert 0<=int(row['fill'])<=int(row['fill_limit'])
        assert 0<=int(row['terms'])<=int(row['term_limit'])
        assert 0<=int(row['heap_peak'])<=24*int(row['fill_limit'])+96*n
    return data


def evaluate(lines,emit=False):
    start = time.perf_counter_ns(); data = audit(lines); audit_ns = time.perf_counter_ns()-start
    counts = collections.Counter(); costs = collections.Counter(); maxima = collections.Counter()
    certificates = {}; references = {}; proofs = {}; baseline_checks = {}; matrices = {}
    for name,row in data['S_MATRIX'].items(): matrices[name] = sparse(row)
    for name,row in data['K_CONTROL'].items():
        n = int(row['n']); flat = vector(row['matrix'])
        matrices[name] = [{j:flat[i*n+j] for j in range(n) if flat[i*n+j]} for i in range(n)]
    for key,row in data['C_RESULT'].items():
        t = time.perf_counter_ns(); name,op = key; control = name in data['K_CONTROL']
        request = data['K_CONTROL'][name] if control else data['S_REQUEST'][key]
        a = directed(matrices[name],row['direction']); b = vector(request['rhs']); x = vector(row['candidate'])
        certified_point = certificate(a,b,row,certificates)
        baseline_metrics = None
        if row['baseline']=='true':
            s = data['S_SESSION'][name]; event = data['S_EVENT'][key]; matrix = data['S_MATRIX'][name]
            pk = matrix['entries'],event['order'],event['proof_rows'],event['proof_columns']
            if pk not in proofs: proofs[pk] = ProofAudit(matrix,event,s)
            ck = pk,request['direction'],request['rhs'],request['values'],request['witness'],request['bounds'],s['forward_limit'],s['backward_limit']
            if ck not in baseline_checks: baseline_checks[ck] = proofs[pk].nominal(request,event,s)
            baseline_metrics = baseline_checks[ck]
        rk = tuple(tuple(sorted(r.items())) for r in a),tuple(b)
        if rk not in references:
            try:
                if len(a)>128 and certified_point is not None:
                    singular,point=False,certified_point
                else:
                    singular,point = exact_elimination([[r.get(j,Q(0)) for j in range(len(a))] for r in a],b)
                if singular:
                    assert norm(point)>0 and residual(a,[Q(0)]*len(a),point)==0
                    kind = 'Singular'; point = None
                else:
                    assert residual(a,b,point)==0
                    kind = 'OutsideF64' if norm(point)>Q.from_float(sys.float_info.max) else 'Point'
            except ResourceLimit: kind,point = 'IndeterminateReference',None
            references[rk] = kind,point
        kind,point = references[rk]
        accuracy = 'UnavailableAnswer' if x is None else 'Indeterminate'
        supplied = None
        if x is not None:
            r = residual(a,b,x); denominator = max(sum(map(abs,r.values())) for r in a)*norm(x)+norm(b)
            backward = r/denominator if denominator else r
            if point is not None:
                supplied = norm([v-w for v,w in zip(x,point)])/max(Q(1),norm(point))
                accuracy = 'Accurate' if supplied<=Q.from_float(float(row['forward_limit'])) and backward<=Q.from_float(float(row['backward_limit'])) else 'Inaccurate'
            elif baseline_metrics is not None: accuracy = 'AccurateEnclosure'
            elif backward>Q.from_float(float(row['backward_limit'])): accuracy = 'Inaccurate'
        if row['combined']=='Supported':
            assert accuracy in ('Accurate','AccurateEnclosure'), ('inaccurate supported answer',key,accuracy)
            if supplied is not None: maxima['supported_point_error'] = max(maxima['supported_point_error'],float(supplied))
        if row['signed']=='Supported':
            assert point is not None and accuracy=='Accurate'
            assert norm([v-w for v,w in zip(x,point)]) <= Q.from_float(float(row['absolute']))
        if control:
            assert accuracy=='Inaccurate' and row['signed']!='Supported' and row['combined']!='Supported'
        phase = 'control' if control else 'warmup' if name.startswith('r0/') else 'measured'
        counts[phase,row['baseline'],row['signed'],row['combined'],accuracy,kind] += 1
        if kind=='OutsideF64':
            distance = (norm(point)-Q.from_float(sys.float_info.max))/max(Q(1),norm(point))
            counts[phase,'RepresentabilityImpossible' if distance>Q.from_float(float(row['forward_limit'])) else 'ApproximateRepresentabilityUnresolved'] += 1
        for field in ('import_ns','generation_ns','construction_ns','checking_ns','proof_ns','recorder_ns'):
            costs[phase,field] += int(row[field])
        for field in ('fill','terms','heap_peak'):
            maxima[field] = max(maxima[field],int(row[field]))
        costs['offline','reference_ns'] += time.perf_counter_ns()-t
        if emit and (name.startswith('r1/') or control):
            print('ANSWER '+json.dumps(dict(case=name,op=op,baseline=row['baseline'],signed=row['signed'],combined=row['combined'],accuracy=accuracy,reference=kind,supplied_error=None if supplied is None else str(supplied)),sort_keys=True))
    for (name,op),event in data['S_EVENT'].items():
        phase = 'warmup' if name.startswith('r0/') else 'measured'
        for f in ('total_ns','proof_ns','check_ns','scaling_ns','lu_ns','solve_ns','mapping_ns'):
            costs[phase,'baseline_'+f] += int(event[f])
        for f in ('raw','corrections','refactors','checks','passes','orderings'):
            maxima['baseline_'+f] = max(maxima['baseline_'+f],int(event[f]))
    result = dict(version=VERSION,requests=len(data['S_REQUEST']),controls=len(data['K_CONTROL']),
        counts={'|'.join(k):v for k,v in sorted(counts.items())},maxima=dict(maxima),
        costs={'|'.join(k):v for k,v in sorted(costs.items())},audit_ns=audit_ns,
        evaluator_ns=time.perf_counter_ns()-start,process=data['PROCESS_RESOURCE'][''],false_acceptances=0)
    if emit: print('VERIFIED '+json.dumps(result,sort_keys=True))
    return result


def freeze(lines):
    data = audit(lines,freezing=True)
    meta = data['METADATA']['']
    history = [BASELINE,'docs/benchmarks/planning-gate-v1-2026-11-12/manifest.json',
        'docs/benchmarks/signed-accuracy-fixtures-v1.json','docs/bounded-signed-accuracy.md','docs/sparse-signed-accuracy.md','docs/signed-planning-gate.md','docs/benchmarks/sparse-signed-fixtures-v1.json','docs/benchmarks/sparse-signed-v1-2026-11-12.txt.gz',
        'docs/benchmarks/signed-accuracy-v1-2026-11-11.txt.gz']
    history += [str(p.relative_to(ROOT)) for p in (ROOT/'docs/benchmarks/planning-gate-v1-2026-11-12').glob('raw.*')]
    fixture = dict(version=VERSION,transcript_sha256=transcript(lines),history_sha256={p:sha(p) for p in sorted(history)},
                   build_identity={k:meta[k] for k in BUILD_KEYS},toolchain=meta['commands'][:2],
                   source_sha256={k:v for k,v in meta['source_sha256'].items() if k!=str(FIXTURE.relative_to(ROOT))},
                   baseline_policy_identity='combined-comparison-rounded-v1',signed_identity='connected-interval-lu-v1',prior_signed_identity='signed-schulz-v1',prior_sparse_identity='sparse-block32-neumann-v1')
    FIXTURE.write_text(json.dumps(fixture,sort_keys=True,indent=2)+'\n')


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    with (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1],'rt') as source: lines = list(source)
    if '--freeze' in sys.argv[2:]: freeze(lines)
    else: evaluate(lines,emit=True)
