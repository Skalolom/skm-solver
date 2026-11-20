#!/usr/bin/env python3
"""Bounded saved-input preparation/freeze/evaluation for approved ticket 84.

Run only inside its declared admission. Does not initialize/reset ledgers,
acquire sources, run historical studies or grant architectural permission.
"""
import argparse
import collections
import gzip
import hashlib
import importlib
import json
import lzma
import pathlib
import platform
import struct
import sys
import time

from qualified_controls import controls, model, packet
from qualified_lp import check, supported_basis_request
from qualified_reference import audit
from verify_qualified_lp import verify

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = ROOT/'docs/benchmarks/qualified-original-lp-eval-v1'
APPROVAL = ROOT/'docs/benchmarks/first-lp-release-evaluation-approval-v1.json'
PLAN = ROOT/'docs/benchmarks/first-lp-release-contract-v1.json'


def sha(path):
    work = hashlib.sha256()
    with open(path, 'rb') as stream:
        while data := stream.read(1024**2):
            work.update(data)
    return work.hexdigest()


def encoded(value):
    # NaN/Infinity appear only in explicitly invalid boundary controls.
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def write_new(path, value):
    data = encoded(value)+'\n'
    assert len(data.encode()) <= 128*1024**2, 'encoded artifact cap'
    with open(path, 'x') as output:
        output.write(data)


def read_json(path, cap=128*1024**2):
    assert path.stat().st_size <= cap, ('encoded input cap', str(path))
    with open(path, 'rb') as stream:
        data = stream.read(cap+1)
    assert len(data) <= cap
    return json.loads(data)


def approval():
    value = read_json(APPROVAL)
    for group in ('approved_authority_sha256', 'pause_handoff_sha256'):
        for name, expected in value[group].items():
            assert sha(ROOT/name) == expected, name
    assert value['disposition'] == 'approved-for-evaluation'
    assert value['pause_condition']['require_explicit_resume']
    return value


def archive(path, opener):
    """Two declared archives only, bounded whole-file decode before JSON parse."""
    assert path.stat().st_size <= 1024**3
    with opener(path, 'rb') as source:
        raw = source.read(512*1024**2+1)
    assert len(raw) <= 512*1024**2
    return raw


def prepare():
    approved = approval()
    plan = read_json(PLAN)
    source = ROOT/'docs/benchmarks/contract-revision-challenge-v1.json.xz'
    basis_source = ROOT/'docs/benchmarks/basis-reliability-v1-2026-11-08.txt.gz'
    assert sha(source) == plan['authority_sha256'][str(source.relative_to(ROOT))]
    assert sha(basis_source) == plan['authority_sha256'][str(basis_source.relative_to(ROOT))]
    raw = archive(source, lzma.open)
    history = json.loads(raw)
    assert history['original_declines'] == plan['original_declines']
    lookup = {r['probe']['identity']: r for r in history['records']}
    assert len(lookup) == 140
    records = []
    for association in plan['retained_request_associations']:
        old = lookup[association['identity']]
        primary = old['request']
        partner = lookup[association['partner_identity']]['request']
        assert old['probe']['partner_identity'] == association['partner_identity']
        assert primary['case'] == association['case'] and primary['op'] == association['op']
        assert primary['direction'] == association['direction'] and primary['limits'] == association['limits']
        assert primary['candidate'] == old['probe']['packet']['x']
        directed = [{int(j): v for j, v in row.items()} for row in primary['matrix']]
        if primary['direction'] == 'Transpose':
            transpose = [{} for _ in directed]
            for i, row in enumerate(directed):
                for j, v in row.items():
                    transpose[j][i] = v
            directed = transpose
        m = model(partner['rhs'], rows=[dict(a=sorted(row.items()), lower=b, upper=b)
                  for row, b in zip(directed, primary['rhs'])], revision=association['identity'])
        p = packet(m, primary['candidate'], {f'row:{i}:equal': -v
                   for i, v in enumerate(partner['candidate'])})
        assert m['c'] == old['probe']['model']['c'] and p['multipliers'] == {
            f'row:{i}:equal': v for i, v in enumerate(old['probe']['packet']['y'])}
        assert len(m['rows']) == len(old['probe']['model']['rows'])
        for new, previous in zip(m['rows'], old['probe']['model']['rows']):
            assert new['lower'] == new['upper'] == previous['b'] and previous['sense'] == 'eq'
            assert [list(entry) for entry in new['a']] == previous['a']
        records.append(dict(name=association['identity'], category='retained-request', model=m,
                            packet=p, settings={}, association=association, basis_input=primary,
                            saved_reference=old['reference'], historical_result=old['result'],
                            inherited_terms=old['inherited_terms'],
                            inherited_producer_work=old['inherited_producer_work'],
                            candidate_origin='saved original numerical candidate and directional partner; no owned construction'))
    raw_basis = archive(basis_source, gzip.open)
    wanted = {(r['case'], r['direction']) for r in plan['retained_ticket06_selectors']}
    basis_records = []
    for line in raw_basis.decode().splitlines():
        assert len(line.encode()) <= 16*1024**2
        if not line.startswith('REFERENCE '):
            continue
        fields = dict(v.split('=', 1) for v in line.split()[1:])
        if (fields['case'], fields['direction']) not in wanted:
            continue

        def vector(key):
            text = fields[key]
            return None if text == 'none' else [struct.unpack('>d', bytes.fromhex(v))[0]
                                              for v in text.split(',')]
        flat, rhs, legacy, reliable = [vector(k) for k in ('matrix', 'rhs', 'legacy', 'reliable')]
        n = int(fields['n'])
        assert flat is not None and rhs is not None
        original = [{j: v for j, v in enumerate(flat[i*n:(i+1)*n]) if v} for i in range(n)]
        directed = original if fields['direction'] == 'Normal' else [
            {i: row[j] for i, row in enumerate(original) if j in row} for j in range(n)]
        selected = legacy if legacy is not None else reliable
        name = 'ticket06:'+fields['case']+':'+fields['direction']
        m = model([0.]*n, rows=[dict(a=sorted(row.items()), lower=b, upper=b)
                  for row, b in zip(directed, rhs)], revision=name)
        p = None if selected is None else packet(m, selected, {f'row:{i}:equal': 0. for i in range(n)})
        record = dict(name=name, category='ticket06-request', model=m, packet=p, settings={},
                      basis_input=dict(matrix=original, rhs=rhs, candidate=selected,
                                       direction=fields['direction'], limits=[1e-10, 1e-12]),
                      candidate_origin='saved legacy candidate' if legacy is not None else 'saved reliable candidate',
                      historical_status=fields['status'], original_reference_bits=fields,
                      original_reference_line_sha256=hashlib.sha256(line.encode()).hexdigest())
        records.append(record)
        basis_records.append(name)
    assert len(basis_records) == len(wanted) == 32
    records += controls()
    assert len({r['name'] for r in records}) == len(records)
    assert all(len(encoded(r).encode()) <= 16*1024**2 for r in records)
    data = dict(records=records, original_declines=plan['original_declines'],
                approval=approved, decode=dict(retained_bytes=len(raw), ticket06_bytes=len(raw_basis)),
                source_sha256={str(p.relative_to(ROOT)): sha(p) for p in (source, basis_source)})
    write_new(BASE/'inputs.json', data)
    print(encoded(dict(prepared=True, records=len(records), retained=140, ticket06=32,
                       controls=len(controls()), encoded_bytes=(BASE/'inputs.json').stat().st_size,
                       decode=data['decode'])))


def freeze():
    approval()
    sources = [ROOT/'scripts'/name for name in ('qualified_lp.py', 'verify_qualified_lp.py',
               'qualified_reference.py', 'qualified_budget.py', 'qualified_controls.py',
               'run_qualified_evaluation.py', 'capture_qualified_work.py', 'test_qualified_lp.py',
               'test_qualified_pause.py', 'contract_probe_gate.py', 'investigation_control.py')]
    sources += list((ROOT/'src').rglob('*.rs'))+[ROOT/'Cargo.toml', ROOT/'Cargo.lock', PLAN, APPROVAL,
                ROOT/'docs/first-lp-release-evaluation-approval.md', ROOT/'docs/first-lp-release-contract-reconciliation.md',
                BASE/'inputs.json', BASE/'plan.json', BASE/'declaration.md']
    sources += [BASE/'environment_probe.py', BASE/'build.stdout', BASE/'build.stderr',
                BASE/'build-metadata.stdout', BASE/'build-metadata.stderr']
    for name in ('math', 'fractions', 'json', 'hashlib', 'gzip', 'lzma', 'struct', 'resource'):
        importlib.import_module(name)
    dependencies = {}
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if isinstance(filename, str) and pathlib.Path(filename).is_file():
            resolved = pathlib.Path(filename).resolve()
            dependencies[str(resolved)] = sha(resolved)
    dependencies[str(pathlib.Path(sys.executable).resolve())] = sha(pathlib.Path(sys.executable).resolve())
    executable = ROOT/'target/release/skm-solver'
    if executable.exists():
        sources.append(executable)
    inputs = read_json(BASE/'inputs.json')
    snapshot = BASE/'frozen-source-v1'
    snapshot.mkdir(exist_ok=False)
    for path in sources:
        if path.suffix == '.py':
            destination = snapshot/path.name
            with destination.open('xb') as output:
                output.write(path.read_bytes())
    cases = [dict(name=r['name'], category=r['category'],
                  sha256=hashlib.sha256(encoded(r).encode()).hexdigest(),
                  expected_status=r.get('expected_status', 'independently validate predicate or explicit refusal'))
             for r in inputs['records']]
    value = dict(identity='qualified-original-lp-eval-v1-frozen-v1', candidate='qualified-original-lp-v1',
                 source_sha256={str(p.relative_to(ROOT)): sha(p) for p in sources},
                 dependency_sha256=dependencies, python=sys.version, platform=platform.platform(),
                 machine=platform.machine(), cases=cases,
                 original_declines=inputs['original_declines'], arithmetic='binary64 nearest/FMA/gradual underflow; no fast math',
                 settings='LP absolute defaults1e-7; original caller basis limits retained, no supported basis claims',
                 candidate_provenance='retained numerical vectors or hand-control literals; no reference candidates',
                 reference_work_separate=True, new_numerical_raw_solves=0,
                 invocation_boundary='Each public LP candidate/checker call and supported-basis refusal; offline supplied-system reference audits use separate 8M/request and1120M combined reference allowance',
                 historical_costs='all source ledgers preserved; inherited request terms are not new runtime',
                 expected='honest qualified KKT and sufficient exact statuses; false status/bound stops attempt; availability not presumed')
    write_new(BASE/'frozen-v1.json', value)
    print(encoded(dict(frozen=True, cases=len(cases), source_files=len(sources),
                       dependency_files=len(dependencies), sha256=sha(BASE/'frozen-v1.json'))))


def frozen():
    value = read_json(BASE/'frozen-v1.json')
    assert value['platform'] == platform.platform() and value['python'] == sys.version
    for group in ('source_sha256', 'dependency_sha256'):
        for name, expected in value[group].items():
            assert sha(ROOT/name) == expected, ('changed frozen target', name)
    return value


def reference():
    frozen()
    data = read_json(BASE/'inputs.json')
    total, results = 0, []
    with open(BASE/'references.jsonl', 'x') as output:
        for record in data['records']:
            if 'basis_input' not in record:
                continue
            result = audit(record)
            total += result['updates']
            assert total <= 1_120_000_000
            item = dict(name=record['name'], reference=result)
            output.write(encoded(item)+'\n')
            output.flush()
            results.append(item)
    print(encoded(dict(references=len(results), outcomes=dict(collections.Counter(
        r['reference']['accuracy'] for r in results)), updates=total,
        peak_bits=max(r['reference']['peak_bits'] for r in results))))


def evaluate():
    frozen()
    data = read_json(BASE/'inputs.json')
    outcomes = collections.Counter()
    with open(BASE/'results.jsonl', 'x') as output:
        for record in data['records']:
            if record['category'] == 'supported-basis-boundary':
                result = supported_basis_request(record['forward_limit'], record['backward_limit'])
            else:
                result = (check(record['model'], record['packet'], **record['settings']) if record['packet'] is not None
                          else dict(status='Unavailable', reason='no retained numerical candidate', upper=None, lower=None, gap=None))
            output.write(encoded(dict(name=record['name'], result=result))+'\n')
            output.flush()
            outcomes[result['status']] += 1
    print(encoded(dict(evaluated=sum(outcomes.values()), outcomes=dict(outcomes))))


def independent():
    frozen()
    inputs = {r['name']: r for r in read_json(BASE/'inputs.json')['records']}
    count = 0
    with open(BASE/'checks.jsonl', 'x') as output, open(BASE/'results.jsonl') as source:
        for line in source:
            assert len(line) <= 16*1024**2
            record = json.loads(line)
            original = inputs.pop(record['name'])
            if original['category'] == 'supported-basis-boundary':
                assert record['result']['status'] == original['expected_status']
                assert record['result']['forward_guarantee'] == 'Unavailable'
                checked = dict(verified=True, scope='request refusal; no basis answer')
            else:
                checked = (verify(original, record['result']) if original['packet'] is not None else
                           dict(verified=record['result']['status'] == 'Unavailable', scope='missing candidate'))
            assert checked['verified']
            output.write(encoded(dict(name=record['name'], check=checked))+'\n')
            output.flush()
            count += 1
    assert not inputs
    print(encoded(dict(independently_checked=count, verified=True)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['prepare', 'freeze', 'reference', 'evaluate', 'independent'])
    args = parser.parse_args()
    globals()[args.operation]()


if __name__ == '__main__':
    main()
