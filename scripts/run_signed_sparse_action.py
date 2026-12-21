#!/usr/bin/env python3
"""Ticket-52 complete actual-input replay and offline independent verification."""
import collections
import json
import lzma
import pathlib
import platform
import sys
import time

from run_signed_lu_defect import ROOT, ARCHIVE, sha, digest, load, requests
from signed_sparse_action import POLICY, certify
from evaluate_sparse_safeguards import fields
from evaluate_signed_sparse_action import check_answer
from historical_evidence import source_snapshot, verified_inventory, verify_files

VERSION = 'signed-sparse-action-study-v1'
UNION = 'combined-comparison-rounded-energy-ordered-lu-defect-sparse-action-v1'
PARENT = ROOT/'docs/benchmarks/planning-reassessment-inventory-v1.json'
# Parent digest from the ticket-52 signed sparse action inventory.
PARENT_SHA256 = 'ddce96a4ebf65c18cff5577335b3731e7f00483ced6c6765e96c5e92a4c3c404'
PREVIOUS = ROOT/'docs/benchmarks/signed-lu-defect-challenge-v1-2026-11-14.jsonl.xz'
SOURCE_NAMES = ['scripts/signed_sparse_action.py', 'scripts/evaluate_signed_sparse_action.py',
                'scripts/run_signed_sparse_action.py', 'scripts/test_signed_sparse_action.py']


def index_records(records, expected):
    seen = {}
    for row in records:
        key = row['cohort'], row['case'], row['op']
        assert key not in seen and key in expected, 'duplicate or unexpected input'
        assert row['input_sha256'] == expected[key], 'changed supplied bits'
        seen[key] = row
    assert seen.keys() == expected.keys(), 'missing supplied input'
    return seen


def supplied_inputs():
    parent = verified_inventory(PARENT, PARENT_SHA256)
    assert parent['selected_policy'] == 'combined-comparison-rounded-v1'
    assert parent['operational_additions'] == parent['operational_losses'] == 0
    assert parent['lp_engine_planning'] is False
    sources = source_snapshot(ROOT, parent['review_base'], parent['source_sha256'])
    verify_files(ROOT, parent['predecessor_sha256'], sources=sources)
    verify_files(ROOT, parent['publication_sha256'])
    previous_inventory = json.loads((ROOT/'docs/benchmarks/signed-lu-defect-challenge-inventory-v1.json').read_text())
    assert sha(PREVIOUS) == previous_inventory['artifact_sha256'][str(PREVIOUS.relative_to(ROOT))]
    with lzma.open(PREVIOUS, 'rt') as source:
        lines = list(map(json.loads, source))
    assert lines[-1]['summary'] == parent['research_summary']
    previous = {(r['case'], r['op']): r for r in lines if r.get('cohort') == 'retained'}
    inputs = []
    data = load()
    initial = {}
    with lzma.open(ARCHIVE, 'rt') as source:
        for line in source:
            if line.startswith('S_EVENT '):
                event = fields(line)
                if event['op'] == '0' and event['case'].startswith('r1/'):
                    initial[event['case']] = event['outcome']
    for key, a, b, x, prior, identity in requests(data):
        old = previous.pop(key)
        assert old['input_sha256'] == identity
        inputs.append(dict(cohort='retained', case=key[0], op=key[1], input_sha256=identity,
                           matrix=a, rhs=b, candidate=x, direction=prior['direction'],
                           limits=(float(prior['forward_limit']), float(prior['backward_limit'])),
                           raw_limit=int(data['S_SESSION'][key[0], 0]['budget'])+(4 if initial[key[0]] == 'Accepted' else 2) if key in data['S_REQUEST'] else 0,
                           correction_limit=int(data['S_SESSION'][key[0], 0]['budget']) if key in data['S_REQUEST'] else 0,
                           prior=old))
    assert not previous
    for old in lines:
        if old.get('cohort') != 'independent':
            continue
        s = dict(old['supplied'])
        s['matrix'] = [{int(j): v for j, v in r.items()} for r in s['matrix']]
        assert digest(s) == old['input_sha256']
        inputs.append(dict(cohort='independent', case=old['case'], op=old['op'],
                           input_sha256=old['input_sha256'], matrix=[{int(j): v for j, v in r.items()} for r in s['matrix']],
                           rhs=s['rhs'], candidate=s['candidate'], direction=s['direction'],
                           limits=tuple(s['limits']), raw_limit=1, correction_limit=0, prior=old))
    blockers = lines[-1]['summary']['accurate_retained_union_declines']
    assert len(inputs) == 2998 and len(blockers) == 206
    return inputs, blockers


def complete_work(supplied, result):
    old, w = supplied['prior']['work'], result['work']
    if supplied['cohort'] == 'retained':
        terms, limit = old['proof_terms'], old['proof_term_limit']
        slots = old['combined_proof_8byte_payload_ceiling']
        raw, corrections, fresh = (old[k] for k in ('numerical_raw_solves', 'numerical_corrections', 'numerical_fresh_attempts'))
    else:
        terms = limit = old['complete_term_limit']  # Prior proposal's complete reservation, including failure.
        slots = 8*old['complete_slot_limit']
        raw, corrections, fresh = old['numerical_raw_solves'], 0, old['numerical_factor_attempts']
    assert raw <= supplied['raw_limit'] and corrections <= supplied['correction_limit'] <= 3 and fresh <= 1
    return dict(proof_terms_or_prior_reserved=terms+w['terms'], proof_plus_driver_term_limit=limit+w['limit'],
                complete_payload_ceiling_bytes=slots+8*w['slot_limit'],
                new_terms=w['terms'], new_term_limit=w['limit'],
                new_slot_limit=w['slot_limit'], numerical_raw_solves=raw,
                numerical_corrections=corrections, numerical_fresh_attempts=fresh,
                numerical_solves_added=0, proof_proposals_added=1, applicable_raw_limit=supplied['raw_limit'],
                prior_complete_work=old)


def study(inputs):
    cache = {}
    for s in inputs:
        result = certify(s['matrix'], s['rhs'], s['candidate'], s['direction'], s['limits'])
        checked = check_answer(s['matrix'], s['rhs'], s['candidate'], s['direction'], s['limits'], result, cache)
        old = s['prior']
        assert checked['accuracy'] == old['checked']['accuracy']
        assert checked['reference'] == old['checked']['reference']
        previous = old['union'] if s['cohort'] == 'retained' else old['status'] == 'Supported'
        supported = result['status'] == 'Supported'
        yield dict(cohort=s['cohort'], case=s['case'], op=s['op'], input_sha256=s['input_sha256'],
                   direction=s['direction'], limits=s['limits'], previous_union=previous,
                   matrix_sha256=digest(s['matrix']), rhs_sha256=digest(s['rhs']),
                   candidate_sha256=digest(s['candidate']),
                   union=previous or supported, prior_proof_sha256=old.get('proof_sha256', digest(old.get('result'))),
                   result=result, checked=checked, work=complete_work(s, result),
                   confidence='Unavailable', source='Unknown')


def summarize(records, original_declines):
    counts, families, reasons, maxima = (collections.Counter() for _ in range(4))
    remaining, resolved = [], []
    original = {(r['case'], r['op']): r for r in original_declines}
    completed = 0
    additions, losses = 0, 0
    for row in records:
        r, c = row['result'], row['checked']
        counts[row['cohort'], r['status'], c['accuracy'], c['reference']] += 1
        families[row['cohort'], row['case'].split(':b', 1)[0], row['direction'], r['status'], c['accuracy']] += 1
        if 'reason' in r:
            reasons[row['cohort'], r['reason']] += 1
        completed += c['bound_checked']
        for k, v in row['work'].items():
            if isinstance(v, int):
                maxima[k] = max(maxima[k], v)
        additions += row['union'] and not row['previous_union']
        losses += row['previous_union'] and not row['union']
        key = row['case'], row['op']
        if row['cohort'] == 'retained' and key in original:
            identity = original.pop(key)
            assert identity['input_sha256'] == row['input_sha256']
            (resolved if row['union'] else remaining).append(identity)
    assert not original and len(remaining)+len(resolved) == 206
    return dict(version=VERSION, policy=POLICY, union=UNION, records=len(records),
                counts={'|'.join(k): v for k, v in sorted(counts.items())},
                families={'|'.join(k): v for k, v in sorted(families.items())},
                reasons={'|'.join(k): v for k, v in sorted(reasons.items())}, maxima=dict(maxima),
                independently_checked_bound_vectors=completed, inaccurate_support=0, invalid_bounds=0,
                research_additions=additions, research_losses=losses,
                original_206_declines_resolved=resolved, original_206_declines_remaining=remaining,
                selected_policy='combined-comparison-rounded-v1', operational_additions=0, operational_losses=0,
                verdict='NoGeneralSuccessorJustified', lp_engine_planning=False)


def run(path, verify=False):
    assert __debug__, 'run without -O'
    assert (sys.float_info.radix, sys.float_info.mant_dig) == (2, 53)
    inputs, declines = supplied_inputs()
    metadata = dict(version=VERSION, policy=POLICY, union=UNION, operational=False,
                    parent_sha256=sha(PARENT), prior_capture_sha256=sha(PREVIOUS),
                    source_sha256={name: sha(ROOT/name) for name in SOURCE_NAMES},
                    python=sys.version, executable_sha256=sha(pathlib.Path(sys.executable)),
                    platform=platform.platform(), numerical_candidates='unchanged retained actual bits',
                    numerical_solves_added=0, exact_references='offline only',
                    source_confidence='Unknown / Unavailable',
                    proposal_products=16, sparse_row_cap=32)
    start = time.perf_counter()
    records = []
    for i, row in enumerate(study(inputs), 1):
        records.append(row)
        if i % 250 == 0:
            print(f'checked {i}/{len(inputs)}', file=sys.stderr, flush=True)
    expected = {(r['cohort'], r['case'], r['op']): r['input_sha256'] for r in inputs}
    index_records(records, expected)
    summary = summarize(records, declines)
    if verify:
        with lzma.open(path, 'rt') as source:
            assert json.loads(next(source)) == dict(metadata=metadata), 'changed study identity'
            for row in records:
                assert json.loads(next(source)) == json.loads(json.dumps(row)), 'changed proof, failure or resource record'
            assert json.loads(next(source)) == dict(summary=summary), 'changed summary'
            assert not source.read(), 'trailing evidence'
    else:
        with lzma.open(path, 'wt') as target:
            for row in [dict(metadata=metadata), *records, dict(summary=summary)]:
                target.write(json.dumps(row, sort_keys=True, allow_nan=False)+'\n')
    print(json.dumps(dict(summary=summary, elapsed_seconds=time.perf_counter()-start), sort_keys=True, indent=2))
    return summary


if __name__ == '__main__':
    assert len(sys.argv) in (2, 3) and (len(sys.argv) == 2 or sys.argv[2] == '--verify')
    run(sys.argv[1], verify=len(sys.argv) == 3)
