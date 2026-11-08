# 15: Integrate the supported policy across the basis lifecycle

**What to build:** Apply the policy supported by ticket 14 through the complete basis lifecycle, returning an answer only when the documented online checks support it and preserving explicit failure otherwise. Demonstrate reliable continuation through accepted updates, rejected candidates, refinement and refactorization in both solve directions.

**Blocked by:** 14 — Establish online accuracy and input-sensitivity checks.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. See [the adopted lifecycle policy](../../../docs/bounded-basis-lifecycle.md). Broader numerical readiness remains ticket 17.

- [x] Adopt only the alternative justified by ticket 14, with an explicit supported-case contract. Explain any change to the existing joint conditioning gate and distinguish basis readiness from per-request acceptance. If ticket 14 establishes no viable alternative, retain operational rejection and demonstrate that policy through the lifecycle instead; record why adoption was declined.
- [x] Exercise initialization, normal and transpose requests, accepted eta updates, repeated replacements, scheduled refactorization, bounded numerical recovery, rejected-candidate rollback and subsequent continuation. Assemble every actual reference basis independently from supplied columns.
- [x] Verify that all public operations preserve the documented basis-state invariants. A failed candidate must not alter the accepted basis, and a failed request must not silently solve a different basis or RHS. A successful answer in one direction must not imply unchecked reliability in the other.
- [x] Apply the supported accuracy and sensitivity reporting rules to updated and freshly refactored representations of equivalent actual systems. Preserve strict coefficient/RHS transformations, checked answer mapping and original-coordinate residual validation; account for transformation and correction uncertainty wherever the adopted rule relies on it.
- [x] Retain the existing numerical limits, a shared finite correction budget and at most one numerical fresh-factorization attempt per operation. Record and verify actual work bounds, including failed work; operational acceptance must not use exact references, known answers or exhaustive unit-RHS probing.
- [x] Add focused regressions and a deterministic versioned demonstration covering supported answers and unsupported cases. Vary strong scaling, RHS direction and cancellation around the retained family, and include singular, unrepresentable, stagnated and small-residual inaccurate controls. Keep every failed and unavailable operation visible.
- [x] Independently validate returned answers in original coordinates using known vectors and supplied-system references as applicable. Report supplied-system, generating-vector and RHS-generation errors separately, with unchanged thresholds; label sensitivity assumptions and unavailable diagnostics explicitly.
- [x] Publish the resulting operational policy, comparison with the prior policy, bounded recovery behavior, accuracy/availability results and checking costs. Preserve historical studies and the parent specification; retain default eta cap 8 unless a later integrated assessment supports a change. Identify any architectural conflict explicitly rather than silently changing the decision.

## Context and scope

Ticket 14's completion provides an assessed policy, not an assumed positive
result. This slice verifies its operational consequences end to end, including
the supported rejection branch if no alternative is justified. Conservative
rejection can be correct behavior while availability remains unresolved.

This is basis-operation work, not LP feasibility or unboundedness classification.
The later integrated reassessment decides whether the evidence supports
LP-engine planning.


## Comments

Adopted the ticket-14 sufficient supplied-system rule as an explicitly selected
`BoundedBasis` policy. Both original-coordinate weighted comparison conditions
and completed LU establish readiness; each returned normal/transpose answer
additionally needs its own enclosed forward/backward error bounds. The earlier
conditioning-floor policy remains available. Fixed factors, strict coefficient/
RHS transformations and checked answer mapping remain in force.

Replacements stage actual columns and etas, with transactional rollback and at
most one fresh candidate attempt. Solve recovery retries the identical actual
basis/RHS/direction; its fresh representation commits only after request
acceptance. Failed requests preserve the prior eta state. Witness solves double
as corrections when required, sharing the finite three-correction budget. The
request limit is seven raw solves and one fresh attempt; zero correction budget
permits four raw solves. No operational oracle, known vector or exhaustive unit
probing is used.

The `bounded-lifecycle-v1` locked release study retains 60 sessions and 2,784
operations, including all 32 replacements of the three generated scaling
families at caps 1/4/8/16 under max-norm and binary factors. Alternate/cancellation
RHSs and declared fixed-coefficient RHS sensitivity boxes are included. Small
controls cover candidate-pivot and both-direction eta recovery, rollback,
unrepresentable requests, singular/unsupported initialization, stagnation,
zero correction budget and continuation under unchanged strict limits.

Independent exact supplied-bit evaluation verifies 1,876 returned answers,
808 accepted replacements and 52 accepted initializations. All 24 failures and
24 unavailable requests remain explicit. There are 252 distinct reference
systems, including three without unique nonsingular references and one with
an exact answer outside f64. Maximum supplied-system error is 3.546838e-11;
generating-vector error reaches 4.357352e-6 and is reported separately. The run
retains 312 fresh-path attempts and 304 applied corrections; observed per-event
maxima are six raw solves, two corrections and one fresh attempt.

Validation: observed red/green seam cycles; seven focused lifecycle regressions;
full Rust suite (79 passed), final focused candidate-pivot check, typecheck,
formatting and Clippy (only existing unused `Infeasible`); complete independent
reference/state/bound/sensitivity/source audit; all 2,941 historical ticket-14
non-timing records unchanged. Negative checks reject missing events, matrices,
columns, steps, sessions or summary, altered absolute bounds, excess work and
changed eta-state reports. The report links complete raw data, exact evaluation
and separate offline cost. Default cap 8, earlier studies, ADRs and parent spec
remain unchanged.

Separate Standards review found no rule or ADR violations and three optional
maintenance suggestions: typed event records, shared result formatting and
shared diagnostic finalization. These nonblocking cleanups are deferred.
Spec review caught a configurable pivot threshold that could drop below the
retained 1e-12 safeguard. Fixed it with a failing-then-passing regression;
default and tightened thresholds remain valid. All 79 tests pass again and
all 6,746 non-timing lifecycle records match the prior capture. Refreshed
evidence and report tables use the final source hashes.

Final independent Spec review reports no remaining findings, reproduces the
analysis byte for byte, and verifies all 27 source hashes, executable, 24 cap
values, 33 phase sums, timing/resource observations, counts and bounded work.
