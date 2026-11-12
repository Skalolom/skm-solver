# 26: Establish references for declined sparse requests

**What to build:** Supply independent point references or rigorous reference enclosures for retained declined sparse requests whose accuracy remains unresolved. Make it possible to distinguish accurate rejected candidates, inaccurate candidates, unavailable answers and unavailable references without changing operational acceptance.

**Blocked by:** None (can start immediately; 23 — Reassess readiness for LP-engine planning is complete).

**Status:** ready-for-agent

- [x] Inventory the retained declined requests lacking ordinary point references, including independent signed-cycle/permuted cases and accuracy-bound-rejected strong-scale requests. Identify each supplied matrix, RHS, direction, candidate and reference gap using actual bits; do not regenerate a nearby mathematical system.
- [x] Implement offline exact or rigorously enclosed reference methods for the selected retained families. Demonstrate reference reliability against the original equations and establish uniqueness or nonsingularity where a unique point solution is claimed. Another unverified f64 factorization or a generating vector is insufficient.
- [x] Cover normal and transpose requests and cache references only under identities that include the actual relevant matrix/RHS bits and direction. Ordering, scaling or basis-revision mismatches must be rejected rather than reusing a nearby reference.
- [x] Classify available candidates as accurate, inaccurate or indeterminate under the original forward/backward limits. Requests without candidates remain unavailable answers even when a reference exists. Keep singular, out-of-range, nonfinite and unavailable-reference categories distinct.
- [x] Report supplied-system error or justified enclosures, exact or bounded backward error, and generating-vector/RHS-generation error where that information exists. Missing generating vectors or inconclusive reference widths must remain explicit and must not become zero errors.
- [x] Preserve every operational decision and work counter. Reference arithmetic and any exhaustive reference work remain outside operational acceptance and timing; improved offline accuracy knowledge does not promote a declined candidate to a supported answer.
- [x] Record reference time, resource assumptions, precision and any finite resource limits separately from operational costs. Where a gap cannot be closed, retain the unavailable or indeterminate category and explain the concrete mathematical or resource limitation.
- [x] Publish a deterministic versioned reference corpus with complete actual inputs, results and reliability evidence. Provide focused checks rejecting missing entries, wrong-system references, altered results and invalid enclosures, and summarize which availability conclusions are now supported or still unknown.

## Context and scope

Ticket 23 independently validates every returned answer, but some large declined
requests still lack point-error information. This is an offline evidence slice,
not a replacement acceptance policy, conditioning estimator or exact solver
product. Existing sufficient bounds for accepted answers remain valid under
their stated assumptions.

This work has no dependency on tickets 24 or 25: it evaluates the retained
supplied systems. Ticket 29 incorporates the improved classifications and any
remaining gaps. Preserve historical evidence and the parent specification;
do not change numerical defaults, eta cap 8 or operational accuracy limits.


## Implementation — 2026-11-12

Completed `declined-references-v1`; see [the reference report](../../../docs/declined-sparse-references.md),
`scripts/collect_declined_requests.py`, `scripts/evaluate_declined_references.py`,
and the versioned corpus plus separate offline cost observations.

The inventory preserves all 3,050 large declined planning requests, all 280
large declined ticket-18/22 diagnostic candidates, 192 singular/outside-f64
control observations and two nonfinite matrix imports. It retains 41 actual
matrices and 196 system identities, including direction, scaling, ordering and
basis revision. Re-extraction verifies pinned historical bytes and every
selected request's outcomes and work.

Exact rational elimination supplies points, exact original-equation substitution
checks them, and independent modular full rank proves uniqueness. Singular
controls carry nonzero exact null vectors; outside-f64 and nonfinite categories
remain distinct. All selected reference gaps close: 200 diagnostic candidates
are accurate, 80 inaccurate, and 3,242 records remain unavailable answers.
All 320 formerly unavailable-general-sparse planning references now have exact
points; their operational answers remain unavailable. No operational source,
policy, decision, work budget, timing or eta cap changes.

The corpus stores exact forward/backward, generating-vector and RHS-generation
metrics with explicit unavailable values. Finite offline dimension, arithmetic
update and fraction-size limits are recorded; no selected system reaches them.
Two independent builds produce identical compressed corpus bytes.

Validation: complete corpus verification and deterministic rebuild pass; all 13
focused tests pass, including the retained-capture CLI test. Full suites pass:
100 Rust tests and 25 enabled Python tests (45 pre-existing optional evidence
tests skipped without their separate capture variables). Typechecking, rustfmt
and Clippy pass with the existing unused Infeasible warning. Independent
Standards and Spec reviews report zero findings on both axes.
