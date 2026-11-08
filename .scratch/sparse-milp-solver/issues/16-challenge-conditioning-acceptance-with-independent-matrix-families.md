# 16: Challenge conditioning acceptance with independent matrix families

**What to build:** A reproducible conditioning-acceptance evaluation using matrix families structurally independent of the retained estimator counterexample. Show where bounded operational decisions agree with independent evidence, where conservative rejection limits availability, and whether new false acceptances expose unresolved reliability risks.

**Blocked by:** None (can start immediately; 13 — Reassess the numerical foundation is complete).

**Status:** ready-for-agent

- [ ] Define deterministic families beyond row/column permutations, transposes and threshold variants of the existing counterexample. Explain their distinct construction and the conditioning or estimator behavior each is intended to exercise; vary scale, dimension and RHS behavior without relying solely on one known inverse pattern.
- [ ] Run the pinned existing operational and exhaustive policies on identical actual bases and requests, in both normal and transpose directions. Include small systems suitable for high-accuracy independent analysis and representative sparse cases; record the policy/source version so this ticket can proceed independently of tickets 14 and 15.
- [ ] For small systems, independently assess actual supplied-system conditioning and returned-answer accuracy from the emitted coefficient/RHS bits. For larger cases, use independent original equations and known vectors or other justified references, and state the limits of the reference evidence. Agreement with exhaustive mode or a second LU is not the sole accuracy oracle.
- [ ] Distinguish a missed conditioning rejection from an inaccurate returned answer, a conservative rejection, a singular or unsupported input, and an unavailable or unreliable reference. Report all categories and thresholds explicitly; accurate answers do not erase a missed policy gate.
- [ ] Verify operational work bounds and absence of exhaustive unit-RHS probing in operational acceptance. Preserve the existing limits and policy for the baseline evaluation; keep offline high-accuracy work outside the numerical path and separate its cost.
- [ ] Turn each newly discovered failure into a minimal reproducible regression or explicit unresolved-case fixture, retaining the family that exposed it. A new estimator miss is a concrete blocker to assess, not a requirement to claim a universal estimator repair within this ticket.
- [ ] Provide a deterministic versioned command, complete raw outcomes, corpus/reference completeness checks, negative checks for missing evidence, independent evaluation and separated operational/exhaustive/offline costs. Retain every failed and unavailable operation and state which cases have no ordinary nonsingular reference.
- [ ] Publish findings and actionable limitations for the integrated reassessment. Preserve the original counterexample family, earlier observations, parent specification and experimental eta cap. Neither a clean finite sample nor expected rejection establishes a universal condition bound or resolves strong-scale operational availability.

## Context and scope

Foundation-v3 resolves the retained estimator counterexample and its tested
variants, but the bounded multi-start estimator remains heuristic. This slice
adds independent evidence and regression coverage rather than treating those
variants as broad reliability proof.

No new estimator algorithm or operational policy change is required to complete
this assessment. Any proposed repair must be justified separately; unresolved
findings remain visible to ticket 17. Historical policy provenance must remain
clear when that later study evaluates the ticket-15 policy against these cases.
