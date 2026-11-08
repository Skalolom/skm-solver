# 10: Strengthen conditioning acceptance

**What to build:** Make the integrated sparse basis-solve seam reject the retained conditioning-estimator counterexample under a justified, bounded operational policy, while continuing to return independently accurate answers on supported controls. Expose the policy's uncertainty and cost rather than treating an inverse-norm estimate as a guaranteed error bound.

**Blocked by:** None (can start immediately; 09 — Measure the revised numerical foundation is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. The status records triage readiness; remaining foundation gates are retained below.

- [x] Reproduce the foundation-v2 missed conditioning rejection: the operational estimate is about 333,333 while the exact supplied-system and exhaustive normal condition numbers are about 500,000. Preserve the distinction between a missed policy rejection and the accurate answers observed for its tested right-hand sides.
- [x] Implement and explain a bounded operational acceptance policy that rejects this case, or explicitly reports that reliability cannot be established, without using known answers, exact reference arithmetic, dense inverse storage, or exhaustive unit-RHS validation operationally. Do not choose a multiplier or probe solely to recognize this fixture.
- [x] Test a deterministic family beyond the original fixture, including row/column permutations, transpose-related cases, and conditioning near the acceptance threshold. Independently compute actual supplied-system reference accuracy and small-case condition information; document remaining estimator limitations and avoid claiming a general upper bound or certificate from finite probes.
- [x] Preserve backward error at most 1e-12 and forward/independent supplied-system accuracy at most 1e-10, including stricter configured requests. Retain accurate well-conditioned controls so rejecting every basis cannot satisfy this ticket.
- [x] Exercise both solve directions after initialization, accepted replacements, scheduled refactorization, numerical recovery, and rejected candidates. A rejected replacement must preserve subsequent valid requests against the previously accepted actual basis.
- [x] Keep estimator and recovery work explicitly bounded. Document hard raw-solve bounds per operation independent of basis dimension, including retry paths, and verify that operational mode performs no exhaustive unit-RHS enumeration. Preserve the shared correction budget and at most one numerical fresh-factorization attempt per operation.
- [x] Add focused regressions through the basis-solve seam and a deterministic runnable demonstration with independent original-coordinate checks, conditioning diagnostics, outcomes, operation counts, and separately reported policy-check cost. Retain every failure and disagreement rather than changing the oracle to match the implementation.
- [x] Preserve historical foundation-v2 observations and version any changed experiment. Document the policy rationale, unresolved risks, and any affected architectural decision. Keep the parent spec and experimental update cap unchanged; completing this ticket alone does not approve LP-engine planning.

## Context and scope

This addresses the first numerical-policy gate retained by ticket 09. The
production direction remains sparse revised simplex with conditionally retained
faer, eta updates, and bounded refactorization. This ticket does not require a
new LU backend, an LP engine, exact certification, a universal conditioning
guarantee, or the other two numerical-policy gates. Its policy and demonstration
must stand alone so tickets 11 and 12 need not complete first.

## Comments

### Implementation completed — 2026-11-08

Published the [conditioning acceptance report](../../../docs/conditioning-acceptance.md)
and complete compressed raw/reference observations for `conditioning-v1`.
The integrated seam now takes the maximum of four bounded scalar inverse-norm
searches plus the historical ramp, using reproducible data-independent sign
starts. It rejects the retained approximately 500,000-condition case without
loosening tolerances or using a fixture-specific multiplier. Diagnostics expose
individual search estimates and their heuristic status; no certified bound is
claimed.

Exact offline references validate all 200 cyclic row/column permutation,
transpose, and threshold variants. Both modes accept the 100 lower-condition
variants and reject the 100 higher-condition variants. A replacement sequence
verifies eta acceptance, scheduled refactorization, conditioning rejection, and
accurate continuation against the preserved accepted basis.

The full demonstration retains 3,240 operations: 2,089 accepted, including
1,402 independently checked returned solve answers, 269 numerical failures,
and 882 unavailable operations. All 476 accepted small references pass exact
supplied-system/backward checks. The 51 remaining mode disagreements concern
the known cyclic subnormal transformation policy. Additional starts expose
that rule on eight more candidate replacements; this is retained availability
loss, not claimed as a repair for ticket 11.

Hard operational raw-solve bounds are 70 for factorization, 141 for replacement,
and 77 for a request including the maximum permitted shared corrections and
one fresh attempt. Observed maxima are 46, 77, and 43 respectively. The default
eta cap remains 8, tolerances and retry/correction limits are unchanged, and
historical evidence, parent spec, and ADRs remain intact. Changed safeguard and
repeated-experiment outputs carry new policy versions.

Validation: observed red/green retained-counterexample regression; focused
basis-solve regressions; typecheck; full unit suite (58 passed); formatting;
Clippy (only the existing unused Infeasible warning); complete exact probe
analysis; negative checks for missing reference/search records and excess raw
solves; historical ticket-08 evaluation remains byte-identical. Tickets 11–13
still gate the integrated numerical-foundation decision and LP-engine planning.

Separate Standards and Spec reviews found no remaining issues. Consolidated an
optional repeated CSC test setup into a private helper, reran the twelve focused
safeguard tests and checks, and refreshed source-hashed evidence and timing rows.
The Spec reviewer independently reproduced the exact evaluation; historical
observations and numerical policy limits remain unchanged.
