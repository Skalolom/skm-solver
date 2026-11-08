# 11: Validate subnormal coordinate transformations

**What to build:** Handle the retained 1,024-row cyclic inverse-tail case through an explicit, tested coordinate-transformation policy that permits independently reliable normal and transpose answers without silently losing meaningful coefficients or weakening accuracy limits. Keep genuinely unsafe transformations and unavailable operations visible.

**Blocked by:** None (can start immediately; 09 — Measure the revised numerical foundation is complete).

**Status:** ready-for-agent

- [ ] Reproduce the foundation-v2 availability disagreement on the well-conditioned 1,024-row cyclic basis: exhaustive mode rejects a subnormal original-coordinate transformation during probing, while operational mode accepts the initial basis and rejects eight later candidates. Preserve the matching block-sparse control and the original observations.
- [ ] Define and implement an explicit policy for rounding and underflow in coefficient, RHS, correction, and returned-answer transformations. Distinguish harmless inverse-tail effects from material information loss using a justified error treatment or a safer equivalent mapping; do not merely disable finite, overflow, nonzero-to-zero, or subnormal checks globally.
- [ ] Demonstrate completed normal and transpose requests on the retained cyclic sequence, including its actual replacements, with independent original-coordinate equations and known/reference accuracy. Report acceptance and availability in both checking modes; diagnose any remaining differences rather than declaring matching failures a successful repair.
- [ ] Cover underflow boundaries, zero and nonzero inputs, overflow, tiny but meaningful values, and singular originals whose transformed coefficients can appear nonsingular. Material coefficient loss and unreliable returned answers must remain explicit failures; stored original columns must not be silently altered to fit the scaled system.
- [ ] Exercise accepted replacements, rejected candidates, fresh factorization, refinement corrections, and valid continuation after failure. Preserve transactional rollback of actual original/scaled columns and the applicable recovery/correction budgets.
- [ ] Keep backward error at most 1e-12 and forward/independent supplied-system accuracy at most 1e-10, including stricter configured requests. Operational behavior must stay sparse and bounded without dense inverse storage, exact reference arithmetic, or exhaustive unit-RHS enumeration.
- [ ] Add focused basis-solve regressions and a deterministic runnable demonstration. Retain transformation diagnostics, original-coordinate errors, operation/retry counts, failures, and operational versus exhaustive checking costs. Independent reference arithmetic remains outside the operational seam.
- [ ] Preserve historical studies and version changed experiments. Document the transformation policy, its limitations and any remaining numerical gate, and any affected architectural decision. Leave the parent spec and experimental update cap unchanged; this ticket alone does not approve LP-engine planning.

## Context and scope

This addresses the second numerical-policy gate retained by ticket 09. Fixed
scaling remains the instance contract unless an alternative is explicitly
justified and tested with complete original-coordinate mappings. General
re-equilibration, conditioning-estimator changes, strong-scale recovery, and
LP-engine implementation are not prerequisites or additional deliverables.
