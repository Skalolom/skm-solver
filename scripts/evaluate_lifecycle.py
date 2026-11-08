#!/usr/bin/env python3
"""Independent supplied-bit, state-transition and bound audit of lifecycle-v1."""

import collections
import gzip
import hashlib
import json
import pathlib
import statistics
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
from evaluate_basis_reliability import backward, error, solve, vector
from evaluate_online_accuracy import check_bound
from evaluate_sparse_safeguards import fields

ROOT=pathlib.Path(__file__).resolve().parents[1]
CORE=[f'cyclic-64-width3-steps32-scale-power{p}' for p in range(3)]
SMALL=['rollback','pivot-recovery','normal-recovery','transpose-recovery','unrepresentable','singular','unsupported-direction','stagnation','zero-budget']


def sequence(case):
    rows=[('factor','None')]
    pair=[('solve','Normal'),('solve','Transpose')]
    if case in CORE:
        rows+=pair*2
        for step in range(1,33):
            rows += [('replace','None')]+pair
            if step in [1,4,32]: rows+=pair
    elif case=='rollback': rows+=pair+([('replace','None')]+pair)*5
    elif case=='pivot-recovery': rows += [('replace','None')]+pair
    elif case in ['normal-recovery','transpose-recovery']:
        rows += [('replace','None')]*2+[('solve','Normal' if case=='normal-recovery' else 'Transpose')]+pair
    elif case=='unrepresentable': rows += [('replace','None'),('solve','Normal')]+pair
    elif case=='zero-budget': rows+=pair
    else: rows += [('solve','Normal')]+pair
    return rows


def main(path):
    opener=gzip.open if path.endswith('.gz') else open
    metadata=study=summary=resource=None
    sessions={};matrices={};events={};columns={};steps=collections.defaultdict(list);legacy={}
    with opener(path,'rt') as source:
        for line in source:
            prefix=line.split(' ',1)[0]
            if prefix=='METADATA':metadata=json.loads(line[len('METADATA '):]);continue
            if prefix=='PROCESS_RESOURCE':resource=json.loads(line[len('PROCESS_RESOURCE '):]);continue
            if prefix not in ['STUDY','SESSION','MATRIX','EVENT','COLUMN','STEP','SUMMARY','LEGACY']:continue
            row=fields(line)
            if prefix=='STUDY':assert study is None;study=row
            elif prefix=='SUMMARY':assert summary is None;summary=row
            elif prefix=='SESSION':assert row['id'] not in sessions;sessions[row['id']]=row
            elif prefix=='LEGACY':assert row['session'] not in legacy;legacy[row['session']]=row
            elif prefix=='MATRIX':
                key=row['session'],row['revision'];assert key not in matrices;matrices[key]=row
            elif prefix=='STEP':steps[row['session'],row['op']].append(row)
            else:
                target=events if prefix=='EVENT' else columns;key=row['session'],row['op'];assert key not in target;target[key]=row
    assert metadata and study and summary and resource
    assert metadata['study']==study['version']==summary['study']=='bounded-lifecycle-v1'
    assert study['precision']=='f64' and study['threads']=='1' and study['caps']=='1,4,8,16'
    assert study['backward_limit']=='1e-12' and study['forward_limit']=='1e-10'
    assert study['corrections']=='3' and study['request_bound']=='7' and study['replacement_bound']=='1'
    for relative,digest in metadata['source_sha256'].items():assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==digest,relative
    assert resource['exit_code']==1
    expected={(case,str(cap),scale) for case in CORE+SMALL for cap in [1,4,8,16] for scale in (['MaxNorm','Binary'] if case in CORE else ['Binary'] if case=='zero-budget' else ['Manual'])}
    assert {(s['case'],s['cap'],s['scaling']) for s in sessions.values()}==expected and len(sessions)==len(expected)
    assert set(sessions)=={str(i) for i in range(len(sessions))}
    assert legacy.keys()=={s for s,r in sessions.items() if r['case'] in CORE}
    for session,row in legacy.items():assert (row['accepted']=='true')==(sessions[session]['case']==CORE[0])
    expected_events={(sid,str(i)) for sid,s in sessions.items() for i in range(len(sequence(s['case'])))}
    assert events.keys()==expected_events,'incomplete lifecycle events'
    assert columns.keys()=={k for k,r in events.items() if r['kind']=='replace'},'missing candidate column'
    assert steps.keys()<=events.keys()
    used_matrices=set();references={};signatures={};counts=collections.Counter();categories=collections.Counter();costs=collections.defaultdict(list)
    max_known=max_supplied=max_backward=0.;singular=outside=0
    for sid,s in sorted(sessions.items(),key=lambda p:int(p[0])):
        assert int(s['budget'])==(0 if s['case']=='zero-budget' else 3)
        assert float(s['forward_limit'])==(1e-30 if s['case']=='stagnation' else 1e-10)
        assert float(s['backward_limit'])==1e-12
        revision=updates=0;available=False
        for op,(kind,direction) in enumerate(sequence(s['case'])):
            key=sid,str(op);r=events[key]
            assert (r['kind'],r['direction'])==(kind,direction)
            assert int(r['previous'])==revision and int(r['before_updates'])==updates
            previous=matrices[sid,str(revision)];old=vector(previous['values']);n=int(s['n'])
            assert int(previous['n'])==n and len(old)==n*n
            expected_values=old.copy();next_revision=revision
            if kind=='replace':
                proposed=vector(columns[key]['values']);position=int(columns[key]['position']);assert len(proposed)==n and 0<=position<n
                if r['outcome']=='Accepted':
                    for i,v in enumerate(proposed):expected_values[i*n+position]=v
                    next_revision+=1
            assert int(r['revision'])==next_revision
            current=matrices[sid,str(next_revision)];actual=vector(current['values']);assert actual==expected_values
            used_matrices.add((sid,str(next_revision)))
            counts[r['outcome']]+=1
            expected_status='Accepted'
            if s['case'] in ['singular','unsupported-direction']:expected_status='NumericalFailure' if kind=='factor' else 'Unavailable'
            elif s['case']=='rollback' and op==12:expected_status='NumericalFailure'
            elif s['case']=='unrepresentable' and op==2:expected_status='NumericalFailure'
            elif s['case']=='stagnation' and op==1:expected_status='NumericalFailure'
            elif s['case']=='zero-budget' and direction=='Transpose':expected_status='NumericalFailure'
            assert r['outcome']==expected_status,(sid,op,s['case'],r['outcome'])
            assert int(r['refactors'])<=1 and int(r['corrections'])<=int(s['budget']) and r['exhaustive_solves']=='0'
            assert int(r['lu_count'])<=(1 if kind=='factor' else int(r['refactors']))
            bound=0 if kind=='factor' or r['outcome']=='Unavailable' else 1 if kind=='replace' else int(r['corrections'])+2*(1+int(r['refactors']))
            assert int(r['raw_solves'])<=bound
            records=steps[key];assert len(records)==int(r['steps']) and [int(v['step']) for v in records]==list(range(len(records)))
            assert all(v['fresh']=='false' or r['refactors']=='1' for v in records)
            if kind=='factor':available=r['outcome']=='Accepted'
            if r['outcome']=='Accepted':
                updates=0 if kind=='factor' or r['refactors']=='1' else updates+1 if kind=='replace' else updates
            assert int(r['after_updates'])==updates,'failed operation changed accepted eta state'
            if kind!='factor' and not available:assert r['outcome']=='Unavailable'
            revision=next_revision
            signature=(current['values'],r['rhs'],r['known'],r['delta'])
            assert signatures.setdefault((s['case'],op),signature)==signature,'cap/scaling inputs differ'
            if kind=='solve':
                rhs=vector(r['rhs']);known=vector(r['known']);assert len(rhs)==n and (known is None or len(known)==n)
                identity=(current['values'],r['rhs'],direction)
                if identity not in references:
                    matrix=[actual[i*n:(i+1)*n] for i in range(n)]
                    if direction=='Transpose':matrix=list(map(list,zip(*matrix)))
                    try:reference=solve(matrix,rhs)
                    except StopIteration:reference=None;singular+=1
                    if reference is not None and max(map(abs,reference))>F.from_float(sys.float_info.max):outside+=1
                    references[identity]=(matrix,reference)
                matrix,reference=references[identity]
                values=vector(r['values'])
                if r['outcome']=='Accepted':
                    assert reference is not None and values is not None and len(values)==n
                    supplied=error(values,reference);generating=error(values,known);back=backward(matrix,rhs,values)
                    assert supplied<=float(s['forward_limit']) and back<=1e-12
                    assert float(r['relative_upper'])<=float(s['forward_limit']) and float(r['backward_upper'])<=float(s['backward_limit'])
                    candidate=dict(r);candidate['model']='Unknown' if r['delta']=='none' else 'RhsBox'
                    absolute=check_bound(matrix,rhs,values,vector(r['witness']),candidate)
                    assert all(abs(v-x)<=e for v,x,e in zip(values,reference,absolute))
                    max_supplied=max(max_supplied,supplied);max_backward=max(max_backward,back)
                    if known is not None:max_known=max(max_known,generating)
                    categories['accepted_solves']+=1
                else:
                    assert values is None and all(r[k]=='none' for k in ['witness','absolute_bounds','variation','weights'])
                    supplied=generating=back=float('inf')
                print('REFERENCE '+' '.join(f'{k}={v}' for k,v in [('session',sid),('op',op),('case',s['case']),('direction',direction),('outcome',r['outcome'])])+
                      f' reference={"Singular" if reference is None else "OutsideF64" if max(map(abs,reference))>F.from_float(sys.float_info.max) else "ExactRational"} supplied_error={supplied:.9e} generating_error={generating:.9e} rhs_generation_error={error(reference,known):.9e} exact_backward={back:.9e}')
            else:assert r['values']=='none'
            categories['recoveries']+=int(r['refactors']);categories['corrections']+=int(r['corrections'])
            costs[s['case'],s['cap'],s['scaling'],kind,r['outcome']].append(r)
    assert matrices.keys()==used_matrices,'missing or extra actual matrix'
    assert int(summary['sessions'])==len(sessions) and int(summary['events'])==len(events)
    assert int(summary['accepted'])==counts['Accepted'] and int(summary['failures'])==counts['NumericalFailure'] and int(summary['unavailable'])==counts['Unavailable']
    assert int(summary['accepted_solves'])==categories['accepted_solves']
    for key,group in sorted(costs.items()):
        fields_out=[]
        for field in ['total_ns','lu_ns','lu_solve_ns','eta_ns','eta_build_ns','scaling_ns','original_check_ns','basis_check_ns','refinement_ns','recovery_ns','mapping_ns']:
            values=[int(r[field])/1000 for r in group];fields_out.append(f'{field[:-3]}_us={statistics.median(values):.6f}[{min(values):.6f},{max(values):.6f}]')
        print('COST '+' '.join(f'{k}={v}' for k,v in zip(['case','cap','scaling','kind','outcome'],key))+f' samples={len(group)} '+' '.join(fields_out))
    print('PROCESS_RESOURCE '+json.dumps(resource,sort_keys=True))
    print(f"VERIFIED sessions={len(sessions)} events={len(events)} accepted={counts['Accepted']} accepted_solves={categories['accepted_solves']} failures={counts['NumericalFailure']} unavailable={counts['Unavailable']} unique_references={len(references)} singular_references={singular} outside_f64_references={outside} refactor_attempts={categories['recoveries']} corrections={categories['corrections']} max_supplied_error={max_supplied:.9e} max_known_error={max_known:.9e} max_exact_backward={max_backward:.9e}")


if __name__=='__main__':main(sys.argv[1])
