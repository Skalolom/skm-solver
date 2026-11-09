# 19: Establish an input-uncertainty contract

**What to build:** Give basis-request users an explicit experimental contract for interpreting declared coefficient and RHS uncertainty. Demonstrate what confidence can be supported about perturbed inputs, while keeping accuracy for the supplied bits separate and reporting unavailable conclusions when assumptions or sufficient bounds are absent.

**Blocked by:** None (can start immediately; 17 — Reassess operational numerical readiness is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-09. See [the input uncertainty contract](../../../docs/input-uncertainty-contract.md). Conditional whole-box bounds are recommended for evaluation through ticket 21; no automatic imported-input uncertainty model is established.

- [x] Define the meaning and source of declared uncertainty, including fixed inputs, RHS uncertainty and coefficient uncertainty. Specify whether guarantees concern the entire declared set and how normal and transpose requests interpret it. Do not claim that an arbitrary epsilon-relative box covers unknown import or RHS-generation errors.
- [x] Implement an executable request/result experiment using the existing supported basis policy as its baseline. Cover absent assumptions, explicitly fixed inputs, validated finite perturbation bounds and malformed declarations; expose unavailable or unsupported confidence explicitly.
- [x] Evaluate a justified f64 sensitivity bound or supported-case rule for the stated uncertainty model. Cover coefficient and RHS perturbations together, or explicitly demonstrate and document why a proposed coefficient-uncertainty contract cannot be supported. Do not silently treat uncertain coefficients as fixed.
- [x] Distinguish supplied-system solve error, input-induced solution variation, generating-vector error and RHS-generation error in observable results. Accurate supplied-bit answers must not imply confidence in unknown real inputs or recovery of information lost before import.
- [x] Include benign and strongly scaled controls, zero uncertainty, uncertainty large enough to undermine the nonsingularity argument, and cases without a sufficient bound. Independently validate supported whole-set enclosures using justified reference bounds; sampled perturbations alone do not establish coverage.
- [x] Keep supplied-system accuracy acceptance independent of an absent uncertainty declaration. Preserve existing solve tolerances and correction/retry limits, and state and verify finite additional work and storage bounds for sensitivity assessment.
- [x] Provide focused regressions, a deterministic versioned demonstration, complete failure/unavailable accounting and separate sensitivity/reference costs. Publish the supported input contract, its limitations and an adoption recommendation, including an explicit negative result if necessary.

## Context and scope

The current policy supports fixed coefficient bits with optional absolute RHS
boxes. Its sample epsilon-relative RHS box does not establish confidence in
imported coefficients or cover all RHS-generation rounding. Ticket 17 leaves
that interpretation unresolved.

This investigation can use the existing restricted basis class independently
of ticket 18. Ticket 21 integrates only its justified outcomes. Preserve the
parent specification and historical studies; this does not create a production
model-import API or require general exact certification.


## Comments

### Implementation completed — 2026-11-09

Added a separate declaration/result experiment around the existing supported
basis policy. Unknown, Fixed and componentwise absolute coefficient/RHS boxes
have explicit semantics. Coefficient radii use original matrix coordinates,
including nominal zeros; transpose requests transpose those radii. Malformed,
unsupported and unavailable confidence remain separate from nominal solving.

A bounded f64 perturbation argument uses the existing sufficient comparison
rule to enclose M inverse Delta M. A contraction below one establishes
nonsingularity for every real coefficient/RHS pair in the declared box; forcing
and nominal-error enclosures bound whole-set variation and combined error.
It adds no basis solves, at most one comparison and two inverse-bound vector
applications. Unknown or invalid declarations do not change nominal answers,
tolerances, shared correction budgets or retry bounds.

The versioned study retains 12 bases, 14 models and 5,376 trials. Independent
exact-rational checks validate 1,328 supported enclosures, with 320 additional
small-system corner checks. All numerical outputs/work agree across declaration
models. Outcomes retain 1,392 unavailable, 2,304 invalid and 352 unsupported
confidence assessments. Supplied-system, known-vector, RHS-generation and
input-induced errors remain separate; hypothetical radii do not infer unknown
import errors.

Observed red/green seam tests establish joint uncertainty, absent/fixed
semantics and missing-evidence rejection. Five focused Rust tests and six
capture/evaluator tests pass, as do all 87 Rust tests, typechecking, formatting
and Clippy (only the pre-existing unused Infeasible warning). All 38 source/
fixture hashes and the executable hash match the retained capture. The report
links complete raw data, independent whole-box analysis, phase costs, work and
storage bounds, reproduction instructions and the restricted recommendation.

Ticket 21 controls lifecycle integration and ticket 23 retains the planning
verdict. Parent specification, historical reports, ADRs and eta cap 8 are
unchanged. Separate Standards and Spec reviews are complete. The single optional matrix-
decoding duplication suggested by Standards was removed and rechecked; no
Standards or Spec findings remain. Spec independently replayed the full capture
and checked an asymmetric mapping example after the helper refactor. Final
source-hashed capture/evaluator tests pass with all 12,830 non-timing records
unchanged. Initial and final observations remain archived; numerical Rust
sources and executable are unchanged by review.
