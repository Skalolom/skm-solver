# Ticket 76 tooling validation — 2026-11-20

This capture concerns workflow tooling, not a new evidence investigation.
The commands and finite timeouts were recorded in `validation-plan.json`
before the final validation launch. Command receipts and measured costs are
in `validation.json`; full stdout/stderr are adjacent files. The live CLI
demonstration separately reserves its own fixed allowances before synthetic
actions, retains every admitted attempt, and closes its identity.

The Python suite is the repository-wide discovery run. Existing tests that
require explicitly supplied evidence captures remain skipped; that is not
a claim that those optional evidence replays ran. The full Rust suite uses
the locked dependency versions. Existing `Infeasible` dead-code warnings are
unrelated to this tooling change. The separate offline `ty` check covers all
three new Python files. No Rust solver source or dependency changed.

## Earlier authoring work and exclusions

Before the final measured capture, test-first iterations exposed these nine
failures: a fixture keyword-argument bug, the initially absent CLI, absent
dependency gating, absent semantic checks, duplicate pending action admission,
SIGTERM leaving a running reservation, absent administrative admission, an
unsupported ceiling being ignored, and shared declared output ownership.
All were corrected, and focused suites were rerun after the relevant changes.
The first offline type check also reported optional-action indexing; that was
fixed. Two sandbox attempts could not open the existing type-checker cache;
the subsequent approved offline runs passed. These are development/validation
failures, not application failures and not charges to ticket 75.

Raw pre-capture unittest/typing diagnostics are in the authoring transcript;
complete command-level CPU/RSS/elapsed totals for that earlier work remain
Unavailable. Do not infer them from the final successful run. The initial
synthetic demonstration, before the output-ownership review fix, is retained
separately as `development-demo.tar.xz` with its source hashes, receipts,
ledger, captures and cost receipt. Its 12 attempts and three failures are not
refunded or silently replaced by the final demonstration. Review probes and
their full CPU/RSS/storage costs remain Unavailable.

OS `RUSAGE_CHILDREN` maximum RSS observations are cumulative high-water
readings across completed children. They are neither per-command incremental
peaks nor simultaneous process-tree peaks. Nested subprocess costs are not
added to their enclosing command. Declared action/unit counts are logical
accounting; encoded file lengths measure saved storage. These measurements
do not imply hard memory, storage or mathematical-operation limits. Actual
filesystem allocation, simultaneous process-tree peak memory, complete
authoring/review costs and universal hard process-memory bounds are Unavailable.

The fixture archive retains CLI calls, final ledgers, partial captures and
databases for synthetic concurrency/interruption cases. In particular, the
wrapper-SIGKILL fixture records manual child-group cleanup while preserving
the unresolved running reservation and all its charges.

## Standards

Independent standards review found no documented-standard breaches or
material Fowler smells in the four implementation/documentation paths.
It found one correctness issue: concurrent actions could share a declared
output. The fix rejects overlapping ownership, including case/Unicode
aliases and ancestor paths, during declaration validation. A public CLI
regression covers refusal before store creation. The reviewer verified the
fix and reported no remaining findings or ADR conflicts. The POSIX helper
restriction does not change solver portability.

## Spec

Independent specification review found the same output ownership issue,
against ticket 76's accidental-overwrite and validated-outcome requirements.
The reviewer verified the fix and reported no remaining material missing
requirements, incorrect implementation or unrequested scope. Administrative
admission and process-containment limitations are explicitly documented.

Final review findings: Standards 0 remaining; Spec 0 remaining. One shared
correctness issue was corrected and regression-tested. The review used
starting commit `0853d5f768c8fa260e3a5b85e3c186c313cd1f1a` and the scoped
staged implementation diff, excluding the user's unrelated index/worktree
changes. Measured final artifacts were produced after the source review.

Historical ticket-75 artifacts are checked only for unchanged bytes in
`validation.json`. No numerical reevaluation occurred. The negative result,
post-limit worker, duplicate ordinals, prior failures and costs are retained.
The workflow gives no new application or LP-engine planning authority.

## Final results

- Python: 281 discovered, 203 passed, 78 existing evidence-dependent skips,
  zero failures; 150.892 seconds in unittest (151.386 seconds enclosing command).
  All 15 ticket-76 CLI tests passed, with their receipts/captures in
  `fixtures.tar.xz` and file identities in `fixture-inventory.json`.
- Rust: 113 passed, zero failures; 13.63 seconds in the test runner
  (13.716 seconds enclosing command).
- `cargo fmt --check`, `cargo clippy --locked --all-targets` and the separate
  offline Python `ty` check passed. Clippy retains the existing `Infeasible`
  dead-code warning.
- Final synthetic demonstration: 24 CLI invocations, 12 admitted attempts,
  three failed attempts, 12 permanently charged units; 1.592 seconds enclosing
  internal workflow. The enclosing validation command is 1.673 seconds;
  these nested spans must not be added together. Closed final ledger, all
  attempts and refusals are retained under `demo/`.
- Observed maximum completed-child RSS for the standalone demonstration:
  32,505,856 bytes. The repository-wide test capture's cumulative child
  high-water reading is 2,318,057,472 bytes and includes existing mathematical
  regression suites. Neither is a simultaneous process-tree peak or a cap.
- Demo encoded regular-file storage before its own cost receipt: 108,209
  bytes, separately from logical action/unit accounting. Full published
  artifact identities and encoded sizes are in `artifact-inventory.json`;
  this inventory excludes its own file.
- Final Python source hashes match the measured files. The unchanged-byte
  check of ticket-75 artifacts passed. No numerical evidence was reevaluated.
- Read-only identity verification covered 49 published artifact files,
  105 archived fixture files, 77 unchanged ticket-75 files and three Python
  source identities. Scoped whitespace checks passed for authored code,
  prose and JSON. Raw stdout/stderr remain unchanged, including the Rust
  test runner's trailing blank line, and are excluded from whitespace cleanup.
