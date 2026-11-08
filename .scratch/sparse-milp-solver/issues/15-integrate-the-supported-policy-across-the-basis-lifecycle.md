# 15: Integrate the supported policy across the basis lifecycle

**What to build:** Apply the policy supported by ticket 14 through the complete basis lifecycle, returning an answer only when the documented online checks support it and preserving explicit failure otherwise. Demonstrate reliable continuation through accepted updates, rejected candidates, refinement and refactorization in both solve directions.

**Blocked by:** 14 — Establish online accuracy and input-sensitivity checks.

**Status:** ready-for-agent

- [ ] Adopt only the alternative justified by ticket 14, with an explicit supported-case contract. Explain any change to the existing joint conditioning gate and distinguish basis readiness from per-request acceptance. If ticket 14 establishes no viable alternative, retain operational rejection and demonstrate that policy through the lifecycle instead; record why adoption was declined.
- [ ] Exercise initialization, normal and transpose requests, accepted eta updates, repeated replacements, scheduled refactorization, bounded numerical recovery, rejected-candidate rollback and subsequent continuation. Assemble every actual reference basis independently from supplied columns.
- [ ] Verify that all public operations preserve the documented basis-state invariants. A failed candidate must not alter the accepted basis, and a failed request must not silently solve a different basis or RHS. A successful answer in one direction must not imply unchecked reliability in the other.
- [ ] Apply the supported accuracy and sensitivity reporting rules to updated and freshly refactored representations of equivalent actual systems. Preserve strict coefficient/RHS transformations, checked answer mapping and original-coordinate residual validation; account for transformation and correction uncertainty wherever the adopted rule relies on it.
- [ ] Retain the existing numerical limits, a shared finite correction budget and at most one numerical fresh-factorization attempt per operation. Record and verify actual work bounds, including failed work; operational acceptance must not use exact references, known answers or exhaustive unit-RHS probing.
- [ ] Add focused regressions and a deterministic versioned demonstration covering supported answers and unsupported cases. Vary strong scaling, RHS direction and cancellation around the retained family, and include singular, unrepresentable, stagnated and small-residual inaccurate controls. Keep every failed and unavailable operation visible.
- [ ] Independently validate returned answers in original coordinates using known vectors and supplied-system references as applicable. Report supplied-system, generating-vector and RHS-generation errors separately, with unchanged thresholds; label sensitivity assumptions and unavailable diagnostics explicitly.
- [ ] Publish the resulting operational policy, comparison with the prior policy, bounded recovery behavior, accuracy/availability results and checking costs. Preserve historical studies and the parent specification; retain default eta cap 8 unless a later integrated assessment supports a change. Identify any architectural conflict explicitly rather than silently changing the decision.

## Context and scope

Ticket 14's completion provides an assessed policy, not an assumed positive
result. This slice verifies its operational consequences end to end, including
the supported rejection branch if no alternative is justified. Conservative
rejection can be correct behavior while availability remains unresolved.

This is basis-operation work, not LP feasibility or unboundedness classification.
The later integrated reassessment decides whether the evidence supports
LP-engine planning.
