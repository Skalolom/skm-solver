# 33: Independently challenge the selected signed policy

**What to build:** Deliver a reproducible challenge of the frozen selected fresh-basis policy using independently constructed matrix families and historical controls. Establish which returned answers and bounds are valid, where benign requests remain declined, and how sparse work/storage scale, without treating finite-corpus success as universal readiness.

**Blocked by:** 31 — Establish basis readiness for the selected signed policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12, non-adoption branch. See the
[independent signed-policy challenge](../../../docs/independent-signed-policy-challenge.md)
and [validation record](../../../docs/benchmarks/signed-challenge-validation-v1-2026-11-12.txt).
The frozen selected policy remains `combined-comparison-rounded-v1`, with zero
operational additions/losses. Full replay independently checks 5,502 requests
and all 543 successful initialization claims; no inaccurate supported answer
was found. A separate supplied-bit tridiagonal reference confirms 96 accurate
declined large skew-path requests and rigorous nonsingularity/condition bounds.
Signed adoption/readiness and LP-engine planning remain blocked. Conditional
new signed-family/session work is inapplicable; no numerical source, policy,
fixture or historical evidence was changed.

- [x] Freeze the exact policy selected by ticket 31 with immutable numerical-source, dependency and build identities. State whether this is a justified signed policy or the retained baseline after non-adoption. Preserve tickets 24 and 30's unsuccessful alternatives and original counterexamples; do not silently challenge a different policy or repair the frozen algorithm inside the challenge.
- [x] For a justified candidate, add matrix constructions independent of its development corpus, not only rescalings or permutations of existing cases. Exercise benign signed cancellation, sparse dimensions beyond 64, varying nonzero structure, grading, ordering, near-singularity and difficult proof fill. Retain historical signed, healthy, strongly scaled, tiny/subnormal, singular and inaccurate-small-residual controls with their actual supplied inputs.
- [x] Exercise initialization and repeated normal/transpose requests with independent RHS patterns, zero/tight configured limits and shared correction budgets. Record actual coefficient/RHS/scaling bits, candidate availability, certificates, full failure text and all unsuccessful work. Generating vectors may be recorded as reference data but must never influence operational acceptance.
- [x] Independently validate every supported answer, readiness claim, original-coordinate mapping and error enclosure. Use exact point references or independently rigorous sufficient bounds against supplied bits; a small residual, another f64 answer or a frozen transcript hash alone is insufficient. Any inaccurate supported answer or invalid certificate fails the challenge.
- [x] Separate supported answers, accurate declined candidates, inaccurate candidates, indeterminate references, singular systems, outside-f64 points, unavailable answers and nonfinite imports. Close reference gaps needed to support claims, or retain their unavailable/indeterminate status; do not count an unverified declined candidate as recoverable accuracy.
- [x] Verify the entire operation's work and storage limits, including unsuccessful proof proposals, sparse fill, baseline fallback, raw solves, corrections, fresh attempts and checking. Confirm the fixed accuracy limits and configured tighter controls, with no operational exact references or exhaustive unit-RHS probing. Report observed work separately from proved caps.
- [x] Provide a locked release-mode versioned capture with explicit sequential execution, complete provenance, warm-ups and repeated measurements. Report supported/failed/unavailable counts, sparse size/fill and owned-storage variation, operational timings and process memory with clear boundaries; keep offline-reference and recorder costs separate and make no whole-solver performance claim.
- [x] Retain complete replayable inputs and decisions, an independent evaluator and focused corruption/mathematical-invalidity regressions. Reject truncated, duplicate, altered or missing evidence and exceeded work. A later numerical correction requires a distinct policy identity and replay of this frozen corpus.
- [x] Publish the finite challenge outcome, concrete remaining acceptance restrictions and implications for ticket 34. If tickets 30/31 select non-adoption, independently check the negative evidence and retained baseline sufficient to confirm that outcome; do not invent a signed challenge or repeat a large historical study without a new claim to test.

## Context and scope

Ticket 29 found no incorrect supported answers in its retained corpus, yet the
policy still rejects whole benign signed families. This challenge must examine
availability and sparse costs as well as accuracy, keeping a per-request
guarantee distinct from basis readiness and condition-estimator reliability.

Ticket 32 is not a blocker: this ticket freezes the policy established by ticket
31 and can proceed alongside lifecycle integration. If that integration changes
acceptance, arithmetic or relevant representations, ticket 34 must replay the
affected independent cases against the final selected policy. Preserve faer
provisionally, experimental eta cap 8, historical evidence, the parent
specification and ADRs. This challenge alone does not permit LP-engine planning.
