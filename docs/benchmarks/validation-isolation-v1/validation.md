# Ticket 90 validation and bounded costs

This is a precommit snapshot. Actual repository commit, terminal capture and
closure are recorded separately in
`.scratch/sparse-milp-solver/ticket90/terminal-receipt.json` after observation.
The evidence archive preserves the declaration, reservation ledger, reproduction,
failed/corrected captures, fixture state and historical identity manifest.

The finite tooling-only allowance is 90 minutes; 50 development, 20 fixture,
20 checking, 6 validation, 8 review, 10 publication/closure and 4 escalation
actions; 20 failures; at most four pending admissions; and 64 MiB of retained
artifacts. Units count enclosing admitted actions, not CPU, bytes or fixture
reservations. Publication/closure was reserved before fixtures. The controller
enforces shared action/unit/failure admission and reservation-to-completion v2
deadlines. Category/storage limits and external/native-tool stopping are
operator controls, not OS quotas. No replenishment or automatic retries occur.

One bootstrap command failed after store initialization because a relative
path could not be converted to a file URI. No reservation/worker existed yet.
It is retained separately as an unadmitted bootstrap failure, with no backdated
admission claim. Read-only reconnaissance also included five path/glob failures
before declaration; complete costs of that reconnaissance are Unavailable.
After independent review, a forward-only debit receipt charges eight external
actions/units/failures: that bootstrap failure, five reconnaissance failures and
two failed review path guesses. The session helper subtracts these from all
future global/category admissions. The original missing prospective admission
is a procedural limitation; later accounting does not repair it. The underlying
immutable declaration and prior reservation records were not rewritten.

## Focused checks

- Synthetic closed-ledger reproduction passed: the original admission logic,
  relocated to synthetic paths only, refused before worker launch and lazily
  mutated only that synthetic expired ledger. Original source identity and
  before/after synthetic ledger hashes are retained.
- The first fresh-admission test failed against the original wrapper, which
  lacked the explicit-store argument. Its nonzero capture and synthetic ledger
  are retained (action 6).
- The first corrected interruption run failed because the sandbox denied
  process-group termination (8). A distinct prospective native escalation
  admission (9), including the approval wait, passed. The denied worker's
  bounded sleep finished independently; its failure is not a successful
  cleanup observation.
- The first refusal run had three passes and one cleanup failure: attempting
  to close an already closed synthetic store (11). Cleanup was corrected to
  query its own store first; all four refusal cases then passed (13).
- Offline typechecking first failed on sandbox cache access (14). Separately
  admitted escalation 15 passed on both changed Python files.
- Two simultaneous complete focused runs passed all ten cases, with six
  distinct synthetic investigation UUIDs under one shared parent (16).
- After focused validation, all 2,162 protected files, including 113 SQLite
  files, retained their original sizes and SHA-256 identities (18).

## Complete validation

The full Python suite (19) ran **320 tests: 242 passed, 78 skipped, zero
failures/errors**, in 166.619 seconds. This includes the formerly failing
interruption test; no exclusion or skip was added to make it pass. The retained
full stderr has an existing workflow-test SQLite ResourceWarning. Skipped
evidence-dependent cases supply no fresh numerical validation.

The after-return comparison (27) confirms all 2,162 protected files, including
113 SQLite files, retained their original sizes and hashes, without restoration.
A separate during-run observation (22) also found no changes; it is explicitly
not the after-return observation.

Rust: all 113 tests passed (28), cargo check (23), fmt (30) and Clippy (31)
passed with the existing unused `Infeasible` warning. An attempted concurrent
second `validation` admission was refused while the Python run was pending;
no Rust worker launched from that refused request. The successful Rust run
received its distinct subsequent admission after the Python run completed.

## Independent review

Standards and Spec agents reviewed the live implementation against agreed
starting commit `25a9526` independently, without running tests or calling
historical controllers. Initial review action 21 is recorded failed because
it required corrections and included two failed read-only path guesses.

Standards: no documented violations or material baseline smells. It found the
replay helper reading the changed source; the original helper was preserved,
original wrapper bytes were retained with an asserted hash, and replay now
requires an explicit fresh output path. Corrected replay action 25 passed.

Spec: found the same replay defect plus the uncharged bootstrap failure. The
forward-debit correction described above reduces remaining allowances without
backdating. Both agents checked both corrections and the completed Python and
historical-identity results; neither found a remaining issue in those changes.
Final independent publication-helper and updated-doc reviews found no remaining
actionable findings. Both explicitly leave actual Git/completion/closure and
native process return for observation; their reports are retained separately
in the evidence archive.

## Resource and publication accounting

Raw command records include observed process start/finish, return codes and full
stdout/stderr. Nested fixture attempts and charges are separate from enclosing
session actions; their durations are enclosed, not added twice. Worker receipts
report sampled direct-child RSS, completed-child CPU and capture bytes where
observed. Complete authoring/review CPU, simultaneous process-tree peak memory,
hard memory/storage bounds and bootstrap cost measurements remain **Unavailable**.
Encoded regular-file bytes and compressed archive size are recorded separately
from logical action/unit counts. The Git index's unrelated staged entries are
preserved by committing only the explicitly listed ticket files.

The committed archive will capture the still-pending publication reservation.
The actual Git operations and substantive backup/hashing occur while it is
pending. Completion, closure and the minimal final receipt serialization tail
follow; the terminal record cannot measure its own last write and does not
claim that missing observation is zero cost. No follow-up commit is used to
self-certify the first commit's completion.
