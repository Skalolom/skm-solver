# First LP release planning disposition — ticket 85

**Recommendation: retain the blocked LP-engine planning gate.** Ticket84 is a
positive bounded demonstration of `qualified-original-lp-v1`'s declared
predicates, but does not supply a validated general numerical candidate path
through initialization, basis changes and reliable original-model outcomes.
The current architectural requirements have not been superseded. No revision
or planning permission is adopted or requested for unconditional adoption here.
This closes the three-stage reassessment at its present evidence boundary;
it launches no automatic research successor.

The [requirement reconciliation](first-lp-release-contract-reconciliation.md),
[explicit evaluation approval](first-lp-release-evaluation-approval.md),
[closed assessment](qualified-original-lp-evaluation.md) and
[disposition inventory](benchmarks/first-lp-release-planning-disposition-v1.json)
identify the exact authorities. Approval of the experiment with pause rights
permitted evaluation only. It was not a separate architectural decision to
weaken supported guarantees, move a planning gate or implement the LP engine.

## What the assessed target establishes

Candidate `qualified-original-lp-v1` was assessed under frozen identity
`qualified-original-lp-eval-v1-frozen-v1`, SHA-256
`dd9158c60f56ce8ded899ef4974c818c6ad2aa01a41f154a4125f1584c3d0ebd`.
There were no post-freeze corrections or changed-case rechecks. All199 outputs
pass independent checks:133 tolerance-qualified KKT results, two validated
infeasible and two validated unbounded, with62 explicit unsolved/invalid/
unsupported/limited outcomes. Each predicate concerns the complete supplied
original model, including objective sense/offset and row/variable sides.

The offline references preserve134 accurate,36 inaccurate and two missing
numerical candidates. **26 inaccurate basis candidates pass qualified KKT**
without receiving any basis forward guarantee. H6's exactly unbounded LP and
H7's exactly infeasible LP also satisfy qualified KKT at their displayed points.
They make no exact-optimality, feasible-upper-bound or certified-gap claim.
These observations are consistent with the approved semantics; they are not
new supported-basis successes or silently corrected historical failures.

The experiment includes80 accurate retained candidates satisfying the weaker
predicate, so its availability gain is substantive for that claim. Of206
original accurate declines, eight are selected; four satisfy qualified KKT,
four decline. **Zero become supported basis answers.** Six orthogonal cases
remain resource refusals. The entire206-identity inventory remains, including
the198 not newly numerically assessed. Finite gains do not show general sparse
availability or justify a narrower product domain.

The numerical candidates are saved vectors and hand-control literals, not
new owned LP construction. There are no new numerical basis solves, eta updates,
pricing/ratio trajectories, candidate warm starts or changing-basis transactions.
The old supported lifecycle retains its previous evidence, but does not certify
a hypothetical private candidate path that bypasses its comparison readiness.
Static H8/H9 lineality/degeneracy checks and wrapper interruption establish
neither simplex progress nor solver-state cancellation correctness.

The binary64 checker and separate original-side exact offline verifier have
different acceptance implementations. References use independent modular rank
plus exact substitution or bounded offline elimination. Python integer/Fraction,
JSON/binary64 infrastructure, OS/native arithmetic and admission accounting
remain shared trusted dependencies. Hashes bind identities; mathematical
authority comes from the independent equations, signs and endpoint checks.

## Every proposed difference remains explicit and unadopted

| Boundary | Retained authority | Assessed proposal and risk |
| --- | --- | --- |
| Algorithm/model | Parent specification and ADRs0003/0004/0008: general sparse dual revised simplex, general row/variable bounds, eta/refactorization | Preserve direction/domain. The research checker implements neither an engine nor an initialization method. Proof refusal or missing provenance is not evidence against algorithm selection. |
| Basis readiness/accuracy | Tickets27/58/72: both directional readiness; supported forward `(0,1e-10]`, backward `[0,1e-12]`, tighter limits and original/intermediate enclosures | Retained API stays intact. Proposed private candidates omit the forward proof/readiness prerequisite and cannot satisfy a supported request. This changes the future engine's eligibility boundary; internal errors may misprice, cycle or exhaust limits. |
| LP success semantics | Parent/ADR0003: explicit tolerances, independent original-model primal/dual validation and reliable outcomes | Qualified KKT has explicit absolute defaults1e-7 for primal/dual/complementarity; the last is a new proposed default. No distance/objective-quality or exact-feasibility/optimality guarantee follows. H6/H7 demonstrate why terminology cannot supply stronger authority. |
| Infeasible/unbounded | Reliable distinct original-model outcomes; later research derives sufficient certificates | Preserve sufficient original-model Farkas or feasible-start/ray checks, with refusal when binary64 cannot prove a zero identity. Only tiny hand-supplied witnesses demonstrate these statuses; owned construction availability remains unproved. Approximate rays cannot justify exact LP or MILP status. |
| Bounds/gaps | Original mappings and ticket67's valid-two-endpoint rule | Preserve. Candidate objectives are diagnostics unless original feasibility is proved; nonzero free-variable stationarity defects cannot yield finite lower bounds. Max reverses restored endpoints. No proposed gap-policy weakening. |
| Exact arithmetic/certification | Parent/ADR0003 defer general exact arithmetic, certification and explicit certificate output;59–72 research replacements unadopted | Preserve deferral. Exact arithmetic is offline verification only. Removing mandatory rational point construction for qualified KKT is justified by its weaker claim; it does not remove the supported-basis or reliable-status obligations by implication. |
| Source confidence | Retained Unknown/Fixed/Box with conditional basis whole-box nonsingularity/variation, original radii including structural zeros | Existing basis Box theorem unchanged. New whole-LP Box Unsupported, Unknown Unavailable, Fixed conditional; malformed declaration Invalid separately. No whole-model LP Box guarantee is added or inherited from the basis theorem. |
| Arithmetic/representation | Binary64 nearest/FMA/gradual underflow, sparse owned columns and bounded eta, finite checked mappings | Same arithmetic assumptions for numerical checks. New Python research records/interval checker are separate from retained Rust factor/eta representation; portability/owned-library integration remains unimplemented. |
| Transformations/state | Original `N=RBD` normal/transpose mappings, proof ordering, guarded primary RHS, strict other transforms, transactional revision/factors/eta/proof | Preserve obligations.84 handles Original mapping only and rejects Scaled, rather than proving a new preprocessing/scaling adapter. No rollback/recovery/revision-aware warm-start evidence for the private route. |
| Configuration/build | Retained limits, explicit opt-in policy and source-matching replay obligations | All140 original limits/directions/partner associations and32 earlier inputs retained. Exact approved and assessed identities pinned. No source/acceptance correction after freeze; future changes need a distinct target and affected original-case replay. |
| Resources | Complete failed/fallback costs and finite shared limits;58/72 require equivalent sequential full/eta1/4/8/16 evidence before planning reassessment |84 obeys its finite investigation limits and retains failures. Proposal would move the equivalent study to a pre-release gate; evaluation approval did not adopt that staging change. New checker costs are not full lifecycle performance evidence. |
| Availability/application evidence | General sparse intended domain and meaningful solved/unsolved reporting; narrowing requires explicit justification/adoption | Preserve domain and all failures. Equality probes/control points do not establish application representativeness, broad owned construction or general availability. No fresh application-source search is made an automatic prerequisite here. |

No parent specification or ADR is silently amended. The original tolerance-based
release did not require general exact certification, and this disposition adds
no such requirement. The later supported numerical policy and planning gate
were explicitly selected/retained responses to real accuracy and availability
obstructions; the earlier tolerance ADR alone cannot repeal them.

## Planning versus implementation and release obligations

**Current pre-planning blocker:** no separate architectural selection/adoption
of the weaker interface, and no evaluated integration argument showing that
its numerical candidate route can maintain correct basis/model state and
deliver useful general outcomes within the intended resource boundary. A
checker accepting supplied points cannot establish that argument. Existing
directional/readiness/lifecycle and equivalent-cost conditions in the retained
gate therefore remain binding until explicitly changed.

This does not claim that a production engine must already exist before it can
be planned. Nor does it assert that every internal candidate needs a rigorous
forward bound under every possible future contract. It distinguishes the
particular adopted gate from the proposed change to it:84 substantiates finite
output predicates, not the missing integration/breadth/cost obligations or
permission to defer them. Missing measurements cannot be treated as zero or
as passed because the measured checker is inexpensive.

If the maintainer later separately selects a weaker architectural boundary,
that decision must name the exact contract, accepted risks (including H6/H7
and inaccurate internal directions), allowed planning scope and which current
pre-planning obligations are replaced or staged. It must specify a replacement
correctness/availability argument and affected-case/lifecycle validation rather
than inheriting the old supported guarantees. No such revision is justified
for automatic adoption by this finite experiment, and none is recorded here.

After any justified selection, concrete implementation work would include
initialization, private-versus-supported state separation, pricing/ratio choices,
transactional updates/rollback, bounded recovery/progress, revision-aware warm
starts, original-model validation and limits/cancellation. These are unbuilt
engineering tasks, not failed mathematical controls or permission to start an
LP-engine breakdown in this disposition.

First-release gates still include hand-checked regressions, pinned HiGHS
differential and independent original-model validation, general-model API and
ownership/lifetime tests, Python/C++ integration and correctness on all three
supported platforms. Exact arithmetic remains deferred. Application lineage
gaps remain honest limitations of the old closed construction investigations;
they do not force a new source hunt for this saved-record decision.

## Complete known costs and independent review

Ticket84 closed after12 administrative admissions/83 units and2,289.961140
seconds to its final snapshot, within26 actions/100 units/four terminal-action
failures/7,200 seconds. Raw failed development commands and review parsing
failure remain separately retained.451 candidate/checker reservations consume
902M of1,024M declared logical steps; main candidate/independent subtotals are
28,000,490/1,352,530, with3,849,049 separately budgeted reference updates.
Inherited3,958,848,162 request terms and historical failed-gate/reference costs
remain their own scopes, not new runtime. The final packaging cutoff records
26,640,566 bytes before its manifest. There is no complete historical/authoring
CPU/RSS aggregate, backend-only fill or hard process-tree memory measurement.

The underlying84 Standards and Spec reviews found zero actionable issues.
This85 disposition is saved-record reconciliation and review only, outside
the now-closed84 ledger. It admits no numerical action, spends no residual84
allowance, repeats no solver/reference/checker run and starts no new evidence
investigation. Complete85 authoring/review elapsed/CPU/RSS are Unavailable.
Its independent recommendation review is recorded in the linked inventory
and review record; shared dependencies and missing validation stay explicit.

## Final disposition and permitted scope

**Retain `combined-comparison-rounded-v1`, provisional faer0.24.4,
experimental eta cap8 and blocked LP-engine planning.** Approval of83–85 and
84's evaluation remains valid for the work actually done; no architecture was
adopted by completing those stages. Current operational additions/losses are0/0.
No superseding ADR or parent-specification edit is warranted on this branch.

Close85 with the precise integration/breadth/cost and architectural-decision
gap above. No automatic retry, extra cases, new application acquisition or
successor research cycle is proposed. Preserve every closed attempt, retained
counterexample, failed/corrected capture/charge and tickets86–92's inapplicability.
No engine, constructor, binding or integer search is implemented or authorized.
A future explicit maintainer architectural decision can reconsider the gate;
none is inferred from elapsed time or from this recommendation.
