# 85: Decide whether the evidence permits LP-engine planning

**What to build:** Give the maintainer an independently reviewed architectural recommendation on whether the assessed first-release contract and evidence permit LP-engine planning. Record the explicit decision and its exact scope, or retain the blocked gate with a precise remaining blocker.

**Blocked by:** 84 — Evaluate the proposed contract against retained numerical failures, with a closed positive, negative or inconclusive assessment. A negative evaluation does not prevent documenting rejection. If ticket 83 produced no justified candidate and 84 is inapplicable, this ticket is also inapplicable.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-20, retained-architecture branch,
independently reviewed. Retain blocked
LP-engine planning:84 proves finite output predicates, not an integrated
general numerical candidate route, replacement lifecycle or equivalent costs.
See the [recommendation](../../../docs/first-lp-release-planning-disposition.md),
[authority inventory](../../../docs/benchmarks/first-lp-release-planning-disposition-v1.json)
and [review](../../../docs/benchmarks/first-lp-release-planning-disposition-v1-review.md).
No architectural revision or planning permission is adopted.

- [x] Reconcile ticket 83's requirement/authority comparison and approved candidate with ticket 84's exact assessed target, independent checks, failures, corrections, coverage gaps and complete known costs. Distinguish a sound guarantee, useful availability and missing evidence; completed tickets alone do not establish readiness.
- [x] Obtain independent review of the proposed contract and assessment against original-model correctness, both-direction numerical obligations, relevant changing-basis behavior, progress/recovery/warm starts, failure/confidence semantics and cost limits. Identify shared trusted dependencies and missing validation; do not treat identity hashes or agreement of numerical solvers as mathematical authority.
- [x] Enumerate every difference from the retained operational contract and existing specification/ADR decisions. State which guarantees remain, change, are deferred or are unsupported, and explain the practical risks. A tolerance-qualified first release must not inherit exact or input-uncertainty guarantees by terminology, and materially narrower domain claims need explicit justification and approval.
- [x] Publish a concrete decision-ready recommendation: permit a precisely scoped LP-engine planning stage under the assessed contract, or retain the blocked gate with the decisive unresolved obligation. Separate requirements that must precede planning from implementation tasks and release-validation obligations; do not waive an existing requirement implicitly.
- [x] Seek a separate explicit maintainer architectural decision before adopting changed guarantees or changing planning permission. Record the approved contract identity, permitted scope, accepted risks and remaining obligations; absent approval, keep the existing architecture and blocked gate. Approval of these tickets or of an experimental candidate is not that decision.
- [x] If the maintainer approves an architectural revision, record the superseding decision and reconcile affected active guidance while preserving the parent issue/specification and all historical evidence. Identify any separately approved follow-up needed to amend those parent authorities; do not silently rewrite original decisions or describe an unapproved proposal as adopted.
- [x] If evidence is insufficient, negative or inconclusive, publish the rejection or unresolved decision plainly and stop this attempt without automatically drafting another investigation. A proposal awaiting a maintainer decision remains awaiting decision, never adopted by elapsed time.
- [x] Preserve all prior negatives, retained obstructions, failed/corrected captures and charges, and the inapplicability of tickets 86–92. Do not reopen ticket 82 or any earlier attempt. Publication of a planning-permission decision implements no LP engine, constructor, bindings or integer search and supplies no production-readiness or whole-solver competitiveness claim. Provisional faer and eta cap 8 remain unchanged absent a separately explicit decision.

## Comments

### Approved publication — 2026-11-20

Approved as stage 3 of the three-stage planning-gate reassessment. The
maintainer's ticket-breakdown approval does not predetermine the architectural
recommendation or approve changed guarantees. A concrete separate decision is
required before any planning gate can change.

### Retained-architecture disposition — 2026-11-20

Close85 with `first-lp-release-planning-disposition-v1`. Ticket84's positive
bounded predicate demonstration is preserved in full:199 independently checked
outputs,133 qualified KKT and four validated statuses;26 inaccurate basis
candidates also satisfy qualified KKT without acquiring a forward guarantee.
H6/H7's exact unbounded/infeasible LPs retain their weak qualified semantics.
All206 decline identities and historical costs/failures remain.

Retain blocked planning because the proposed private numerical route lacks a
validated initialization/changing-basis/recovery/progress/warm-start integration
and general useful-availability/complete-cost argument. Existing supported
lifecycle evidence does not validate that different route. The proposed move
of equivalent full/eta costs to pre-release was evaluated as a proposal only;
no separate architectural staging decision adopted it. This does not require
general exact certification, a fresh application-source hunt, a completed
production engine or universal forward proofs under every future contract.

Independent Standards and Spec/architectural reviews report zero actionable
findings. No new numerical evidence, reference/checker run or source acquisition
was launched in85; the closed84 ledger and all captures remain unchanged.
Retain current operational policy, provisional faer and eta cap8. No changed
guarantees/planning permission are adopted, so the conditional superseding-ADR
branch is inapplicable and no adoption approval is inferred or sought on this
unsupported branch. A future revision would need a separate explicit decision.
Stop this attempt without drafting or launching an automatic research successor;
tickets86–92 remain inapplicable. No engine, bindings or integer search is
implemented or authorized.
