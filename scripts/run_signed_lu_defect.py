#!/usr/bin/env python3
"""Research replay of every round-1 actual input/candidate from ticket 41."""
import hashlib
import json
import lzma
import pathlib
import platform
import struct
import subprocess
import sys
import time

from evaluate_sparse_safeguards import fields
from signed_lu_defect import POLICY, certify

ROOT = pathlib.Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'docs/benchmarks/ordering-equilibration-v1-2026-11-13.txt.xz'
VERSION = 'signed-lu-defect-study-v1'
UNION = 'combined-comparison-rounded-energy-ordered-lu-defect-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def decode(text):
    return None if text == 'none' else [struct.unpack('>d', bytes.fromhex(v))[0] for v in text.split(',')]


def load():
    # This immutable archive is pinned in ticket 41's own validation publication.
    inventory = json.loads((ROOT/'docs/benchmarks/planning-permission-inventory-v1.json').read_text())
    expected = inventory['pinned_artifact_sha256'][str(ARCHIVE.relative_to(ROOT))]
    assert sha(ARCHIVE) == expected, 'changed retained actual inputs'
    data = {}
    with lzma.open(ARCHIVE, 'rt') as source:
        for line in source:
            prefix = line.split(' ', 1)[0]
            if prefix not in ('S_MATRIX', 'S_SESSION', 'S_REQUEST', 'D_RESULT', 'D_CONTROL', 'O_RESULT'):
                continue
            row = fields(line)
            name = row['case']
            if not name.startswith('r1/') and prefix not in ('D_CONTROL', 'D_RESULT', 'O_RESULT'):
                continue
            if not name.startswith('r1/') and not name.startswith('diagnostic/'):
                continue
            key = name, int(row.get('op', 0))
            assert key not in data.setdefault(prefix, {}), 'duplicate retained record'
            data[prefix][key] = row
    return data


def requests(data):
    for key, result in sorted(data['D_RESULT'].items()):
        name, op = key
        if name.startswith('diagnostic/'):
            request = data['D_CONTROL'][name, 0]
            flat = decode(request['matrix'])
            n = int(len(flat)**0.5)
            a = [{j: v for j, v in enumerate(flat[i*n:(i+1)*n]) if v} for i in range(n)]
            session, matrix = {}, request
        else:
            session = data['S_SESSION'][name, 0]
            matrix = data['S_MATRIX'][name, 0]
            request = data['S_REQUEST'][key]
            n = int(matrix['n'])
            a = [{} for _ in range(n)]
            for item in matrix['entries'].split(','):
                i, j, bits = item.split(':')
                a[int(i)][int(j)] = decode(bits)[0]
        identity = digest(dict(session=session, matrix=matrix, request=request,
                               numerical_result=result, previous=data['O_RESULT'][key]))
        yield key, a, decode(request['rhs']), decode(result['candidate']), result, identity


def main(output):
    assert __debug__, 'run without -O'
    assert (sys.float_info.radix, sys.float_info.mant_dig) == (2, 53)
    data = load()
    sources = list((ROOT/'scripts').glob('*.py'))+list((ROOT/'src').rglob('*.rs'))
    sources += [ROOT/'Cargo.toml', ROOT/'Cargo.lock']
    metadata = dict(version=VERSION, policy=POLICY, union=UNION, operational=False,
                    operational_policy='combined-comparison-rounded-v1', archive_sha256=sha(ARCHIVE),
                    source_sha256={str(p.relative_to(ROOT)): sha(p) for p in sorted(sources)},
                    python=sys.version, executable=sys.executable,
                    executable_sha256=sha(pathlib.Path(sys.executable)), platform=platform.platform(),
                    machine=platform.machine(), numerical_candidates='unchanged retained locked-release bits',
                    revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                    rounds=['r1'], warmups=0, numerical_solves_added=0, proof_proposals_per_request=1)
    with lzma.open(output, 'wt') as target:
        target.write(json.dumps(dict(metadata=metadata), sort_keys=True)+'\n')
        for key, a, b, x, prior, identity in requests(data):
            start = time.perf_counter_ns()
            result = certify(a, b, x, prior['direction'],
                             (float(prior['forward_limit']), float(prior['backward_limit'])))
            elapsed = time.perf_counter_ns()-start
            row = dict(case=key[0], op=key[1], input_sha256=identity, result=result,
                       prior_union=data['O_RESULT'][key]['union'] == 'true',
                       baseline=prior['baseline'] == 'true', elapsed_ns=elapsed)
            row['union'] = row['prior_union'] or result['status'] == 'Supported'
            target.write(json.dumps(row, sort_keys=True, allow_nan=False)+'\n')


if __name__ == '__main__':
    assert len(sys.argv) == 2, 'usage: run_signed_lu_defect.py OUTPUT.xz'
    main(sys.argv[1])
