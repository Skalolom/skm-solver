#!/usr/bin/env python3
"""Package closed ticket-75 evidence; does not import/solve/check any LP.

Read existing receipts only. This publication operation cannot reopen slots.
The manifest excludes itself; all evidence and executed script versions are
identified individually. Historical authorities are compared with git HEAD.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/documented-application-v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((OUT / name).read_text())


if __name__ == '__main__':
    started = time.monotonic_ns()
    work = [json.loads(s) for s in (OUT / 'work.jsonl').read_text().splitlines()]
    transport = [json.loads(s) for s in (OUT / 'transport.jsonl').read_text().splitlines()]
    checks = [read(p.name) for p in sorted(OUT.glob('*-check.json'))]
    imports = [read(p.name) for p in sorted(OUT.glob('stand*-model.json'))]
    candidates = [read(p.name) for p in sorted(OUT.glob('*-candidate.json'))]
    scripts = [ROOT / 'scripts' / name for name in (
        'documented_application.py', 'audit_documented_application.py',
        'run_documented_references.py', 'check_documented_application.py',
        'record_documented_work.py', 'acquire_documented_application.py',
        'summarize_documented_application.py', 'test_documented_application.py',
        'acquire_application_evidence.py', 'run_application_references.py',
        'check_application_candidates.py')]
    dependencies = [ROOT / 'docs/benchmarks/application-evidence-v1' / name for name in (
        'reference-identity.json', 'artifacts.json', 'setup.jsonl', 'netlib-readme.txt',
        'afiro-scip-candidate.json', 'adlittle-scip-candidate.json', 'candidate-checks.json')]
    files = sorted([p for p in OUT.iterdir() if p.is_file()]+scripts+dependencies+
                   [ROOT / 'docs/benchmarks/documented-application-v1-plan.md'])
    artifacts = [dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=sha(p)) for p in files]
    # Only read tracked authorities that this ticket promises to preserve.
    # Pending user ticket renames and unrelated staged files are outside scope.
    tracked = subprocess.check_output(['git', 'ls-files', 'src', 'scripts', 'Cargo.toml',
                                      'Cargo.lock', 'docs', '.scratch/sparse-milp-solver/spec.md',
                                      '.scratch/sparse-milp-solver/issues/73-*',
                                      '.scratch/sparse-milp-solver/issues/74-establish-*'],
                                     cwd=ROOT, text=True).splitlines()
    preserved = []
    baseline_paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only',
                                               'b7d2ef25b896d269644fc56cd927b76635573d82'],
                                              cwd=ROOT, text=True).splitlines()
    original_paths = set(baseline_paths)
    for name in tracked:
        if name not in original_paths:
            continue
        p = ROOT / name
        if not p.is_file():
            continue
        original = subprocess.check_output(['git', 'show', 'b7d2ef25b896d269644fc56cd927b76635573d82:'+name], cwd=ROOT)
        digest = hashlib.sha256(original).hexdigest()
        assert sha(p) == digest, 'historical authority changed: '+name
        preserved.append(dict(path=name, sha256=digest))
    totals = {category:dict(attempts=sum(r['category'] == category for r in work),
                           elapsed_ns=sum(r['elapsed_ns'] for r in work if r['category'] == category))
              for category in ('import', 'audit', 'solve', 'check')}
    value = dict(ticket=75, result='Negative', advance_ticket76=False,
                 baseline='b7d2ef25b896d269644fc56cd927b76635573d82',
                 closure=read('closure.json'), discovery_calls=len(read('source-discovery.json')['calls']),
                 transport=dict(attempts=len(transport),
                                bytes_received=sum(r['bytes_received'] for r in transport),
                                elapsed_ns=sum(r['elapsed_ns'] for r in transport)),
                 subprocess_work=totals,
                 models=[dict(name=r['model_name'], rows=len(r['model']['rows']),
                              columns=len(r['model']['c']),
                              nonzeros=sum(len(row['a']) for row in r['model']['rows']),
                              logical_binary_payload_bytes=r['logical_binary_payload_bytes'],
                              import_elapsed_ns=r['import_elapsed_ns']) for r in imports],
                 checked_packets=[dict(model=r['model'], reference=r['reference'],
                                       usable_approximate=r['usable_approximate_optimal_candidate'],
                                       exactly_valid=r['exactly_valid_optimal_witness']) for r in checks],
                 costs=dict(charged_rational_operations=sum(r['arithmetic_operations'] for r in checks),
                            candidate_check_elapsed_ns=sum(r['elapsed_ns'] for r in checks),
                            peak_operand_bits=max(r['peak_operand_bits'] for r in checks),
                            max_logical_checker_reservation_bytes=max(r['logical_workspace_reservation_bytes'] for r in checks),
                            reference_worker_peak_rss_bytes=max(r['observed_worker_peak_rss_bytes'] for r in candidates),
                            new_directory_encoded_bytes=sum(p.stat().st_size for p in OUT.iterdir() if p.is_file()),
                            full_manifest_payload_bytes=sum(r['bytes'] for r in artifacts),
                            hard_process_tree_memory_limit='Unavailable',
                            full_authoring_cpu_rss='Unavailable',
                            setup_install_build_attempts=0,
                            setup='Reused ticket-74 environment/wheels after digest/runtime checks; old setup costs retained',
                            publication_elapsed_before_serialization_ns=time.monotonic_ns()-started),
                 preserved_authorities=preserved, artifacts=artifacts,
                 retained=dict(policy='combined-comparison-rounded-v1', backend='faer 0.24.4 provisional',
                               eta_cap=8, lp_engine_planning='Blocked', operational_changes=0,
                               owned_constructor_calls=0, new_supported_basis_answers=0))
    destination = ROOT / 'docs/benchmarks/documented-application-v1.json'
    destination.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')
    print(json.dumps({k:value[k] for k in ('result', 'discovery_calls', 'transport', 'subprocess_work', 'costs')}))
