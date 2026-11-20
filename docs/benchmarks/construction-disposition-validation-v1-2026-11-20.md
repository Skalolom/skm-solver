# Ticket 72 validation and independent review

Review base: user-confirmed task-start HEAD
`97da440081fb41cb7734acc72e39d9a1559551a1` on
`integrate/ticket-06-reliability`. Scope: ticket 72,
`docs/construction-architectural-disposition.md`,
`docs/benchmarks/construction-disposition-v1.json` and this validation record.
Pre-existing staged/untracked files are excluded. No executable, frozen
source, operational policy, historical capture, parent specification or ADR
changes. The originating specification is the local ticket-72 file.

The code-review skill's precommit adaptation uses
`git diff --cached 97da440 -- <the four scoped paths>`; the base resolves and
the scoped diff is nonempty. No task commit exists at initial review time.
Both independent axes use fresh-context sub-agents. TDD is inapplicable to
this assessment: no executable behavior or new public seam is introduced.
Existing public mathematical validators and regression seams suffice.

## Current validation

- `cargo check --locked --all-targets`: pass.
- `python3 -B -m unittest discover -s scripts -p test_construction_challenge.py`:
  all 11 existing packet/evidence CLI tests pass, 1.440 seconds.
- `python3 -B -m unittest discover -s scripts -p test_construction_evaluation.py`:
  all five existing CLI regressions pass, 0.079 seconds.
- `python3 -B scripts/run_construction_challenge.py verify`: pass. All 61
  original records, 28 new inputs, 45 public corruptions, four corrected gaps,
  independent mathematics, original associations and conserved costs validate.
  Encoding diagnostic remains Failed with no model authority, not repaired.
- Current-workspace `run_construction_evaluation.py verify` stops at
  `changed after preflight`: later ticket-71 files enlarge its exact historical
  directory set. This is an identity-set limitation, not changed pinned files
  or a mathematical failure. Failed output is retained locally at
  `/private/tmp/ticket72-evaluation-verify.log`; no target or guard is modified.
- Exact frozen-file-set evaluator snapshot: pass. All 61 LP results, 69
  charged constructor attempts, 25 corruptions, four correction controls,
  predecessor/journal associations and complete scoped costs match. Snapshot
  creation, hashing and verification took 1,707,653,792 enclosing ns. This is
  checking-only work, zero new construction trials, not a timing repeat.
- `cargo fmt --check`: pass.
- `cargo clippy --locked --all-targets`: pass with the pre-existing unused
  `SimplexResult::Infeasible` warning (also present in cargo check).
- `cargo test --locked`: 113 passed, zero failed, 13.90 test seconds
  (14.08 enclosing seconds).
- `python3 -B -m unittest discover -s scripts -p 'test_*.py'`: 262 tests,
  184 passed, 78 existing configured skips, zero failures, 145.407 test
  seconds (145.92 enclosing seconds). Skips supply no historical replay
  evidence. Test logs remain local under `/private/tmp/ticket72-*-tests.log`.
- Inventory association checks: all 549 authority hashes, 140 unique
  request/partner links, 110/30/206 inventories, 21 controls, two singular
  refusals, 52 original probes and exact current LP/control record offsets
  match. All 24 corrected independent fixture names match the v2 freeze.
  Research/challenged and operational/retained change lists are empty.
- Publication links: all 13 local Markdown links resolve. Scoped staged
  `git diff --check`: pass. `git diff 97da440 -- src Cargo.toml Cargo.lock
  docs/adr .scratch/sparse-milp-solver/spec.md` is empty.

All current verification/tests/review are additional offline work. Complete
aggregate verification/development/review time and memory are Unavailable;
individual observed test/command times do not establish hard memory or
equivalent performance. No lost historical measurement is recovered and no
successor readiness/lifecycle/cost cycle is started. Existing configured skips
do not count as historical replay successes. Original frozen experiments and
their scoped costs remain distinct.

## Reproduce the exact evaluator snapshot

From the repository root, with the frozen Python executable/dependencies and
platform, run this checking-only procedure. Source files are copied so their
root resolves to the snapshot; authorities are individually linked and read,
never modified by `verify`. The temporary directory includes exactly the
frozen historical set, avoiding later artifact additions while retaining all
original identity guards. No current workspace file is removed.

```python
import hashlib, json, pathlib, subprocess, sys, tempfile

root = pathlib.Path.cwd()
b = root / 'docs/benchmarks'
f = json.loads((b / 'construction-breadth-v2-frozen.json').read_text())
with tempfile.TemporaryDirectory(prefix='ticket72-frozen70-') as folder:
    snapshot = pathlib.Path(folder)
    for group in ('source_sha256', 'historical_sha256',
                  'operational_sha256', 'authority_sha256'):
        for name, expected in f[group].items():
            source = root / name
            assert hashlib.sha256(source.read_bytes()).hexdigest() == expected, name
            target = snapshot / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                if name.startswith('scripts/'):
                    target.write_bytes(source.read_bytes())
                else:
                    target.symlink_to(source)
    for suffix in ('-frozen.json', '-preflight.json', '.json', '-journal.jsonl'):
        name = 'construction-breadth-v2' + suffix
        (snapshot / 'docs/benchmarks' / name).symlink_to(b / name)
    subprocess.run([sys.executable, '-B',
                    str(snapshot / 'scripts/run_construction_evaluation.py'),
                    'verify'], cwd=snapshot, check=True)
```

## Reproduce inventory association checks

These hashes/associations establish provenance, not mathematical correctness;
the independent public validator above supplies separate mathematical checks.
Canonical input/result digests below use sorted compact JSON. Record offsets
always refer to the indicated original immutable capture.

```python
import hashlib, json
from pathlib import Path

b = Path('docs/benchmarks')
read = lambda name: json.loads((b / name).read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
digest = lambda value: hashlib.sha256(json.dumps(
    value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
d = read('construction-disposition-v1.json')
for path, expected in d['authority_sha256'].items():
    assert sha(Path(path)) == expected, path
e = read('construction-breadth-v2.json')
f = read('construction-breadth-v2-frozen.json')
a = read('construction-independent-challenge-v2.json')
af = read('construction-independent-challenge-v2-frozen.json')
old = read('replacement-disposition-v1.json')
assert af['target'] == f
assert af['target_sha256'] == d['research_target_sha256'] == sha(
    b / 'construction-breadth-v2-frozen.json')
assert d['independent_freeze_sha256'] == sha(
    b / 'construction-independent-challenge-v2-frozen.json')
assert d['retained'] == a['retained']
for field in ('inventory', 'request_associations', 'replay_authorities',
              'controls', 'singular_controls', 'public_probes'):
    assert d['retained'][field] == old[field]
assert {k: len(v) for k, v in d['retained']['inventory'].items()} == {
    'planned': 110, 'additional': 30, 'declines': 206}
requests = {r['identity']: r for r in d['retained']['request_associations']}
assert len(requests) == 140
for r in requests.values():
    partner = requests[r['partner_identity']]
    assert partner['partner_identity'] == r['identity']
    assert partner['matrix_sha256'] == r['matrix_sha256']
    assert partner['limits'] == r['limits']
    assert partner['direction'] != r['direction']
for saved, actual, field in (
    (d['evaluation_records'], e['records'], 'records'),
    (d['independent_new_records'], a['new'], 'new'),
    (d['evaluation_corruptions'], e['probes'], 'probes'),
    (d['independent_corruptions'], a['probes'], 'probes')):
    assert len(saved) == len(actual)
    for i, (item, row) in enumerate(zip(saved, actual)):
        assert item['capture_record'] == f'{field}[{i}]'
        assert item['name'] == row['name']
        assert item['input_sha256'] == digest(row['input'])
        assert item['result_sha256'] == (
            digest(row['result']) if 'result' in row else None)
assert d['historical_corrections']['ticket71']['affected_new_cases'] == (
    af['prior_audit']['affected_new_cases'])
assert len(d['historical_corrections']['ticket71']['affected_new_cases']) == 24
assert all(not v for v in d['changes_from_challenged_target'].values())
assert all(not v for v in d['changes_from_retained_operational_baseline'].values())
assert d['current_corrections'] == []
assert d['affected_operational_cases'] == {'Normal': [], 'Transpose': []}
assert d['operational_additions'] == d['operational_losses'] == 0
assert not d['seek_adoption_now'] and not d['lp_engine_planning']
print('CONSTRUCTION_DISPOSITION_IDENTITY_PASS')
```

## Standards

No findings in the four scoped staged additions.

Ticket 72's canonical status, appended completion comment, issue location and
relative evidence links follow the local tracker/triage guidelines. The
disposition uses glossary vocabulary, preserves ADRs 0003/0004/0008 and
explicitly identifies the potential f64/exact-certification conflict and
separate decision requirement. Repeated static inventory records preserve
identities/provenance rather than duplicating executable logic. Reproduction
procedures retain frozen identities and separate checking from construction/
performance evidence. No documented-standard breach or actionable baseline
smell was found.

The fresh-context reviewer independently executed both published Python
snippets: inventory association checks and the exact frozen-file-set evaluator
snapshot pass (61 records, 69 constructor attempts, 25 corruption rejections,
four correction controls). No review-driven changes requested.

## Spec

No actionable findings in the four-file scoped diff.

All nine acceptance bullets are addressed. The disposition retains the
architecture and blocked gate, separates genuine bounded-row construction
from equality probes and supported basis answers, preserves negative evidence
and corrections, and defines conditional successor and complete-cost gates
without authorizing adoption or integration. No missing/partial requirement,
incorrect implementation or unasked scope expansion found.

The fresh-context reviewer independently checked all 549 authority hashes,
140 request associations, 206 declines, 24 corrected fixtures, frozen research/
audit source and operational identities, and summary agreement with the
original captures. The public independent validator passes all 61 original/
28 new cases, 45 corruption controls, four corrected gaps, original associations
and conserved costs. The known diagnostic remains Failed with no model
authority. No review-driven changes requested.

Standards: zero findings. Spec: zero findings. Both reviews inspected the
complete scoped disposition/inventory/reproduction diff; final full-suite
results and review reports are completion bookkeeping, with no target changes.
