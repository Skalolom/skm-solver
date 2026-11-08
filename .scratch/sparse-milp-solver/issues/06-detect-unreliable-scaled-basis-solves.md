# 06: Detect unreliable scaled basis solves

**What to build:** Evaluate conditioning diagnostics and bounded iterative refinement through the scaled basis-solve boundary. Demonstrate when a requested answer is reliable under explicit experimental criteria and report numerical failure when reliability cannot be established, including cases with small residuals but poor forward accuracy.

**Blocked by:** 05 — Validate reversible basis scaling.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. The status above records triage readiness; implementation evidence is below.

- [x] Expose documented reliability diagnostics for normal and transpose requests in original coordinates. Evaluate conditioning information and its relationship to backward error, forward accuracy, and RHS rounding; clearly distinguish estimates from guaranteed bounds or certificates.
- [x] Use independently computed original equations and reference answers to evaluate diagnostics. Include hand-checked cases, the retained strongly scaled case, and a reference for the actual supplied rounded system where needed to separate RHS-generation error from solve error. Agreement between two paths using the same backend is insufficient as the sole oracle.
- [x] Evaluate bounded iterative refinement with residuals computed against original equations. State the correction-coordinate mapping, iteration budget, stopping criteria, and how refinement interacts with the existing bounded refactorization path. Prevent nested recovery from creating an unbounded retry loop.
- [x] Cover well-conditioned accurate requests, small-residual/poor-forward-accuracy requests, recoverable requests, stagnation or worsening corrections, singular bases, and nonfinite or overflowing computations. Check both directions and include requests after eta updates and fresh refactorization.
- [x] Preserve the existing experimental backward-error and known-solution-error limits. Report original-system diagnostics without silently loosening tolerances or substituting scaled residuals for original accuracy checks. Known solutions remain external test oracles, not required operational inputs.
- [x] Return explicit numerical failure when the selected checks cannot establish reliability; retain diagnostics explaining the failed criterion and attempted refinement/recovery. Preserve the accepted basis after a failed request and verify subsequent valid operations.
- [x] Publish focused regressions and a reproducible evaluation with retained failures, selected experimental policy, observed limitations, and refinement/diagnostic costs. If the evidence is insufficient, record the unresolved gate rather than claiming production readiness.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).
Evidence: [Numerical foundation assessment](../../../docs/numerical-foundation-report.md).

Ticket 05 establishes reversible scaling and original-coordinate answers. This ticket evaluates reliability beyond normwise backward error while the dense independent prototype reference and exhaustive validation remain available. Use `f64` for operational basis arithmetic; independent reference calculations may use a more accurate method with its assumptions documented. Exact arithmetic and exact certification are not product requirements.

Sparse storage is independent work in ticket 07. Ticket 08 integrates these diagnostics into a sparse operational validation path. No LP feasibility, infeasibility, optimality, or unboundedness classification is introduced here.

## Comments

### Implementation completed — 2026-11-08

Implemented at the confirmed scaled basis-solve seam on integration branch
`integrate/ticket-06-reliability`.

- Added explicit reliable requests, original-coordinate conditioning and
  compensated residual diagnostics, bounded refinement, and one shared fresh
  recovery attempt. The existing configured backward limit is preserved
  (default `1e-12`); `ReliabilityPolicy` may tighten the new `1e-10` forward
  gate. The external known-solution limit remains `1e-10`.
- Nine focused regressions cover both directions, eta/fresh paths, retained
  small-residual failures, actual refinement, stagnation, overflow, singular
  candidate rejection, state preservation, and continuation.
- [Evaluation report](../../../docs/basis-reliability.md) and retained raw/output
  references document 24 accepted requests and 90 numerical failures across
  114 requests. Exact-rational supplied-f64 references independently verify all
  accepted reference requests and distinguish solve from RHS-generation error.
- The strongly scaled transpose gate remains unresolved, with conservative
  rejection of accurate requests also retained. These are experimental
  estimates and dense diagnostic costs; no production LP readiness is claimed.
- Validation: all 37 tests, formatting, clippy, check, both earlier correctness
  probes, and the sample pass. Reliability probe intentionally exits 1 for
  retained failures; independent reference evaluation passes.
- Separate Standards and Spec reviews have no outstanding findings after
  the probe's named-field refactor and policy wording clarification. Final
  integrated release output independently reproduces all 114 outcomes, and
  exact reference evaluation and retained source hashes pass verification.
