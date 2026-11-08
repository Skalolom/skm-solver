# 12: Assess recovery for strongly scaled solves

**What to build:** Establish an evidence-backed bounded recovery or supported-case policy for the retained strongly scaled basis. Return solutions only when accuracy for the actual supplied system is supported, distinguish that accuracy from error relative to a generating vector, and explicitly retain unsupported or unreliable cases.

**Blocked by:** None (can start immediately; 09 — Measure the revised numerical foundation is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. Assessment is complete; the strong-scale operational gate remains unresolved.

- [x] Reproduce the foundation-v2 scale-power-2 control at initialization and replacement checkpoints 1, 4, and 32 in both solve directions. Preserve the eight retained transpose accuracy failures, the original IEEE-754 systems, and the distinction between legacy backward-only results and integrated initial-basis rejection.
- [x] Compare no scaling and row/column scaling against independent high-accuracy references for the actual rounded coefficients and RHSs. Separately report supplied-system solve error, generating-vector error, RHS-generation error, original residual/backward error, and reliability diagnostics; agreement with fresh LU is not the independent oracle.
- [x] Evaluate at least one justified bounded recovery or scaling/refinement alternative against the existing behavior, with deterministic experiments that can show improvement or rule the alternative out. Explain whether failure comes from basis acceptance, the numerical solve, transformation, correction stagnation, or the information already lost in the supplied RHS. Repeating the existing report without a new tested alternative does not satisfy this criterion.
- [x] If an alternative is supported, integrate it through the basis-solve seam and test both directions, replacements, rejection/rollback, recovery, and continuation. If no alternative is supported, publish the comparison evidence and an explicit supported-case policy, including diagnostic regressions and the remaining gate; do not label the numerical problem solved merely because rejection is expected.
- [x] Preserve the original backward limit of 1e-12 and external supplied-system and generating-vector reporting thresholds of 1e-10. Define the acceptance contract explicitly: a supplied-system solution must not imply recovery of its generating vector, and an inaccurate or unavailable answer must not be counted as solved. Do not loosen limits or hide failures to obtain a positive verdict.
- [x] Keep operational arithmetic within the existing f64 prototype scope. Bound every new attempt and correction path, retain at most one numerical fresh-factorization attempt per operation and a shared finite correction budget, and report actual solve counts. High-accuracy reference arithmetic remains an offline oracle, not a new exact-solver feature.
- [x] Add focused regressions and a documented deterministic command retaining complete raw outcomes, unavailable references, accuracy comparisons, diagnostic steps, and separated operational/recovery/oracle costs. Retain well-conditioned controls and failed cases, including cases where refinement cannot help.
- [x] Preserve earlier studies and version changed experiments. Record the resulting supported-case policy, unresolved risks, and any affected architectural decision. Keep the parent spec and experimental update cap unchanged; the later integrated reassessment decides whether any remaining gate blocks LP-engine planning.

## Context and scope

This addresses the third numerical-policy gate retained by ticket 09. The
experiment must not promise to reconstruct information lost during RHS
generation. It can complete with evidence supporting explicit numerical failure
for some inputs, while leaving the foundation provisional. Changes to the
conditioning estimator and subnormal policy are independent work; evaluate
against the available policies and record their versions without waiting for
tickets 10 or 11. Their combined behavior is assessed by ticket 13.

## Comments

### Implementation completed — 2026-11-08

Published the [strong-scale recovery assessment](../../../docs/strong-scale-recovery.md)
with a deterministic `strong-recovery-v1` command, complete retained observations,
exact supplied-bit reference evaluation, and separate offline-reference timing.
The sixteen legacy controls retain their original matrix/RHS/generating-vector
bits and all eight transpose accuracy failures.

Evaluated fresh checkpoint snapshots with no scaling, max-norm scaling and
power-of-two scaling, each with zero versus three shared compensated-original-
residual corrections. All iterates and both bounded attempt outcomes are
retained. A diagnostic request permits at most five raw solves and one fresh
factorization, without resetting correction budgets or accessing known answers.
Candidates are selected by original residual only and never set operational
accepted flags.

All twelve three-correction strong transpose candidates meet supplied-system
accuracy, while their generating-vector error remains around 3e-6 to 4e-6,
matching independent RHS-generation error. Binary scaling alone is not a cure.
No tested alternative is adopted operationally: all 48 strong operational paths
still fail the unchanged original-basis conditioning gate, leaving their
requests unavailable. This is supported diagnostic improvement, not proof that
the operational numerical problem is solved or that lost RHS information can
be recovered.

The corpus retains 24 systems, 96 operational paths (48 accurate healthy answers,
48 strong basis failures and unavailable requests), and 112 diagnostic trials.
Of 104 candidate vectors, 92 pass exact supplied-system/backward checks and
12 fail accuracy; eight trials have no candidate. Two singular references and
two exact solutions outside f64 range remain explicit. Candidate vectors are
not added to operational solved counts.

Validation: observed red/green new-seam tests; focused bounded-budget and
unsupported-case regressions; typecheck, formatting, Clippy; full suite
(67 passed); exact reference evaluation; missing system/iterate/attempt and
excess-correction negative checks. All 16,011 non-timing lines of the prior
subnormal probe are unchanged. Measured sources and executable match retained
hashes. Default tolerances, retry/correction rules, eta cap 8, historical studies,
parent spec and ADRs are unchanged.

The supported-case policy keeps operational checks mandatory and strong cases
explicitly unsolved. Ticket 13 must assess the combined evidence and remaining
online-reliability/input-sensitivity gate before LP-engine planning proceeds.

Separate Standards and Spec reviews found no remaining issues. Independent
review reproduced all exact-reference output and verified provenance, tables,
counts, budgets and the supported-case policy. Consolidated the optional
repeated stop formatting; refreshed evidence and timing rows match current
sources, with all numerical/non-timing records unchanged.
