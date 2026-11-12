# 25: Resolve avoidable tiny-RHS transformation failures

**What to build:** Determine which retained tiny-RHS refusals arise from avoidable computational transformations, and return additional supported normal and transpose answers wherever the original-system accuracy contract can be preserved. Retain explicit refusals for unrepresentable answers, insufficient enclosures and unresolved cases.

**Blocked by:** None (can start immediately; 23 — Reassess readiness for LP-engine planning is complete).

**Status:** ready-for-agent

- [x] Freeze the selected primary-transform, answer-mapping and zero-witness policies. Retain actual bits for tiny isolated and mixed-magnitude RHSs, nearby representable controls, zero/tight budgets, strong scaling and the retained cyclic witness cases.
- [x] Classify each refusal by its actual cause: coefficient transformation, primary RHS transformation, numerical solve, answer mapping, representability or accuracy enclosure. Distinguish an out-of-range exact reference from proof that no f64 candidate can meet the requested limits; unsupported classifications remain explicit.
- [x] Evaluate a bounded computational treatment for avoidable primary-transform failures in both directions. Preserve the original supplied equations and explain every representation mapping. Any computational rounding or loss that is permitted must be explicitly enclosed as numerical error, not silently treated as changed input data.
- [x] Independently verify every additional supported answer in original coordinates. Preserve forward limit 1e-10, backward limit 1e-12, tighter configured limits and the separation between supplied-system, generating-vector and RHS-generation error.
- [x] Preserve at most three shared corrections and one numerical fresh-factorization attempt per operation. State and verify finite total attempted-solve, checking and mapping budgets, counting failed transforms and witnesses. No known-answer or reference oracle may enter operational decisions.
- [x] Preserve the justified zero-witness treatment without applying a failed witness as a correction. Retain explicit rejection when a primary answer or complete original-equation enclosure is unavailable; resolving a witness failure alone does not establish primary-transform availability.
- [x] Keep Unknown, Fixed and caller-declared input-box semantics separate from nominal solving. A supported computational treatment must not manufacture imported-input confidence or silently alter uncertainty coordinates or radii.
- [x] Provide focused regressions, complete versioned actual-bit observations and an independent evidence audit. Report availability changes and costs alongside retained failures, and reject altered answers, invalid bounds, missing work or incomplete evidence.
- [x] Recommend adoption or non-adoption with precise assumptions and limitations. A negative result is valid when it preserves the refusals and explains the demonstrated barrier; universal subnormal availability is not required or implied.

## Context and scope

Ticket 20 addressed retained secondary-witness failures, and ticket 23 confirms
that those cyclic requests remain supported through the lifecycle. Strict
primary transformations and tiny-request availability remain a separate
limitation. This investigation must not relabel witness success as resolution
of that limitation.

The investigation can proceed independently of the wider acceptance proof in
ticket 24. Ticket 27 combines only justified outcomes from the two. Preserve
historical inputs and evidence, the parent specification and experimental eta
cap 8; this work does not implement the LP engine or change its planning gate.


## Implementation — 2026-11-12

Completed the opt-in `rounded-primary-v1` investigation. See [the transformation
report](../../../docs/tiny-rhs-transformations.md), `--basis-tiny-rhs-probe`,
`scripts/evaluate_tiny_rhs.py`, and the versioned `tiny-rhs-*` evidence.

The selected revised policy remains unchanged. Permitting finite primary RHS
underflow rounding returns 210 additional supported measured requests (105 per
round), including both solve directions, zero correction budgets, nonbinary
factors and strong scaling. All 4,161 returned answers pass independent
original-bit checks, and all retained cyclic witness requests remain supported.
The experiment preserves strict coefficients, guarded answer mapping, explicit
zero-witness enclosures, shared corrections <=3, one numerical fresh attempt
and attempted raw solves <=7. Observed request maximum is four.

The audit distinguishes exact references outside f64 range from sufficient
proofs that no finite candidate can meet the limits. It retains a near-MAX
request whose exact reference is outside range but a finite candidate meets
the limits; that numerical refusal remains unresolved. Isolated subnormal
barriers, insufficient enclosures, tight limits and mapping refusals remain
explicit. Unknown/Fixed/Box input semantics stay separate from nominal solving.

Recommend this opt-in policy for ticket 27's combined lifecycle evaluation;
this result does not change the LP-engine gate, faer, historical evidence,
parent spec or experimental eta cap 8.

Validation: 100 Rust tests and all seven evidence tests pass; typechecking,
rustfmt and Clippy pass (only the pre-existing unused Infeasible warning).
Independent Standards and Spec reviews have no remaining findings. Spec's
missing-residual evidence finding was corrected with mandatory schemas,
independent witness-RHS bit reconstruction and deletion/alteration tests; the
source-hashed capture and independent audit were refreshed after correction.
