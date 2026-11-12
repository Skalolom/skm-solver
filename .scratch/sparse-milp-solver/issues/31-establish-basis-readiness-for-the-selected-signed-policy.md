# 31: Establish basis readiness for the selected signed policy

**What to build:** Deliver a fresh basis session that can initialize and serve repeated normal and transpose requests under the justified signed policy, with explicit readiness and input-confidence semantics. Preserve reliable refusal when ticket 30 cannot justify adoption.

**Blocked by:** 30 — Evaluate a bounded sparse signed accuracy proof.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12, negative-predecessor branch. See
[signed basis readiness](../../../docs/signed-basis-readiness.md) and its
[validation record](../../../docs/benchmarks/signed-readiness-validation-v1-2026-11-12.txt).
Ticket 30 recommends non-adoption: retain `combined-comparison-rounded-v1`, with
zero operational additions/losses against ticket 29. Signed readiness and signed
input-confidence adoption remain blocked. Conditional signed integration and
new signed-session demonstrations are inapplicable; retained-baseline checks
and the unchanged versioned fresh-request experiment supply the negative-path
validation. No solver, recorder, policy or historical evidence is changed.

- [x] Identify ticket 30's selected outcome and reconcile it with ticket 29's baseline. If adoption is justified, expose the selected behavior as a distinct opt-in policy; preserve historical/default policy behavior. If ticket 30 is negative, document non-adoption and the blocked signed-readiness outcome rather than forcing integration or claiming that fresh-request accuracy establishes readiness.
- [x] Define what an initialized basis guarantees before any particular RHS is supplied, what every answer must additionally prove, and what remains unsupported. Justify nonsingularity and the required direction-specific checks; an accurate selected RHS or a heuristic condition estimate is not a general readiness certificate.
- [x] For a justified candidate, demonstrate initialization and repeated requests on representative signed-cancellation bases, including sparse dimensions beyond 64, both directions, independent RHS patterns, ordering/scaling changes and retained baseline successes. Keep any unsupported family or dimension explicit.
- [x] Bind retained proof state to the actual original basis, direction, scaling and policy configuration. Independently reconstruct and check these mappings, nonsingularity claims and every returned original-coordinate answer/bound; reject stale, wrong-direction or wrong-basis certificates.
- [x] Preserve supplied-system forward `1e-10`, backward `1e-12` and tighter configured limits. Account for initialization, proof construction, reuse, all failed attempts and per-request checks under finite combined work/storage bounds, at most three shared corrections and one numerical fresh-factorization attempt. Keep exact references and exhaustive unit-RHS probing offline.
- [x] Preserve Unknown, Fixed and caller-declared coefficient/RHS-box semantics separately from nominal-answer accuracy. Unknown input confidence remains unavailable; Fixed remains a caller assertion. Supply box guarantees only where nonsingularity and variation bounds are proved in original coordinates; otherwise return explicit unsupported/unavailable confidence without discarding an independently justified nominal answer solely for missing input assumptions.
- [x] Retain singular, nonfinite, unsafe-transform, out-of-range, inaccurate-small-residual, tiny/subnormal, zero/tight-limit and budget-exhaustion controls. Failed initialization must not expose a usable basis session, and failed requests must leave the accepted fresh basis reusable.
- [x] Provide focused regressions, a deterministic versioned fresh-session demonstration, complete inputs/proof decisions/failed work and independent evidence checks. Report added support and regressions against the frozen baseline, separate operational/reference costs, and publish the readiness and input-confidence adoption/non-adoption result.

## Context and scope

Ticket 29's decisive blocker concerns representative basis acceptance, not just
the accuracy of a finite set of returned answers. Ticket 30 deliberately
addresses the narrower fresh-request proof. This ticket makes the distinction
operational at initialization and repeated-request boundaries without assuming
that a signed nominal certificate also supports imported-input uncertainty.

Eta updates, scheduled refactorization, recovery and rollback belong to ticket
32. Ticket 33 challenges the frozen policy produced here and can proceed
alongside that lifecycle work. A negative predecessor requires an explicit
non-adoption result and retained-baseline checks, not speculative signed-policy
implementation or a new large benchmarking exercise. Preserve faer provisionally,
experimental eta cap 8, historical evidence, the parent specification and ADRs.
This ticket does not reopen LP-engine planning.
