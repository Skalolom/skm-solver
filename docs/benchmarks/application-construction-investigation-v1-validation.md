# Ticket 73 validation and independent review

Base: `0e35503efe610327cc9c7c78767664445550d981`, task-start HEAD on
`integrate/ticket-06-reliability`. The precommit review compares the explicitly
staged ticket-73 scope against this base. It excludes the user's pre-existing
staged IDE/ignore files and unrelated untracked files. No task commit exists
at initial review. Originating spec: ticket 73 and ticket 72's retained
architecture; tickets 74–76 are changed only to record their negative-branch
inapplicability.

The implement skill requires code-review. Its two fresh-context Standards and
Spec reviewers inspect `git diff --cached <base> -- <scoped paths>`, a precommit
adaptation of the skill's committed-diff workflow. TDD has no new public seam:
this is a bounded design investigation with static evidence, no executable or
solver behavior change. Existing regression/public validation seams are used.

## Reproduction

From the repository root, the following offline check verifies evidence
identity and retained associations. Hashes establish provenance, not mathematics.
No network, model solving or new construction is performed.

```python
import gzip, hashlib, json
from pathlib import Path

b = Path('docs/benchmarks')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
digest = lambda v: hashlib.sha256(json.dumps(
    v, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
d = json.loads((b / 'application-construction-investigation-v1.json').read_text())
for name, expected in d['authority_sha256'].items():
    assert sha(Path(name)) == expected, name
old = json.loads((b / 'construction-disposition-v1.json').read_text())
for name, expected in old['authority_sha256'].items():
    assert sha(Path(name)) == expected, name
assert len(old['authority_sha256']) == d['transitive_retained_authorities_checked']
assert len(d['original_application_models']) == 3
for model in d['original_application_models']:
    p = Path(model['path'])
    raw = p.read_bytes()
    decoded = gzip.decompress(raw)
    assert sha(p) == model['sha256']
    assert len(raw) == model['bytes']
    assert len(decoded) == model['decoded_bytes']
    assert hashlib.sha256(decoded).hexdigest() == model['decoded_sha256']
    assert model['candidate_information'] == 'Unavailable'
    assert model['application_representativeness'] == 'NotEstablished'
assert sum(m['bytes'] for m in d['original_application_models']) == 3706
assert len(d['retained_case_associations']) == 27
for item in d['retained_case_associations']:
    capture = json.loads(Path(item['path']).read_text())
    key, index = item['record'].rstrip(']').split('[')
    row = capture[key][int(index)]
    assert row['name'] == item['name']
    assert digest(row['input']) == item['input_sha256']
    assert digest(row['result']) == item['result_sha256']
    assert row['result']['status'] == item['status']
assert d['external_research']['search_requests'] + d['external_research']['open_requests'] == 12
assert not d['advance_ticket74'] and not d['lp_engine_planning']
assert d['investigation_time']['enclosing_upper_bound_seconds'] <= 1800
assert set(d['successor_applicability'].values()) == {'InapplicableForThisChain'}
assert all(d['work'][k] == 0 for k in (
    'construction_calls', 'numerical_solves', 'reconstructions',
    'certificate_checks', 'reference_solves', 'new_supported_basis_answers',
    'resolved_historical_declines', 'operational_additions', 'operational_losses'))
print('APPLICATION_CONSTRUCTION_INVESTIGATION_IDENTITY_PASS')
```

The shifted-system identity and the 17-variable counterexample are analytic
arguments in the investigation. They are not executed LP experiments, new
benchmark successes or an independent arithmetic-kernel validation. The
source/packet-bit import, application candidates, pinned references, hard
process-memory enforcement and complete research/development/review cost
remain unavailable. Local acquisition elapsed nanoseconds and the enclosing
research upper bound do not recover those missing measurements.

## Validation results

- Published offline identity procedure: pass, 62 direct authority hashes,
  549 inherited authorities, three compressed/decoded input identities and
  27 retained original-case associations. The research time upper bound is
  365 seconds, measured conservatively from the observed pre-plan clock
  (08:36:34 UTC) through the 08:42:39 UTC stop; the plan's stated 08:37 minute
  is not used to undercount that interval.
- `cargo check --locked --all-targets`: pass.
- Focused `python3 -B -m unittest discover -s scripts -p
  test_construction_challenge.py`: 11 passed, zero failures, 3.097 seconds.
- `python3 -B scripts/run_construction_challenge.py verify`: pass: 61 original
  cases, 28 independent cases, 45 corruption rejections and four corrected
  gaps; the historical encoding diagnostic remains Failed with no model
  authority. This is checking-only replay, not new construction.
- `cargo fmt --check`: pass.
- `cargo clippy --locked --all-targets`: pass. Cargo check/Clippy retain the
  pre-existing unused `SimplexResult::Infeasible` warning.
- `cargo test --locked`: 113 passed, zero failures, 18.90 test seconds
  (19.005 enclosing seconds).
- `python3 -B -m unittest discover -s scripts -p 'test_*.py'`: 262 tests,
  184 passed, 78 existing configured skips, zero failures; 175.478 test
  seconds (176.026 enclosing seconds). Skips supply no historical replay
  evidence.
- All ten local Markdown links resolve. Scoped staged `git diff --check`:
  pass. `git diff 0e35503 -- src Cargo.toml Cargo.lock docs/adr
  .scratch/sparse-milp-solver/spec.md` is empty.

Command logs remain under `/private/tmp/ticket73/`. Existing full-suite checks
and independent review are additional offline validation work; individual
observed times are not complete research/development/review cost or hard
memory bounds. No new TDD seam, executable behavior or frozen mathematical
target was introduced. Full-suite completion and review summaries below are
bookkeeping; the final timestamp correction conservatively widens the
research interval and changes no experiment or selection result.

## Standards

No documented-standard violations or baseline smell findings.

Reviewed all 13 scoped staged files against AGENTS.md, issue-tracker and
triage conventions, domain vocabulary, and ADRs 0003–0008. Ticket paths/statuses
follow repository conventions; the negative investigation preserves the
retained architecture and explicitly separates proposed exact research from
operational adoption under ADR 0003.

Offline checks passed for staged JSON parsing, all three compressed/decoded
model identities, and local Markdown links. No solver or reference runs were
performed. Validation/review placeholders remained intentionally pending for
the parent agent to complete.

## Spec

No actionable Spec findings.

Ticket 73 explicitly permits “a precise negative result that stops this
chain.” The investigation satisfies that branch: it distinguishes the
shifted-system lemma from original-coordinate reconstruction, correctly
derives the 17,185-bit denominator obstruction, records absent application/
candidate/reference evidence, and marks tickets 74–76 inapplicable without
claiming evaluation or adoption.

The fresh-context reviewer read ticket 73 against ticket 72, the retained
disposition, parent specification and relevant ADRs. Independently checked
the skew-symmetric norm identity and the counterexample's unique optimum,
dual multipliers and denominator bit count analytically. Verified all
inventory authority hashes, including 549 transitive retained authorities,
and all 27 retained case associations. Decompressed all three saved MPS inputs;
checked compressed/decoded identities, sizes, row types, columns, matrix/
objective entry counts and sections. Reconciled six acquisition invocations
and summed elapsed costs. Reviewed finite prospective allowances, refusal
semantics and explicit separation of logical storage, backend fill and
unavailable hard process-memory enforcement.

No network, acquisition, LP/reference solve or executable change was performed.
Pending validation/review fields were treated as completion bookkeeping.

Standards: zero findings. Spec: zero findings. Neither axis requested changes.
