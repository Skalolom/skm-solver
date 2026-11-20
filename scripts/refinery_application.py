#!/usr/bin/env python3
"""Ticket 77's bounded offline evidence actions; never a solver interface.

Use investigation_control.py for every evidence action. This module creates a
declaration, verifies reused identities, inspects lineage, and packages receipts.
The original import auditor and candidate checker remain separate programs.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import platform
import resource
import shutil
import subprocess
import sys
import time
import zlib

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'docs/benchmarks/documented-application-v1'
BASELINE = 'bd3b2a5'
PYTHON = '/private/tmp/skm-ticket74-reference-env/bin/python'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')


def declaration(destination):
    work = destination.resolve() / 'work'
    script = str(Path(__file__).resolve())
    scripts = ROOT / 'scripts'

    def action(name, stage, command, dependencies=(), checks=None, units=1, timeout=60):
        return dict(id=name, stage=stage, command=command, depends_on=list(dependencies),
                    checks=checks or [dict(source='stdout', kind='nonempty')],
                    units=units, timeout_seconds=timeout)

    def own(name, stage, dependencies=(), units=1):
        return action(name, stage, [sys.executable, script, name, str(work)], dependencies,
                      units=units)

    actions = [own('reuse', 'setup', units=4),
               own('inspect', 'discovery', ['reuse'], units=2),
               dict(id='source-review', stage='discovery', mode='administrative', command=None,
                    checks=[], depends_on=['inspect'], units=2, timeout_seconds=300),
               dict(id='source-acquisition', stage='acquisition', mode='administrative', command=None,
                    checks=[], depends_on=['reuse'], units=2, timeout_seconds=120)]
    for name in ('standata', 'standmps'):
        actions.append(action('audit-'+name, 'checking',
            [sys.executable, str(scripts / 'audit_documented_application.py'),
             str(work / (name+'.mps')), str(work / (name+'-model.json')),
             str(work / (name+'-audit.json'))], ['reuse'],
            [dict(source=name+'-audit.json', kind='json', equals={'audit': 'Passed'})], units=2))
    actions.append(own('relationship', 'checking', ['audit-standata', 'audit-standmps', 'source-review'], units=4))
    for reference in ('highs', 'scip'):
        actions.append(action('run-'+reference, 'reference',
            [PYTHON, str(scripts / 'run_documented_references.py'), str(work), 'standmps', reference],
            ['relationship'], [dict(source='standmps-'+reference+'-candidate.json', kind='json',
              equals={'value_valid': True, 'dual_valid': True})], units=4, timeout=45))
        actions.append(action('check-'+reference, 'checking',
            [sys.executable, str(scripts / 'check_documented_application.py'), str(work), 'standmps',
             reference, str(work / ('standmps-'+reference+'-check.json'))], ['run-'+reference],
            [dict(source='standmps-'+reference+'-check.json', kind='json',
              equals={'usable_approximate_optimal_candidate': True})], units=3))
    actions.append(own('publish', 'publication', units=4))
    return dict(name='ticket-77-complete-refinery-application-v1',
                limits=dict(max_actions=24, max_failures=6, max_units=64, wall_seconds=3600),
                actions=actions)


def reuse(work):
    # Compare every reused file against the implementation-start commit, not
    # against a new self-reported digest. Historical artifacts are read only.
    paths = [OLD / name for name in ('standata.mps', 'standata.mps.gz', 'standata-model.json',
             'standata-audit.json', 'standmps.mps', 'standmps.mps.gz', 'standmps-model.json',
             'standmps-audit.json', 'reference-identity.json', 'fourer-network-rows-api.pdf',
             'source-discovery.json', 'closure.json', 'work.jsonl', 'transport.jsonl')]
    paths += [ROOT / 'docs/benchmarks/application-evidence-v1' / name
              for name in ('netlib-readme.txt', 'artifacts.json', 'setup.jsonl')]
    paths += [ROOT / 'scripts' / name for name in (
        'documented_application.py', 'audit_documented_application.py',
        'run_documented_references.py', 'run_application_references.py',
        'check_documented_application.py', 'check_application_candidates.py', 'investigation_control.py')]
    wheels = json.loads((ROOT / 'docs/benchmarks/application-evidence-v1/artifacts.json').read_text())
    paths += [ROOT / 'docs/benchmarks/application-evidence-v1' / item['filename'] for item in wheels]
    identities = []
    for path in paths:
        relative = str(path.relative_to(ROOT))
        expected = hashlib.sha256(subprocess.check_output(['git', 'show', BASELINE+':'+relative], cwd=ROOT)).hexdigest()
        if sha(path) != expected:
            raise ValueError('baseline identity mismatch: '+relative)
        identities.append(dict(path=relative, sha256=expected, encoded_bytes=path.stat().st_size))
    for name in ('standata', 'standmps'):
        if gzip.decompress((OLD / (name+'.mps.gz')).read_bytes()) != (OLD / (name+'.mps')).read_bytes():
            raise ValueError('compressed source identity mismatch')
        for suffix in ('.mps', '.mps.gz', '-model.json'):
            shutil.copyfile(OLD / (name+suffix), work / (name+suffix))
    shutil.copyfile(OLD / 'reference-identity.json', work / 'reference-identity.json')
    identity = json.loads((work / 'reference-identity.json').read_text())
    if sha(identity['executable']) != identity['executable_sha256']:
        raise ValueError('Python identity mismatch')
    env = Path(identity['executable']).parents[1]
    for path, digest in identity['native_libraries'].items():
        if sha(env / path) != digest:
            raise ValueError('native library mismatch: '+path)
    runtime = subprocess.check_output([PYTHON, '-c',
        'import highspy,pyscipopt,numpy,sys,platform; '
        'print(sys.version); print(platform.platform()); '
        'print(highspy.Highs().version()); print(pyscipopt.__version__); '
        'print(numpy.__version__); pyscipopt.Model().printVersion()'], text=True, timeout=20)
    save(work / 'reuse.json', dict(verified=True, baseline=BASELINE, inputs=identities,
         runtime=runtime, platform=platform.platform(), python=sys.version,
         historical_charges='Tickets 74/75 retained unchanged; reuse is a new charged setup action',
         excluded='All historical candidate/settings/check/solution/basis captures, including post-limit STANDMPS HiGHS; none copied or numerically reevaluated',
         new_installations=0, new_imports=0))
    print(runtime)


def inspect(work):
    # Diagnostic Flate stream extraction is intentionally labelled as such;
    # the retained PDF remains the assessable source of record.
    raw = (OLD / 'fourer-network-rows-api.pdf').read_bytes()
    chunks = []
    import re
    for match in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', raw, re.S):
        try:
            chunk = zlib.decompress(match[1]).decode('latin1')
        except (zlib.error, UnicodeError):
            continue
        if 'STAND' in chunk or 'refin' in chunk:
            chunks.append(chunk)
    (work / 'paper-streams.txt').write_text('\n'.join(chunks))
    shutil.copyfile(ROOT / 'docs/benchmarks/application-evidence-v1/netlib-readme.txt', work / 'netlib-readme.txt')
    left, right = [json.loads((work / (name+'-model.json')).read_text()) for name in ('standata', 'standmps')]
    common = []
    old_rows = dict(zip(left['row_names'], left['model']['rows']))
    for name, row in zip(right['row_names'], right['model']['rows']):
        if name in old_rows and row != old_rows[name]:
            common.append(dict(name=name, standata=old_rows[name], standmps=row))
    save(work / 'relationship-diagnostic.json', dict(changed_common_rows=common,
         added_rows=[dict(name=n, row=r) for n,r in zip(right['row_names'], right['model']['rows']) if n not in old_rows]))
    print(json.dumps(dict(changed_common_rows=len(common),
          paper_diagnostic_streams=len(chunks), diagnostic='No equivalence claim')))


def relationship(work):
    # The separate mapping auditor is independent of import and solver code.
    from audit_refinery_relationship import audit
    left, right = [json.loads((work / (name+'-model.json')).read_text())
                   for name in ('standata', 'standmps')]
    standata_rows = dict(zip(left['row_names'], left['model']['rows']))
    standmps_rows = dict(zip(right['row_names'], right['model']['rows']))
    mapping = {name:[[name,'1']] for name,row in standmps_rows.items() if name in standata_rows and standata_rows[name] == row}
    save(work / 'row-mapping.json', mapping)
    report = audit(left, right, mapping)
    additions, occupied, differences = [], set(), []
    for name,row in standmps_rows.items():
        if name in standata_rows:
            if name not in mapping:
                standata_cells, standmps_cells = dict(standata_rows[name]['a']), dict(row['a'])
                differences.append(dict(row=name, original_sides=[row['lower'],row['upper']],
                    coefficients=[dict(column=j, name=right['column_names'][j],
                         standata=standata_cells.get(j), standmps=standmps_cells.get(j))
                         for j in sorted(set(standata_cells)|set(standmps_cells)) if standata_cells.get(j) != standmps_cells.get(j)]))
            continue
        columns = [j for j,v in row['a']]
        if not (row['lower'] is not None and row['lower'] == row['upper'] and
                all(v == float(1).hex() for j,v in row['a']) and
                not occupied.intersection(columns) and
                all(right['model']['bounds'][j][0] is not None and
                    float.fromhex(right['model']['bounds'][j][0]) >= 0 for j in columns)):
            raise ValueError('added rows not disjoint nonnegative GUB equalities')
        occupied.update(columns)
        additions.append(dict(row=name, columns=columns, names=[right['column_names'][j] for j in columns],
                              coefficients=row['a'], lower=row['lower'], upper=row['upper']))
    report.update(mapping_sha256=sha(work / 'row-mapping.json'),
         mapping_auditor_sha256=sha(ROOT / 'scripts/audit_refinery_relationship.py'),
         imported_model_sha256={n:sha(work / (n+'-model.json')) for n in ('standata','standmps')},
         added_gub_rows=additions, changed_common_rows=differences,
         relationship='Identity map proves common unchanged rows only. Added disjoint GUB equalities are fully enumerated; one changed common coefficient remains unresolved.',
         complete_formulation_equivalence_established=False,
         original_selected_formulation='Unmodified STANDMPS, including the +1 coefficient. No sign correction or STANDATA substitution.',
         source_to_import='Separate fixed-field audits preserve every source coefficient, side, decimal rounding cell, name and default.',
         decimal_relationship='Changed coefficients are exact decimal -1/+1. Common source decimal token equality audited separately below; equality of rounded bits alone is not decimal equality.')
    # Compare exact decimal cells of the two saved original MPS files, independently
    # of the free-field importer. Keep this a relationship diagnostic, not a parser.
    from fractions import Fraction
    def cells(path):
        section, result = None, {}
        for line in path.read_text().splitlines():
            if not line or line.startswith('*'):
                continue
            if not line.startswith(' '):
                section = line.split()[0]
            elif section == 'COLUMNS':
                column = line[4:12].strip()
                for start,end in ((14,24),(39,49)):
                    row, text = line[start:start+8].strip(), line[end:end+12].strip()
                    if row:
                        key = (row,column)
                        if key in result:
                            raise ValueError('duplicate source cell')
                        result[key] = Fraction(text)
        return result
    standata_cells,standmps_cells = [cells(work / (name+'.mps')) for name in ('standata','standmps')]
    common_names = set(standata_rows)|{left['objective_row']}
    changes = [dict(row=r,column=c,standata=str(standata_cells.get((r,c),0)),standmps=str(standmps_cells.get((r,c),0)))
               for r,c in sorted(set(standata_cells)|set(standmps_cells)) if r in common_names and standata_cells.get((r,c),0) != standmps_cells.get((r,c),0)]
    report['exact_decimal_common_coefficient_differences'] = changes
    report['exact_decimal_common_coefficient_count'] = sum(r in common_names for r,c in set(standata_cells)|set(standmps_cells))
    save(work / 'relationship.json', report)
    print(json.dumps(dict(proved_rows=len(mapping), added_gub_rows=len(additions),
          changed_common_rows=differences, complete_formulation_equivalence_established=False)))


def publish(work):
    """Read saved receipts only; never re-import, solve or check a candidate."""
    store = work.parent
    ledger = json.loads(subprocess.check_output([sys.executable,
        str(ROOT / 'scripts/investigation_control.py'), 'status', str(store)], text=True))
    for tag,action in (('initial','reuse'),('relationship','relationship')):
        completed = [a for a in ledger['attempts'] if a['action'] == action and a['state'] == 'succeeded']
        if not completed:
            raise ValueError('missing successful source action: '+action)
        ordinal = completed[-1]['ordinal']
        expected = json.loads((store / f'captures/{ordinal:06d}.stdout').read_text().splitlines()[-1])['executed_source_sha256']
        sources = [Path(__file__), Path('/private/tmp/refinery-'+tag+'.py'),
                   ROOT / 'docs/benchmarks/refinery-application-v1/investigation/work' / ('executed-'+tag+'.py')]
        source = next((p for p in sources if p.is_file() and sha(p) == expected), None)
        if source is None:
            raise ValueError('executed source archive mismatch')
        shutil.copyfile(source, work / ('executed-'+tag+'.py'))
    saved_checks = [json.loads((work / ('standmps-'+r+'-check.json')).read_text()) for r in ('highs','scip')]
    candidates = [json.loads((work / ('standmps-'+r+'-candidate.json')).read_text()) for r in ('highs','scip')]
    models = [json.loads((work / (n+'-model.json')).read_text()) for n in ('standata','standmps')]
    payload = sum(m['logical_binary_payload_bytes'] for m in models)
    if payload > 16*1024**2:
        raise ValueError('administrative logical layout allowance exceeded')
    # Preserve all existing tracked solver, historical evidence and policy files.
    # Pending user ticket deletions/renames remain outside this work's authority.
    preserved = []
    names = subprocess.check_output(['git','ls-tree','-r','--name-only',BASELINE],cwd=ROOT,text=True).splitlines()
    for name in names:
        path = ROOT / name
        if not path.is_file():
            continue
        expected = hashlib.sha256(subprocess.check_output(['git','show',BASELINE+':'+name],cwd=ROOT)).hexdigest()
        if sha(path) != expected:
            raise ValueError('historical authority changed: '+name)
        preserved.append(dict(path=name,sha256=expected))
    pending_captures = {store / f"captures/{a['ordinal']:06d}.{stream}"
                        for a in ledger['attempts'] if a['completed'] is None
                        for stream in ('stdout','stderr')}
    paths = sorted(p for p in store.rglob('*') if p.is_file() and
                   p.name != 'ledger.sqlite3' and p not in pending_captures)
    encoded = sum(p.stat().st_size for p in paths)
    if encoded + 1024**2 > 128*1024**2:
        raise ValueError('administrative encoded storage allowance exceeded')
    attempts = ledger['attempts']
    costs = dict(attempts_before_publication_completion=len(attempts),
        charged_units_including_pending_publication=sum(a['units'] for a in attempts),
        failures=sum(a['state']=='failed' for a in attempts),
        spans_seconds={str(a['ordinal']):a['completed']-a['reserved'] for a in attempts if a['completed'] is not None},
        arithmetic_wrapper_operations=sum(c['arithmetic_operations'] for c in saved_checks),
        checker_nested_elapsed_ns=sum(c['elapsed_ns'] for c in saved_checks),
        peak_operand_bits=max(c['peak_operand_bits'] for c in saved_checks),
        largest_logical_checker_workspace_bytes=max(c['logical_workspace_reservation_bytes'] for c in saved_checks),
        logical_models_bytes=payload, encoded_store_files_before_report_excluding_live_database=encoded,
        observed_reference_worker_peak_rss_bytes=max(c['observed_worker_peak_rss_bytes'] for c in candidates),
        observed_checker_peak_rss_bytes=max(c['observed_process_peak_rss_bytes'] for c in saved_checks),
        hard_process_memory_limit='Unavailable', simultaneous_process_tree_peak_memory='Unavailable',
        full_authoring_review_cpu_rss='Unavailable', new_imports_installs_builds=0,
        acquisition='Two attempts: DNS failure and separately admitted escalated 27836-byte success; no refunds',
        source_review='463.476 seconds reservation-to-completion, including authoring and permission wait; 900-second prose allowance but 300-second administrative timeout field. Discrepancy retained, no strict per-action compliance claim.',
        acquisition_reservation='Second reservation 309.889 seconds includes permission/coordination wait; measured transfer 0.702 seconds. Actual external timeout enforcement Unavailable.')
    save(work / 'publication.json', dict(ticket=77, result='Negative complete-example result',
        one_complete_documented_application_established=False, advance_ticket78=False,
        reason='Complete paper/STANDGUB/STANDMPS equivalence remains unresolved, including one sign difference; no missing corporate source data invented. Administrative timeout/prose mismatch also prevents strict per-action compliance claim.',
        checked_packets=[{k:c[k] for k in ('reference','returned_status','usable_approximate_optimal_candidate',
            'exactly_valid_optimal_witness','primal_objective_float','formal_dual_objective_float',
            'max_primal_violation','max_sign_violation','max_stationarity_residual','signed_gap')} for c in saved_checks],
        costs=costs, preserved_authorities=preserved,
        artifacts=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),encoded_bytes=p.stat().st_size) for p in paths],
        exclusions='Manifest excludes itself, its still-open stdout/stderr, live database and subsequent closure snapshot. Final ledger supplies completed publication cost.',
        retained=dict(policy='combined-comparison-rounded-v1',backend='provisional faer 0.24.4',eta_cap=8,
                      lp_engine_planning='Blocked',tickets79_through83='Inapplicable',owned_constructor_calls=0)))
    print(json.dumps(dict(result='Negative',checked_approximate_packets=2,exact_witnesses=0,costs=costs,
                          preserved_authorities=len(preserved))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('plan', 'reuse', 'inspect', 'relationship', 'publish'))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    started = time.monotonic_ns()
    if args.action == 'plan':
        print(json.dumps(declaration(args.output), indent=2))
        return
    globals()[args.action](args.output)
    print(json.dumps(dict(action=args.action, elapsed_ns=time.monotonic_ns()-started,
          observed_process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
          executed_source_sha256=sha(__file__))))


if __name__ == '__main__':
    main()
