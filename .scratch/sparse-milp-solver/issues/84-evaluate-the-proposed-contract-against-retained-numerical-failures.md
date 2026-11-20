# 84: Evaluate the proposed contract against retained numerical failures

**What to build:** Give the maintainer a bounded demonstration of what ticket 83's approved candidate first-release contract accepts, declines and guarantees on retained numerical counterexamples and hand-checked original LP cases. Deliver independently checked results and complete known costs, ending with a positive, negative or inconclusive assessment of that candidate.

**Blocked by:** 83 — Reconcile the first LP release contract with the current planning gate, with a concrete candidate and bounded evaluation scope explicitly approved by the maintainer. No justified candidate makes this ticket inapplicable; awaiting approval does not satisfy the prerequisite.

**Status:** ready-for-agent

**Approval prerequisite:** Satisfied — 2026-11-20, evaluation only. Exact target
and maintainer pause/resume condition are in the
[approval handoff](../../../docs/first-lp-release-evaluation-approval.md) and
[receipt](../../../docs/benchmarks/first-lp-release-evaluation-approval-v1.json).
**Implementation:** Evaluation and independent checking completed — 2026-11-20;
positive bounded predicate demonstration, independently reviewed and closed.
See the [assessment](../../../docs/qualified-original-lp-evaluation.md),
[full inventory](../../../docs/benchmarks/qualified-original-lp-eval-v1/assessment.json)
and [validation/review](../../../docs/benchmarks/qualified-original-lp-eval-v1/validation.md).
Fresh admission/freeze and tested local interruption controls preceded evidence.
No architectural adoption or planning permission is granted.

- [x] Before evidence work, declare a distinct evaluation identity and justified finite shared allowances for development, acquisition if specifically needed, dependency/setup/build work, imports/mappings, reference work, evaluation, independent checking, encoding, storage, wall-time and failures. Use ticket 76's admission/dependency controls and ticket 79's reservation-to-completion timing contract, including approval waits. Stop before further launches on declared conditions; never replenish a failed or closed attempt.
- [x] Honor maintainer pause requests: use interruptible controlled launches and short polling/progress checkpoints; on receiving pause, stop new launches, interrupt active workers/process groups and preserve partial captures/charges. Resume only on explicit instruction and within the same unexpired, unstopped ledger and remaining allowances. Pauses do not suspend deadlines, refund interrupted attempts or authorize reopening; bind the exact approval handoff/receipt into the pre-evidence freeze.
- [x] Freeze the exact approved candidate contract, selected cases/requests, source/build/dependency/platform identities, settings, mappings, tolerances, expected acceptance/refusal observations and success criteria before inspecting new outcomes. Explain how each case tests a claimed guarantee or known obstruction and which broader structures remain untested.
- [x] Implement only the bounded research demonstration needed to exercise that contract end to end. Reuse existing numerical components where justified and cost every reused input, source, executable, reference and saved answer against frozen identities. Preserve historical charges and failures; reference candidates cannot be described as owned solver construction.
- [x] Assess affected normal and transpose basis operations, original-coordinate error/diagnostic semantics and relevant update, recovery and refusal behavior on the selected retained failures. Preserve accurate-but-declined and inaccurate candidates as separate outcomes; report missing lifecycle or general-domain coverage instead of implying it from static checks.
- [x] Independently validate all new claimed LP results against complete original coefficients, row and variable sides, objective sense/offset and mappings. Exercise the candidate's declared primal/dual feasibility, signs, stationarity, objective and status obligations without clipping. State precisely what tolerance-qualified outcomes establish; small residuals, numerical agreement or approximate rays cannot be relabelled exact optima, exact infeasibility or exact unboundedness. An LP ray alone never establishes MILP unboundedness.
- [x] Use hand-checked mathematical cases and independently assessable retained references within their declared scope. Where pinned HiGHS/SCIP comparisons are part of the approved question, retain complete settings, candidate identities, successful/failed captures and independent validity checks. Missing reference or application-provenance evidence remains Unavailable; do not reopen old attempts or start a replacement source hunt without separate authorization.
- [x] Include invalid/mismatched inputs, unsupported requests/confidence and exhausted-budget controls through the demonstration boundary. Keep unsupported guarantees unavailable and numerical failures visible as unsolved. Retain the original and every corrected frozen target, identify affected cases and require affected new checks before relying on changed evidence.
- [x] Publish per-case accepted/declined/failed/unavailable results, known successes and unresolved limitations, reproduction instructions and complete scoped successful/failed/corrected/discarded/escalated costs. Distinguish declared work, logical/encoded storage, observed memory and demonstrated hard limits; missing measurements remain Unavailable. No finite successful subset establishes general sparse availability or whole-solver competitiveness.
- [x] Close the evaluation with a positive, negative or inconclusive assessment for ticket 85, preserving every capture and charge. A negative/inconclusive result is an assessment input, not permission for automatic retry, extra cases or a successor research cycle. Preserve the retained operational policy, provisional faer, eta cap 8 and historical negatives; change no specification/ADR, production solver or planning gate in this ticket.

## Comments

### Approved publication — 2026-11-20

Approved as stage 2 of the three-stage planning-gate reassessment. The
maintainer approved publication, not an as-yet unspecified candidate contract
or evidence run. Ticket 83's explicit candidate/evaluation approval and this
ticket's fresh admission controls must precede execution.

### Candidate and evaluation approved with pause condition — 2026-11-20

Approved candidate `qualified-original-lp-v1`, evaluation
`qualified-original-lp-eval-v1`, with all original case/work/storage/stop
conditions: 26 actions, 100 units, four failures, 7,200 seconds shared.
Candidate document SHA-256:
`738f6e9da27a3974c1550b10c5c2d2d0e9f9053f04c29a08fb16c582433347e1`;
candidate inventory SHA-256:
`883c5806eae06323cc7bf60cf5758ddb6d57f96f386fa2127c1f883608c6bf3d`.

The maintainer can pause the investigation. Apply the linked handoff's operator
hold, cancellation, partial-result retention and explicit-resume requirements.
Clocks and charges continue under tickets 76/79; no replenishment or automatic
resume. Record this condition in the immutable declaration/freeze before
launching evidence. This update records approval only and initializes no ledger,
runs no evidence, changes no numerical scope and grants no planning/adoption
permission.

### Closed positive bounded assessment — 2026-11-20

Frozen target `qualified-original-lp-eval-v1-frozen-v1`, SHA-256
`dd9158c60f56ce8ded899ef4974c818c6ad2aa01a41f154a4125f1584c3d0ebd`.
All199 outputs pass independent checks:133 qualified KKT, two validated
infeasible, two validated unbounded,44 numerical failures, seven resource
limits, seven Invalid, two missing, one TimeLimit and one unsupported request.
Reference audits retain134 accurate/36 inaccurate/two absent candidates;
26 inaccurate candidates meet qualified LP predicates without gaining a basis
forward guarantee. H6/H7 retain unbounded/infeasible exact mathematics despite
qualified KKT; no exact optimality or certified gap is inferred.

All206 original declines,140+32 selected request identities and historical
charges remain. Eight original declines overlap the140; four meet the weaker
LP predicate, zero become supported basis answers. No owned LP construction,
new basis lifecycle, application representativeness or differential/equivalent
cost study is established. Both independent review axes report zero actionable
findings. Nine Python and113 Rust regressions, typecheck, Clippy, formatting
and offline release build pass. Synthetic pause/partial-output/worker-stop
behavior is demonstrated; no real maintainer pause was requested.

Close this attempt with all failures/partial costs retained; no automatic retry
or research successor. Ticket85 may assess this saved result and request a
separate architectural decision. Operational policy, provisional faer, eta cap8,
parent specification, ADRs and LP-engine planning gate remain unchanged.
