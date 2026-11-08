# 11: Validate subnormal coordinate transformations

**What to build:** Handle the retained 1,024-row cyclic inverse-tail case through an explicit, tested coordinate-transformation policy that permits independently reliable normal and transpose answers without silently losing meaningful coefficients or weakening accuracy limits. Keep genuinely unsafe transformations and unavailable operations visible.

**Blocked by:** None (can start immediately; 09 — Measure the revised numerical foundation is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. The retained cyclic availability case is resolved; later foundation gates remain explicit.

- [x] Reproduce the foundation-v2 availability disagreement on the well-conditioned 1,024-row cyclic basis: exhaustive mode rejects a subnormal original-coordinate transformation during probing, while operational mode accepts the initial basis and rejects eight later candidates. Preserve the matching block-sparse control and the original observations.
- [x] Define and implement an explicit policy for rounding and underflow in coefficient, RHS, correction, and returned-answer transformations. Distinguish harmless inverse-tail effects from material information loss using a justified error treatment or a safer equivalent mapping; do not merely disable finite, overflow, nonzero-to-zero, or subnormal checks globally.
- [x] Demonstrate completed normal and transpose requests on the retained cyclic sequence, including its actual replacements, with independent original-coordinate equations and known/reference accuracy. Report acceptance and availability in both checking modes; diagnose any remaining differences rather than declaring matching failures a successful repair.
- [x] Cover underflow boundaries, zero and nonzero inputs, overflow, tiny but meaningful values, and singular originals whose transformed coefficients can appear nonsingular. Material coefficient loss and unreliable returned answers must remain explicit failures; stored original columns must not be silently altered to fit the scaled system.
- [x] Exercise accepted replacements, rejected candidates, fresh factorization, refinement corrections, and valid continuation after failure. Preserve transactional rollback of actual original/scaled columns and the applicable recovery/correction budgets.
- [x] Keep backward error at most 1e-12 and forward/independent supplied-system accuracy at most 1e-10, including stricter configured requests. Operational behavior must stay sparse and bounded without dense inverse storage, exact reference arithmetic, or exhaustive unit-RHS enumeration.
- [x] Add focused basis-solve regressions and a deterministic runnable demonstration. Retain transformation diagnostics, original-coordinate errors, operation/retry counts, failures, and operational versus exhaustive checking costs. Independent reference arithmetic remains outside the operational seam.
- [x] Preserve historical studies and version changed experiments. Document the transformation policy, its limitations and any remaining numerical gate, and any affected architectural decision. Leave the parent spec and experimental update cap unchanged; this ticket alone does not approve LP-engine planning.

## Context and scope

This addresses the second numerical-policy gate retained by ticket 09. Fixed
scaling remains the instance contract unless an alternative is explicitly
justified and tested with complete original-coordinate mappings. General
re-equilibration, conditioning-estimator changes, strong-scale recovery, and
LP-engine implementation are not prerequisites or additional deliverables.

## Comments

### Implementation completed — 2026-11-08

Published the [subnormal transformation report](../../../docs/subnormal-transformations.md)
with `subnormal-v1` reproduction, complete compressed raw observations, exact
small supplied-system/reference evaluation, mapping diagnostics and costs.
Historical foundation-v2 cap-8 observations independently confirm the original
eight operational candidate failures and exhaustive initial rejection. The
basis-solve regression was observed red before the policy change and green
for both modes afterward.

Only finite answer unscaling can use a minimum-subnormal absolute quantization
allowance. A sparse original-equation guard propagates it with upward error
arithmetic and a downward backward-error scale. Coefficients, incoming RHSs,
and incoming correction RHSs retain strict transformation checks; original
columns, fixed factors, tolerances, retry/correction budgets and cap 8 are
unchanged. A zero backward limit cannot accept positive mapping uncertainty.
The same guard applies to returned correction and internal diagnostic vectors.

Both checking modes now complete the unchanged 1,024-row cyclic sequence:
initial basis, sixteen replacements and 34 normal/transpose solves per mode.
Block controls also complete. Small regressions cover rounded tails/zeros,
meaningful tiny RHSs, coefficient rollback, overflow/check failures, rounded
correction vectors, strict zero tolerance, and accurate continuation.

All 3,284 corpus operations remain visible: 2,190 accepted, including 1,462
independently validated returned answers, 262 numerical failures and 832
unavailable operations. All 502 accepted exact small references pass; zero
mode outcome/value disagreements and zero oracle failures remain. All 200
conditioning variants preserve their expected acceptance/rejection outcomes.
The retained strong-scale failures are not repaired or hidden.

Validation: focused red/green and boundary regressions; typecheck; full unit
suite (63 passed); formatting; Clippy (only the existing unused Infeasible
warning); full independent release evaluation; missing mapping/example and
invalid exact-error negative checks. Historical conditioning-v1 evaluation
remains byte-identical. All measured source/executable hashes match metadata.

Historical studies, parent spec and ADRs are unchanged. Changed current studies
use new versions, and the repeated-study evaluator separately records mapping
cost. This targeted availability gate is resolved; conditioning is still
heuristic, and tickets 12 and 13 still gate the overall foundation verdict and
LP-engine planning.

Separate Standards and Spec reviews found no issues. Review independently
reproduced the complete reference output, verified source/executable provenance
and all eight cost rows, reran all 63 tests, and checked the mathematical guard,
negative diagnostic checks, historical failure counts, rollback, and budgets.
No review fixes were needed.
