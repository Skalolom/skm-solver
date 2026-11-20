# First LP release evaluation approval and pause condition

**Disposition: approved-for-evaluation, not started.** The maintainer approved
`qualified-original-lp-v1` and the bounded ticket-84 evaluation scope in this
conversation, with the condition that they can pause the investigation:

> i approve these steps, but i should have an opportunity to pause the investigation

This approval supersedes the awaiting-decision disposition of ticket 83. The
original [candidate document](first-lp-release-contract-reconciliation.md) and
[inventory](benchmarks/first-lp-release-contract-v1.json) are preserved byte for
byte, including their historical awaiting-decision text. Approval binds the
following exact target, plus the pause condition below; it changes no numerical
predicate, tolerance, case selection or allowance.

| Approved authority | SHA-256 |
| --- | --- |
| Candidate document | `738f6e9da27a3974c1550b10c5c2d2d0e9f9053f04c29a08fb16c582433347e1` |
| Candidate inventory | `883c5806eae06323cc7bf60cf5758ddb6d57f96f386fa2127c1f883608c6bf3d` |

The separate [approval receipt](benchmarks/first-lp-release-evaluation-approval-v1.json)
pins this condition and the original authorities. The evaluation identity is
`qualified-original-lp-eval-v1`; its pre-evidence freeze must include the
receipt, this document, both approved target hashes and the complete inherited
scope. Numerical contract identity remains `qualified-original-lp-v1`.

Approved ceilings remain 26 actions, 100 weighted units, four failures and
7,200 seconds from investigation admission, including waits. The complete
invocation, work, reference, storage and memory conditions in the approved
candidate remain binding. No new application acquisition, installation or
external reference solve is authorized. Approval does not start a ledger or
spend those allowances.

## Maintainer pause and explicit resumption

Before evidence starts, ticket 84 must arrange controlled, interruptible worker
launches and progress checkpoints that allow the maintainer's instruction to
be received during the investigation. Do not launch an unattended detached
sequence that prevents responding to the maintainer. Provide a progress update
at least every 60 seconds while working; poll active tool sessions in short
intervals, at most 10 seconds per wait, rather than holding a long blocking call.

On receiving an instruction such as **pause**, stop admitting or launching new
investigation work immediately. Interrupt active local wrappers/workers and
their original process groups using the existing runner's cancellation path;
collect available partial stdout/stderr and ledger receipts. Do not wait for a
whole numerical phase to finish before attempting interruption. Cancellation
has host/tool scheduling latency; it is not a hard real-time guarantee, and
detached/remote/uninterruptible work must not be assumed stopped without
observation. Report any work whose termination cannot be verified.

Record the maintainer request, interrupted attempts, partial results, remaining
allowances and observed stop state. Interruption is not success: admitted
actions/units stay charged and an interrupted attempt consumes a failure slot
under the existing [admission workflow](investigation-control.md). Pausing is
an operator launch hold, not a new ledger command, a refunded attempt or a
proof that interruption has been implemented or tested for ticket 84.

Resume only after an explicit maintainer instruction such as **resume**.
First inspect the same ledger and original target, ensure active workers have
stopped, and recheck dependencies, time and all remaining budgets. A retry
requires a distinct permitted admission with its original charges preserved;
do not overwrite captures or assume a failed prerequisite succeeded. If no
allowed continuation exists, report that fact instead of starting one.

The [reservation-to-completion contract](administrative-action-deadlines.md)
does **not** stop its clocks during a pause. Action/shared deadlines continue;
there is no automatic extension, reset or replenishment. A pause can therefore
exhaust the existing attempt. A closed, expired or otherwise stopped attempt
cannot be resumed or reopened; further evidence would require separately
authorized work and retained historical charges. Mere passage of time never
resumes the investigation. The ability to pause does not require an automatic
approval question after every action or phase.

## Scope of permission and handoff

Ticket 83's approval prerequisite is satisfied. Ticket 84 still needs its fresh
immutable declaration, admission, target/dependency freeze and workable pause
controls before evidence. The current state is **not started**, not paused:
the maintainer requested a future pause capability, not an immediate pause.
No new numerical evidence, acquisition, reference solve or closed replay was
performed while recording approval.

Ticket 85 retains its independent review and separate explicit architectural
decision before changing guarantees or LP-engine planning permission. Current
operational policy, provisional faer, eta cap 8 and the blocked planning gate
remain unchanged. No LP engine implementation or operational adoption is
approved by this handoff; tickets 86–92 remain inapplicable.
