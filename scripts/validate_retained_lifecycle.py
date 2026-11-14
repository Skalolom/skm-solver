#!/usr/bin/env python3
"""Ticket 55: audit the exact ticket-54 retained changing-basis lifecycle.

Offline validation only. Archived supplied inputs remain authoritative; no
operational policy, frozen predecessor or numerical allowance is changed.
"""
import argparse
import collections
import hashlib
import json
import pathlib

from challenge_selected_policy import ROOT, POLICY, read_lines, sha
from evaluate_readiness import decode
from evaluate_revised_lifecycle import ProofAudit, entry_dict
from evaluate_sparse_safeguards import fields
from freeze_retained_readiness import FROZEN, DIFFERENCE_FIELDS, verify_frozen

VERSION = 'retained-changing-basis-validation-v1'
LIFECYCLE = ROOT/'docs/benchmarks/selected-changing-basis-inventory-v1.json'


def audit_transactions(lines):
    """Check actual commits and continuation without a capture/fixture hash.

    Independent rational readiness checks apply to every usable basis, even
    when no RHS returns an answer. Full answer, enclosure, confidence and work
    mathematics are checked separately by evaluate_adopted_lifecycle.
    """
    records = collections.defaultdict(dict)
    prefixes = ('S_SESSION', 'S_MATRIX', 'S_COLUMN', 'S_EVENT', 'S_REQUEST', 'S_END', 'P_STORAGE')
    for line in lines:
        prefix = line.split(' ', 1)[0]
        if prefix not in prefixes:
            continue
        row = fields(line)
        key = row['case'] if prefix in ('S_SESSION', 'S_END') else (
            row['case'], int(row['revision' if prefix == 'S_MATRIX' else 'op']))
        assert key not in records[prefix], ('duplicate transaction evidence', prefix, key)
        records[prefix][key] = row
    sessions, matrices, columns, events, requests, ends, storage = (records[p] for p in prefixes)
    assert sessions and sessions.keys() == ends.keys()
    expected = {(name, op) for name in sessions for op in range(int(ends[name]['ops']))}
    assert events.keys() == storage.keys() == expected
    assert columns.keys() == {key for key, e in events.items() if e['kind'] == 'replace'}
    assert requests.keys() == {key for key, e in events.items() if e['kind'] == 'solve'}
    used_matrices = set()
    proofs = set()
    counts, continuations, triggers = (collections.Counter() for _ in range(3))
    directions = collections.Counter()
    for name, session in sessions.items():
        revision = updates = 0
        ready = False
        identity = None
        failures = set()
        actual = entry_dict(matrices[name, 0])
        n, cap, budget = (int(session[f]) for f in ('n', 'cap', 'budget'))
        assert 0 < cap <= 8 and 0 <= budget <= 3
        assert 0 < float(session['forward_limit']) <= 1e-10
        assert 0 <= float(session['backward_limit']) <= 1e-12
        for op in range(int(ends[name]['ops'])):
            key = name, op
            e, stored = events[key], storage[key]
            kind, status = e['kind'], e['outcome']
            assert kind in ('factor', 'replace', 'solve') and (kind == 'factor') == (op == 0)
            assert status in ('Accepted', 'NumericalFailure', 'Unavailable')
            assert int(e['previous']) == revision and int(e['before']) == updates
            assert 0 <= int(e['raw']) <= (0 if kind == 'factor' else 1 if kind == 'replace' else budget+4)
            assert 0 <= int(e['corrections']) <= (budget if kind == 'solve' else 0)
            assert 0 <= int(e['refactors']) <= (0 if kind == 'factor' else 1)
            assert 0 <= int(e['lu']) <= (1 if kind == 'factor' else int(e['refactors']))
            assert e['exhaustive'] == '0'
            for field, limit in (('orderings', 2), ('checks', 132), ('passes', 128)):
                assert 0 <= int(e[field]) <= (0 if kind == 'solve' else limit)
            proof = tuple(e[f] for f in ('order', 'proof_rows', 'proof_columns'))
            if kind == 'factor':
                assert status != 'Unavailable'
                ready = status == 'Accepted'
            else:
                assert (status == 'Unavailable') == (not ready)
            if kind == 'replace' and status == 'Accepted':
                column = columns[key]
                position = int(column['position'])
                rows, values = column['rows'].split(','), decode(column['values'])
                assert 0 <= position < n and len(rows) == len(values)
                assert len(set(rows)) == len(rows) and all(0 <= int(i) < n for i in rows)
                actual = {ij: v for ij, v in actual.items() if ij[1] != position}
                actual.update({(int(i), position): v for i, v in zip(rows, values) if v})
                revision += 1
            if kind != 'replace' or status != 'Accepted':
                if op:
                    assert proof == identity, 'request or rejection changed reusable proof'
            if status == 'Accepted':
                if kind == 'replace':
                    updates = 0 if e['refactors'] == '1' else updates+1
                elif kind == 'solve' and e['refactors'] == '1':
                    updates = 0
            assert int(e['revision']) == revision and int(e['after']) == updates
            assert 0 <= updates < cap
            matrix = matrices[name, revision]
            used_matrices.add((name, revision))
            assert entry_dict(matrix) == actual, 'actual column commit/rollback mismatch'
            assert stored['stored'] == str(ready).lower()
            assert int(stored['updates']) == updates
            assert int(stored['eta_entries']) == n*updates
            assert int(stored['eta_payload_bytes']) == 8*n*updates
            if ready:
                assert int(stored['nnz']) == len(actual)
                signature = matrix['entries'], proof
                if signature not in proofs:
                    assert all(ProofAudit(matrix, e, session).proofs.values()), 'wrong-basis readiness'
                    proofs.add(signature)
            else:
                assert proof == ('none', 'none', 'none')
                assert all(stored[f] == '0' for f in ('original_bytes', 'scaled_bytes', 'nnz'))
            if kind == 'solve':
                request = requests[key]
                assert request['direction'] in ('Normal', 'Transpose')
                assert (request['values'] != 'none') == (status == 'Accepted')
                directions[request['direction']+'|'+status] += 1
                if status == 'Accepted':
                    for failure in failures:
                        continuations[failure+'|'+request['direction']] += 1
            if status != 'Accepted':
                failures.add(kind)
            identity = proof
            counts[kind+'|'+status] += 1
            triggers[kind+'|'+status+'|'+e['trigger']] += 1
        assert ends[name]['revision'] == str(revision) and ends[name]['updates'] == str(updates)
    assert matrices.keys() == used_matrices, 'orphan actual basis revision'
    return dict(sessions=len(sessions), events=len(events),
                counts=dict(sorted(counts.items())), directions=dict(sorted(directions.items())),
                continuation_answers=dict(sorted(continuations.items())), triggers=dict(sorted(triggers.items())))


def replay():
    from evaluate_adopted_lifecycle import evaluate
    from freeze_retained_readiness import SELECTED
    frozen = json.loads(FROZEN.read_text())
    verify_frozen(frozen)
    prior = json.loads(LIFECYCLE.read_text())
    selected = json.loads((ROOT/SELECTED).read_text())
    assert prior['selected_policy'] == frozen['selected_policy'] == POLICY
    assert prior['binary_sha256'] == frozen['binary_sha256']
    for path, digest in prior['source_sha256'].items():
        assert frozen['source_sha256'][path] == digest == sha(ROOT/path)
    capture = prior['captures']['lifecycle']
    lines = read_lines(ROOT/capture['path'])
    assert sha(ROOT/capture['path']) == capture['sha256']
    assert hashlib.sha256(''.join(lines).encode()).hexdigest() == capture['decoded_sha256']
    # Existing immutable fixture/provenance guards and full independent rational
    # mathematics stay enabled. This is a fresh audit, not copied audit results.
    result = evaluate(lines)
    stable = {field: result[field] for field in prior['unchanged_predecessor_audit_fields']}
    assert stable == selected['summary']['lifecycle'], 'changed ticket-54 lifecycle authority'
    assert stable == {field: prior['audit'][field] for field in stable}
    transactions = audit_transactions(lines)
    assert transactions['events'] == stable['events'] and transactions['sessions'] == stable['sessions']
    assert all(transactions['continuation_answers'][kind+'|'+direction] > 0
               for kind in ('replace', 'solve') for direction in ('Normal', 'Transpose'))
    for trigger in ('Some(UpdateLimit)', 'Some(ReplacementCheck)'):
        assert transactions['triggers']['replace|Accepted|'+trigger] > 0
    assert transactions['triggers']['solve|Accepted|Some(SolveCheck)'] > 0
    return dict(version=VERSION, selected_policy=POLICY,
                review_base='e3fe81f475baf383ef388ce9bfe02f919f0fe755',
                frozen_readiness_sha256=sha(FROZEN), lifecycle_inventory_sha256=sha(LIFECYCLE),
                verifier_sha256={path: sha(ROOT/path) for path in (
                    'scripts/validate_retained_lifecycle.py', 'scripts/test_retained_lifecycle.py')},
                source_sha256=frozen['source_sha256'], binary_sha256=frozen['binary_sha256'],
                operational_contract=frozen['operational_contract'], capture=capture,
                differences_from_ticket54={field: [] for field in DIFFERENCE_FIELDS},
                numerical_corrections=[], affected_original_cases=[],
                ticket56_original_challenge_preserved=True,
                operational_additions=0, operational_losses=0, lp_engine_planning=False,
                evidence_boundary='Fresh offline audits of source-matching archived actual lifecycle inputs; no new operational run, timing study or equivalent full/eta comparison',
                audit=stable, transactions=transactions,
                retained_exclusions=prior['retained_exclusions'],
                handoff='Ticket 56 challenges the original frozen target. Any correction needs a distinct identity and replay of all affected independent actual inputs in both directions before ticket 57 assesses the changed lifecycle. Faer remains provisional; eta cap 8 experimental; no LP-engine planning permission.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=pathlib.Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    assert __debug__, 'run without -O; evidence checks require assertions'
    result = replay()
    if args.verify:
        assert json.loads(args.output.read_text()) == result, 'changed retained lifecycle replay'
    else:
        args.output.write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print('RETAINED_LIFECYCLE_PASS', result['transactions'])


if __name__ == '__main__':
    main()
