# 30: Evaluate a bounded sparse signed accuracy proof

**What to build:** Deliver an executable fresh-request experiment that can justify accurate normal and transpose answers for benign nonsingular sparse bases excluded by absolute comparison. Publish a precise adoption or non-adoption recommendation, supported by independent accuracy checks and sparse work and storage measurements.

**Blocked by:** None (can start immediately; 29 — Reassess the LP-engine planning gate is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12. See [the sparse signed accuracy investigation](../../../docs/sparse-signed-accuracy.md). The distinct `sparse-block32-neumann-v1` proof supports additional sparse signed requests, including dimensions 96 and 128; do not adopt it as the general policy because larger connected families and coordinate-sensitive bounds remain excluded. The explicit union preserves all frozen ticket-29 baseline outcomes. Ticket-24 identity and evidence remain unchanged.

- [x] Freeze ticket 29's selected `combined-comparison-rounded-v1` policy, actual baseline inputs and outcomes. Preserve ticket 24's `signed-schulz-v1` identity, negative adoption finding and counterexamples rather than relabeling that experiment as corrected.
- [x] Evaluate a sufficient proof that accounts for signed cancellation and operates on sparse input. State its theorem, arithmetic assumptions, supported domain, rounding treatment, explicit refusals and finite proposal/checking bounds. Algorithm choice is part of this investigation; no convergence heuristic, fixture-specific exception or dimension-cap increase alone establishes a sparse proof.
- [x] Retain representative saddle, orthogonal, weak-diagonal skew-path and graded/permuted-cycle misses alongside healthy, strongly scaled, near-singular, singular and inaccurate-small-residual controls. Include larger sparse cases beyond dimension 64, varied sparsity and ordering, zero RHSs, tiny/subnormal inputs, and tighter or zero requested limits. Report any remaining excluded family explicitly.
- [x] Independently validate every supported normal and transpose answer and its claimed bounds against the original supplied binary64 bits using point references or rigorous enclosures. Preserve operational f64 arithmetic, relative supplied-system forward limit `1e-10`, backward limit `1e-12`, and configured tighter limits. A small residual, another f64 solve or generating-vector agreement cannot grant acceptance.
- [x] Preserve baseline support through an explicitly identified combined or fallback policy, measuring all attempted paths together. Retain at most three shared corrections and one numerical fresh-factorization attempt; declare and verify total raw-solve, proof, transformation and checking budgets, including failed work. Exact references, known generating vectors and exhaustive unit-RHS probing remain outside operational acceptance.
- [x] Derive work and live-storage bounds in dimension, nonzero count and any explicitly limited proof fill or proposal size; enforce those limits before excess allocation/work. Report construction, checking and numerical costs separately from reference and recorder costs. An unconditional dense inverse or dense cubic replacement for the dimension-64 experiment does not satisfy the sparse objective.
- [x] Distinguish supported answers, accurate declined candidates, inaccurate candidates, unsupported domains, indeterminate references and unavailable answers. Keep exact singular, outside-f64 and unresolved representability cases distinct; do not invent candidates or treat an outside-f64 exact point alone as proof that no approximate answer can meet the limits.
- [x] Provide focused regressions and a deterministic versioned demonstration with actual inputs, candidates, certificates, bounds, complete failed work, provenance and separate operational/reference costs. Independently reject invalid certificates, inaccurate supported answers, corrupted or incomplete evidence and exceeded budgets.
- [x] Publish the evaluated policy's exact identity, supported breadth, baseline differences and adoption/non-adoption recommendation. A negative result is valid completion with a concrete limitation. A corrected successor needs a distinct identity and replay of the frozen corpus before claiming improvement.

## Context and scope

Ticket 29 retains faer provisionally and blocks LP-engine planning because the
comparison proof excludes benign signed-cancellation bases. No independently
demonstrated backend defect currently warrants replacement. Ticket 24 showed
that signed certificates can add accurate support, but its dense cubic,
dimension-64 experiment is not a general sparse acceptance policy.

This ticket evaluates fresh requests at the existing basis-request boundary.
It does not establish basis readiness, input-confidence guarantees or lifecycle
adoption; tickets 31 and 32 address those separately. Reuse existing numerical
and evidence boundaries where practical without broad recorder refactoring.
Preserve historical evidence, the parent specification, architectural decisions
and experimental eta cap 8. No LP engine, bindings, integer search or whole-solver
performance claim is in scope.
