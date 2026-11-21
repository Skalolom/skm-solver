# Prospective escalation and terminal publication — ticket 89

This is a synthetic, tooling-only demonstration. It adds `workflow_control.py`
on top of tickets 76/79's retained `investigation_control.py` v2 timing contract.
It does not change the solver, historical controllers, declarations or ledgers.
The operational policy, provisional `faer`, eta cap 8 and LP-engine planning
block remain. Historical tickets 93–100 remain inapplicable. Ticket 88's complete
AFIRO mathematical packet, inconclusive controlled-investigation result and
separate-admission deviation, and ticket 86's unresolved deviation, are preserved.
No new mathematical LP acquisition, reference solve, constructor, adoption,
production integration, bindings, integer search or competitiveness claim follows.

## Admission and receipts

The ordinary path is prospective admission → work start → actual work finish →
stdout/stderr close and hash → receipt → completion → dependent admission.
The escalated path retains the original failure and charges, then obtains a
**distinct** admission → permission start → successful permission receipt →
external work start → actual work finish → capture → completion. Both paths then
require checking and a separately admitted publication. A pending publication
reservation cannot stand in for successful checking.

A workflow admission wraps a fresh administrative reservation, identifies the
investigation, attempt ordinal and random nonce, pins permission/work argv, and
optionally links the original failed/interrupted attempt with `--escalates`.
The original failure and units never change. A bare earlier reservation has no
workflow token and cannot launch a mediated permission request or worker. The
nonce binds operations; it is not a security boundary against ledger owners.

Every phase rechecks the actual token, latest attempt, pinned successful
prerequisites, pending state, latched stop, closure and both persisted deadlines.
The permission/work process is launched under the same ledger lock as this gate.
No automatic retry exists. Concurrent pending reservations hold possible-failure
capacity; success releases that capacity, while failures spend it. Action and
unit charges are never refunded, including corrected, discarded or escalated
attempts. Dependencies use the latest validated success, and a newer pending,
failed or different successful prerequisite invalidates an earlier pinned token.

Reservation-to-completion timing includes approval and coordination waits,
work, capture hashing and final completion. Equality with either deadline is
expired. Deadline observations and refusals are committed even when the requested
operation fails. A late operation receipt is retained as `late_phase_receipt`,
never accepted as timely success or allowed to unlock publication. Pending
reservations remain charged if the controller is killed or capture fails.
Original-process-group cancellation covers mediated subprocesses while the
wrapper lives; detached/remote workers and a killed wrapper require operator
cleanup. There is no background watchdog for external tools.

`execute` measures work finish and hashes actual stdout/stderr after closing
them. `complete` requires a successful work receipt and verifies that its captures
still match. Completion stores and checks the same timestamp. Files are ordinary
local evidence, not tamper-proof records or portable persisted clocks.

## External permission/tool boundary

`execute --phase permission` and `execute --phase work` mediate declared local
argv. The fixtures use synthetic permission workers. They do **not** intercept
Codex native approval dialogs, arbitrary `exec_command`, browser operations,
remote tools, other shells or direct calls to the older administrative CLI.
The old CLI remains available with its original attestation semantics; it must
not be represented as enforcing the new workflow protocol.

Where interception is unavailable, the operator must:

1. Retain the failed command's receipt/outcome. Before requesting permission or
   starting external continuation, call `admit` for a distinct declared action
   with its own live reservation; pass the original ordinal as `--escalates`.
2. Save the returned `token` object. Call `start --phase permission` with that
   token **before** making the external permission request. Save the returned
   operation receipt. Approval waits consume the existing deadlines.
3. Retain the actual permission result/capture. Use `receipt` with that exact
   operation receipt and `--capture PATH`. A receipt from another identity,
   nonce, ordinal or operation is refused. Operator attestations identify
   themselves as such; unobserved external finish times remain **Unavailable**.
4. Only after a timely successful permission receipt, call `start --phase work`,
   perform the pinned external operation, retain captures, record its receipt,
   then call `complete`. Recheck deadlines immediately before unmediated work.
   If the native tool combines approval and execution, its caller must perform
   this prospective admission before the combined call and retain the real
   combined receipt. The synthetic two-phase protocol does not automatically
   intercept or independently time the interior boundary of that tool.
5. On expiry, denial, exhaustion, closure or changed prerequisites, stop. Retain
   late/failure receipts and pending charges. Do not reset/replenish a store,
   reuse a failed reservation, backdate admission or create an unauthorized
   successor investigation. Capture/closure capacity must already be reserved.

Truthful external capture, operation identity, operator stopping and finite
external resource use remain operator obligations. Token/capture binding is a
bookkeeping guarantee, not independent proof that an external tool performed
its claimed work. No universal permission interception or stopping is claimed.

## Publication without circular self-measurement

`demonstrate_workflow_publication.py` runs the complete ordinary-failure,
separately admitted escalation, checking and publication paths in a fresh store.
Its ordinary action also charges local Git fixture setup. Publication writes a
precommit snapshot containing its **pending** reservation. The reserved worker
then performs real `git add`, `git commit`, `git rev-parse`, tracked-status
bookkeeping and bundle creation. Its stdout/stderr, work-finish and capture
receipts precede completion. Closure, a stable SQLite backup, final JSON ledger
and separate terminal receipt follow. The enclosing charged session command
observes the demonstration process and terminal file write through actual return.
Its backup/export work remains inside that enclosing synthetic reservation; a
standalone replay operator must also budget the complete command, including its
terminal exports, in the outer investigation.

The terminal receipt binds the investigation/attempt, committed snapshot SHA-256,
actual Git commit, Git bundle, actual work/capture/completion receipts, closed
SQLite backup and final JSON ledger by hashes. The bundle retains the actual
commit and its snapshot for offline inspection. The precommit snapshot explicitly
marks its future commit/completion **Unavailable (pending)**. It never certifies
them. The final ledger and terminal receipt remain outside that Git snapshot.
This avoids pretending a committed file measured its own future commit.

There is an explicit observation boundary: a receipt cannot measure the completion
of its own last write. The demonstration terminal receipt labels that write's
completion **Unavailable**; its enclosing parent records the observed process
return afterward. The enclosing receipt's own final write/ledger-commit tail is
also not recursively self-certified. These missing observations are not zero
cost, and do not authorize more work. Substantive terminal exports, backups and hashing must occur while the enclosing
publication/closure reservation is pending. Only the minimal final completion,
closure and receipt serialization tail is self-recording; its duration and own
write completion remain **Unavailable**, not part of a claimed measured interval. No chain
of extra commits is used to claim a self-contained measurement of future work.

For this repository change, the committed evidence is likewise a precommit
snapshot with a pending session publication reservation. A separate local
terminal record under `.scratch/sparse-milp-solver/ticket89/` records the actual
repository commit, post-commit capture and closure. The repository terminal helper
backs up and hashes its pending ledger before completing publication; the final
closure delta and final ledger JSON are part of the disclosed receipt tail. It
checks the completion result and final state before reporting success; a refused
or timed-out completion cannot be reported as successful publication. See the retained validation
record for the observation boundary; the committed report does not attest that
future operation completed.

## Reproduction

Use new output directories; existing stores/output directories are refused:

```sh
WORKFLOW_FIXTURE_OUTPUT=/private/tmp/ticket89-workflow-fixtures \
  python3 -m unittest discover -s scripts -p test_workflow_control.py -v
python3 scripts/demonstrate_workflow_publication.py /private/tmp/ticket89-publication
uvx --offline ty check scripts/workflow_control.py \
  scripts/test_workflow_control.py scripts/demonstrate_workflow_publication.py
```

These fixtures launch only synthetic local Python workers and local Git. They
never acquire inputs or launch HiGHS/SCIP. The focused controller compatibility
suite uses its own fresh `INVESTIGATION_FIXTURE_OUTPUT`. Complete validation and
independent review are recorded in
[the validation record](benchmarks/workflow-publication-v1/validation.md).

## Resource claims

Logical reservations/actions, units and failure slots describe admission work,
not memory or encoded bytes. Encoded artifacts have separately counted regular
file bytes and hashes. Captures/SQLite/Git bundles contain overhead. Authoring,
review and approval waits consume the shared wall interval. CPU, simultaneous
process-tree peak memory and hard memory/storage containment remain **Unavailable**.
The new-retained-artifact storage allowance is an operator accounting ceiling,
not an OS quota. Reused historical files for validation remain historical inputs,
not newly generated mathematical evidence. Only the documented local admission,
phase/dependency gates, deadline checks and live-wrapper process-group stopping
are demonstrated enforcement.
