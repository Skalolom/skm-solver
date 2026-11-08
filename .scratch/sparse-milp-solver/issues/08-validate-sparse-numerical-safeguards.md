# 08: Validate sparse numerical safeguards

**What to build:** Integrate reversible scaling and reliability diagnostics with sparse basis operations, using measured numerical safeguards in the operational path instead of exhaustive unit-RHS solves after every factorization. Retain the exhaustive independent validation path to evaluate what the new checks detect and miss.

**Blocked by:** 06 — Detect unreliable scaled basis solves; 07 — Maintain basis columns in sparse storage.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. The status above records triage readiness; implementation evidence is below.

- [x] Exercise one integrated sparse basis-solve boundary through scaling/unscaling, normal and transpose requests, eta updates, fresh refactorization, and bounded refinement/recovery. All reported answers and accuracy diagnostics refer to original equations.
- [x] Define and document operational checks for initial factorization, candidate replacements, and requested solves. Remove exhaustive unit-RHS solves from the operational path while retaining explicit finite, pivot, residual, and reliability checks supported by the prior experiments.
- [x] Retain a separate exhaustive validation mode and independent original-equation oracle. Replay equivalent actual basis sequences and requests through both modes; report disagreements and missed detections rather than assuming cheaper checks are equivalent to exhaustive validation.
- [x] Include singular bases whose selected RHS lies in the matrix range, nearly singular or badly scaled bases, growing update chains, refinement stagnation, and nonfinite failures. Demonstrate that a successful selected RHS alone is insufficient evidence that a basis is usable, and document limits of the checks without claiming exact certification.
- [x] Preserve a finite per-operation budget across refinement and refactorization. Commit replacements only after the applicable candidate checks pass; failed requests preserve the accepted basis and permit later independently checked operations. Expose trigger, attempt counts, final outcome, and original-system diagnostics.
- [x] Preserve explicit tolerances and keep known-solution/reference checks outside operational inputs. Do not accept cases by weakening limits, suppressing failed workloads, or treating scaled backward error as proof of original forward accuracy.
- [x] Measure operational checking, scaling, refinement, and recovery overhead separately from LU and eta work on deterministic small and larger sparse sequences. Keep validation-mode costs identifiable; policy settings remain provisional pending ticket 09.
- [x] Provide focused regressions and a documented command covering accepted requests, rejected replacements, successful recovery, unrecoverable failure, and continuation. Record any unresolved reliability blocker explicitly.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).
Evidence: [Numerical foundation assessment](../../../docs/numerical-foundation-report.md).

Ticket 06 supplies evaluated scaling/reliability behavior; ticket 07 supplies sparse operational storage. This ticket integrates them at the existing basis-solve seam and evaluates a candidate production checking strategy. It does not authorize treating empirical checks as a nonsingularity certificate or removing the independent experimental validation path.

Keep eta updates and full refactorization as the architectural direction. Thresholds and update limits require the next measured assessment. The LP engine, full model API, bindings, and integer search remain outside scope.


## Comments

### Implementation completed — 2026-11-08

Implemented one integrated sparse scaled basis-solve seam with operational and
exhaustive modes, cached conditioning estimates, original compensated residuals,
transactional eta/candidate checks, bounded corrections and a shared one-fresh-
factorization budget. Operational mode does not enumerate all unit RHSs or
materialize a dense square matrix. Accuracy limits are unchanged.

[Safeguard evaluation](../../../docs/sparse-numerical-safeguards.md) links full
raw output and exact-rational reference/cost evaluation. All 988 returned solve
answers pass independent equations/known checks; 62 accepted small references
pass exact supplied-system checks. Fifty-eight failed operations and 480
unavailable operations remain visible. The 54 mode disagreements retain a
concrete inverse-norm-estimator missed rejection and conservative cyclic-tail
underflow failures; these leave the production numerical gate unresolved for
ticket 09. No LP classifications, ADR changes, or parent-spec changes are made.

Validation: ten focused regressions, all 55 full-suite tests, typechecking,
formatting, Clippy, all prior command expectations, exact reference/budget
verification, and evaluator completeness guards pass. Standards and Spec
reviews have no outstanding findings after the follow-up fixes below.

Review updates: probe operations use a typed event kind; shared scaling-factor
selection and its temporary input conversion are now measured once per case.
The refreshed evidence preserves all non-timing outcomes, and the evaluator
verifies eleven shared setups and rejects missing setup records. Both axes
re-reviewed the final diff successfully; the Spec reviewer independently
reproduced the retained evaluator results. Work is committed on the existing
`integrate/ticket-06-reliability` branch. Ticket 09 remains the measured
assessment of the explicitly unresolved production numerical gate.
