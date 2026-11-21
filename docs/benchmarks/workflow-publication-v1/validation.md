# Ticket 89 validation and bounded accounting

Investigation identity: `ticket89-tooling-20261121`. The prospective declaration,
shared finite limits and exact UTC deadline are in `session-snapshot.tar.gz`.
This committed artifact is a **precommit snapshot**, not evidence that its own
future repository commit completed. The separately retained local terminal
record is `.scratch/sparse-milp-solver/ticket89/terminal-receipt.json`; the final
session ledger is beside it. Terminal results are only attested after observation.

The shared allowances are 60 development, 15 setup, 50 synthetic-control,
35 checking, 25 validation, 15 review and 15 publication/closure actions; 30
possible failures with at most four concurrently pending; two hours; and 64 MiB
of new retained artifacts. The publication/closure reservation was obtained
before development/fixtures and remains pending through final Git bookkeeping.
There is no replenishment, automatic retry or free closure continuation.

## Observed focused results

- Thirteen new public workflow regressions pass, covering ordinary and separately
  admitted escalated work; missing/stale/wrong tokens; failed permission;
  pending/failed/changed prerequisites; unavailable pending failure slots;
  exhausted actions/failures and closed investigations; action/shared expiry;
  late receipts; missing/changed captures; and actual terminal Git publication.
- All 20 existing investigation-control CLI regressions pass in new stores.
- Offline `ty` passed on all three new scripts. Two sandbox cache-access failures
  remain charged. Each successful escalation had a **new** prospective checking
  reservation before the native permission request. The first successful
  continuation is action 15 (from 14); the second is action 19 (from 18).
  Reservation timestamps include the native approval waits; command receipts
  separately record actual process start/finish and capture before completion.
- Five expected failing development checks remain retained: missing capture,
  rolled-back stop observation, changed capture, refusal-created files and the
  independent-review missing-capture stop case.
  Each correction has a separate charged green check. The first temporary red
  fixture ledger was discarded by its temporary-directory cleanup and is
  **Unavailable**; its command/failure capture is retained. Its admitted synthetic
  attempt remains a charged discarded attempt, not zero-cost evidence.
- One attempted duplicate development admission was refused because the prior
  interval was still pending. The refusal remains in the session event ledger;
  no new worker started and the original pending failure reservation remained.

## Standards

Independent review found no documented-standards breaches or high-confidence
smells. It identified a P2 correctness issue: missing/unreadable capture access
could roll back a deadline observation. Its dedicated public regression failed
before the correction and passed afterward. Read-only follow-up confirmed the correction. Final helper review also caught
an ignored administrative completion refusal and post-completion backup work.
The helper now checks the actual completion/final state, reports refusal when
appropriate, and performs substantive backup/export/hash work before completion.
Only minimal closure and final receipt serialization remain in the explicitly
unmeasured self-recording tail. Final follow-up found no remaining actionable
Standards findings.

## Spec

Independent review found no actionable missing/wrong-scope requirements in the
workflow implementation, including the live missing-capture correction. The
review checked prospective permission/work gating, actual attempt receipt
binding, latest-prerequisite refusal, unchanged charges and Git terminal evidence.
Final helper review identified the same ignored-refusal and late-backup issues;
both were corrected before publication, with final follow-up retained in the
review record. Both axes ran independently and launched no tests or evidence work.

## Complete validation

Rust passed all 113 tests, `cargo check --locked`, `cargo fmt --check` and
`cargo clippy --locked --all-targets`; the existing unused `Infeasible` warning
remains. Final offline `ty` passed on all three new scripts under separately
reserved native approval action 31.

The first isolated Python run (action 29) ran 308 tests and had 27 errors plus
78 skips: the copy omitted pinned Rust/Cargo/executable inputs, alongside the
known closed-ledger test error. Setup corrections received new admissions 32/33.
The second run (34) ran 316 tests with 3 errors and 78 skips: two missing pinned
tracker-input errors and the historical closed-ledger error. Setup correction
36 supplied the tracker inputs; preflight 37 verified all 343 affected pinned
identities before the distinct final validation admission. These are retained
manual corrections, not automatic retries, refreshed budgets or fresh evidence
investigations. Original captures and diagnostic ledgers remain available.
The final run (action 38) completed all **316 tests: 237 passed, 78 skipped,
and 1 error** in 165.004 seconds. The error is the unchanged
`test_qualified_pause.test_interrupt_preserves_partial_capture_and_stops_worker`,
whose wrapper refuses its closed historical ledger. All 13 new regressions pass.
No clean-full-suite claim is made, and ticket 90 remains the follow-up for this
existing validation defect. This final run followed a specific setup correction
and verified preflight, not an automatic retry loop. All three complete attempts
remain charged, with their actual durations and diagnostic ledgers retained.

Original historical integrity verification has found zero changes across all
1,395 pinned files. The closed-ledger test's diagnostic mutation occurs only in
the isolated validation copy, never in the original. The test and historical
controller remain unchanged; ticket 90 retains its validation-isolation scope.

## Accounting interpretation

The session ledger preserves every admitted enclosing action, failed check,
correction, escalated continuation and pending possible-failure reservation.
Nested fixture attempts/units are counted separately from enclosing command
admissions; their elapsed time is enclosed, not added again. Synthetic failures
are intentionally generated outcomes, distinct from failing test commands.
The three full-suite runs also executed all 20 baseline and 13 workflow
scenarios each. Their test harnesses cleaned temporary fixture stores. Those
actual ledgers/final states are **Unavailable**; logical actions/units are
reconstructed from the equivalent passing retained focused scenarios, explicitly
identified in `cost.json`, and remain charged. They are additional to the first
discarded red fixture, not silently zero-cost or re-created as actual receipts.
Logical action/unit counts are not CPU or storage. Exact precommit encoded bytes,
synthetic store counts and enclosing results are retained in `cost.json`.

The initial declaration/bootstrap/read-only setup interval is covered by the
shared wall deadline; finer per-operation timing, authoring CPU, reviewer CPU,
observed simultaneous memory and hard memory/storage containment remain
**Unavailable**. The development interval and independent review interval include
coordination waits. The command recorder measures process return, then saves
capture metadata and completes the administrative reservation. It does not claim
that its own final receipt/SQLite write measured itself.

The historical baseline is reused as validation input, including 1,395 files
and 732,440,167 encoded bytes pinned before validation. An isolated temporary
copy is not a new LP evidence investigation. Any reused working-copy storage
is reported separately from new retained artifacts; there is no hard disk quota
claim. Complete validation does not authorize fresh application or mathematical
LP evidence. The known historical-ledger validation issue belongs to ticket 90;
this ticket preserves its test and records the actual full-suite result.

The repository publication snapshot contains a pending publication reservation.
Actual final repository Git work, substantive capture/export/backup and hashing
remain under the already reserved publication allowance until completion. The
final closure delta and final ledger/terminal JSON serialization are the minimal
self-recording tail; their own duration/write completion remain **Unavailable**.
They are retained locally outside the committed snapshot and are not presented
as measured earlier. The final SQLite ledger remains in `accounting/ledger.sqlite3`;
its pending precompletion backup is separate. A refused completion must be
reported as refusal even if a Git commit already exists. There is no follow-up commit claiming to measure its own future
completion. Read the [workflow contract](../../workflow-publication.md) for
mediated guarantees and operator obligations.
