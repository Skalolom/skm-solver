# Ticket 71 validation — 2026-11-20

Final challenged target: unchanged ticket-70 `construction-breadth-v2`, freeze
SHA-256 `473eaeb098e882b9e47d010b6999cd0801d5f20c74368df3c43fc101c0786541`.
Final independent audit v2 freeze SHA-256
`38bf75dec0f0bfbeb0ec59939e2a638d966eb440e091d1d263a44fea4c23de92`.
No operational source, specification, ADR or predecessor authority changed.

## Commands and outcomes

| Command | Outcome | Enclosing command time |
| --- | --- | ---: |
| `python3 scripts/run_construction_challenge.py freeze` | Exclusive v2 freeze written | 0.845408250s |
| `python3 scripts/run_construction_challenge.py run` | 61 deterministic original replays; 28 new models; 45 corruption rejections; four gap corrections; known diagnostic reproduced | 10.996529000s |
| `python3 scripts/run_construction_challenge.py verify` | Frozen identities, independent mathematics, replay associations and conserved costs pass | 0.728425583s |
| `python3 -m unittest discover -s scripts -p test_construction_challenge.py` | 11 focused public-CLI tests pass | 1.167s test-reported |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | 262 tests, 78 configured skips, no failures/errors | 144.981800958s |
| `cargo test --locked` | 113 passed | 14.409902334s |
| `cargo check --locked` | Passed | 0.077644542s |
| `cargo fmt --check` | Passed | 0.297716750s |
| `cargo clippy --locked --all-targets` | Passed | 0.187929666s |

Cargo check/Clippy retain the pre-existing unused `SimplexResult::Infeasible`
warning. Formatting is clean. Full outputs are in the adjacent
`construction-independent-challenge-v2-{python-tests,rust-tests,cargo-check,format,clippy}.log`
files. Setup controller measurements are in
`construction-independent-challenge-v2-setup-cost.jsonl`; final full-suite
measurements are in `construction-independent-challenge-v2-validation-cost.jsonl`.
Those original validation commands ran once; later completion checks are
listed below.

The full Python suite's controller observed 2,433,171,456 bytes cumulative
child-process high-water RSS. Subsequent Rust/check log entries inherit that
controller high-water mark; it cannot be attributed to each later command.
Tests are separate validation work outside the audit's 768MiB observed run
cap. The frozen audit itself observed v2 worker 206,684,160 bytes and child
27,590,656 bytes; v1 observed 192,757,760/27,623,424 bytes. These are not hard
or aggregate simultaneous process-tree bounds.

## TDD and corrected audit versions

The user confirmed both public seams: original-model certificate audit CLI
and evidence/cost audit CLI. No private pivot, factor or producer helper is
the test boundary. Literal independently worked examples include optimum1/3,
the exact binary64 point below 1/3, valid positive endpoint gap1/6 under an
Inconclusive Optimal request, and a failed Farkas request with no bound output.

Observed red→green cycles covered phase chronology, hidden operand/storage
summaries, missing phases, negative counters, canonical rational syntax,
missing Box declarations, request Gap-limit/candidate binding and the two
valid diagnostic-publication cases. All 11 final focused tests pass and also
run in the full suite. Initial development/red executions were not completely
metered; their aggregate cost remains Unavailable, not zero. Development
diagnostic checks and identity reads were separate from frozen operational
work. Two reviewer test executions additionally reported 1.129s (expected red)
and 1.280s (green); retain these as separate checking work, not run costs.

Preserve the v1 independent freeze, source snapshots, full capture, exclusive
journal and setup costs. It completed 237 calls and had 24 invalid sparse-order
fixtures. A checking-only v1 verification passed before source correction;
its exact metered command cost was not retained. V2 sorts the affected row
coordinates, strengthens only independent checking and tests, and replays all
61 original/28 new cases plus controls. No producer target was corrected.

The combined v1/v2 audit conserves 474 public calls, 373M constructor and 286M
public checker reservations, 4.612B static reservations, 101,697,358 scoped
construction/correction/diagnostic steps and 19.954559334s enclosing time.
The larger v2 combined caps explicitly include every v1 allowance; no failed
constructor/search allowance is replenished. Checking-only final verification
holds a separate conservative8B static-operation reservation, zero new
construction/public producer calls and its own command/RSS measurement.
Command time overlaps its internal run intervals and is not additive.

## Standards review

Fresh-context Standards reviewer found no hard AGENTS/domain/ADR breaches.
Initial concrete findings were omitted successful phase receipts and missing
combined time/RSS checking in checking-only replay. Both were corrected before
the v2 freeze. Final source review reports **zero actionable findings**.
The optional possible Duplicated Code judgement in independent new/retained
witness derivation was accepted: keeping those visibly separate supports
independent inspection; no extraction is required.

## Spec review

Fresh-context Spec reviewer found no scope creep or original-bit theorem
error. Initial findings: unbound requested Gap limit/candidate, noncanonical
representations, missing Box declaration, negative/incomplete work counters,
incomplete checking-only cost checks and two false refusals of valid
diagnostic results. Each was corrected and replayed before the v2 freeze;
public-seam red/green regressions cover the boundary changes. Final source
review reports **zero unresolved findings**, with all 11 focused tests passing.
The final frozen results/report received a separate review follow-up.

Final artifact reviews: Standards reports zero actionable standards,
numerical or provenance findings; Spec reports no unresolved mathematical or
cost findings. Both independently matched the final hash, cohort/rejection
counts, 41 retained proofs, shared reservations, actual work/time and RSS to
the captures. Spec's precision correction is reflected in the report:
fill-arrow's coupled-ray request exhausts its prefix during feasible-start
search, before recession search can do additional work. The final validation
artifact and ticket completion update were then published after the full
suites passed. No frozen source changed after these reviews.

The known frozen-target UTF-8/ASCII-normalization diagnostic inconsistency
remains disclosed and reproduced; it is not repaired in place. General sparse
availability, original basis-answer coverage, whole-box/source confidence,
transactional lifecycle correctness, backend fill/hard-memory/phase timings,
complete historical/development aggregates and pinned HiGHS/SCIP differential
evidence remain unresolved or Unavailable. Source/check correctness does not
turn those missing obligations into passes. Ticket 66, provisional faer,
experimental eta cap 8 and blocked planning remain unchanged.

## Completion checks before commit

On resuming ticket 71 for its requested commit, independently verify the
existing artifacts rather than rerunning construction or replacing a freeze.
Checking-only replay passes in the worktree and in a clean `git checkout-index`
export containing only staged files. Include the existing, byte-identical
specification and ADR files because they are pinned verification inputs that
were not previously tracked. Their contents and hashes remain unchanged.

The 11 focused public-CLI tests pass again. The full Python suite passes with
262 tests and 78 configured skips in 145.385s; all 113 Rust tests pass in
14.17s. Preserve the new outputs separately as
`construction-independent-challenge-v2-completion-{python,rust}-tests.log`.
Cargo check, formatting and Clippy also pass with only the existing unused
`SimplexResult::Infeasible` warning. These are additional validation runs,
separate from all frozen construction costs; aggregate completion time and
memory were not measured and remain Unavailable.

Fresh independent Standards and Spec reviews against baseline
`2702cb0c36bc47d4b9f9bdeb838e3b37710269c2` each report zero actionable
findings. They independently check mathematics, provenance, costs and the
negative disposition. No frozen source or artifact changes were needed.
The staged whitespace check passes for source and documentation; raw captured
logs retain their original terminal blank lines. Unrelated staged `.gitignore`
and `.idea` changes are excluded from the ticket commit.
