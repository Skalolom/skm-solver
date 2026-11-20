# First LP release contract reconciliation — ticket 83

**Disposition: awaiting-decision.** Propose `qualified-original-lp-v1` for
the bounded ticket-84 evaluation below. It is a justified experiment, not a
validated replacement or an adopted release contract. Request explicit
maintainer approval of this identity, its changed guarantees and evaluation
scope before 84 starts. Publication of tickets 83–85 is not that approval.
LP-engine planning remains blocked; ticket 85 needs a separate architectural
decision even after a positive evaluation.

This reconciliation uses saved records only. No numerical experiment, source
acquisition, reference solve or closed-investigation replay was launched.
Retain operational `combined-comparison-rounded-v1`, provisional faer 0.24.4
and experimental eta cap 8. No parent specification, ADR, historical record,
closed attempt or inapplicable ticket 86–92 is revised. Historical numbering
is interpreted through the [current numbering map](../.scratch/sparse-milp-solver/ticket-numbering.md),
so ticket 82's old successor 83 means current 86, not this reconciliation.

The [inventory](benchmarks/first-lp-release-contract-v1.json) pins the saved
authorities, unchanged operational source and exact proposed case selectors.
Hashes identify documents and inputs; they do not prove numerical correctness.

## Authority and adoption history

| Authority | Status of requirement or finding | Present consequence |
| --- | --- | --- |
| [Parent specification](../.scratch/sparse-milp-solver/spec.md), Implementation/Testing Decisions and Out of Scope; [ADR 0003](adr/0003-use-sparse-revised-simplex.md) | Adopted target: general sparse dual revised simplex, binary64, explicit primal/dual/optimality tolerances, original-model validation, reliable distinct outcomes; exact arithmetic/certification and explicit certificate outputs deferred. Initial primal/dual defaults are 1e-7. | Defines the original first usable LP release, not proof that today's prototype can deliver it. No original universal basis forward-bound requirement is stated. |
| [ADR 0008](adr/0008-start-with-eta-basis-updates.md), [ADR 0004](adr/0004-use-two-sided-row-and-variable-bounds.md), [ADR 0005](adr/0005-benchmark-on-macos-apple-silicon.md) | Adopted direction: eta updates/refactorization, general two-sided rows/variables, equality/free variables; numerical prototype before engine; independent correctness and measured costs. | These algorithm/model choices survive subsequent non-adoptions. Neither a proof-construction refusal nor missing application provenance selects another LP algorithm. |
| [Ticket 06](basis-reliability.md), [14](online-accuracy-policy.md), [17](operational-numerical-readiness.md) | 06's inverse/condition indicators are explicitly heuristic. 14 supplies conditional comparison/error enclosures for fresh candidates. 15–17 establish a supported restricted lifecycle and blocked general-breadth gate. | Strong transpose inaccuracies and an estimator miss justified stronger guarantees. Small backward residuals cannot restore a forward claim. These were deliberate engineering responses, not assumed accidental scope growth. |
| [Ticket 23](lp-planning-readiness.md), [19](input-uncertainty-contract.md) | Selected lifecycle adopts bounded ordering/weights, whole-box uncertainty and zero-witness treatment; both directional readiness and supported forward/backward bounds. Source declarations remain caller-conditional. | Explicit later numerical contract; the older tolerance ADR does not silently override it. Source confidence is separate from nominal supplied-bit accuracy. |
| [Ticket 27](adopted-basis-lifecycle.md), [29](lp-engine-planning-gate.md) | Explicitly adopt opt-in `BoundedPolicy::adopted()` / `combined-comparison-rounded-v1`, including guarded primary-RHS rounding. Default/revised policies stay historical. | Current operational authority: forward <=1e-10, backward <=1e-12 and tighter valid limits, both directional proofs, original/intermediate enclosures, transactional updates and finite shared work. |
| [34](signed-planning-gate.md), [39](connected-signed-planning-gate.md), [45](lp-planning-permission.md), [51](lp-planning-permission-reassessment.md), [58](lp-engine-planning-permission-retained.md) | Reject general adoption of dense/block/interval, energy/ordering, LU-defect and polynomial signed-proof proposals. Some research unions gain support; none replaces the retained operational policy. | General signed breadth, useful availability and original-coordinate bounds remain blockers. Preserve all 206 original accurate full-union declines and the inaccurate/indeterminate/no-candidate partitions. |
| [59](alternative-certification-contract.md), [62](certification-architectural-disposition.md) | Proposed exact original-model point-witness replacement rejected: finite binary64 cannot exactly satisfy 3*x=1. | This refutes a general exact point-witness contract, not tolerance-qualified KKT validation or all other representations. No architectural revision adopted. |
| [66](replacement-architectural-disposition.md), [67](certified-gap-correction.md) | Rational witnesses resolve the one-third/subnormal representation obstruction in finite equality probes; general construction/integration remains absent. 67 adopts a corrected research reporting boundary, not a production architecture. | Exact certificates are experimental. The valid two-endpoint gap rule remains mathematical truth regardless of chosen release contract; an approximate objective difference is not an original-LP gap. |
| [72](construction-architectural-disposition.md) | Reject adoption of the small general-row exact constructors. Certified genuine-LP dimension reaches five; lineality, near-singularity, prefixes, dimensions and resources cause real losses. | Exact existence is distinct from useful finite construction. No signed inverse-bound, lifecycle, Box or general application theorem follows. Preserve known public diagnostic inconsistency too. |
| [73](application-backed-construction-investigation.md), [74](application-evidence-investigation.md), [75](documented-application-investigation.md), [77/80](refinery-application-investigation.md), [82](distinct-application-investigation.md) | Closed source/application investigations do not establish the required complete representative application evidence. 82 stops at SHIP04S formulation provenance, before numerical import/solve. | Missing identity/source confidence is Unavailable, not a numerical failure, inequivalence proof or backend defect. No retry or source hunt follows from 83. |
| [76](investigation-control.md), [79](administrative-action-deadlines.md), [83–85](../.scratch/sparse-milp-solver/issues/83-reconcile-the-first-lp-release-contract-with-the-current-planning-gate.md) | Adopted investigation admission/stopping controls; new reassessment explicitly permits saved-record reconciliation and a separately approved bounded candidate test. | A different evidence question can use mathematical controls without calling them applications. Evaluation approval and architectural adoption are separate decisions. |

The unresolved authority question is whether a tolerance-qualified LP boundary
may replace mandatory uniform supported-basis certification for the first
release. No saved authority answers yes. This document makes that difference
reviewable; only an explicit future decision can resolve it. Useful general
availability and reliable original-model outcomes were never deferred merely
because exact certification was deferred.

## Requirement comparison and release consequences

| Requirement | Retained obligation | Candidate preserves, changes or defers; consequence/risk |
| --- | --- | --- |
| Ordinary numerical reliability | IEEE nearest binary64, gradual underflow, correct FMA, outward enclosures, finite transforms; failures visible. See 27/58. | Preserve arithmetic, original-coordinate diagnostics, bounded recovery and failures. Estimators become hints only. No universal stability claim. |
| Normal/transpose basis accuracy | Both readiness proofs before usable basis; every supported answer has forward <=1e-10 and backward <=1e-12, tighter limits binding. | Preserve this API and all existing supported claims unchanged. **Propose a separate private candidate path without a forward proof or supported-answer label.** General engine candidacy no longer requires uniform comparison readiness. Bad directions may misprice, cycle or waste work; final LP checks do not prove earlier pivots correct. |
| Original-model primal/dual validation | Parent/ADR 0003 require independent validation; 58/72 prohibit unsupported irreversible conclusions. | Preserve complete original-side checks. New `OptimalWithinTolerances` has the explicit KKT meaning below, not exact optimality, solution distance or objective-gap accuracy. This weaker status semantics needs approval. |
| Infeasible/unbounded statuses | Reliable distinct original-model outcomes; exact research uses Farkas or feasible-start/ray proofs. | Preserve sound original-model claims with sufficient outward binary64 checks; ambiguous approximate certificates return NumericalFailure, never a bare status. General certificate construction/availability remains unproved. |
| Exact certification | Originally deferred; 59–72 propose/reject exact replacements and enforce correct research reporting. | Defer general exact arithmetic, rational construction and certificate outputs. Do not require a rational witness for qualified KKT. Any exact conclusion still needs its actual proof; changing its name supplies none. |
| Objectives, bounds and gap | Original objective sense/offset and row/variable mappings; gap needs valid endpoints (67). | Preserve mappings and endpoint rules. A qualified feasible point supplies a candidate objective, not necessarily an original-model upper bound; approximate stationarity supplies no general lower bound for free variables. Gap unavailable without both endpoints. |
| Input/source confidence | Unknown Unavailable; Fixed caller assertion; valid Box requires whole-box nonsingularity/variation including structural zeros. | Preserve retained basis Box support unchanged. Candidate LP adds no whole-model uncertainty theorem: valid Box is Unsupported, Unknown Unavailable, Fixed nominal/caller-conditional only. No confidence uplift from KKT or sampled corners. |
| Domain and useful availability | General sparse LPs; no comparison-only, SPD-only, dyadic-only or finitely bounded-variable product restriction. | Preserve full intended model domain. Finite qualified/checkable outputs are the supported result domain; universal solve success is not promised. This does not establish useful availability: ordinary-case failures remain unsolved and can defeat adoption. |
| Complete costs | Shared numerical/proof/mapping/checking budgets including failures; backend fill/hard memory limits often unavailable. Equivalent full/eta 1/4/8/16 study required before planning reassessment (58/72). | Preserve existing bounds when reusing components; budget the new path and independent checking separately. Propose staging the equivalent study as a later pre-release obligation rather than a pre-planning requirement; **this is an explicit proposed gate change**, not performed/waived by 83/84. 85 may reject it. |
| Application and reference evidence | Complete application identity needed for the closed application-construction question; pinned independent/differential release evidence required by parent/58/72. | Do not make a fresh source search prerequisite for this finite mathematical question. Application representativeness and pinned differential evidence stay Unavailable until supplied; parent release requirements remain. Mathematical controls demonstrate their declared mathematics only. |
| Lifecycle/progress/warm starts | Transactions, failed-update rollback, recovery, degeneracy/progress and revision-aware reuse; engine not implemented. | Preserve obligations. Candidate state cannot masquerade as certified state; no irreversible original-LP/node elimination from residuals alone. Static validation in 84 cannot establish anti-cycling, engine readiness or safe warm starts. These need later implementation/evidence, explicitly assessed by 85. |
| Library/release delivery | Parent: owned Rust models/results, CSR/CSC, reusable solves, cancellation/limits, Python/C++ ownership/lifetimes, three platforms. | Preserve as first-release obligations. They are implementation/release work, not completed by the numerical prototype or this reconciliation. No engine breakdown is authorized here. |

Sparse factorization and eta updates remain selected engineering directions.
Recovery, stable pricing/ratio tests, degeneracy handling and basis warm starts
remain implementation obligations. Proof-construction obstructions do not
establish that those algorithms are unfit. Conversely, keeping an algorithm
does not establish implementation readiness or sufficient evidence to plan it.
The old engine gate remains binding until explicitly superseded.

## Concrete candidate: qualified-original-lp-v1

### Models, arithmetic and supported claims

Accept finite binary64 sparse coefficients/objectives, valid infinite absent
bounds, minimization/maximization with finite offset, two-sided rows and
variables, fixed/equality and free variables, without the demo's b>=0
restriction. Reject NaN, malformed dimensions/CSR/CSC, invalid infinities,
overflowing canonicalization and nonfinite candidate values. Finite crossed
bounds are a checkable infeasibility case, not a silent model repair. No
integrality or MILP inference is supported. Logical/physical resource refusal
does not narrow the mathematical model class or count as solved.

Use the supplied bits as the nominal exact real model. Work in binary64 under
27's arithmetic assumptions; compensated/outward checks must enclose the
original expression, including underflow. Do not infer input-generation
accuracy. Failed enclosures or nonfinite arithmetic fail closed. General exact
arithmetic and rational reconstruction are not operational fallbacks.

The private numerical candidate interface returns a vector and diagnostics,
never `Supported` or a forward error guarantee. It cannot accept a caller's
supported-answer request at weaker limits: route that request through the
unchanged retained interface or report unsupported/unavailable. Basis backward
diagnostics use the retained normwise formula and default 1e-12, but even a
passing residual does not authorize an LP status. Both directions and every
intermediate candidate remain auditable, including inaccurate candidates.

### Exact meaning of tolerance-qualified optimality

Normalize max to min with `p=-c`, `o=-offset`; min uses `p=c`, `o=offset`.
Expand **all** finite row and variable upper/lower sides into `G*x<=h`;
keep equality/fixed sides as `E*x=d` with free multipliers. Lower sides negate
both coefficients and RHS. No clipping, bound tightening or rescaling of
the original acceptance units is permitted.

For finite primal x, nonnegative inequality multipliers y and free equality
multipliers z, independently enclose:

```
primal = max(0, max_i(G_i*x-h_i), max_k(abs(E_k*x-d_k)))
dual   = max_j(abs(p_j + (G^T*y)_j + (E^T*z)_j))
complementarity = sum_i(abs(y_i * (G_i*x-h_i)))
```

Empty maxima/sums are zero. Multiplier signs are exact input conditions,
not tolerance-clipped. `OptimalWithinTolerances` requires conservative upper
bounds `primal<=tau_p`, `dual<=tau_d`, `complementarity<=tau_o`, all checked
against the complete original model/revision. Proposed explicit defaults are
`tau_p=tau_d=tau_o=1e-7`, **absolute in original units**; tau_o is a new
proposal, not an inherited default. Each may be tightened through zero;
larger limits are rejected in v1. These LP limits do not replace basis forward
`(0,1e-10]`/backward `[0,1e-12]` limits. Always expose actual violations,
selected tolerances, signs, arithmetic enclosures and candidate objective.

This status means exactly those three predicates. It does not prove existence
of an exactly feasible original point, distance to an optimum, boundedness,
an objective gap <=tau_o, or insensitivity to inputs. Ill conditioning and free
directions can amplify arbitrarily small defects. It cannot authorize a
certified MILP/node bound or an irreversible original-model infeasibility or
unboundedness decision. These limitations are visible result semantics, not
fine print attached to an unqualified `Optimal` status.

For original min, candidate objective is `offset+c^T*x`; for max restore the
negated normalized value. Independently enclose it before display. Exact
original feasibility is required to label it an objective bound. A dual lower
bound requires exact signs and stationarity, or a separately proved residual
compensation over the **actual** variable domain. For a free direction with
nonzero stationarity defect that infimum can be -infinity. Do not invent a
finite bound. Restore a normalized interval `[L,U]` to `[-U,-L]` for max;
publish a gap only with two valid original-model endpoints and outward gap
arithmetic. Candidate primal/dual objective differences are diagnostics only.

### Reliable statuses and failure boundaries

`InfeasibleValidated` requires nonnegative y, free z, a rigorously zero
`G^T*y+E^T*z` and a strictly negative upper enclosure of `h^T*y+d^T*z`.
`UnboundedValidated` requires an exactly feasible original start x0, a ray v
with `G*v<=0`, `E*v=0` and strictly negative upper enclosure of `p^T*v`.
All predicates need sufficient original-expression enclosures, including zero
identities. A small residual, normalized approximate ray, infeasible start,
LU agreement or known generated vector cannot substitute. Binary64 checking
may fail to prove a true zero; then the requested status is unavailable.
This permits rigorous sufficient statuses without requiring a general exact
arithmetic constructor. Their useful availability is an open question.

`NumericalFailure` supplies no status/bound when checks are inconclusive;
unsupported requests are explicit. TimeLimit, IterationLimit and Cancelled
remain separate termination reasons, with separately validated optional values.
Limit exhaustion cannot promote the last iterate. Invalid input remains Invalid.
No unqualified exact `Optimal` is promised by v1. A previously supported basis
answer or exact research certificate keeps its original stronger meaning.

Retained basis declarations and configuration are not inherited by a constructed
LP or changed revision. Candidate LP Unknown/Fixed/Box follow the comparison
table; malformed declarations are Invalid independently of nominal diagnostics.
No global perturbed-LP or probability guarantee is supplied.

### Transformations, state and resources

For `N=R*B*D`, normal solves map `N*y=R*b, x=D*y`; transpose solves map
`N^T*y=D*b, x=R*y`. Proof ordering `P*B` maps normal RHS by P and transpose
answer/error by P^T. Reversible preprocessing must restore objective offset,
fixed/free variables, row/variable sides, dual signs and all diagnostics.
Check after restoration; a transformed residual is not an original residual.
Strict coefficient/witness/correction transforms and guarded primary-RHS
loss retain their existing rules whenever those components are reused.

Keep model/basis revision, factors, eta chain, mappings and any retained proof
transactional. An uncertified candidate has separate validity; it cannot
overwrite certified state. Rejected updates preserve the usable prior basis;
successful same-basis recovery can reset eta. Warm starts require current
revision/configuration checks, with cold restart/refusal on failure. Numerical
pricing/ratio choices are speculative; validate state and later final results.
Recovery and finite limits must stop cycling even where no progress theorem
is available. Static checks do not establish these properties for a new engine.

Reuse retains shared limits: initialization <=1 LU/0 raw solves; replacement
<=1 raw solve/1 fresh attempt; request <=3 corrections/1 fresh attempt/
`budget+4<=7` raw attempts. No witness, fallback, failed transform or retry
resets allowances. Retained proof search/checking limits and Box work remain
unchanged; no exhaustive probing or offline oracle is hidden in a request.
New original-model validation is separately charged with finite scan/storage
and wall limits. Sparse proof/eta payload, proposal fill, backend LU fill,
encoded artifacts and process RSS have different units. Unknown backend fill,
hard memory bounds and authoring costs stay Unavailable.

Independent original-model validation, pinned HiGHS differential checks,
cross-platform correctness, limit/cancellation/snapshot and cold/warm-start
regressions remain release gates. Source-matching full/eta costs and general
availability remain necessary evidence; the proposed timing of that evidence
is a decision for 85, not an exemption granted here.

## Bounded question proposed for ticket 84

**Question:** Can this candidate preserve honest original-model result meanings
on retained numerical failures, while avoiding the exact-point/uniform-basis-
proof prerequisite for qualified KKT outputs? Is there finite useful evidence
to recommend a separately scoped planning decision? Neither answer is assumed.

Preselect all 140 original/additional request associations in ticket 72's
inventory, including both directions, original partners, budget 0/3, nominal,
tighter and zero limits. These are the saved 110+30 requests, not regenerated
family examples. Audit all 206 original accurate decline identities by
association; that audit alone neither evaluates nor resolves those declines.
The inventory copies the exact associations and authorities unchanged.

| Frozen cases/controls | Expected decisive observation, not a new result |
| --- | --- |
| Retained 140: star n64, nonnormal n96/n73, independently ordered n128, natural/permuted bands n129/n67, graded n256/n512, grid n81/n144, saddle n70, rotations n66, orthogonal n128 | Preserve accurate/inaccurate/missing/reference partitions and original limits. Candidate admission may differ from supported acceptance, but no new supported basis claim follows. Small backward errors cannot conceal actual forward inaccuracies, especially graded budget-0 versus accurate budget-3. Six historical orthogonal storage refusals stay refusals. |
| Saved ticket-06 `small-residual-poor-forward`, `accurate-conservative-rejection`, `rounded-rhs`, `stagnation-strict`, `budget-zero`, `eta-normal-overflow`, `eta-transpose-overflow`, `unrepresentable-answer`, `continuation` and `strong-{updated,fresh}-step{0,1,4,32}` | Retain inaccurate near-singular/strong-transpose answers despite tiny backward error; distinguish RHS-generation loss from supplied-system error. Both available directions and each isolated overflow direction retain their original identities. Refusal, shared recovery and updated/fresh differences remain visible. Freeze exact source records before new checking; no closed investigation is replayed. |
| H1: min x, 3*x=1, x free; H2: min x, 3*t*x=t, t=2^-1074 | Mathematical optimum 1/3. Rounded x=1/3 and z=-1/3 can meet default KKT without exact feasibility; zero primal tolerance cannot accept H1. H2 can have a tiny primal defect but z=-1/(3*t) is not finite binary64: it must not pass the stationarity predicate or be called an exact success. |
| H3: max 2*x+3, 1<=x<=2 | x=2, normalized upper-side multiplier 2, restored candidate objective 7. Check sense, offset, both bound signs and endpoint reversal. |
| H4: min 0*x, x>=1, x<=0; H5: min -x, x>=0 | H4 exact contradiction y=(1,1) proves infeasible; H5 start 0/ray 1 proves unbounded. Perturbed nonzero stationarity or infeasible start cannot inherit these statuses. |
| H6: min e*x, x free, e=2^-30; H7: x=0 and x=e, objective 0 | H6 has unbounded exact objective despite x=0 passing approximate KKT with zero dual multipliers. H7 is exactly infeasible despite its x=0 passing primal tolerance. Qualified KKT must make neither exact optimality nor finite-gap claim. These counterexamples fix the intended weak semantics. |
| H8: min x, x+y=1, x>=0, y and z free (z absent from objective/rows); H9: min x, x>=0 repeated twice | Known optimum 0; H8 has lineality along z, H9 is degenerate. Static candidate checks cannot establish vertex enumeration, anti-cycling or engine progress. |
| H10: min 0, 0*x=1; H11: min x, 0*x=0, x free | Singular basis/construction does not imply LP status: H10 infeasible, H11 unbounded. |
| Invalid dimensions/nonfinite/NaN, stale revision, bad mappings, negative multiplier, Unknown/Fixed/Box including invalid and zero-radius Box; valid zero-backward requests in the 140, a new invalid zero-forward request, zero budget and forced timeout | Reject mismatches and unsupported claims. Preserve nominal/source distinction, partial work and limit/failure outcomes. H1 covers computed-zero versus exact-residual semantics. No clipping, false gap or recycled budget. |

H1–H11 are mathematical controls, explicitly not operational applications.
All other variables above are continuous; omitted bounds mean free. Case
formulae and witness hints are preselected here; 84 freezes their complete
original binary64 encodings, expected predicates and corruptions before running.
Retained equality probes may use the saved partner RHS as objective only with
that explicit constructed-model identity. They are not recovered historical LPs.

### Identity, independence and finite proposed allowances

84 must first admit a fresh `qualified-original-lp-eval-v1` investigation under
76/79. Pin this document and inventory digest, sources, build/executable,
Cargo.lock, settings, environment, platform, arithmetic assumptions, original
bits/order, directions, limits, declarations, revisions and every mapping.
Use exact saved archive/context pointers for 140/206 and ticket-06 selectors;
missing/ambiguous records are Unavailable, never replacements selected after
outcomes. Preserve original numerical producers, failed gates and prior charges.

No fresh application acquisition, installation or external reference solver is
proposed: their allowances are **zero**. Reuse saved references only with exact
identity/source/settings matches. Independently assess each new claim by
original equations/hand mathematics and a checker separate from candidate
selection/factors. Exact rational arithmetic may be an explicitly charged
offline checker, not an operational fallback or owned candidate generator.
If a saved reference cannot be independently justified within allowance, mark
Unavailable. HiGHS/SCIP differential evidence is outside this question and
remains missing; a positive result does not satisfy that release gate.

Proposed shared ceilings, including failed/corrected/discarded work:

| Phase | Maximum weighted units / actions | Reservation-to-completion allowance |
| --- | --- | --- |
| Declaration, dependency/identity inspection and saved imports/mappings | 15 / 4 | 600 s per action |
| Demonstration/checker development and focused software tests | 35 / 8 | 900 s per action |
| Locked setup/build using already available dependencies | 10 / 2 | 600 s per action |
| Offline reference decoding/independent mathematics | 15 / 4 | 600 s per action |
| Candidate evaluation and separate independent result checking | 15 / 4 | 600 s per action |
| Encoding, review and publication | 10 / 4 | 600 s per action |
| **Combined** | **100 units / 26 actions / 4 failures** | **7,200 s shared from admission, including approval waits** |

Units are admission weights, not CPU instructions. There is one evaluation
pass; at most one corrected frozen target and affected-case recheck can fit
inside those same totals. Cap total new candidate/checker invocations at 512,
including failures, corruptions and corrected checks. <=2M declared logical
steps per candidate/checker invocation and <=1,024M combined, <=16,384-bit
offline rationals; numerical work also obeys the inherited shared operation
limits. New live logical payload <=256 MiB, retained new encoded artifacts
<=128 MiB. Historical archive reuse/decode separately capped at 1 GiB encoded
and 512 MiB decoded per archive, 2 GiB decoded combined, 16 MiB per record;
at most four archives. Cap offline elimination at dimension 512 and 8M
updates per request, 1,120M combined for 140 requests; reference work cannot
fund candidate work. These finite allowances fit known retained corpus sizes
without ticket 60's failed 20,000-record ceiling being silently reused.
Reserve whole files before bounded reads; stream/discard within those caps.
Sample worker RSS with a 1 GiB stop threshold; this is not hard instantaneous
or process-tree containment. Include backend fill, temporary storage and
unmeasured memory as observed or Unavailable, never infer them from sparsity.

Each phase depends on timely validated predecessors. Reserve before work;
approvals, capture collection and completion consume that same deadline.
Stop on missing required identity, a false claimed predicate, expired action
or shared time, exhausted work/storage/failure caps, or RSS stop. No reset,
closed-attempt replay, automatic source hunt or automatic successor. Publish
only permitted closure records after a stop. Every attempt retains raw output,
partial work, elapsed/memory boundaries and sunk historical charges; unknown
authoring/development costs remain Unavailable. 84 must encode consistent
allowances in its immutable plan; this proposal is not an active ledger.

### Assessment rules and remaining evidence

A positive **bounded** result requires all new claimed predicates independently
valid, H3/H4/H5 and the ordinary H8/H9 candidate checks available, H1's qualified
versus exact distinction preserved, H2/H6/H7 adversarial limits honest, and
retained partitions/identities/costs complete. At least one accurate retained
candidate previously refused for proof availability must be usable for a
qualified LP predicate without being relabelled a supported basis answer.
No inaccurate candidate may acquire a false forward or exact-status claim.
General fixed numerical counts are not predicted from saved summaries.

A false claimed guarantee, tolerance clipping or false bound is negative;
missing required independent checks, decisive ordinary-case availability,
identity or exhausted allowances yields an inconclusive/negative assessment
with its exact cause. Stop and send that assessment to 85; do not expand the
question automatically. Finite success cannot establish general sparse
availability, source confidence, anti-cycling, recovery/warm-start correctness,
full lifecycle equivalence, cross-platform correctness or solver competitiveness.
Those remain explicit gaps in any planning recommendation.

## Decision requested and handoff

Approve or reject **`qualified-original-lp-v1` plus precisely the ticket-84
scope and shared ceilings above for evaluation only**. Approval accepts testing
the weaker private-basis/qualified-KKT boundary, conservative reliable-status
refusals, unavailable source/differential/general-lifecycle evidence and the
proposed staging of full/eta costs. It does not adopt any of them operationally.
Any material condition change needs a distinct candidate/scope identity before
evidence, rather than an unrecorded tolerance or domain change.

Until that explicit approval, the disposition is **awaiting-decision** and
84 must not start. 83's substantive reconciliation is complete; its approval
checkbox remains open. 84/85 are conditional, not inapplicable, because a
candidate was produced. If rejected with no justified candidate selected,
record that reason and mark 84/85 inapplicable; do not create a research
successor automatically. If approved, copy the exact document/inventory hashes
and maintainer conditions to 84 before its fresh declaration. Ticket 85 alone
can request a separate explicit architectural decision on guarantees and
planning permission. Current policy, faer, eta cap and blocked planning remain.
