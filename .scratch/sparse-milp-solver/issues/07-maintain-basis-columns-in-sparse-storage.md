# 07: Maintain basis columns in sparse storage

**What to build:** Maintain the actual accepted basis in owned sparse column storage and use it for normal/transpose solves, replacements, residual calculations, and refactorization. Preserve the observable behavior of the existing basis-solve boundary while removing its operational dense matrix dependency.

**Blocked by:** None (can start immediately; ticket 04 is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. The status above records triage readiness; implementation evidence is below.

- [x] Accept an owned or copied sparse basis representation at the experimental boundary and document its invariants. Validate dimensions, index bounds, finite coefficients, and duplicate-entry handling; reject invalid inputs explicitly and retain caller-data independence.
- [x] Factor and refactor the actual sparse basis without materializing an operational dense square matrix. Compute normal and transpose matrix-vector products, residuals, and applicable norms from sparse columns. Dense RHS, solution, and eta vectors remain permitted.
- [x] Apply actual sparse column replacements and eta updates, including changes in sparsity pattern, without confusing transformed update columns with original basis columns. Fresh refactorization must use the requested actual candidate or accepted current basis as appropriate.
- [x] Preserve transactional failure behavior: invalid or rejected replacements leave the previous accepted basis usable. Preserve bounded recovery, both solve directions, and continuation after recovery or rejection.
- [x] Independently assemble reference equations outside the boundary under test. Compare values, diagnostics, and failed outcomes against hand-checked cases and the retained dense reference path, including nonidentity/permuted bases, empty columns, singular candidates, and normal/transpose requests after multiple replacements.
- [x] Exercise a deterministic larger sparse case through import, solves, replacements, and refactorization. Document operational storage growth and distinguish it from dense test-oracle costs; avoid asserting platform-specific memory or timing thresholds.
- [x] Provide focused regressions and a documented reproducible command. Keep existing numerical evidence reproducible or document an equivalent compatibility path without overwriting retained observations.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).
Evidence: [Numerical foundation assessment](../../../docs/numerical-foundation-report.md).

This ticket can proceed independently of scaling work because it preserves the existing unscaled basis-solve behavior. It does not introduce a general public model API or require all production CSR/CSC model-import features. Avoid an unrelated repository-wide module redesign.

Dense independent validation may remain in the harness, and exhaustive unit-RHS validation may remain in the experimental wrapper until ticket 08. Dense storage must no longer be required for operational basis ownership, residuals, or refactorization. Integration with the scaled reliability path occurs in ticket 08. No LP engine, bindings, or integer search is included.


## Comments

### Implementation completed — 2026-11-08

Implemented sparse CSC import and owned actual columns through the existing
basis-solve seam. A shared numerical implementation retains dense storage as
the historical reference adapter. Sparse products, original-equation residuals,
column replacements, and refactorization require no dense square matrix.

[Storage evaluation](../../../docs/basis-sparse-storage.md) and its retained
release output document 844 sequence requests (778 accepted by the external
oracle, 66 retained strong-scale failures), matching sparse/dense outcomes,
all eight recovery expectations with three explicit failed operations, and
78 accepted larger sparse requests through dimension 2,048. Eight focused
regressions cover import, ownership, pattern changes, transactional rejection,
bounded recovery, and independent dense equations. Existing numerical limits
and prior evidence are unchanged; scaled sparse integration remains ticket 08.

Typechecking, focused tests, formatting, Clippy, all prior command expectations,
and the prior exact reliability evaluator pass. The full suite passes all 45
tests. Separate Standards and Spec reviews have no findings; the Spec reviewer
independently reran the sparse regressions and release probe and verified the
retained source hashes. Work is committed on the existing
`integrate/ticket-06-reliability` branch. Sparse scaling/reliability integration
and the production numerical gate remain ticket 08 and later work.
