# 76: Enforce investigation limits before launching work

**What to build:** Give the maintainer a demonstrable evidence-investigation CLI workflow that records and reserves shared allowances before launching work, stops dependent work after failure, and refuses new actions once a declared stop condition is reached. Prevent the scheduling and accounting failures observed in ticket 75 without reopening its closed investigation.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-20. Controlled workflow tooling only;
see the [workflow](../../../docs/investigation-control.md) and
[validation capture](../../../docs/benchmarks/investigation-control-v1/validation-notes.md).

- [x] Define one investigation identity, immutable declared allowances, action dependencies and success/failure classifications. Cover discovery, acquisition, setup, import, reference solving, independent checking and publication work admitted to that investigation. State which controls are enforced and which require recorded administrative admission; do not claim control of unmediated external tools.
- [x] Demonstrate an end-to-end controlled CLI sequence from action admission through subprocess/output validation to its final ledger and disposition. Reserve allowance before launch; keep successful, failed, corrected, discarded, escalated and interrupted work charged. A retry must consume remaining allowance rather than reset it.
- [x] Assign unique action identities and record reservation, start, completion and disposition without races or duplicate attempt ordinals. Preserve partial stdout/stderr and interrupted reservations; reject accidental overwrite or silent reuse of closed investigations. State how pending or interrupted actions affect remaining allowance.
- [x] Make each dependent launch wait for the prerequisite's validated outcome. A failed import must prevent its dependent audit/solve; a failed source extraction must prevent a search of its absent output. Validate semantic success where process exit alone is insufficient, including an empty HTTP response or a checker reporting an unusable candidate.
- [x] Refuse launches after a shared failure, action-count, wall-time or other declared admission ceiling is exhausted, including commands submitted in the same sequence. Bound admitted subprocess duration by its own limit and the remaining investigation deadline. Record cancellation/timeout and child-process handling; identify any controls that cannot be demonstrated.
- [x] At the public CLI boundary, use controlled fixtures to reproduce the ticket-75 failure-then-launch pattern, failed dependency scheduling, overlapping reservations and duplicate logger ordinals, semantic output failure and interrupted work. Verify that no forbidden child starts, no allowance is refunded and the final ledger preserves every attempt. Keep these fixtures distinct from application evidence and reference-solver internals.
- [x] Publish reproduction instructions and the scoped cost of this tooling validation. Distinguish logical/encoded storage, observed memory and enforced limits; missing measurements remain Unavailable. Do not turn this narrow workflow into a general execution platform or claim universal hard process-memory control.
- [x] Preserve ticket 75's negative result, post-limit worker, historical failures, inputs, captures and costs without numerical reevaluation. Preserve tickets 73–74, the parent specification, ADRs, retained policy, provisional faer and experimental eta cap 8. Keep LP-engine planning blocked; authorize no owned constructor, adoption, production integration, bindings, integer search or whole-solver performance claim.

## Comments

### Published after ticket 75's negative result — 2026-11-20

Approved in conversation as proposal 81; published as 76 at the maintainer's
request, before the older inapplicable tickets. This is an approved workflow
prerequisite for the new investigation, not a new architectural solver gate.
It does not prescribe ticket 75's chosen twelve-failure allowance for future work.

### Implementation and scope — 2026-11-20

Implement a separate finite-investigation CLI with immutable declarations,
transactional reservation and unique attempt identities, validated prerequisite
outcomes, semantic output checks, shared admission ceilings, subprocess
timeouts/cancellation, retained partial captures and explicit administrative
admission. Pending/interrupted reservations remain charged; retries and
corrections consume remaining allowance. Reject overlapping declared output
ownership before launch.

Demonstrate all declared stages using synthetic fixtures, preserve every
admitted attempt and disposition, and close the tooling-only identity. Public
CLI regressions cover same-sequence post-failure launch refusal, dependency
failures, overlapping reservations, semantic failures and interruption. Publish
raw captures, ledgers, scoped measured costs and reproduction instructions.
POSIX group control excludes detached/remote jobs; wrapper SIGKILL requires
recorded operator child cleanup and leaves its reservation unresolved. External
tools require pre-admission and operator attestations; actual external stopping,
output validation and resource limits are not automatically enforced.

This completion establishes the workflow prerequisite only. Preserve ticket
75's negative result, post-limit worker, historical failures/costs and unchanged
artifacts, without numerical reevaluation. Tickets 73–74, the specification,
ADRs, retained policy, provisional faer and experimental eta cap 8 are unchanged.
LP-engine planning stays blocked, with no constructor, adoption, production,
bindings, integer-search or whole-solver performance authority.
