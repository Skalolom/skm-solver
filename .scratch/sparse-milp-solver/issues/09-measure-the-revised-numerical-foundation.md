# 09: Measure the revised numerical foundation

**What to build:** Run the integrated scaled, sparse numerical prototype as a versioned accuracy and timing study on macOS Apple Silicon. Publish evidence for backend retention, numerical checks, bounded recovery, and update-policy choices, with an explicit verdict on whether LP-engine planning can proceed.

**Blocked by:** 08 — Validate sparse numerical safeguards.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. Numerical-policy blockers remain explicit; this completion does not approve LP-engine planning.

- [x] Provide a deterministic release-mode command with a new study version, pinned dependencies, workload definitions or seeds, and documented warm-up and repeated-measurement procedures. Record hardware, OS, toolchain, build settings, backend version, numerical settings, and explicitly single-threaded execution.
- [x] Preserve the original study and retained raw observations. Include its workloads as controls alongside larger sparse bases, different sparsities and scaling, longer replacement chains, conditioning stress, and refinement/recovery stagnation or failure cases. Explain any measurement changes that prevent direct timing comparison.
- [x] Compare full refactorization and multiple finite eta-update limits on equivalent actual basis sequences and RHSs. Evaluate the integrated operational checking path against independent validation; separate exhaustive validation cost from operational cost. Do not select a cap from total timings dominated by the oracle.
- [x] Independently validate normal and transpose answers in original coordinates, including after replacements, scaling changes where supported, recovery, and rejection. Report residuals, backward error, known-solution/reference accuracy, reliability diagnostics, and missing or unreliable references without silently changing acceptance criteria.
- [x] Keep the retained strongly scaled failure visible. Distinguish accuracy for the actual rounded system from error relative to its generating vector; document whether scaling/refinement improves each and what remains unresolved.
- [x] Report per-phase timing summaries and variation for import/storage conversion, scaling/unscaling, LU, solves, eta application/building, numerical checks, refinement, refactorization/recovery, independent validation, and total elapsed time where applicable. Explain overlap and partial timings. Report basis-storage and available memory observations with measurement boundaries and limitations.
- [x] Retain every failed workload and operation in raw results and summary counts. Distinguish expected failure-handling tests from successfully solved requests, and do not compare partial failure timings as completed-workload speedups.
- [x] Publish reproduction instructions, complete raw results, accuracy and timing summaries, and a justified verdict: proceed to LP-engine planning, retain the backend provisionally with named blockers, or recommend further backend evaluation. Record supported experimental policy choices without presenting synthetic evidence as whole-solver competitiveness or a universal update threshold.
- [x] Identify any affected ADR if evidence changes an architectural decision and record the rationale. Leave the parent spec unchanged and link the report from the completion notes. Numerical failures and unresolved checks remain explicit gates for subsequent work.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).
Baseline evidence: [Numerical foundation assessment](../../../docs/numerical-foundation-report.md).

This ticket closes the next numerical-foundation milestone. Its conclusions must reflect the scaling/reliability work and the removal of dense operational basis storage and exhaustive operational validation, rather than extrapolating the original validation-heavy timings. Workloads remain synthetic basis experiments unless their provenance establishes otherwise.

No LP engine implementation, MPS import, Netlib/full-LP comparison, foreign-language integration, integer search, cross-platform release packaging, or unmeasured release performance threshold is included. A positive result permits a later LP-engine breakdown; it does not imply that a usable LP library already exists.

## Comments

### Implementation completed — 2026-11-08

Published the [revised numerical foundation report](../../../docs/revised-numerical-foundation-report.md)
with deterministic `foundation-v2` reproduction commands, complete compressed
raw observations, repeated per-phase summaries, source/tool provenance, exact
strong-scale references, and bounded storage/process/host-memory observations.
Two warm-ups and five measured replays per cap (1, 4, 8, 16) cover both checking
modes, the seven historical controls, larger/different sparse bases, longer
chains, rollback, recovery, and failure/stagnation fixtures.

Independent validation checks all 91,896 trial events and 51,296 returned solve
answers. It retains 1,624 numerical failures and 13,440 unavailable operations;
the separate backward-only strong controls retain eight accuracy failures.
Only equivalent complete paths enter cap comparisons. Original studies,
observations, generators, parent spec, and ADRs are preserved.

Verdict: retain faer 0.24.4 provisionally, keep experimental cap 8, and do not
approve LP-engine planning until the estimator missed rejection, subnormal
transformation availability, and strong-scale transpose accuracy gates are
resolved. Caps 4 and 8 are further-study candidates, not universal policy.

Validation: typecheck, focused storage-observation regression, full unit suite
(56 passed), formatting, Clippy, all earlier correctness commands, refreshed
legacy exact evaluation/non-timing comparison, full repeated-study analysis,
and completeness-negative checks. Expected failure exits remain visible.

Separate Standards/Spec reviews completed. The independent analysis matches the
retained summaries byte for byte. Corrected a report-only whole-suite median
that had included warm-ups; cap tables are unchanged. One optional duplicated
output-encoding helper is deferred to preserve measured runtime provenance;
there are no documented-standard violations or blocking review findings.
