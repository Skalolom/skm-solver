#!/usr/bin/env python3
"""Ticket 54: freeze and replay retained readiness after a negative selection.

This is an offline evidence boundary, not a new operational acceptance policy.
Historical exact guards and mathematical auditors remain unchanged.
"""
import argparse
import collections
import hashlib
import json
import pathlib

from challenge_selected_policy import ROOT, POLICY, read_lines, sha
from evaluate_sparse_safeguards import fields

VERSION = 'retained-readiness-handoff-v1'
BASE = 'a22249671ad3b763d390b39283f00d34b1c91054'
SELECTED = 'docs/benchmarks/selected-policy-challenge-inventory-v1.json'
PREDECESSOR = 'docs/benchmarks/sparse-action-challenge-inventory-v1.json'
FROZEN = ROOT/'docs/benchmarks/retained-readiness-frozen-v1.json'
DIFFERENCE_FIELDS = ('acceptance', 'confidence', 'arithmetic', 'representations',
                     'transformations', 'mappings', 'configuration', 'budgets',
                     'source', 'build', 'supported_domain')


def verify_selection(selected, predecessor):
    """Reject adoption, budget changes or invented affected-case exemptions."""
    for record in (selected, predecessor):
        assert record['selected_policy'] == POLICY
        assert record['operational_additions'] == record['operational_losses'] == 0
        assert record['lp_engine_planning'] is False
        assert record['numerical_corrections'] == record['lifecycle_changes'] == []
    assert predecessor['verdict'] == 'RejectGeneralAdoptionRetainBaseline'
    assert predecessor['source_changes'] == predecessor['integration_affected_inputs'] == []
    assert selected['affected_replay'] == []
    assert predecessor['binary_sha256'] == selected['binary_sha256']
    summary = predecessor['summary']
    assert summary['inaccurate_support'] == summary['invalid_bounds'] == 0
    assert len(summary['original_206_declines_remaining']) == 206
    assert summary['original_206_declines_resolved'] == []
    return {field: [] for field in DIFFERENCE_FIELDS}


def audit_reuse(lines):
    """Check actual fixed-basis proof identity and failed-request continuation.

    Used after the full original-system auditors in replay(). Deliberate
    corruption tests can call this seam without relying on a file hash.
    """
    records = collections.defaultdict(dict)
    for line in lines:
        prefix = line.split(' ', 1)[0]
        if prefix not in ('S_SESSION', 'S_MATRIX', 'S_EVENT', 'S_REQUEST', 'S_END', 'P_STORAGE'):
            continue
        row = fields(line)
        key = (row['case'], int(row['op'])) if prefix in ('S_EVENT', 'S_REQUEST', 'P_STORAGE') else row['case']
        assert key not in records[prefix], ('duplicate readiness evidence', prefix, key)
        records[prefix][key] = row
    sessions, matrices, events, requests, ends, storage = (
        records[p] for p in ('S_SESSION', 'S_MATRIX', 'S_EVENT', 'S_REQUEST', 'S_END', 'P_STORAGE'))
    assert sessions and sessions.keys() == matrices.keys() == ends.keys()
    expected = {(name, op) for name in sessions for op in range(int(ends[name]['ops']))}
    assert events.keys() == storage.keys() == expected
    assert requests.keys() == {key for key in expected if key[1] != 0}
    counts = collections.Counter()
    directional = collections.Counter()
    for name, session in sessions.items():
        assert session['broad'] == session['zero'] == session['rounded_rhs'] == 'true'
        assert session['cap'] == '8'
        initial = events[name, 0]
        ready = initial['outcome'] == 'Accepted'
        assert initial['kind'] == 'factor' and initial['raw'] == '0'
        assert initial['outcome'] in ('Accepted', 'NumericalFailure')
        assert 0 <= int(initial['lu']) <= 1
        budget = int(session['budget'])
        assert 0 <= budget <= 3
        assert 0 <= float(session['forward_limit']) <= 1e-10
        if float(session['forward_limit']) == 0:
            assert not ready and initial['lu'] == '0', 'invalid zero forward exposes readiness'
        assert 0 <= float(session['backward_limit']) <= 1e-12
        identity = tuple(initial[f] for f in ('order', 'proof_rows', 'proof_columns'))
        accepted = 0
        failed = False
        for op in range(int(ends[name]['ops'])):
            e, stored = events[name, op], storage[name, op]
            assert all(e[f] == '0' for f in ('previous', 'revision', 'before', 'after', 'exhaustive'))
            assert stored['stored'] == str(ready).lower()
            assert all(stored[f] == '0' for f in ('eta_entries', 'eta_payload_bytes', 'updates'))
            if not op:
                continue
            r = requests[name, op]
            assert e['kind'] == 'solve' and r['direction'] in ('Normal', 'Transpose')
            assert all(e[f] == '0' for f in ('checks', 'passes', 'orderings'))
            assert 0 <= int(e['raw']) <= budget+4
            assert 0 <= int(e['corrections']) <= budget
            assert 0 <= int(e['lu']) <= int(e['refactors']) <= 1
            if ready:
                assert tuple(e[f] for f in ('order', 'proof_rows', 'proof_columns')) == identity, 'changed reusable proof'
                assert e['outcome'] in ('Accepted', 'NumericalFailure')
            else:
                assert e['outcome'] == 'Unavailable' and e['raw'] == e['lu'] == '0'
            success = e['outcome'] == 'Accepted'
            assert success == (r['values'] != 'none')
            if success:
                accepted += 1
                counts['answers_after_failed_request'] += failed
            else:
                failed = True
            directional[r['direction']+'|'+e['outcome']] += 1
        counts['accepted_initializations' if ready else 'refused_initializations'] += 1
        counts['accepted_initializations_without_answer'] += ready and not accepted
    return dict(sessions=len(sessions), requests=len(requests), counts=dict(sorted(counts.items())),
                directions=dict(sorted(directional.items())))


def snapshot():
    from challenge_sparse_action import frozen_identity
    from challenge_selected_policy import frozen_target
    frozen_identity()
    frozen_target()
    selected = json.loads((ROOT/SELECTED).read_text())
    predecessor = json.loads((ROOT/PREDECESSOR).read_text())
    differences = verify_selection(selected, predecessor)
    pins = {SELECTED: sha(ROOT/SELECTED), PREDECESSOR: sha(ROOT/PREDECESSOR)}
    for record in (selected, predecessor):
        for group in ('source_sha256', 'challenger_source_sha256', 'predecessor_sha256', 'publication_sha256'):
            for path, expected in record.get(group, {}).items():
                assert sha(ROOT/path) == expected, ('changed predecessor', path)
                assert path not in pins or pins[path] == expected
                pins[path] = expected
    for path in ('docs/reusable-basis-readiness.md', 'docs/input-uncertainty-contract.md',
                 '.scratch/sparse-milp-solver/spec.md', 'docs/adr/0003-use-sparse-revised-simplex.md',
                 'docs/adr/0008-start-with-eta-basis-updates.md',
                 'scripts/freeze_retained_readiness.py', 'scripts/test_retained_readiness.py'):
        pins[path] = sha(ROOT/path)
    captures = {**{'selected-'+k: v for k, v in selected['captures'].items()},
                **{'predecessor-'+k: v for k, v in predecessor['captures'].items()}}
    for row in captures.values():
        assert sha(ROOT/row['path']) == row['sha256']
        assert hashlib.sha256(''.join(read_lines(ROOT/row['path'])).encode()).hexdigest() == row['decoded_sha256']
    frozen = dict(version=VERSION, review_base=BASE, selected_policy=POLICY,
                  source_sha256=selected['source_sha256'], pins_sha256=pins, captures=captures,
                  binary_sha256=selected['binary_sha256'],
                  metadata=json.loads((ROOT/'docs/benchmarks/selected-readiness-inventory-v1.json').read_text())['metadata'],
                  operational_contract=selected['operational_contract'],
                  retained_actual_inputs=selected['retained_actual_inputs'],
                  additional_actual_inputs=selected['additional_actual_inputs'],
                  differences_from_ticket53=differences, affected_original_cases=[],
                  operational_additions=0, operational_losses=0, lp_engine_planning=False,
                  evidence_boundary='Source-matching archived actual inputs; fresh offline audits, no new operational run or benchmark',
                  handoff='Tickets 55 and 56: retain this exact source/build/contract and supplied-input authority; changes require a new identity and replay of all affected original cases in both directions.')
    return frozen


def verify_frozen(frozen):
    assert frozen == snapshot(), 'changed or incomplete frozen handoff'
    assert frozen['version'] == VERSION and frozen['review_base'] == BASE
    assert frozen['selected_policy'] == POLICY and frozen['lp_engine_planning'] is False
    assert frozen['operational_additions'] == frozen['operational_losses'] == 0
    selected = json.loads((ROOT/SELECTED).read_text())
    predecessor = json.loads((ROOT/PREDECESSOR).read_text())
    assert frozen['differences_from_ticket53'] == verify_selection(selected, predecessor)
    assert frozen['affected_original_cases'] == []
    for path, expected in frozen['pins_sha256'].items():
        assert sha(ROOT/path) == expected, ('changed readiness authority', path)
    for field in ('source_sha256', 'binary_sha256', 'operational_contract',
                  'retained_actual_inputs', 'additional_actual_inputs'):
        assert frozen[field] == selected[field], ('changed frozen contract/input', field)
    assert sha(ROOT/'target/release/skm-solver') == frozen['binary_sha256']
    for row in frozen['captures'].values():
        assert sha(ROOT/row['path']) == row['sha256']
        assert hashlib.sha256(''.join(read_lines(ROOT/row['path'])).encode()).hexdigest() == row['decoded_sha256']


def replay():
    from challenge_sparse_action import run as challenge
    frozen = json.loads(FROZEN.read_text())
    verify_frozen(frozen)
    # Strict predecessor replay repeats every original proposal/refusal and
    # independent bound/reference check, plus the full operational audit.
    predecessor = json.loads((ROOT/PREDECESSOR).read_text())
    research = challenge(ROOT/predecessor['captures']['challenge']['path'], verify=True)
    selected = json.loads((ROOT/SELECTED).read_text())
    # audit_baseline is already called by challenge(); don't reset or rerun the
    # audit just to return its deterministic, fully compared summary.
    baseline = json.loads(json.dumps(selected['summary']))
    for field in ('audit_ns', 'evaluator_ns'):
        baseline['retained'].pop(field)
    lines = read_lines(ROOT/selected['captures']['ordering']['path'])
    reuse = audit_reuse(lines)
    return dict(version=VERSION, frozen_sha256=sha(FROZEN), selected_policy=POLICY,
                verdict='RetainConditionalReadinessNoSuccessor', operational_additions=0,
                operational_losses=0, differences_from_ticket53=frozen['differences_from_ticket53'],
                affected_original_cases=[], lp_engine_planning=False, reuse=reuse,
                baseline=baseline, independently_replayed_research=research)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze', action='store_true')
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('output', nargs='?', type=pathlib.Path)
    args = parser.parse_args()
    assert __debug__, 'run without -O; evidence checks require assertions'
    if args.freeze:
        assert not args.verify and args.output is None
        assert not FROZEN.exists(), 'freeze exists; a change requires a distinct identity'
        FROZEN.write_text(json.dumps(snapshot(), sort_keys=True, indent=2)+'\n')
    else:
        assert args.output is not None, 'provide output JSON path'
        summary = replay()
        if args.verify:
            assert json.loads(args.output.read_text()) == summary, 'changed readiness replay'
        else:
            args.output.write_text(json.dumps(summary, sort_keys=True, indent=2)+'\n')
        print('RETAINED_READINESS_PASS', summary['reuse'])


if __name__ == '__main__':
    main()
