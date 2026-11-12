# 36: Establish reusable readiness for the selected connected signed policy

**What to build:** If ticket 35 justifies a connected signed candidate, deliver an opt-in initialized basis session that safely reuses its proof state across repeated normal and transpose requests, with explicit readiness and input-confidence semantics. If it does not, preserve the selected baseline and publish the concrete readiness blocker.

**Blocked by:** 35 — Evaluate a bounded signed proof for connected sparse bases.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12, negative-predecessor branch. See
[connected signed basis readiness](../../../docs/connected-signed-basis-readiness.md)
and the [validation record](../../../docs/benchmarks/connected-signed-readiness-validation-v1-2026-11-12.txt).
Ticket 35 selects non-adoption of `connected-interval-lu-v1`. Retain
`combined-comparison-rounded-v1` with zero operational additions/losses against
ticket 34; no signed session, retained signed proof or signed box claim is
introduced. Conditional signed-integration/demonstration requirements are
inapplicable. Retained baseline and verified negative evidence supply this
branch's validation; faer, experimental eta cap 8 and the blocked LP-engine
planning gate remain unchanged.

- [x] Identify ticket 35's exact selected outcome and reconcile it with ticket 34's retained baseline. For a justified candidate, expose a distinct opt-in contract without changing historical/default behavior. For non-adoption, record the blocked readiness outcome and retained support delta; do not force integration or invent signed sessions.
- [x] Define what successful initialization guarantees before any particular RHS is supplied and what every answer must additionally prove. Establish nonsingularity and sufficient direction-specific bounds for both normal and transpose requests. Selected-RHS accuracy, a heuristic condition estimate or fresh-request proof construction alone cannot establish reusable readiness.
- [x] Bind retained proof state to the actual owned original basis, both directions, numerical scaling, ordering and policy configuration. Explain original-coordinate mappings and separate proof weights from numerical scaling. Reject stale, wrong-basis, wrong-direction or mismatched-configuration proof reuse; no usable session may escape failed initialization.
- [x] For a justified candidate, demonstrate initialization followed by repeated independent RHS patterns in both directions on connected skew paths, rotations, saddle/orthogonal and graded/permuted cases, including dimensions beyond 64 and retained baseline successes. Exercise zero RHSs, ordering/scaling changes, zero/tight limits and shared correction budgets. State unsupported domains explicitly rather than claiming every finite RHS is answerable.
- [x] Preserve supplied-system forward `1e-10`, backward `1e-12` and tighter configured limits for every returned answer. Independently check all successful readiness claims and returned original-coordinate enclosures from actual supplied bits, including sessions whose later requests all fail. A small residual or known generating vector cannot authorize readiness or answer acceptance.
- [x] State nominal accuracy separately from source input confidence. Unknown confidence remains Unavailable; Fixed remains a caller assertion. Coefficient/RHS boxes use original coordinates and transpose-aware radii and need proved perturbation nonsingularity/variation bounds. Preserve retained guarantees; explicitly report any unsupported signed box claim instead of inferring it from nominal success. Missing input assumptions alone must not discard a justified nominal answer.
- [x] Derive and enforce finite initialization, retained-proof storage, reuse and whole-request work bounds, including failed work and fallback. Keep at most three shared corrections and one numerical fresh-factorization attempt; declare total raw-solve, transformation and checking limits. Reuse must not reset budgets or introduce exhaustive unit-RHS probing or operational exact references.
- [x] Preserve the accepted basis after failed requests and demonstrate later continuation. Keep unsafe coefficient/witness transforms, singular/out-of-range systems, tight-limit failures and tiny/subnormal restrictions explicit. Do not silently change the retained primary-RHS rounding or input-confidence contract.
- [x] Publish complete versioned inputs, initialization/request decisions, certificates, failures and resource observations, with independently checked mappings, bounds, provenance and corruption/budget regressions. Separate proof construction from reuse and operational from recorder/reference costs. For non-adoption, use sufficient retained-baseline validation and the verified negative evidence rather than launch speculative signed-session work.

## Context and scope

Ticket 34 finds that accurate fresh signed candidates do not imply a usable
basis session. Ticket 35 must first establish whether its connected sparse
successor warrants readiness work. This ticket owns that initialization/repeated
request boundary; eta integration and recovery across basis changes belong to
ticket 37.

A negative predecessor is a valid completed outcome, with explicit limits and
no claimed support additions. The supported-domain argument must remain aligned
with general sparse revised simplex; a materially narrower target requires an
explicit architectural decision. Preserve historical evidence, the parent
specification, provisional faer retention and experimental cap 8. This ticket
does not authorize LP-engine planning, bindings or integer search.

## Comments

### Implementation completed — 2026-11-12

Published `connected-signed-readiness-non-adoption-v1`. Ticket 35's useful
fresh-request additions remain research-only: wider connected bands, graded
coordinates and ordering/fill exclusions still prevent a justified general
signed-readiness adoption. The report reconciles ticket 34's retained policy,
documents initialization versus per-request guarantees, both directional
original-coordinate mappings, private proof ownership/configuration, conditional
input confidence, primary-RHS rounding, failure continuation and finite shared
work/storage limits. No solver behavior or new behavioral test seam is added.

The frozen connected evidence and a fresh unchanged retained-baseline lifecycle
replay provide the validation boundary. An additional existing independent audit
checks all 549 accepted initializations (both directions, including sessions with
no answers) and 648 refusals in the connected capture. Full numerical/evidence,
corruption/budget and review outcomes are in the linked validation record.
Historical artifacts, the parent specification and ADRs remain unchanged.
Ticket 37 must respect readiness non-adoption; ticket 39 owns later planning
reassessment. Further investigation should address interval dependency with
bounded justified ordering/equilibration, preserving original-coordinate proofs.

Final validation: 107 Rust tests pass; 47 Python tests pass with 62 unrelated
historical-capture skips, plus all seven separately enabled retained-lifecycle
tests. Every connected-evidence test runs, including exact replay and corruption/
budget checks. Typechecking, formatting, Clippy, local links and diff checks pass.
Independent review: Standards 0 findings; Spec 0 findings.
