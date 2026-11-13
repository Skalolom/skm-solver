#!/usr/bin/env python3
"""Replay supplied bits from ticket 35; never regenerate a retained family."""
import collections
import lzma
import os
import pathlib
import struct
import sys
from evaluate_sparse_safeguards import fields
from evaluate_dependency_controlled import ARCHIVE


def retained():
    data=collections.defaultdict(dict)
    with lzma.open(ARCHIVE,'rt') as source:
        for line in source:
            prefix=line.split(' ',1)[0]
            if prefix not in {'S_SESSION','S_MATRIX','S_REQUEST','S_EVENT','C_RESULT','K_CONTROL','K_WORK','K_STEP','K_ATTEMPT','K_DETAIL','S_END'}: continue
            row=fields(line)
            if prefix in {'S_SESSION','S_MATRIX','K_CONTROL','S_END'}: key=row['case']
            elif prefix in {'K_STEP','K_ATTEMPT','K_DETAIL'}: key=row['case'],int(row['op']),int(row['index'])
            else: key=row['case'],int(row['op'])
            assert key not in data[prefix]
            data[prefix][key]=row
    return data


def bits(values): return ','.join(struct.pack('>d',v).hex() for v in values)


def additions(round):
    """New independent (not exactly skew) sparse accretive progression/controls."""
    for n in (17,48,80,128):
        for width in (1,2,5):
            a=[[0.]*n for _ in range(n)]
            for i in range(n):
                a[i][i]=4.+(i%3)/4.
                for d in range(1,width+1):
                    if i+d<n:
                        a[i][i+d]=0.5/d
                        a[i+d][i]=-0.25/d
            for budget in (0,3):
                name=f'r{round}/energy-general-n{n}-w{width}:b{budget}/Revised/chain'
                entries=','.join(f'{i}:{j}:{bits([a[i][j]])}' for i in range(n) for j in range(n) if a[i][j])
                yield f'M {name} {n} {entries} {bits([1.]*n)} {bits([1.]*n)} {budget} 1e-10 1e-12\n'
                for direction in ('Normal','Transpose'):
                    # Independent supplied RHS patterns; no generating answer enters acceptance.
                    for rhs in ([1.]*n, [(-1.)**i for i in range(n)],
                                [2.**(-20*(i%3)) for i in range(n)], [0.]*n):
                        yield f'R {direction} {bits(rhs)} none\n'
    # Ordinary connected invertible nonnormal band, but nonpositive symmetric margin.
    n=96
    entries=[]
    for i in range(n):
        for j in range(n):
            v=0.125 if i==j else 1. if j==i+1 else -2. if i==j+1 else 0.
            if v: entries.append(f'{i}:{j}:{bits([v])}')
    for budget in (0,3):
        name=f'r{round}/energy-nonnormal-n96:b{budget}/Revised/chain'
        yield f'M {name} {n} {",".join(entries)} {bits([1.]*n)} {bits([1.]*n)} {budget} 1e-10 1e-12\n'
        for direction in ('Normal','Transpose'):
            for rhs in ([1.]*n, [(-1.)**i for i in range(n)], [2.**(-20*(i%3)) for i in range(n)], [0.]*n):
                yield f'R {direction} {bits(rhs)} none\n'


def protocol(data):
    for round in range(3):
        for name,s in data['S_SESSION'].items():
            if not name.startswith(f'r{round}/'): continue
            matrix=data['S_MATRIX'][name]
            yield f'M {name} {s["n"]} {matrix["entries"]} {s["rows"]} {s["columns"]} {s["budget"]} {s["forward_limit"]} {s["backward_limit"]}\n'
            requests=sorted((op,row) for (case,op),row in data['S_REQUEST'].items() if case==name)
            for op,row in requests:
                yield f'R {row["direction"]} {row["rhs"]} {row["known"]}\n'
        yield from additions(round)
    for name,c in data['K_CONTROL'].items():
        x=data['C_RESULT'][name,0]['candidate']
        yield f'X {name} {c["direction"]} {c["matrix"]} {c["rhs"]} {x}\n'


if __name__=='__main__':
    assert len(sys.argv)==2, 'usage: run_dependency_controlled.py OUTPUT'
    output=pathlib.Path(sys.argv[1]).resolve()
    replay=output.with_suffix('.input')
    replay.write_text(''.join(protocol(retained())))
    os.environ['DEPENDENCY_REPLAY']=str(replay)
    from run_foundation_benchmark import main
    main(output,'dependency-controlled')
