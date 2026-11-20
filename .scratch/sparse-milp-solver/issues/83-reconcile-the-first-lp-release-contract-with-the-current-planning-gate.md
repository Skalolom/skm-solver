# 83: Reconcile the first LP release contract with the current planning gate

**What to build:** Give the maintainer a decision-ready comparison of the original tolerance-based first LP release, subsequently adopted numerical guarantees and experimental certification requirements. Identify a justified candidate first-release contract for bounded evaluation, or explain why the retained gate remains necessary and stop this attempt.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**Implementation:** Reconciliation complete — 2026-11-20;
**approved-for-evaluation** on `qualified-original-lp-v1` and its bounded evaluation,
subject to the [maintainer pause condition](../../../docs/first-lp-release-evaluation-approval.md).
See the [requirement comparison and concrete candidate](../../../docs/first-lp-release-contract-reconciliation.md),
[identity/association inventory](../../../docs/benchmarks/first-lp-release-contract-v1.json)
and [validation/review record](../../../docs/benchmarks/first-lp-release-contract-v1-validation.md).
Evaluation approval is recorded and handed to ticket 84; its fresh admission,
freeze and pause controls must precede evidence. No architectural adoption is
recorded. LP-engine planning remains blocked.

- [x] Reconcile the parent specification, sparse dual revised simplex and eta-update ADRs, retained operational contract and later architectural dispositions using saved authorities. Trace which requirements were explicitly adopted, proposed only, experimental, deferred or remain ambiguous. Do not assume that stronger requirements were accidental or that the original ADR alone overrides later decisions.
- [x] Publish a requirement-by-requirement comparison distinguishing ordinary numerical reliability, supported normal/transpose basis accuracy, original-model primal/dual/status validation, exact certification, input/source confidence, useful availability and complete costs. Identify the authority and concrete release or planning consequence of every requirement.
- [x] Separate algorithm selection from implementation readiness and evidence availability. Distinguish sparse factorization, updates, recovery, degeneracy/progress and warm starts from proof-construction and application-provenance obstructions. Preserve prior accurate-but-declined cases, actual inaccuracies, unsupported confidence, missing references and resource failures without relabelling them successes.
- [x] Define one concrete candidate contract if justified: intended and supported domain, binary64/tolerance semantics, objective and bound mappings, qualified versus exact conclusions, numerical-failure/limit behavior, uncertainty claims, independent validation and resource obligations. State exactly which retained guarantees it preserves, changes or defers, and the risks created by each difference. No silent tolerance loosening or domain narrowing.
- [x] Define a bounded evaluation question for ticket 84 with preselected retained counterexamples and hand-checked original LP cases, expected decisive observations, identity/replay obligations and finite proposed allowances. Mathematical controls may support their declared mathematical claims without being relabelled operational applications; do not make a new application-source search a default prerequisite.
- [x] Request explicit maintainer approval of the concrete candidate and evaluation scope before ticket 84 starts. Approval of this ticket breakdown is not approval of that future contract, operational adoption or permission to implement the LP engine. Publish a clear approved-for-evaluation, awaiting-decision or no-justified-candidate disposition.
- [x] If no justified candidate is produced, close this attempt with its precise reason and mark tickets 84–85 inapplicable; do not initiate an automatic research successor. If a candidate is approved for evaluation, transfer its exact identity and conditions to 84 without changing current policy or granting planning permission.
- [x] Use saved records only for this reconciliation; launch no new numerical evidence, source acquisition, reference solve or closed-investigation replay. Preserve all closed attempts and historical evidence/charges, parent specification, ADRs and inapplicable tickets 86–92. Retain the operational policy, provisional faer and eta cap 8. LP-engine planning remains blocked pending a separate explicit architectural decision.

## Comments

### Reconciliation published — 2026-11-20

Propose `qualified-original-lp-v1` for evaluation only. Distinguish the original
tolerance-based release, explicitly adopted supported-basis guarantees and
unadopted exact-certification research. The proposal preserves the retained
API; it separately permits private numerical candidates and explicit
original-model tolerance-qualified KKT outputs. It does not infer exact
optimality, feasibility, objective bounds/gaps or source confidence from them.
Reliable infeasible/unbounded conclusions still require sufficient original-
model checks; unavailable proofs remain numerical failures. Changed guarantees,
availability risks, missing lifecycle/differential evidence and proposed staging
of equivalent full/eta costs require a separate architectural decision in 85.

Request explicit maintainer approval of the concrete candidate and the bounded
ticket-84 scope/ceilings in the linked document. Approval is pending, not implied
by this implementation request or elapsed time. After approval, transfer the
exact document/inventory hashes and conditions before 84's fresh admission.
No numerical evidence, acquisition, reference solve or closed replay was run.
Candidate exists, so 84–85 remain conditional; 86–92 stay inapplicable.

### Approved publication — 2026-11-20

Approved as stage 1 of the three-stage planning-gate reassessment. Published
before the inapplicable tickets at the maintainer's request. Publication creates
planning work only; it does not presume a certification-policy change or
reopen ticket 82 or any earlier evidence attempt.

### Maintainer evaluation approval with pause condition — 2026-11-20

The maintainer explicitly approved the proposed steps and required the ability
to pause the investigation. Record **approved-for-evaluation**, with the exact
original candidate/inventory hashes and interruption/resumption conditions in
the [approval handoff](../../../docs/first-lp-release-evaluation-approval.md)
and [receipt](../../../docs/benchmarks/first-lp-release-evaluation-approval-v1.json).
The historical proposal/inventory and their awaiting-decision text remain
unchanged. Ticket 84 receives the exact scope and condition; no investigation
has started. Pause stops launches and interrupts active work; explicit resume
and still-valid remaining allowances are required. Existing clocks/charges
continue and cannot be reset. No architectural adoption or planning permission.
