#!/usr/bin/env python3
"""Streaming independent audit of planning-readiness-v1; no operational oracle."""
import collections
import gzip
import hashlib
import io
import json
import lzma
import pathlib
import re
import statistics
import sys
import time
from fractions import Fraction as Q
from evaluate_basis_reliability import vector
from evaluate_sparse_safeguards import fields
from evaluate_revised_lifecycle import (audit as lifecycle_audit, evaluate as lifecycle_evaluate,
    cases as lifecycle_cases, hashed, entry_dict, DIRECTIONS)

ROOT=pathlib.Path(__file__).resolve().parents[1]
VERSION='planning-readiness-v1'
FIXTURE='docs/benchmarks/planning-readiness-fixtures-v1.json'
MODES=[('Full',1),('Eta1',1),('Eta4',4),('Eta8',8),('Eta16',16)]
PHASES=['wall_ns','total_ns','proof_ns','check_ns','lu_ns','solve_ns','eta_ns','scaling_ns',
        'recovery_ns','mapping_ns','factor_wall_ns','raw_wall_ns','import_ns','refinement_ns','unscaling_ns']
VOLATILE=set(PHASES+['input_ns'])


class Joined(io.RawIOBase):
    def __init__(self,paths):self.paths=iter(paths);self.current=None
    def readable(self):return True
    def readinto(self,buffer):
        while True:
            if self.current is None:
                try:self.current=next(self.paths).open('rb')
                except StopIteration:return 0
            n=self.current.readinto(buffer)
            if n:return n
            self.current.close();self.current=None
    def close(self):
        if self.current:self.current.close()
        super().close()


class Capture:
    """Re-iterable raw/gzip/chunked text; never materializes the multi-GB capture."""
    def __init__(self,path):self.path=pathlib.Path(path)
    def __iter__(self):
        manifest=None
        if self.path.is_dir():
            manifest=json.loads((self.path/'manifest.json').read_text());paths=[]
            for row in manifest['chunks']:
                path=self.path/row['name'];assert path.name==row['name']
                assert path.stat().st_size==row['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],'changed/truncated compressed evidence'
                paths.append(path)
            assert manifest['compression'] in ['ordered chunks of one gzip stream','ordered chunks of one xz stream']
            compressed=io.BufferedReader(Joined(paths))
            decoded=lzma.LZMAFile(compressed) if manifest['compression'].endswith('xz stream') else gzip.GzipFile(fileobj=compressed)
            source=io.TextIOWrapper(decoded,encoding='utf-8')
        else:source=gzip.open(self.path,'rt') if self.path.suffix=='.gz' else self.path.open()
        digest=hashlib.sha256();size=0
        with source:
            for line in source:
                if manifest:
                    encoded=line.encode();digest.update(encoded);size+=len(encoded)
                yield line
        if manifest:
            assert size==manifest['decoded_bytes'] and digest.hexdigest()==manifest['decoded_sha256'],'incomplete decoded evidence'


def trial_schedule():
    return [dict(id=str(r*5+o),round=str(r),order=str(o),phase='warmup' if r<2 else 'measured',
                 repeat=str(r if r<2 else r-2),mode=MODES[(r+o)%5][0],cap=str(MODES[(r+o)%5][1]),reverse=str(r%2==1).lower())
            for r in range(5) for o in range(5)]


def cases():
    result=lifecycle_cases()
    result['base-permuted-3']=(4,0)
    for n,w,k,p in [(16,3,8,0),(64,3,32,0),(128,3,64,0),(64,9,32,0),(64,3,32,1),(64,3,32,2)]:
        result[f'base-cyclic-{n}-width{w}-steps{k}-scale-power{p}']=(k,0)
    for n in [256,1024,2048]:result[f'larger-n{n}']=(12,0)
    return result


def source_cases(dataset):
    path='acceptance-challenge-fixtures-v1.json' if dataset=='challenge' else 'fresh-acceptance-fixtures-v1.json'
    return json.loads((ROOT/'docs/benchmarks'/path).read_text())['cases']


def schedule():
    sessions={};pairs={}
    for trial in trial_schedule():
        for base,(updates,specials) in cases().items():
            name=f'r{trial["id"]}/m{trial["mode"]}:{base}/Revised/chain';ops=[('factor',None,None)]
            def requests(model):ops.extend(('solve',d,model) for d in DIRECTIONS)
            requests('Unknown')
            for step in range(1,updates+1):
                ops.append(('replace',None,None))
                if not base.startswith('eta-overflow'):requests('Unknown')
                if step in [1,4,8,updates]:
                    first=len(ops);requests('Fixed');child=f'{name}/fresh-{step}'
                    sessions[child]=[('factor',None,None)]+[('solve',d,'Fixed') for d in DIRECTIONS]
                    pairs[name,first]=(child,1);pairs[name,first+1]=(child,2)
                    requests('SmallBox');requests('Invalid')
            for _ in range(specials):
                for d in DIRECTIONS:ops.append(('solve',d,'Unknown'));requests('Fixed')
            for model in ['Fixed','SmallBox','LargeBox','Invalid','Unknown']:requests(model)
            sessions[name]=ops
    for round_ in range(5):
        for dataset in ['challenge','development']:
            patterns=4 if dataset=='challenge' else 2
            for base in source_cases(dataset):
                for budget in [0,3]:
                    encoded_name=base.replace('/', '~')
                    name=f'r{25+round_}/{dataset}:{encoded_name}:b{budget}/Revised/chain'
                    sessions[name]=[('factor',None,None)]+[('solve',d,'Unknown') for d in DIRECTIONS for _ in range(patterns)]
    return sessions,pairs


def normalized(name):return re.sub(r'^r\d+/','r/',name)


def stable_record(line):
    """Only named timing fields vary; preserve quoted errors byte-for-byte."""
    header,sep,error=line.rstrip('\r\n').partition(' error=')
    words=[]
    for word in header.split():
        key,_,value=word.partition('=')
        if key in VOLATILE:continue
        if key in ['case','fresh']:word=key+'='+normalized(value)
        words.append(word)
    return ' '.join(words)+sep+error+'\n'


def session_check(session,name):
    base=name.split('/')[1]
    if base.startswith('m'):
        mode,base=base[1:].split(':',1);cap=dict(MODES)[mode]
        budget=0 if base.endswith('-b0') or base=='tight' else 3
    else:cap=8;budget=int(base.rsplit(':b',1)[1])
    assert session['cap']==str(cap) and session['budget']==str(budget)
    assert session['forward_limit']==('1e-30' if base=='stagnation' else '1e-10')
    assert session['backward_limit']==('0e0' if base=='tight' else '1e-12')


def contract():
    return dict(study=dict(version=VERSION,rounds='5',warmups='2',threads='1',precision='f64',
                          modes='Full,Eta1,Eta4,Eta8,Eta16',corrections='3',raw_bound='7',refactors='1',proof_checks='132',proof_passes='128',proof_orderings='2'),
                summary=dict(version=VERSION,lifecycle_cases='37',trials='25',replay_rounds='5'),schedule=schedule(),fixture=FIXTURE,
                sources=['scripts/evaluate_planning_readiness.py','scripts/test_planning_readiness.py',FIXTURE],session_check=session_check)


def scan(lines,fixtures=None):
    transcripts={};counts=collections.Counter();ended=set();headers=[];ends={};specs={};storage={};replays={};invalid=[];replay_begin=[];replay_end=[];session_order=hashlib.sha256()
    for line in lines:
        prefix=line.split(' ',1)[0]
        if prefix.startswith('S_') and prefix not in ['S_STUDY','S_SUMMARY'] or prefix in ['P_STORAGE','P_REPLAY']:
            row=fields(line);name=row['case'];key=normalized(name)
            if prefix=='S_SESSION':session_order.update((name+'\n').encode())
            if prefix in ['S_DIAG_CASE','S_DIAGNOSTIC']:name=key='diagnostic:'+name
            transcripts.setdefault(name,hashlib.sha256()).update(stable_record(line).encode());counts[name]+=1
            if prefix=='S_END':
                ended.add(name)
                if fixtures:assert [counts[name],transcripts[name].hexdigest()]==fixtures['transcripts'][key],('altered transcript',name)
            if prefix=='P_STORAGE':
                k=row['case'],int(row['op']);assert k not in storage;storage[k]=row
            if prefix=='P_REPLAY':
                k=row['case'],int(row['op']);assert k not in replays;replays[k]=row
        elif prefix=='P_BEGIN':headers.append(fields(line))
        elif prefix=='P_END':
            row=fields(line);assert row['id'] not in ends;ends[row['id']]=row
        elif prefix=='P_CASE':
            row=fields(line);assert row['case'] not in specs;specs[row['case']]=row
        elif prefix=='P_INVALID':invalid.append(fields(line))
        elif prefix=='P_REPLAY_BEGIN':replay_begin.append(fields(line))
        elif prefix=='P_REPLAY_END':replay_end.append(fields(line))
        elif prefix.startswith('P_'):raise AssertionError(('unknown study evidence',prefix))
    assert headers==trial_schedule(),'missing/changed trial, cap, mode or order'
    assert ends.keys()=={str(i) for i in range(25)} and all(int(r['wall_ns'])>=0 for r in ends.values())
    assert {k:(int(r['updates']),int(r['specials'])) for k,r in specs.items()}==cases(),'missing lifecycle family'
    assert replay_begin==[dict(round=str(r),phase='warmup' if r<2 else 'measured') for r in range(5)]
    assert [r['round'] for r in replay_end]==list(map(str,range(5))) and all(int(r['wall_ns'])>=0 for r in replay_end)
    expected,_=schedule();assert ended==expected.keys(),'missing/truncated session'
    assert transcripts.keys()==expected.keys()|{'diagnostic:'+n for n in ['vandermonde-n6-p4-s0','vandermonde-n8-p4-s0','vandermonde-n8-p8-s0']}
    gold={}
    for name,digest in transcripts.items():
        key=normalized(name);value=[counts[name],digest.hexdigest()]
        assert gold.setdefault(key,value)==value,('non-deterministic transcript',name)
    if fixtures:
        assert gold==fixtures['transcripts'],'changed actual evidence'
        assert list(specs)==fixtures['case_order'] and session_order.hexdigest()==fixtures['session_order_sha256'],'changed actual case/mode execution order'
        assert invalid==fixtures['invalid'],'missing/nonfinite control changed'
        assert {k:hashed(r,list(r)) for k,r in specs.items()}==fixtures['case_specs']
    assert len(invalid)==2 and all(r['rejected']=='true' and r['raw']==r['exhaustive']=='0' for r in invalid)
    return gold,storage,replays,headers,ends


def audit(lines):
    assert lines,'missing integrated evidence'
    fixture=json.loads((ROOT/FIXTURE).read_text())
    assert fixture['version']==VERSION
    for path,digest in fixture['policy_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,('selected policy changed',path)
    _,storage,replays,headers,ends=scan(lines,fixture)
    records=lifecycle_audit(lines,contract=contract())
    singles,sessions,matrices,events,requests,pairs,diag_cases,diagnostics=records
    assert storage.keys()==events.keys(),'missing owned sparse/eta storage'
    for key,row in storage.items():
        event=events[key];n=int(sessions[key[0]]['n'])
        assert row['updates']==event['after'] and int(row['eta_payload_bytes'])==8*int(row['eta_entries'])
        assert all(int(row[k])>=0 for k in ['original_bytes','scaled_bytes','nnz','eta_entries','eta_payload_bytes','updates'])
        if row['stored']=='true':
            assert int(row['nnz'])==len(entry_dict(matrices[key[0],int(event['revision'])]))
            assert int(row['eta_entries'])==n*int(row['updates'])
        else:assert row['stored']=='false' and all(row[k]=='0' for k in ['original_bytes','scaled_bytes','nnz','eta_entries','eta_payload_bytes','updates'])
    assert replays.keys()=={k for k in requests if k[0].split('/')[1].startswith(('challenge:','development:'))}
    return records,storage,replays,headers,ends


def session_metadata(name):
    index=int(name.split('/')[0][1:]);round_=index//5 if index<25 else index-25
    phase='warmup' if round_<2 else 'measured'
    mode=name.split('/')[1].split(':',1)[0][1:] if index<25 else 'Replay'
    return round_,phase,mode


def classify(name):
    _,phase,mode=session_metadata(name)
    return phase,mode


def old_capture(dataset):
    filename='acceptance-challenge-v1-2026-11-10.txt.gz' if dataset=='challenge' else 'fresh-acceptance-v1-2026-11-09.txt.gz'
    cases_={};systems={};results={}
    for line in Capture(ROOT/'docs/benchmarks'/filename):
        prefix=line.split(' ',1)[0]
        if prefix not in ['F_CASE','F_SYSTEM','F_RESULT']:continue
        row=fields(line)
        if prefix=='F_CASE':cases_[row['case']]=row
        elif prefix=='F_SYSTEM':systems[row['case'],row['direction'],row['pattern']]=row
        elif row['round']=='0':results[row['case'],row['direction'],row['pattern'],int(row['budget'])]=row
    assert cases_.keys()==source_cases(dataset).keys()
    return cases_,systems,results


def compare_replays(records,replays,emit):
    singles,sessions,matrices,events,requests,*_=records
    old={d:old_capture(d) for d in ['challenge','development']};counts=collections.Counter();seen=set()
    for key,row in replays.items():
        dataset=row['dataset'];source=row['source'];direction=row['direction'];pattern=row['pattern'];budget=int(row['budget'])
        cases_,systems,results=old[dataset];case=cases_[source];system=systems[source,direction,pattern];prior=results[source,direction,pattern,budget]
        request=requests[key];session=sessions[key[0]];event=events[key];matrix=matrices[key[0],int(event['revision'])]
        n=int(case['n']);flat=vector(case['matrix']);actual=entry_dict(matrix)
        assert all(actual.get((i,j),Q(0))==flat[i*n+j] for i in range(n) for j in range(n)),('changed challenge equations',key)
        assert all(request[f]==system[f] for f in ['rhs','known']) and request['direction']==direction
        assert session['rows']==case['rows'] and session['columns']==case['columns'] and session['budget']==str(budget),'changed replay scaling/budget'
        new=event['outcome']=='Accepted';before=prior['outcome']=='Supported'
        category='BothSupport' if new and before else 'NewSupport' if new else 'LostSupport' if before else 'NeitherSupports'
        phase,_=classify(key[0]);counts[phase,dataset,prior['outcome'],event['outcome'],category]+=1
        seen.add((dataset,source,direction,pattern,budget))
        if emit and key[0].startswith('r27/'):
            print('REPLAY '+json.dumps(dict(case=source,dataset=dataset,direction=direction,pattern=pattern,budget=budget,
                  frozen_outcome=prior['outcome'],selected_outcome=event['outcome'],comparison=category),sort_keys=True))
    expected={(d,name,direction,pattern,budget) for d,(cs,ss,rs) in old.items() for name,direction,pattern,budget in rs}
    assert seen==expected,'missing affected frozen challenge'
    return {'|'.join(k):v for k,v in sorted(counts.items())}


def sequence_samples(records,storage, *, case_inventory=None):
    singles,sessions,matrices,events,requests,*_=records
    grouped=collections.defaultdict(list)
    for key,event in events.items():
        if key[0].split('/')[1].startswith('m') and key[0].endswith('/chain'):grouped[key[0]].append((key,event))
    cohorts=collections.defaultdict(list);samples=[]
    for name,group in sorted(grouped.items()):
        group.sort(key=lambda pair:pair[0][1]);round_,phase,mode=session_metadata(name)
        base=name.split('/')[1].split(':',1)[1]
        signature=[]
        for key,event in group:
            request=requests.get(key)
            signature.append((event['kind'],matrices[name,int(event['previous'])]['entries'],matrices[name,int(event['revision'])]['entries'],
                              tuple(request[f] for f in ['rhs','direction','model','radii','delta']) if request else None))
        sample=dict(case=base,round=round_,phase=phase,mode=mode,complete=all(e['outcome']=='Accepted' for k,e in group),
                    events=len(group),accepted=sum(e['outcome']=='Accepted' for k,e in group),failed=sum(e['outcome']=='NumericalFailure' for k,e in group),unavailable=sum(e['outcome']=='Unavailable' for k,e in group))
        sample.update({field:sum(int(e[field]) for k,e in group) for field in PHASES})
        sample['input_ns']=sum(int(requests[k]['input_ns']) for k,e in group if k in requests)
        for field in ['original_bytes','scaled_bytes','eta_payload_bytes']:
            sample[field]=max(int(storage[k][field]) for k,e in group)
        cohorts[base,round_].append((sample,signature));samples.append(sample)
    for key,group in cohorts.items():
        assert {s['mode'] for s,_ in group}==dict(MODES).keys()
        equivalent=all(signature==group[0][1] for s,signature in group)
        category='CompleteEquivalent' if equivalent and all(s['complete'] for s,_ in group) else 'EquivalentPartial' if equivalent else 'DivergedActualInputs'
        for s,_ in group:s['cohort']=category
        full=next((s,signature) for s,signature in group if s['mode']=='Full')
        eta1=next((s,signature) for s,signature in group if s['mode']=='Eta1')
        assert full[1]==eta1[1] and all(full[0][k]==eta1[0][k] for k in ['complete','accepted','failed','unavailable']),'Full and cap-1 scheduling differ'
    eligible={base for base in (cases() if case_inventory is None else case_inventory) if all(s['cohort']=='CompleteEquivalent' for s in samples if s['case']==base and s['phase']=='measured')}
    totals={}
    for mode,_ in MODES:
        rounds=[]
        for round_ in [2,3,4]:
            selected=[s for s in samples if s['case'] in eligible and s['round']==round_ and s['mode']==mode]
            rounds.append({field:sum(s[field] for s in selected) for field in PHASES+['input_ns']})
        totals[mode]={field:dict(min=min(r[field] for r in rounds),median=statistics.median(r[field] for r in rounds),max=max(r[field] for r in rounds)) for field in PHASES+['input_ns']}
    return samples,sorted(eligible),totals


def evaluate(lines,emit=False):
    start=time.perf_counter_ns();records,storage,replays,headers,ends=audit(lines)
    def observe(key,metrics):
        round_,_,_=session_metadata(key[0])
        if emit and round_==2:print('ANSWER_REFERENCE '+json.dumps(dict(case=key[0],op=key[1],**metrics),sort_keys=True))
    result=lifecycle_evaluate(lines,emit=False,auditor=lambda _:records,classify=classify,observe=observe)
    result['replay_comparisons']=compare_replays(records,replays,emit)
    samples,eligible,totals=sequence_samples(records,storage)
    result['complete_equivalent_cases']=eligible;result['complete_equivalent_costs_ns']=totals
    result['sequence_cohorts']=dict(collections.Counter(s['phase']+'|'+s['cohort'] for s in samples))
    result['owned_storage_max_bytes']={field:max(int(r[field]) for r in storage.values()) for field in ['original_bytes','scaled_bytes','eta_payload_bytes']}
    result['trial_wall_ns']={mode:dict(min=min(int(ends[h['id']]['wall_ns']) for h in headers if h['mode']==mode and h['phase']=='measured'),
                                 median=statistics.median(int(ends[h['id']]['wall_ns']) for h in headers if h['mode']==mode and h['phase']=='measured'),
                                 max=max(int(ends[h['id']]['wall_ns']) for h in headers if h['mode']==mode and h['phase']=='measured')) for mode,_ in MODES}
    result['total_evaluator_ns']=time.perf_counter_ns()-start
    result['verdict']='RetainFaerProvisionallyBlockLpPlanning'
    result['blockers']=['Restricted sufficient readiness excludes accurate benign requests',
                        'No justified general acceptance contract for signed cancellation and greedy-ordering misses',
                        'Large declined references and strict-transform availability remain incomplete']
    if emit:
        for sample in samples:print('SEQUENCE '+json.dumps(sample,sort_keys=True))
        print('INTEGRATED_AUDIT '+json.dumps(result,sort_keys=True))
    return result


if __name__=='__main__':
    assert __debug__,'run without -O; evidence checks require assertions'
    evaluate(Capture(sys.argv[1]),emit=True)
