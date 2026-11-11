# 24: Evaluate bounded accuracy proofs beyond absolute comparison

**What to build:** Evaluate a fresh basis-request policy that can justify accurate normal and transpose answers for benign nonsingular bases excluded by the current absolute-comparison proof. Deliver an executable experiment and a supported-domain recommendation, or a concrete evidence-backed reason for non-adoption.

**Blocked by:** None (can start immediately; 23 — Reassess readiness for LP-engine planning is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-11. See [the bounded signed accuracy assessment](../../../docs/bounded-signed-accuracy.md). Verdict: do not adopt `signed-schulz-v1` as the general acceptance policy.

- [x] Freeze the ticket-23 selected policy, assumptions and baseline outcomes. Retain accurate rejected saddle, reflection and graded/permuted-cycle requests alongside healthy, strongly scaled, near-singular, singular and inaccurate small-residual controls.
- [x] Evaluate an operationally computable sufficient accuracy proof that can account for signed cancellation beyond the retained absolute-comparison class. State its mathematical assumptions, rounding treatment, supported domain and explicit failure conditions; fixture-specific acceptance exceptions are not an alternative contract.
- [x] Check every returned normal and transpose answer against the original supplied coefficient/RHS bits using independent point references or rigorous error enclosures. Agreement with another f64 solve, a small residual or a heuristic condition estimate alone cannot justify acceptance.
- [x] Preserve f64 operational arithmetic, supplied-system forward limit 1e-10, backward limit 1e-12 and tighter configured limits. Preserve at most three shared corrections and one numerical fresh-factorization attempt per operation. Declare and verify finite total raw-solve, certificate-checking and storage bounds, including failed work and any additional proof work.
- [x] Keep exact references, known generating vectors and exhaustive unit-RHS probing outside operational acceptance. Distinguish a per-request accuracy guarantee from general condition-estimator reliability and from basis readiness.
- [x] Report supported answers, accurate but rejected candidates, inaccurate candidates, unsupported domains and unavailable answers separately. Retain singular, out-of-range, nonfinite, stagnation and zero/tight-budget outcomes without weakening the contract.
- [x] Provide focused regressions and a deterministic versioned demonstration retaining actual inputs, answers, witnesses or certificates, bounds, all failed work and separate operational/reference costs. Reject missing, altered, truncated or mathematically invalid evidence.
- [x] Publish an adoption or non-adoption recommendation. Identify the evaluated policy precisely; preserve unsuccessful alternatives and any counterexample. A subsequent numerical correction must have a distinct identity and replay the same corpus before claiming a pass.

## Context and scope

Ticket 23 retains faer provisionally and blocks LP-engine planning because
sufficient readiness still excludes benign bases. This investigation addresses
that acceptance restriction; it does not assume a backend defect or repair the
historical conditioning estimator by returning accurate selected requests.

Use the existing basis-request boundary and evidence harness where appropriate.
This slice concerns fresh requests. Ticket 27 handles lifecycle adoption and
ticket 28 independently challenges the frozen outcome. Preserve historical
evidence, the parent specification and experimental eta cap 8. A negative
investigation is a valid completed result; it must identify the concrete
remaining limitation rather than invent a broader guarantee.


## Implementation — 2026-11-11

Completed as a negative adoption investigation. See
[bounded signed accuracy report](../../../docs/bounded-signed-accuracy.md),
`--basis-signed-accuracy-probe`, `scripts/evaluate_signed_accuracy.py`, and the
versioned `signed-accuracy-*` fixture/raw/reference/validation artifacts.

The frozen `signed-schulz-v1` policy adds 108 independently accurate supported
requests per round beyond the ticket-23 selected policy, including saddle and
reflection requests. All 4,864 trials pass independent supplied-bit checks;
maximum signed-supported point error is 3.330669074e-15. The same 76-matrix corpus
retains 193 accurate but declined candidates per round, graded-cycle misses,
zero-RHS interval refusals, singular/outside-f64/nonfinite failures, tight and
zero budgets, stagnation, inaccurate small-residual controls and all failed work.

Do not adopt this dense cubic, dimension-64 experiment as the general acceptance
policy. Preserve its original identity and unsuccessful cases; no correction is
claimed. Existing revised policy, historical evidence, parent specification and
experimental eta cap 8 remain unchanged. Lifecycle readiness, universal estimator
reliability and the LP-engine planning gate remain separate and unproved.

Validation: 99 Rust tests and five evidence tests pass; cargo check, rustfmt and
Clippy pass (only the pre-existing unused Infeasible variant warning).

Review against 9ccdd92: Standards has no material findings. Spec's P2 storage
accounting finding is resolved by removing the fallible-map enum array, reusing
the iterate buffer and copying only logical input elements. Full frozen
transcript and exact-reference replay pass unchanged after this allocation-only
correction. Final outstanding findings: Standards 0, Spec 0.
