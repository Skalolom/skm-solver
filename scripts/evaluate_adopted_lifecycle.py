#!/usr/bin/env python3
"""Independent supplied-bit lifecycle audit for combined-comparison-rounded-v1."""
import collections
import gzip
import hashlib
import json
import math
import sys
import time
from fractions import Fraction as Q
from evaluate_readiness import decode
from evaluate_sparse_safeguards import fields
from evaluate_revised_lifecycle import (ROOT, DIRECTIONS, ProofAudit, entry_dict, hashed,
    cases as prior_cases, audit as lifecycle_audit, evaluate as lifecycle_evaluate)
from evaluate_tiny_rhs import check_trace, representability, refusal

VERSION = 'adopted-lifecycle-v1'
FIXTURE = 'docs/benchmarks/adopted-lifecycle-fixtures-v1.json'
STUDY = dict(version=VERSION, policy='combined-comparison-rounded-v1', signed='not-adopted',
    rounds='3', warmups='1', threads='1', precision='f64', cap='8', corrections='3',
    raw_bound='7', refactors='1', proof_checks='132', proof_passes='128', proof_orderings='2')
TINY = ['tiny-rows-b0', 'tiny-rows-b3', 'tiny-columns', 'tiny-nonbinary',
        'tiny-cap1', 'tiny-tight', 'tiny-forward', 'tiny-strong']
INPUT_KEYS = {'S_SESSION': ['n','cap','budget','forward_limit','backward_limit','broad','zero','rows','columns'],
    'S_MATRIX': ['n','entries'], 'S_COLUMN': ['position','rows','values'],
    'S_REQUEST': ['direction','model','declaration','radii','delta','rhs','known'],
    'S_DIAG_CASE': ['n','entries','rows','columns'], 'S_DIAGNOSTIC': ['direction','operational','rhs']}


def cases():
    return dict(prior_cases(), **{c: (12, 4) for c in TINY},
                **{'retained-saddle': (0,0), 'retained-reflection': (0,0), 'cancellation': (10,0)})


def schedule():
    sessions = {}; pairs = {}
    for round_ in range(3):
        for case, (updates, specials) in cases().items():
            for mode in ['Selected', 'Combined']:
                name = f'r{round_}/{case}/Revised/{mode}'; ops = [('factor',None,None)]
                def known(model): ops.extend(('solve', d, model) for d in DIRECTIONS)
                def requests():
                    for _ in range(specials):
                        ops.extend(('solve',d,m) for d in DIRECTIONS for m in ['Unknown','Fixed','SmallBox'])
                def checkpoint(step, suffix):
                    first = len(ops); known('Fixed'); child = f'{name}/{suffix}-{step}'
                    sessions[child] = [('factor',None,None)] + [('solve',d,'Fixed') for d in DIRECTIONS]
                    pairs[name,first] = child,1; pairs[name,first+1] = child,2
                known('Unknown')
                if case in TINY: requests()
                for step in range(1, updates+1):
                    ops.append(('replace',None,None))
                    if not case.startswith('eta-overflow'): known('Unknown')
                    if case in TINY: requests()
                    if step in [1,4,8,updates]:
                        checkpoint(step,'fresh')
                        if case in TINY: checkpoint(step,'rhs')
                        known('SmallBox'); known('Invalid')
                if case not in TINY: requests()
                for model in ['Fixed','SmallBox','LargeBox','Invalid','Unknown']: known(model)
                sessions[name] = ops
    return sessions,pairs


def session_check(s, name):
    case = name.split('/')[1]
    assert s['broad'] == s['zero'] == 'true'
    assert s['rounded_rhs'] == str(name.split('/')[3] == 'Combined').lower()
    assert s['cap'] == ('1' if case in ['tiny-cap1','retained-cyclic-cap1'] else '8')
    assert s['budget'] == ('0' if case.endswith('-b0') or case in ['tight','tiny-tight','tiny-forward'] else '3')
    assert s['forward_limit'] == ('1e-30' if case == 'stagnation' else '1e-320' if case == 'tiny-forward' else '1e-10')
    assert s['backward_limit'] == ('0e0' if case in ['tight','tiny-tight'] else '1e-12')


def scan(lines):
    """Freeze all non-timing evidence, including failed work and full errors."""
    inputs = {}; outcomes = {}; digests = {}; counts = collections.Counter()
    storage = {}; details = collections.defaultdict(list); order = hashlib.sha256()
    allowed = set(INPUT_KEYS) | {'S_EVENT','S_DETAIL','S_STEP','S_END','S_PAIR','P_STORAGE'}
    for line in lines:
        prefix = line.split(' ',1)[0]
        if prefix not in allowed:
            assert prefix in ['METADATA','PROCESS_RESOURCE','S_STUDY','S_SUMMARY','HOST_MEMORY_BEFORE','HOST_MEMORY_AFTER'], ('unknown evidence',prefix)
            continue
        row = fields(line); name = row['case']; normalized = name.split('/',1)[1] if name.startswith('r') else name
        key = '|'.join([normalized,prefix,row.get('revision',row.get('op',row.get('direction','')))])
        if prefix in INPUT_KEYS:
            digest = hashed(row,INPUT_KEYS[prefix]); assert inputs.setdefault(key,digest) == digest
        if prefix == 'S_EVENT':
            k = normalized+'|'+row['op']; assert outcomes.setdefault(k,row['outcome']) == row['outcome']
        if prefix == 'S_SESSION': order.update((name+'\n').encode())
        if prefix == 'P_STORAGE':
            k = name,int(row['op']); assert k not in storage; storage[k] = row
        if prefix == 'S_DETAIL': details[name,int(row['op'])].append(json.loads(line.split(' error=',1)[1]))
        header,sep,error = line.rstrip('\r\n').partition(' error=')
        stable = []
        for word in header.split():
            field,_,value = word.partition('=')
            if field.endswith('_ns'): continue
            if field in ['case','fresh'] and value.startswith('r'): word = field+'='+value.split('/',1)[1]
            stable.append(word)
        digests.setdefault(name,hashlib.sha256()).update((' '.join(stable)+sep+error+'\n').encode())
        counts[name] += 1
    transcripts = {}
    for name,digest in digests.items():
        normalized = name.split('/',1)[1] if name.startswith('r') else name
        value = [counts[name],digest.hexdigest()]
        assert transcripts.setdefault(normalized,value) == value, ('non-deterministic transcript',name)
    history = ['docs/benchmarks/revised-lifecycle-fixtures-v1.json',
        'docs/benchmarks/planning-readiness-fixtures-v1.json', 'docs/benchmarks/signed-accuracy-fixtures-v1.json',
        'docs/benchmarks/tiny-rhs-fixtures-v1.json', 'docs/bounded-signed-accuracy.md', 'docs/tiny-rhs-transformations.md']
    # Include the complete ticket-23 pinned historical evidence inventory.
    historical = json.loads((ROOT/history[1]).read_text())['historical_sha256'].copy()
    historical.update({p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in history})
    return dict(version=VERSION,inputs=inputs,outcomes=outcomes,transcripts=transcripts,
        session_order_sha256=order.hexdigest(),historical_sha256=historical),storage,details


def mapping_audit(messages, request, event, session):
    """Check actual primary and answer transform bits and attempted work."""
    n = int(session['n']); direction = request['direction']; raw = int(event['raw'])
    factors = decode(session['rows' if direction == 'Normal' else 'columns'])
    rhs = decode(request['rhs']); rounded = []
    for message in messages:
        if message.startswith('primary RHS rounded '):
            row = fields('R '+message[len('primary RHS rounded '):]); rounded.append(row)
            assert row.keys() == {'attempt','component','input','factor','mapped'}
            i = int(row['component']); assert 0 <= i < n and 1 <= int(row['attempt']) <= raw
            v,f,m = [decode(row[k])[0] for k in ['input','factor','mapped']]
            assert v == rhs[i] and f == factors[i]
            assert Q.from_float(float(v)*float(f)) == m and abs(m) < Q.from_float(sys.float_info.min)
            assert (v != 0 and m == 0) or Q.from_float(float(m)/float(f)) != v
    expected = []
    for i,(v,f) in enumerate(zip(rhs,factors)):
        m = float(v)*float(f)
        if math.isfinite(m) and ((v != 0 and m == 0) or (0 < abs(m) < sys.float_info.min and Q.from_float(m/float(f)) != v)):
            expected.append(i)
    primaries = sum(m == 'primary succeeded' or m.startswith('primary failed:') for m in messages)
    if session['rounded_rhs'] == 'true':
        assert collections.Counter(int(r['component']) for r in rounded) == collections.Counter({i:primaries for i in expected}), 'missing transformation work'
    else: assert not rounded
    answers = [fields('R '+m[len('answer rounded '):]) for m in messages if m.startswith('answer rounded ')]
    assert len(answers) == int(event['rounded']) <= n*raw
    assert sum(decode(r['mapped'])[0] == 0 for r in answers) == int(event['rounded_zeros'])
    assert len({r['attempt'] for r in answers}) == int(event['mapping_checks'])
    for row in answers:
        assert row.keys() == {'attempt','component','input','factor','mapped'}
        i = int(row['component']); assert 0 <= i < n and 1 <= int(row['attempt']) <= raw
        v,f,m = [decode(row[k])[0] for k in ['input','factor','mapped']]
        assert f == decode(session['columns' if direction == 'Normal' else 'rows'])[i]
        assert Q.from_float(float(v)*float(f)) == m
        assert (v != 0 and m == 0) or (0 < abs(m) < Q.from_float(sys.float_info.min) and Q.from_float(float(m)/float(f)) != v)


def checking_bounds(messages, event, budget, traced):
    """Charge whole passes even if an attempt stops early; never omit failure.

    A successful primary and each correction can start ordinary metrics. Each
    witness attempt can start an enclosure (including the zero-witness path).
    Each enclosure charges a comparison, two rigorous defects and one norm
    sweep, in addition to ordinary metrics and guarded mapping propagation.
    """
    primaries = messages.count('primary succeeded')
    witnesses = sum(m == 'witness succeeded' or m.startswith('witness failed:') for m in messages)
    enclosures = sum(m.startswith('enclosure candidate ') for m in messages)
    corrections = int(event['corrections']); mappings = int(event['mapping_checks'])
    assert 0 <= primaries <= 2 and 0 <= corrections <= budget <= 3
    assert 0 <= witnesses <= budget+2 and 0 <= mappings <= int(event['raw']) <= budget+4
    assert enclosures == (witnesses if traced else 0), 'missing failed enclosure attempt'
    ordinary = primaries+corrections+mappings
    defects = 2*witnesses
    # Include the mapping uncertainty propagation pass and the enclosure's
    # comparison and backward-denominator norm passes, beyond its defects.
    passes = ordinary+mappings+4*witnesses
    assert ordinary <= 12 and defects <= 10 and ordinary+defects <= 22 and passes <= 39
    return dict(ordinary_residuals=ordinary, rigorous_defects=defects,
                residuals=ordinary+defects, enclosure_comparisons=witnesses,
                enclosure_norms=witnesses, mapping_propagations=mappings,
                coefficient_passes=passes)


def audit(lines):
    assert lines, 'missing adopted lifecycle capture'
    fixture = json.loads((ROOT/FIXTURE).read_text())
    actual,storage,details = scan(lines)
    assert actual == fixture, 'altered, missing or non-deterministic evidence'
    contract = dict(study=STUDY,summary=dict(version=VERSION,cases=str(len(cases()))),
        fixture=FIXTURE,schedule=schedule(),session_check=session_check,
        sources=['scripts/evaluate_adopted_lifecycle.py','scripts/test_adopted_lifecycle.py',
                 'scripts/evaluate_tiny_rhs.py',FIXTURE])
    data = lifecycle_audit(lines,contract=contract)
    return audit_work(data,storage,details)


def audit_work(data,storage,details):
    """Shared actual-basis, transform, enclosure and combined-work checks."""
    _,sessions,matrices,events,requests,pairs,_,_ = data
    assert storage.keys() == events.keys(), 'missing storage evidence'
    proofs = {}
    for key,e in events.items():
        s = sessions[key[0]]; row = storage[key]; n = int(s['n']); messages = details[key]
        assert row['updates'] == e['after'] and int(row['eta_payload_bytes']) == 8*int(row['eta_entries'])
        assert all(int(row[k]) >= 0 for k in ['original_bytes','scaled_bytes','nnz','eta_entries','eta_payload_bytes','updates'])
        matrix = matrices[key[0],int(e['revision'])]
        if row['stored'] == 'true':
            assert int(row['nnz']) == len(entry_dict(matrix)) and int(row['eta_entries']) == n*int(e['after'])
        else:
            assert row['stored'] == 'false' and all(row[k] == '0' for k in ['original_bytes','scaled_bytes','nnz','eta_entries','eta_payload_bytes','updates'])
        if e['outcome'] == 'Accepted':
            if e['kind'] == 'replace':
                assert int(e['after']) == (0 if e['refactors'] == '1' else int(e['before'])+1)
            if e['kind'] == 'solve': assert int(e['after']) == (0 if e['refactors'] == '1' else int(e['before']))
        if row['stored'] == 'true':
            pkey = matrix['entries'],e['order'],e['proof_rows'],e['proof_columns']
            if pkey not in proofs:
                proofs[pkey] = ProofAudit(matrix,e,s)
                assert all(proofs[pkey].proofs.values()), 'wrong-basis readiness certificate'
        if key not in requests: continue
        r = requests[key]; budget = int(s['budget'])
        charged = checking_bounds(messages,e,budget,s['rounded_rhs'] == 'true')
        assert charged['coefficient_passes']+int(r['comparisons']) <= 40
        assert 0 <= int(e['steps']) <= budget+2
        assert sum(m.startswith('enclosure candidate ') for m in messages) <= budget+2
        assert sum(m.startswith('enclosure result ') for m in messages) == (int(e['steps']) if s['rounded_rhs'] == 'true' else 0)
        assert messages.count('fresh attempt') == int(e['lu'])
        mapping_audit(messages,r,e,s)
        if s['rounded_rhs'] == 'true' and row['stored'] == 'true':
            check_trace(proofs[pkey],messages,r['direction'],e,dict(s,rhs=r['rhs']))
    for key,pair in pairs.items(): assert sessions[key[0]]['rounded_rhs'] == sessions[pair['fresh']]['rounded_rhs']
    return data


def evaluate(lines, emit=False):
    start = time.perf_counter_ns()
    data = audit(lines); _,sessions,matrices,events,requests,_,_,_ = data
    audit_ns = time.perf_counter_ns()-start
    result = lifecycle_evaluate(lines,emit=emit,auditor=lambda _:data,
        classify=lambda name:('warmup' if name.startswith('r0/') else 'measured',name.split('/')[3]))
    _,storage,details = scan(lines); classifications = collections.Counter(); changes = collections.Counter()
    matrices_cache = {}; reference_start = time.perf_counter_ns(); checking_maxima = collections.Counter()
    for key,r in requests.items():
        name,op = key; e = events[key]; s = sessions[name]; mode = name.split('/')[3]
        row = matrices[name,int(e['revision'])]
        if row['entries'] not in matrices_cache:
            from evaluate_readiness import Matrix
            matrices_cache[row['entries']] = Matrix(row)
        matrix = matrices_cache[row['entries']]
        domain = representability(matrix,decode(r['rhs']),r['direction'],Q.from_float(float(s['forward_limit'])),Q.from_float(float(s['backward_limit'])))
        for field,value in checking_bounds(details[key],e,int(s['budget']),s['rounded_rhs'] == 'true').items():
            checking_maxima[field] = max(checking_maxima[field],value)
        classifications[mode,e['outcome'],*domain,refusal(details[key],e['outcome'])] += 1
        if mode == 'Combined':
            other = name.replace('/Combined','/Selected'),op
            a,b = events[other],e
            # Nominal equations must agree before comparing availability.
            assert entry_dict(matrices[other[0],int(a['revision'])]) == entry_dict(row)
            assert all(requests[other][f] == r[f] for f in INPUT_KEYS['S_REQUEST'])
            if a['outcome'] == 'Accepted': assert b['outcome'] == 'Accepted', 'lost baseline answer'
            changes['warmup' if name.startswith('r0/') else 'measured',a['outcome'],b['outcome']] += 1
    result.update(classifications={'|'.join(k):v for k,v in sorted(classifications.items())},
        availability_changes={'|'.join(k):v for k,v in sorted(changes.items())},
        independent_audit_ns=audit_ns,
        charged_checking_pass_maxima=dict(checking_maxima),
        lifecycle_evaluator_ns=result['evaluator_ns'],
        classification_ns=time.perf_counter_ns()-reference_start,
        checked_intermediate_enclosures=sum(m.startswith('enclosure result ') for messages in details.values() for m in messages),
        owned_storage_max_bytes={f:max(int(r[f]) for r in storage.values()) for f in ['original_bytes','scaled_bytes','eta_payload_bytes']},
        work_totals={f:sum(int(e[f]) for e in events.values()) for f in ['raw','corrections','refactors','lu','checks','passes','orderings','mapping_checks','rounded','rounded_zeros']})
    result['evaluator_ns'] = time.perf_counter_ns()-start
    if emit: print('A_AUDIT '+json.dumps(result,sort_keys=True))
    return result


if __name__ == '__main__':
    with (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1],'rt') as source: lines = list(source)
    if len(sys.argv) == 3 and sys.argv[2] == '--freeze':
        (ROOT/FIXTURE).write_text(json.dumps(scan(lines)[0],sort_keys=True,indent=2)+'\n')
    else: evaluate(lines,emit=True)
