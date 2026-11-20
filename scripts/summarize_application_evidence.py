#!/usr/bin/env python3
"""Package the closed ticket-74 attempt without imports, solves or new checks."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'


def read(name):
    return json.loads((OUT / name).read_text())


def lines(name):
    return [json.loads(line) for line in (OUT / name).read_text().splitlines()]


if __name__ == '__main__':
    transport, setup, solves = [lines(name+'.jsonl') for name in ('transport', 'setup', 'solves')]
    checks, imports, audits = [read(name+'.json') for name in ('candidate-checks', 'imports', 'import-audits')]
    manifest = {str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                for p in sorted(OUT.iterdir()) if p.is_file()}
    for p in [ROOT / 'docs/benchmarks/application-evidence-v1-plan.md',
              *[ROOT / 'scripts' / (s+'.py') for s in ('acquire_application_evidence', 'setup_application_references',
                 'import_application_models', 'audit_application_imports', 'run_application_references',
                 'check_application_candidates', 'summarize_application_evidence')]]:
        manifest[str(p.relative_to(ROOT))] = dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    result = dict(
        version='application-evidence-v1', ticket=74, base='e191424',
        investigation=dict(start_utc='2026-11-20T08:54:21Z', stop_utc='2026-11-20T09:03:16Z',
                           enclosing_seconds=535, limit_seconds=3600, closed=True),
        decision='Negative: representative application cohort with usable candidate information not established',
        decisive_limitations=['Originating operational uses and maintainer-workload relevance not established for any screened model',
                              'General two-sided-row/variable-bound coverage not established',
                              'SCIP AFIRO and ADLITTLE raw dual captures fail original-model numerical checks'],
        advance_ticket75=False, original_chain_tickets76_to78='Inapplicable; not reopened',
        retained=dict(policy='combined-comparison-rounded-v1', backend='faer 0.24.4 provisional', eta_cap=8,
                      lp_engine_planning='Blocked', operational_changes=0, new_basis_answers=0,
                      construction_calls=0, historical_declines_resolved=0),
        costs=dict(
            source_discovery_invocations=read('source-discovery.json')['new_web_invocations'],
            transport_attempts=len(transport), transport_failures=sum('error' in r for r in transport),
            transport_bytes_received=sum(r['bytes_received'] for r in transport),
            transport_elapsed_ns=sum(r['elapsed_ns'] for r in transport),
            setup_subprocesses=len(setup), setup_install_build_attempts=1,
            setup_elapsed_ns=sum(r['elapsed_ns'] for r in setup),
            reference_invocations=len(solves), failed_reference_invocations=sum(r['exit_code'] != 0 for r in solves),
            reference_enclosing_ns=sum(r['elapsed_ns'] for r in solves),
            import_elapsed_ns=sum(r['elapsed_ns'] for r in imports),
            import_audit_elapsed_ns=sum(r['elapsed_ns'] for r in audits),
            candidate_check_elapsed_ns=sum(r['elapsed_ns'] for r in checks),
            charged_candidate_arithmetic_operations=sum(r['arithmetic_operations'] for r in checks),
            candidate_check_failures=sum(not r['usable_approximate_optimal_candidate'] for r in checks),
            total_failed_transport_setup_solve_candidate_actions=sum('error' in r for r in transport)+sum(r['exit_code'] != 0 for r in setup+solves)+sum(not r['usable_approximate_optimal_candidate'] for r in checks),
            discarded_setup_selection='Python 3.14 / NumPy 2.3.5 metadata selection; no compatible highspy wheel, no install attempted',
            encoded_evidence_payload_bytes=sum(r['bytes'] for r in manifest.values()),
            logical_model_binary_payload_bytes=sum(r['logical_binary_payload_bytes'] for r in imports),
            max_logical_checker_reservation_bytes=max(r['logical_workspace_reservation_bytes'] for r in checks),
            observed_reference_peak_rss_bytes=max(read(f'{n}-{s}-candidate.json')['observed_worker_peak_rss_bytes']
                                                  for n in ('afiro','adlittle','sc50b') for s in ('highs','scip')),
            hard_process_tree_memory_limit='Unavailable', backend_fill='Unavailable',
            aggregate_process_tree_peak_rss='Unavailable', environment_inspection_elapsed='Unavailable',
            source_discovery_cpu_rss_bytes_elapsed='Unavailable',
            full_authoring_review_cpu_rss='Unavailable',
            hard_arithmetic_instruction_bound='Unavailable; charged rational wrapper operations exclude parsing/gcd internals/comparisons outside wrappers',
            historical_input_acquisition='Not recharged or erased: ticket 73 acquisition logs remain authoritative'),
        per_model=[dict(name=n, import_receipt=next(r for r in imports if r['name']==n),
                        candidate_checks=[r for r in checks if r['model']==n],
                        encoded_model_outputs_bytes=sum(p.stat().st_size for p in OUT.glob(n+'*') if p.is_file()),
                        originating_use='Unavailable', intended_use='Nominal sparse LP construction screening; Optimal candidate request',
                        application_representative=False)
                   for n in ('afiro','adlittle','sc50b')],
        deviations=['NumPy 2.3.5 metadata fetched before compatible interpreter selection; retained and charged. NumPy not pinned by the plan; final dependency frozen at 2.0.2 before install.',
                    'No end-to-end hard process-memory or whole investigation OS supervisor. The declared investigation/byte/operation ceilings are observed administrative limits unless specific enforcement is demonstrated.',
                    '512-bit checker workspace reservation is checked after the pass; observed peak <=194 bits. It is not a preallocation hard-memory guarantee. The declared 65536-bit operand ceiling is checked by the arithmetic wrapper.'],
        artifacts=manifest)
    assert result['costs']['transport_attempts'] <= 16
    assert result['costs']['transport_bytes_received'] <= 128*1024**2
    assert result['costs']['encoded_evidence_payload_bytes'] <= 256*1024**2
    assert result['costs']['total_failed_transport_setup_solve_candidate_actions'] <= 12
    assert len(solves) == len(checks) == 6 and len(imports) == len(audits) == 3
    target = ROOT / 'docs/benchmarks/application-evidence-v1.json'
    target.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps(result['costs'], indent=2))
