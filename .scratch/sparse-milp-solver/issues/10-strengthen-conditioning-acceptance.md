# 10: Strengthen conditioning acceptance

**What to build:** Make the integrated sparse basis-solve seam reject the retained conditioning-estimator counterexample under a justified, bounded operational policy, while continuing to return independently accurate answers on supported controls. Expose the policy's uncertainty and cost rather than treating an inverse-norm estimate as a guaranteed error bound.

**Blocked by:** None (can start immediately; 09 — Measure the revised numerical foundation is complete).

**Status:** ready-for-agent

- [ ] Reproduce the foundation-v2 missed conditioning rejection: the operational estimate is about 333,333 while the exact supplied-system and exhaustive normal condition numbers are about 500,000. Preserve the distinction between a missed policy rejection and the accurate answers observed for its tested right-hand sides.
- [ ] Implement and explain a bounded operational acceptance policy that rejects this case, or explicitly reports that reliability cannot be established, without using known answers, exact reference arithmetic, dense inverse storage, or exhaustive unit-RHS validation operationally. Do not choose a multiplier or probe solely to recognize this fixture.
- [ ] Test a deterministic family beyond the original fixture, including row/column permutations, transpose-related cases, and conditioning near the acceptance threshold. Independently compute actual supplied-system reference accuracy and small-case condition information; document remaining estimator limitations and avoid claiming a general upper bound or certificate from finite probes.
- [ ] Preserve backward error at most 1e-12 and forward/independent supplied-system accuracy at most 1e-10, including stricter configured requests. Retain accurate well-conditioned controls so rejecting every basis cannot satisfy this ticket.
- [ ] Exercise both solve directions after initialization, accepted replacements, scheduled refactorization, numerical recovery, and rejected candidates. A rejected replacement must preserve subsequent valid requests against the previously accepted actual basis.
- [ ] Keep estimator and recovery work explicitly bounded. Document hard raw-solve bounds per operation independent of basis dimension, including retry paths, and verify that operational mode performs no exhaustive unit-RHS enumeration. Preserve the shared correction budget and at most one numerical fresh-factorization attempt per operation.
- [ ] Add focused regressions through the basis-solve seam and a deterministic runnable demonstration with independent original-coordinate checks, conditioning diagnostics, outcomes, operation counts, and separately reported policy-check cost. Retain every failure and disagreement rather than changing the oracle to match the implementation.
- [ ] Preserve historical foundation-v2 observations and version any changed experiment. Document the policy rationale, unresolved risks, and any affected architectural decision. Keep the parent spec and experimental update cap unchanged; completing this ticket alone does not approve LP-engine planning.

## Context and scope

This addresses the first numerical-policy gate retained by ticket 09. The
production direction remains sparse revised simplex with conditionally retained
faer, eta updates, and bounded refactorization. This ticket does not require a
new LU backend, an LP engine, exact certification, a universal conditioning
guarantee, or the other two numerical-policy gates. Its policy and demonstration
must stand alone so tickets 11 and 12 need not complete first.
