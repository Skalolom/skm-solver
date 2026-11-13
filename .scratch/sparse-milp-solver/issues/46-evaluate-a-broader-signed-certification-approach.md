# 46: Evaluate a broader signed certification approach

**What to build:** Give the maintainer a bounded, reproducible prototype of a justified signed inverse-action proof on actual retained ordinary sparse blockers, or an evidence-backed recommendation to reconsider the certification interface. Resolve the mathematical or architectural next decision identified by ticket 45 before attempting another readiness or lifecycle integration.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-13. See the
[theorem, experiment and decision](../../../docs/signed-lu-defect-certification.md),
[capture inventory](../../../docs/benchmarks/signed-lu-defect-inventory-v1.json)
and [validation record](../../../docs/benchmarks/signed-lu-defect-validation-v1-2026-11-13.txt).

- [x] Start from ticket 45's verified negative verdict and unchanged operational `combined-comparison-rounded-v1` baseline. Identify which retained ordinary signed exclusions the proposed approach addresses and why it differs materially from unsuccessful interval, energy and ordering approaches.
- [x] State the proposed theorem, assumptions, supported domain, normal/transpose mappings and original-coordinate componentwise error bounds. Demonstrate the complete candidate-to-acceptance path on actual retained blocker inputs, including an independently checked success and an explicit refusal or counterexample. Small residuals, generating vectors or a special-family success alone do not establish general support.
- [x] Assign any experimental candidate a distinct identity. Specify finite complete-operation construction, application, transformation, checking, fill and storage budgets, including failed attempts and fallback work. Keep exact references and exhaustive probing offline.
- [x] Preserve nominal relative infinity-norm forward accuracy of 1e-10, normwise backward accuracy of 1e-12, tighter valid caller limits, and the existing input-confidence contract. Do not silently revise these requirements to obtain acceptance.
- [x] If no candidate is justified, publish the mathematical obstruction and a concrete recommendation about the certification interface or supported domain, including the consequences for general sparse dual revised simplex. Distinguish a proposed architectural revision from an adopted decision; leave the parent specification and ADRs unchanged in this ticket.
- [x] Publish actual input identities, successful and unsuccessful evidence, independent checks and reproduction instructions. Conclude with either a candidate suitable for ticket 47 or a verified negative outcome; neither conclusion alone permits LP-engine planning, backend replacement or speculative integration.

## Context and scope

Ticket 45 is complete and retains the blocked LP-engine planning gate. Faer remains provisional and eta cap 8 experimental. This ticket evaluates a new justified approach rather than assuming another theorem will succeed. A negative result is valid completion and must leave a concrete decision for the following assessments.

## Comments

### Implementation completed — 2026-11-13

Implemented distinct bounded research proof `sparse-lu-defect-componentwise-v1`
and explicit union `combined-comparison-rounded-energy-ordered-lu-defect-v1`.
Point sparse LU plus an outward-enclosed signed factor defect supplies a
sufficient weighted contraction and original-coordinate componentwise error
bounds, with separate normal/transpose mappings. No exact arithmetic, inverse,
unit-RHS probing or new numerical answer enters the proof.

Replayed all 425 actual round-1 sessions, 2,906 requests and two inaccurate
controls from the immutable ticket-41 capture. Independent exact supplied-bit
proof and original-system reference checks find 2,047 accurate supported
candidates, 2,514 valid completed bound vectors and no inaccurate support.
The research union adds 789 successes over the energy/ordering union, loses
none, and adds 1,159 over the operational baseline. Standalone LU-defect proof
declines 232 earlier research successes; it does not replace those proofs.
Actual independently permuted width-3 n128 and nonnormal n96 blockers pass
both directions. Natural width-3 n128 contraction refusal, accurate graded
declines, factor-fill refusals and all unsuccessful historical evidence remain.

Verdict: candidate suitable for ticket 47's independent challenge, with explicit
remaining restrictions. No readiness or changing-basis adoption, architectural
revision, backend replacement or LP-engine planning permission. Keep operational
`combined-comparison-rounded-v1`, zero operational additions/losses, provisional
faer, experimental eta cap 8, the parent specification and ADRs. Complete
operation work/fill/storage caps include failed attempts; nominal limits and
source-confidence contracts remain unchanged.
