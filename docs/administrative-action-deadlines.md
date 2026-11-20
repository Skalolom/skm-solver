# Administrative action deadlines — ticket 79

New investigation stores enforce `reservation-to-completion-v2`. This tooling
correction does not repair ticket 77's timing history or reopen its closed
attempt. Ticket 76's original demonstration and all historical stores remain
unchanged. Stores without the new contract metadata retain the earlier timing
behavior; their old declarations must not be presented as satisfying v2.

## Timing contract

The immutable declaration may explicitly specify
`"timing_contract": "reservation-to-completion-v2"`; new stores default to that
contract and persist it separately from the original declaration hash. No other
contract is accepted by `init`. Each action has exactly one timing allowance,
`timeout_seconds`. Unknown fields such as `approval_wait_seconds` and
`work_timeout_seconds` are rejected before store creation. Prose must agree with
the encoded allowance before launch; the CLI cannot detect contradictory prose.

Reservation starts the clock. Each new attempt persists its wall and monotonic
reservation times and effective deadlines: reservation plus `timeout_seconds`,
capped by the shared investigation deadline. Approval and coordination waits,
external work, capture collection and completion/validation all consume this
interval. Time is not restarted on permission approval, subprocess start or
completion. A completion is timely only when recorded before both deadlines;
equality is expired. A fast transfer after a long approval wait is still late.
An operator cannot backdate an attestation to obtain success.
Completion compares the exact wall timestamp it saves, paired with its monotonic
observation, so a clock boundary crossed while processing the request cannot
leave a successful completion timestamp past its deadline. Reservation is
timestamped at the transaction's admission observation; database commit and
receipt printing are subsequent bookkeeping, not new work allowances.

`status`, admission, completion, disposition and closure observe the persisted
clocks inside the ledger transaction. A pending administrative action observed
past either deadline becomes `timed_out`, with a `deadline_observed` event.
Its original reservation, effective deadlines, dependencies and full action/unit
charges remain. The failure slot becomes spent. The observation time in
`completed` is **not** an observed external finish time. Receipts and operator
notes must describe actual work separately.

An administrative expiry latches the investigation's `stopped` reason, even
when action, unit, failure and shared time allowances remain. All later
admissions, including independent actions, publication and retries, are refused.
A dependency requires the latest attempt's validated `succeeded` state; a late
receipt never grants that state. Publication mediated by this CLI is subject to
the same checks. Status and closing an expired attempt remain available.

`complete` after expiry retains one `late_attestation` event with the requested
outcome and note, leaving `timed_out` and its original expiry observation intact.
A requested success returns a nonzero refusal with `value=timed_out`; a late
failure/interruption receipt can be recorded without claiming timeliness.
Repeated late attestations are refused. Disposition labels cannot change the
outcome, erase receipts, clear the stop or refund any charges. Timely failures,
corrections and escalated continuations require distinct admissions within the
remaining allowances; an exhausted/stopped attempt has none available. No reset,
reopen or replenishment operation exists. Another investigation requires its
own authorization and must retain historical charges.

Wall and monotonic deadlines are both persisted. An observed change larger than
one second in the wall-minus-monotonic offset fails closed and latches a stop in
new stores. Restoring a clock cannot clear an observed stop. Stores remain local,
same-machine, same-boot bookkeeping; these clocks do not prove clock-tampering
resistance or reliable migration across boots/machines. Deadline observation is
lazy: without a CLI invocation there is no watchdog to kill an external tool.
Subprocess launch rechecks deadlines and stop state; running wrappers observe a
latched stop and cancel their original process groups. Detached or remote work
and external tools still require operator stopping and truthful retained receipts.

## Reproduction and demonstrated scope

From the repository root, use a fresh directory:

```sh
INVESTIGATION_FIXTURE_OUTPUT=/private/tmp/admin-deadline-fixtures \
  python3 -m unittest discover -s scripts -p test_investigation_control.py \
  -k administrative_deadline -v
```

These tests exercise the actual CLI in separate processes, using synthetic
work and short real waits. The conflicting-declaration fixture creates no store.
Late external completion cannot unlock a marker-writing dependent or a later
independent action. Pending overdue approval is discovered by publication
admission itself, with no intervening status call. An escalated retry is refused
and its prior attempt remains charged. Another fixture crosses the shared
deadline, and an independent timely store validates completion and publication.
Every fixture retains its CLI receipts and final ledger when the environment
variable is set. The shared and timely stores have separate saved declarations
and ledger snapshots. The fixtures are scheduling controls, never application
evidence or reference-solver candidates.

See the [validation record](benchmarks/administrative-deadlines-v1/validation.md)
for measured commands, outcomes, finite allowances, failures and storage.
Administrative development/storage ceilings and external-tool stopping are not
universal OS enforcement. Logical action/unit accounting, encoded file bytes,
observed child RSS and actually enforced admission checks are separate claims.
Complete authoring/review CPU and memory, simultaneous process-tree peak memory
and universal hard memory limits remain **Unavailable**.

Tickets 73–75's negative results, ticket 76's original demonstration, tickets
77–78's closed dispositions, historical evidence and charges, the parent
specification and ADRs are preserved. Retain the operational policy, provisional
`faer` and eta cap 8. LP-engine planning remains blocked; older tickets 82–86
remain inapplicable for their existing attempts. No application evidence
investigation, constructor implementation, adoption, production integration,
bindings, integer search or whole-solver competitiveness claim is authorized.
