#!/usr/bin/env python3
"""Original-bit independent assessment of planning-gate-v1. Offline only."""
import collections
import gzip
import hashlib
import json
import sys
import time
if not __debug__:
    raise RuntimeError('run without -O; independent evidence checks require assertions')
from fractions import Fraction as Q
from evaluate_sparse_safeguards import fields
from evaluate_basis_reliability import vector
from evaluate_revised_lifecycle import (
    ROOT, DIRECTIONS, entry_dict, encoded, audit as lifecycle_audit,
    evaluate as lifecycle_evaluate)
from evaluate_adopted_lifecycle import (
    TINY, INPUT_KEYS, cases as adopted_cases, scan as adopted_scan, audit_work,
    checking_bounds)
from evaluate_planning_readiness import (
    Capture, MODES, PHASES, trial_schedule, cases as prior_cases,
    session_metadata, classify, sequence_samples)

VERSION = 'planning-gate-v1'
FIXTURE = 'docs/benchmarks/planning-gate-fixtures-v1.json'
STUDY = dict(version=VERSION, policy='combined-comparison-rounded-v1', signed='not-adopted',
    rounds='5', warmups='2', threads='1', precision='f64', modes='Full,Eta1,Eta4,Eta8,Eta16',
    corrections='3', raw_bound='7', refactors='1', proof_checks='132', proof_passes='128', proof_orderings='2')
HISTORY = ['docs/adopted-basis-lifecycle.md', 'docs/independent-wider-acceptance-challenge.md',
    'docs/declined-sparse-references.md', 'docs/lp-planning-readiness.md',
    'docs/benchmarks/adopted-lifecycle-fixtures-v1.json',
    'docs/benchmarks/wider-acceptance-fixtures-v1.json',
    'docs/benchmarks/wider-acceptance-v1-2026-11-12.txt.gz',
    'docs/benchmarks/declined-references-v1.json.gz']
SOURCES = ['scripts/evaluate_planning_gate.py', 'scripts/test_planning_gate.py',
    'scripts/evaluate_adopted_lifecycle.py', 'scripts/evaluate_tiny_rhs.py',
    'scripts/evaluate_planning_readiness.py', 'scripts/evaluate_declined_references.py',
    'scripts/collect_declined_requests.py', 'scripts/evaluate_conditioning.py',
    'scripts/evaluate_subnormal.py', 'scripts/evaluate_strong_recovery.py',
    'scripts/evaluate_online_accuracy.py', 'scripts/evaluate_conditioning_challenge.py',
    'scripts/evaluate_lifecycle.py', 'scripts/evaluate_foundation_benchmark.py', FIXTURE]
BUILD_KEYS = ['binary_sha256','build_command','release_profile','environment',
              'dependency_packages','numerical_threads','parallelism']


def sha(path): return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def cases():
    return dict(prior_cases(), **adopted_cases())


def source_cases(dataset):
    name = 'wider-acceptance-fixtures-v1.json' if dataset == 'challenge' else 'fresh-acceptance-fixtures-v1.json'
    return json.loads((ROOT/'docs/benchmarks'/name).read_text())['cases']


def schedule():
    sessions = {}; pairs = {}
    for trial in trial_schedule():
        for base,(updates,specials) in cases().items():
            name = f'r{trial["id"]}/m{trial["mode"]}:{base}/Revised/chain'
            ops = [('factor',None,None)]
            def known(model): ops.extend(('solve',d,model) for d in DIRECTIONS)
            def requests():
                for _ in range(specials):
                    ops.extend(('solve',d,m) for d in DIRECTIONS for m in ['Unknown','Fixed','SmallBox'])
            def checkpoint(step,suffix):
                first = len(ops); known('Fixed'); child = f'{name}/{suffix}-{step}'
                sessions[child] = [('factor',None,None)]+[('solve',d,'Fixed') for d in DIRECTIONS]
                pairs[name,first] = child,1; pairs[name,first+1] = child,2
            known('Unknown')
            if base in TINY: requests()
            for step in range(1,updates+1):
                ops.append(('replace',None,None))
                if not base.startswith('eta-overflow'): known('Unknown')
                if base in TINY: requests()
                if step in [1,4,8,updates]:
                    checkpoint(step,'fresh')
                    if base in TINY: checkpoint(step,'rhs')
                    known('SmallBox'); known('Invalid')
            if base not in TINY:
                for _ in range(specials):
                    for d in DIRECTIONS: ops.append(('solve',d,'Unknown')); known('Fixed')
            for model in ['Fixed','SmallBox','LargeBox','Invalid','Unknown']: known(model)
            sessions[name] = ops
    for round_ in range(5):
        for dataset in ['challenge','development']:
            patterns = 4 if dataset == 'challenge' else 2
            for base in source_cases(dataset):
                for budget in [0,3]:
                    name = f'r{25+round_}/{dataset}:{base.replace("/","~")}:b{budget}/Revised/chain'
                    sessions[name] = [('factor',None,None)]+[('solve',d,'Unknown') for d in DIRECTIONS for _ in range(patterns)]
    return sessions,pairs


def session_check(s,name):
    base = name.split('/')[1]
    if base.startswith('m'):
        mode,base = base[1:].split(':',1); cap = dict(MODES)[mode]
        budget = 0 if base.endswith('-b0') or base in ['tight','tiny-tight','tiny-forward'] else 3
    else: cap = 8; budget = int(base.rsplit(':b',1)[1])
    assert s['rounded_rhs'] == 'true' and s['cap'] == str(cap) and s['budget'] == str(budget)
    assert s['forward_limit'] == ('1e-30' if base == 'stagnation' else '1e-320' if base == 'tiny-forward' else '1e-10')
    assert s['backward_limit'] == ('0e0' if base in ['tight','tiny-tight'] else '1e-12')


class NumericalRecords:
    def __init__(self,lines,frozen=None): self.lines = lines; self.frozen=frozen
    def __iter__(self):
        digests={}; counts=collections.Counter(); trial=0; active=None
        replay_requests=collections.defaultdict(set); replay_records=collections.defaultdict(set)
        for line in self.lines:
            prefix=line.split(' ',1)[0]
            if prefix == 'METADATA' and self.frozen:
                metadata=json.loads(line.split(' ',1)[1])
                assert {k:metadata[k] for k in BUILD_KEYS} == self.frozen['build_identity'], 'changed executable/build provenance'
            if prefix.startswith(('S_','P_')):
                header,sep,error=line.rstrip('\r\n').partition(' error=')
                row=fields(header)
                allowed_time = set(PHASES) if prefix == 'S_EVENT' else {'input_ns'} if prefix == 'S_REQUEST' else {'wall_ns'} if prefix in ['P_END','P_REPLAY_END'] else {'wall_ns'} if prefix == 'S_DIAGNOSTIC' else set()
                assert {k for k in row if k.endswith('_ns')} <= allowed_time, ('unknown timing field',prefix,row.keys())
                assert all(int(row[k]) >= 0 for k in allowed_time if k in row), 'negative phase cost'
                if prefix == 'P_BEGIN':
                    assert active is None and row == trial_schedule()[trial]; active=row['id']; trial+=1
                elif prefix == 'P_END':
                    assert row['id'] == active; active=None
                elif prefix == 'P_REPLAY':
                    name=row['case']; op=int(row['op']); assert op not in replay_records[name]
                    assert row['budget'] == name.split('/')[1].rsplit(':b',1)[1]
                    replay_records[name].add(op)
                elif prefix == 'P_INVALID' and self.frozen:
                    assert row in self.frozen['invalid']
                if prefix == 'S_REQUEST' and row['case'].split('/')[1].startswith(('challenge:','development:')):
                    replay_requests[row['case']].add(int(row['op']))
                if prefix.startswith('S_') and prefix not in ['S_STUDY','S_SUMMARY'] or prefix == 'P_STORAGE':
                    name=row['case']; normalized=name.split('/',1)[1] if name.startswith('r') else name
                    stable=[]
                    for word in header.split():
                        field,_,value=word.partition('=')
                        if field.endswith('_ns'): continue
                        if field in ['case','fresh'] and value.startswith('r'): word=field+'='+value.split('/',1)[1]
                        stable.append(word)
                    digests.setdefault(name,hashlib.sha256()).update((' '.join(stable)+sep+error+'\n').encode()); counts[name]+=1
                    if prefix == 'S_END':
                        assert replay_requests[name] == replay_records[name], 'missing replay identity'
                        if self.frozen:
                            assert [counts[name],digests[name].hexdigest()] == self.frozen['transcripts'][normalized], ('altered transcript',name)
                        del digests[name]
            if not line.startswith('P_') or line.startswith('P_STORAGE '): yield line
        assert trial == 25 and active is None and not any(not n.startswith('vandermonde-') for n in digests), 'truncated study'


def scan(lines,frozen=None):
    fixture,storage,details = adopted_scan(NumericalRecords(lines,frozen))
    fixture['version'] = VERSION
    fixture['historical_sha256'].update({p:sha(p) for p in HISTORY})
    fixture['policy_sha256'] = {str(p.relative_to(ROOT)):sha(str(p.relative_to(ROOT)))
        for p in (ROOT/'src/simplex').rglob('*.rs')}
    trials=[]; ends={}; specs={}; replays={}; invalid=[]; begins=[]; replay_ends=[]
    metadata=None
    for line in lines:
        prefix = line.split(' ',1)[0]
        if prefix == 'METADATA':
            assert metadata is None; metadata=json.loads(line.split(' ',1)[1])
        if not prefix.startswith('P_') or prefix == 'P_STORAGE': continue
        row = fields(line)
        if prefix == 'P_BEGIN': trials.append(row)
        elif prefix == 'P_END':
            assert row['id'] not in ends; ends[row['id']] = row
        elif prefix == 'P_CASE':
            assert row['case'] not in specs; specs[row['case']] = row
        elif prefix == 'P_REPLAY':
            key = row['case'],int(row['op']); assert key not in replays; replays[key] = row
        elif prefix == 'P_INVALID': invalid.append(row)
        elif prefix == 'P_REPLAY_BEGIN': begins.append(row)
        elif prefix == 'P_REPLAY_END': replay_ends.append(row)
        else: raise AssertionError(('unknown study record',prefix))
    assert trials == trial_schedule(), 'missing/changed trial or cap order'
    assert ends.keys() == {str(i) for i in range(25)} and all(int(r['wall_ns']) >= 0 for r in ends.values())
    assert {k:(int(r['updates']),int(r['specials'])) for k,r in specs.items()} == cases()
    assert begins == [dict(round=str(r),phase='warmup' if r < 2 else 'measured') for r in range(5)]
    assert [r['round'] for r in replay_ends] == list(map(str,range(5))) and all(int(r['wall_ns']) >= 0 for r in replay_ends)
    assert len(invalid) == 2 and [r['case'] for r in invalid] == ['infinity','nan']
    assert all(r['rejected'] == 'true' and r['raw'] == r['exhaustive'] == '0' for r in invalid)
    fixture.update(case_order=list(specs),case_specs=specs,invalid=invalid,
        build_identity={k:metadata[k] for k in BUILD_KEYS},
        replays_sha256=hashlib.sha256(json.dumps(list(replays.values()),sort_keys=True).encode()).hexdigest())
    return fixture,storage,details,replays,trials,ends


def audit(lines):
    assert lines, 'missing integrated evidence'
    frozen = json.loads((ROOT/FIXTURE).read_text())
    fixture,storage,details,replays,trials,ends = scan(lines,frozen)
    assert fixture == frozen, 'changed, missing or nondeterministic evidence'
    contract = dict(study=STUDY,summary=dict(version=VERSION,lifecycle_cases=str(len(cases())),trials='25',replay_rounds='5'),
        fixture=FIXTURE,schedule=schedule(),session_check=session_check,sources=SOURCES)
    data = lifecycle_audit(lines,contract=contract)
    audit_work(data,storage,details)
    requests = data[4]
    assert replays.keys() == {k for k in requests if k[0].split('/')[1].startswith(('challenge:','development:'))}
    meta = data[0]['METADATA']
    assert meta['machine'] and meta['platform'] and meta['commands'] and meta['environment']
    assert meta['numerical_threads'] == 1 and meta['parallelism'] == 'faer::Par::Seq; faer rayon feature disabled'
    assert any(p['name'] == 'faer' and p['version'] == '0.24.4' for p in meta['dependency_packages'])
    assert data[0]['PROCESS_RESOURCE']['process_wall_ns'] > 0
    return data,storage,details,replays,trials,ends


def frozen_capture(dataset):
    path = 'wider-acceptance-v1-2026-11-12.txt.gz' if dataset == 'challenge' else 'fresh-acceptance-v1-2026-11-09.txt.gz'
    cases_={}; systems={}; results={}
    for line in Capture(ROOT/'docs/benchmarks'/path):
        prefix = line.split(' ',1)[0]
        if prefix not in ['F_CASE','F_SYSTEM','F_RESULT']: continue
        row = fields(line)
        if prefix == 'F_CASE': cases_[row['case']] = row
        elif prefix == 'F_SYSTEM': systems[row['case'],row['direction'],row['pattern']] = row
        elif row['round'] == '0': results[row['case'],row['direction'],row['pattern'],int(row['budget'])] = row
    assert cases_.keys() == source_cases(dataset).keys()
    return cases_,systems,results


def compare_replays(data,replays,emit):
    _,sessions,matrices,events,requests,*_ = data
    old = {d:frozen_capture(d) for d in ['challenge','development']}
    counts = collections.Counter(); seen=set()
    for key,row in replays.items():
        dataset,source,direction,pattern = [row[k] for k in ['dataset','source','direction','pattern']]
        budget = int(row['budget']); cs,ss,rs = old[dataset]
        c = cs[source]; s = ss[source,direction,pattern]; prior = rs[source,direction,pattern,budget]
        event = events[key]; request = requests[key]; session = sessions[key[0]]
        actual = entry_dict(matrices[key[0],int(event['revision'])]); n = int(c['n']); flat = vector(c['matrix'])
        assert all(actual.get((i,j),Q(0)) == flat[i*n+j] for i in range(n) for j in range(n))
        assert all(request[f] == s[f] for f in ['rhs','known']) and request['direction'] == direction
        assert all(session[f] == c[f] for f in ['rows','columns']) and session['budget'] == str(budget)
        new = event['outcome'] == 'Accepted'; before = prior['outcome'] == 'Supported'
        category = 'BothSupport' if new and before else 'NewSupport' if new else 'LostSupport' if before else 'NeitherSupports'
        phase,_ = classify(key[0]); counts[phase,dataset,prior['outcome'],event['outcome'],category] += 1
        seen.add((dataset,source,direction,pattern,budget))
        if emit and key[0].startswith('r27/'):
            print('REPLAY '+json.dumps(dict(source=source,dataset=dataset,direction=direction,pattern=pattern,budget=budget,
                frozen_outcome=prior['outcome'],selected_outcome=event['outcome'],comparison=category),sort_keys=True))
    assert seen == {(d,*key) for d,(_,_,rs) in old.items() for key in rs}
    return {'|'.join(k):v for k,v in sorted(counts.items())}


def compare_baseline(fixture):
    """Compare identical historical operations through pinned actual-input hashes."""
    old=json.loads((ROOT/'docs/benchmarks/planning-readiness-fixtures-v1.json').read_text())
    counts=collections.Counter()
    for key,before in old['outcomes'].items():
        assert key in fixture['outcomes'], ('lost historical operation',key)
        name,op=key.rsplit('|',1)
        for prefix,index in [('S_SESSION',''),('S_REQUEST',op),('S_COLUMN',op)]:
            input_key='|'.join([name,prefix,index])
            if input_key in old['inputs']:
                assert old['inputs'][input_key] == fixture['inputs'][input_key], ('baseline input changed',input_key)
        after=fixture['outcomes'][key]
        assert before != 'Accepted' or after == 'Accepted', ('lost baseline support',key)
        counts[before,after]+=1
    # Matrix revisions and all retained declarations are pinned independently.
    for key,value in old['inputs'].items():
        assert fixture['inputs'].get(key) == value, ('historical actual equations changed',key)
    return {'|'.join(k):v for k,v in sorted(counts.items())}


def reference_assessment(data,emit):
    """Verify ticket-26 artifacts and compute fresh, context-keyed gap references.

    The historical reference corpus is never an operational support inventory.
    New reference identities include all current supplied bits, scaling, proof
    order and basis revision. No nearby historical reference is substituted.
    """
    from collect_declined_requests import collect_requests, HISTORY as REFERENCE_HISTORY
    from evaluate_declined_references import (verify_corpus,make_reference,verify_reference,
        system_identity,classify as reference_classify)
    with gzip.open(ROOT/'docs/benchmarks/declined-references-v1.json.gz','rt') as source: historical=json.load(source)
    assert historical['history_sha256'] == REFERENCE_HISTORY
    old_summary = verify_corpus(historical,collect_requests())
    _,sessions,matrices,events,requests,*_ = data
    references={}; counts=collections.Counter()
    for key,r in requests.items():
        e=events[key]; m=matrices[key[0],int(e['revision'])]; n=int(m['n'])
        # All supported answers already receive a point or rigorous bound audit.
        # Close the larger unsupported comparison-class gaps separately.
        if e['outcome'] == 'Accepted' or n <= 20 or e['order'] != 'none': continue
        s=sessions[key[0]]; entries=entry_dict(m)
        request=dict(n=n,matrix=encoded([entries.get((i,j),Q(0)) for i in range(n) for j in range(n)]),
            rhs=r['rhs'],direction=r['direction'],rows=s['rows'],columns=s['columns'],revision=e['revision'],
            order=e['order'],basis=key[0].split('/')[1].split(':',1)[-1],
            candidate=r['values'],known=r['known'],forward_limit=s['forward_limit'],backward_limit=s['backward_limit'])
        identity=system_identity(request)
        if identity not in references:
            ref=make_reference(request); verify_reference(request,ref); references[identity]=ref
            if emit: print('GAP_REFERENCE '+json.dumps(dict(input=request,reference=ref),sort_keys=True))
        metrics=reference_classify(request,references[identity]); phase,_=classify(key[0])
        counts[phase,references[identity]['kind'],metrics['accuracy']] += 1
    return dict(historical=old_summary,current_gap_counts={'|'.join(k):v for k,v in sorted(counts.items())},
                current_distinct_references=len(references))


def evaluate(lines,emit=False):
    assert __debug__, 'run without -O'
    start=time.perf_counter_ns(); data,storage,details,replays,trials,ends=audit(lines)
    audit_ns=time.perf_counter_ns()-start
    def observe(key,metrics):
        if emit and session_metadata(key[0])[0] == 2:
            print('ANSWER_REFERENCE '+json.dumps(dict(case=key[0],op=key[1],**metrics),sort_keys=True))
    result=lifecycle_evaluate(lines,auditor=lambda _:data,classify=classify,observe=observe)
    result['ticket23_baseline']=compare_baseline(json.loads((ROOT/FIXTURE).read_text()))
    result['replay_comparisons']=compare_replays(data,replays,emit)
    samples,eligible,totals=sequence_samples(data,storage,case_inventory=cases())
    result.update(complete_equivalent_cases=eligible,complete_equivalent_costs_ns=totals,
        sequence_cohorts=dict(collections.Counter(s['phase']+'|'+s['cohort'] for s in samples)),
        owned_storage_max_bytes={f:max(int(r[f]) for r in storage.values()) for f in ['original_bytes','scaled_bytes','eta_payload_bytes']})
    _,sessions,_,events,requests,*_=data
    maxima=collections.Counter()
    for key,r in requests.items():
        for field,value in checking_bounds(details[key],events[key],int(sessions[key[0]]['budget']),True).items():
            maxima[field]=max(maxima[field],value)
    result['combined_checking_maxima']=dict(maxima)
    result['work_totals']={f:sum(int(e[f]) for e in events.values()) for f in ['raw','corrections','refactors','lu','checks','passes','orderings','mapping_checks']}
    before=time.perf_counter_ns(); result['reference_assessment']=reference_assessment(data,emit)
    result['gap_and_historical_reference_ns']=time.perf_counter_ns()-before
    result['independent_audit_ns']=audit_ns
    result['total_offline_ns']=time.perf_counter_ns()-start
    result['trial_wall_ns']={mode:{str(h['round']):int(ends[h['id']]['wall_ns']) for h in trials if h['mode']==mode} for mode,_ in MODES}
    result['verdict']='RetainFaerProvisionallyBlockLpPlanning'
    result['blockers']=['Benign signed-cancellation bases remain outside sufficient readiness',
        'Finite weight search and greedy proof ordering remain incomplete',
        'Imported-input confidence remains conditional on caller declarations',
        'Tiny/subnormal primary, mapping, enclosure and representability refusals remain']
    if emit:
        for sample in samples: print('SEQUENCE '+json.dumps(sample,sort_keys=True))
        print('GATE_AUDIT '+json.dumps(result,sort_keys=True))
    return result


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    source=Capture(sys.argv[1])
    if len(sys.argv) == 3 and sys.argv[2] == '--freeze':
        (ROOT/FIXTURE).write_text(json.dumps(scan(source)[0],sort_keys=True,indent=2)+'\n')
    else: evaluate(source,emit=True)
