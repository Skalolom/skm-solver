# 50: Independently challenge the frozen selected policy

**What to build:** Give the maintainer an independent mathematical audit of ticket 48's frozen selected policy, using actual retained counterexamples and additional bounded challenges to test readiness, nominal accuracy, original-coordinate bounds, mappings and budgets. This challenge can proceed alongside ticket 49's lifecycle validation.

**Blocked by:** 48 — Establish reusable readiness for the selected policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-14, non-adoption branch. See the
[independent challenge](../../../docs/selected-policy-independent-challenge.md),
[frozen inventory](../../../docs/benchmarks/selected-policy-challenge-inventory-v1.json)
and [validation record](../../../docs/benchmarks/selected-policy-challenge-validation-v1-2026-11-14.txt).

- [x] Pin the actual frozen contract, selected identity, source/build provenance, arithmetic, representations, transformations, mappings, confidence semantics and work/storage allowances. Verify the implementation matches that target rather than relying on policy-name equality.
- [x] Reconstruct supplied matrices and RHS values from their actual binary64 inputs. Independently validate all accepted initializations and every returned normal/transpose answer and claimed bound without trusting operational factors, proof assertions, generating vectors or residual size alone.
- [x] Replay the retained decisive permutation, grading, fill, nonnormal/indefinite and original-coordinate blockers. Add bounded independent counterexamples appropriate to the candidate's claims and preserve every unsuccessful result; special-family successes cannot establish general breadth.
- [x] Audit both proof directions and correct normal/transpose mappings, input-confidence and whole-box claims where supported, tight/zero limits, tiny/subnormal transformations, singular cases and out-of-range answers. Keep unavailable and unresolved conclusions explicit.
- [x] Independently check finite complete-operation numerical, proof, transformation, checking, fill and storage budgets, including failed and fallback work. Keep exact mathematics offline and verify that the operational policy does not gain hidden reference solves or exhaustive probing.
- [x] Publish complete actual-input outcomes, independent mathematical references, provenance, reproduction instructions and meaningful corruption/budget regressions. Hash integrity supplements mathematical verification rather than replacing it.
- [x] Report an explicit pass/fail and all breadth exclusions for the frozen target. If ticket 49 subsequently changes relevant behavior, preserve this challenge and identify the actual-case replay needed for ticket 51; this ticket alone cannot approve a changed lifecycle policy.
- [x] On the non-adoption branch, independently verify retained accuracy/readiness and decisive negative findings. Do not invent a successor or infer planning permission from correct answers within the retained restricted domain.

## Comments

### Implementation completed — 2026-11-14

Pass retained accuracy and conditional readiness; reject general readiness.
The exact ticket-48 selected target and ticket-49 source-matching lifecycle are
independently checked. All 103 predecessor sources, the actual release binary,
144 distinct direct pins and compressed/decoded evidence match. Two new offline
challenger sources are explicitly added to capture provenance; no old guard,
fixture, policy or historical artifact is changed or re-frozen.

The complete retained replay checks 1,275 initializations, 8,718 requests, both
proofs for every accepted initialization (including 30 no-answer sessions), all
returned bounds and 144 separately referenced decisive blocker requests.
Strict ticket-47 recomputation retains 206 accurate research full-union declines.
The unchanged lifecycle independently verifies 31,488 events, 19,353 answers,
13,620 intermediate bounds and whole-box claims, rollback and continuation.

New bounded challenges add 12 actual supplied matrices / 288 configurations /
1,728 requests, both directions and zero/three correction budgets, nominal,
tighter and zero-limit controls. Exact rational elimination and substitution
reference all 72 distinct supplied systems. Per round there are 96 accurate
answers, 120 failed requests and 360 unavailable requests, including 84 accurate
and 90 inaccurate diagnostic declines. Every unsuccessful operation remains
visible. All accepted readiness and returned bounds pass; new out-of-range
approximate representability stays unresolved. Six focused corruption/budget
regressions execute at the user-confirmed offline capture-validation seam.

There are zero operational additions/losses, numerical corrections or changed
lifecycle behavior; the integration-affected replay is `[]`. No hidden exact
solve or exhaustive probe enters the operational binary. General cancellation,
permutation, nonnormal/indefinite/orthogonal, grading and tiny/range exclusions
remain. Provisional faer and experimental eta cap 8 stay unchanged. Ticket 51
alone owns planning reassessment; any later correction needs a distinct identity
and replay of every affected actual case through both challenge and lifecycle.

Validation passes 113 Rust tests and 77 enabled Python tests, with 73 explicit
historical-capture-dependent skips. Typechecking, rustfmt and Clippy pass with
the existing unused Infeasible warning. Independent Standards review finds
0 hard violations/0 judgment findings; Spec finds 0 findings after rerunning the
full archived mathematical audit, six new regressions and integrity program.
Final source, predecessor, compressed/decoded publication identity, links and
whitespace checks pass. Review fixed point: `4b2042cfc479e815225549ee3e3e404fbe65a0a4`.
