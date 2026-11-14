# LP-engine planning permission after tickets 52–57

**Planning permission remains denied.** Tickets 52–57 do not justify a general
successor to ticket 51's explicit opt-in `combined-comparison-rounded-v1`.
Supported answers retain conditional accuracy; ordinary general sparse dual
revised simplex breadth still fails. Retain provisional faer 0.24.4 and
experimental eta cap 8, with **zero operational additions and zero losses**.
No architectural revision is adopted. Completion of the investigations supplies
evidence for this decision, rather than permission by itself.

The [integrated inventory](benchmarks/planning-permission-retained-inventory-v1.json),
[reproducer](../scripts/reassess_planning_permission.py) and
[validation record](benchmarks/planning-permission-retained-validation-v1-2026-11-14.txt)
make the decision auditable. The new identity
`planning-permission-retained-non-adoption-v1` names an offline assessment,
not an operational policy. The parent specification, ADRs and historical
policies, captures, exact references and unsuccessful evidence remain intact.

## Reconciliation against ticket 51

Ticket 51's [baseline verdict](lp-planning-permission-reassessment.md) and
[inventory](benchmarks/planning-reassessment-inventory-v1.json) remain the
starting authority. Its actual selected source map, executable SHA-256 and
complete operational contract equal the final freeze, lifecycle, challenge and
cost assessment. The integration compares those values, rather than relying
on policy names. Each predecessor contributes the following decision:

| Ticket | Finding retained here | Adoption or unresolved consequence |
| --- | --- | --- |
| [52](signed-sparse-action-decision.md) | Bounded signed matrix-polynomial inverse action improves actual independent natural/permuted n129 requests. All 442 completed original-coordinate bounds pass. | Research only. Zero of the original 206 accurate full-union declines resolved; no general successor or interface revision adopted. |
| [53](sparse-action-independent-challenge.md) | Independent exact supplied-input challenge checks all 4,744 research records and 610 completed bound vectors, including 32 rejected bounds. Ten ticket-47 additions and 48 repeated ticket-50 additions are real research-union gains. | Reject general adoption. Standalone replacement loses 1,861 retained historical-union successes; the research union preserves them but resolves none of the 206 original declines. |
| [54](retained-policy-readiness.md) | Both directional readiness proofs and all retained request semantics are frozen under the no-successor branch. | Retain conditional readiness only; no signed cache, session or new recovery/confidence promise. |
| [55](retained-policy-changing-basis.md) | Actual matrix commits, rejection rollback, failed-request continuation, proof reuse and complete budgets pass independent lifecycle auditing. | No numerical correction or lifecycle change; the original challenge remains applicable. |
| [56](retained-policy-independent-challenge.md) | Independent supplied-bit references verify retained accuracy and negative findings, plus seven new families, 56 initializations and 336 requests. | Pass conditional accuracy; reject general readiness. Diagnostic accuracy does not imply operational availability. |
| [57](retained-equivalent-lifecycle-costs.md) | Complete failed/fallback work, timing variation, actual-input cohorts and resource boundaries are reconciled against the unchanged challenge. | Verified non-adoption: successor full/eta studies are inapplicable. No cap, backend or planning decision follows from timing. |

The 48 ticket-50 additions include repeated rounds and limits, not 48 new
matrices. Those and the ten independent n129 additions are **research** gains,
not operational additions. The final retained policy has neither losses nor
gains versus ticket 51. Historical `Default`, `revised()` and the strict-primary
`Selected` control keep their different semantics and identities.

## Exact selected contract and original-case replay

The [frozen target](benchmarks/retained-readiness-frozen-v1.json),
[final lifecycle](benchmarks/retained-changing-basis-replay-v1.json),
[original ticket-56 challenge](benchmarks/retained-policy-challenge-inventory-v1.json)
and [complete cost assessment](benchmarks/retained-complete-operation-costs-v1.json)
agree across acceptance, confidence, arithmetic, representations,
transformations, mappings, configuration, budgets, source, build and supported
domain. Every difference list is empty. Numerical corrections and the exact
affected independent original basis/RHS/direction/configuration/declaration
inventory are `[]`. No changed target is being exempted from replay. The
integration rejects a nonempty change/replay list on this unchanged branch.
Any later relevant change needs a distinct identity and every affected original
case replayed in both directions at its original configuration and declarations,
including failures, before this conclusion can apply to it.

`BoundedPolicy::adopted()` remains explicit opt-in. The owned basis stores actual
original/scaled sparse columns, checked configuration, numerical factors, eta
chain and private directional comparison proof. Initialization establishes
both proofs before an RHS, using zero raw solves and at most one numerical LU.
For ordered original matrix `C=P B`, each of `C` and `C^T` must have positive
weights `w`, downward bounds `D[i] <= abs(C[i,i])*w[i]` for that directed
matrix and an outward contraction `q<1`. Its sufficient inverse bound is
`abs(C^-1 r)[i] <= w[i]*max_j(abs(r[j])/D[j])/(1-q)`.
This comparison-domain condition proves nonsingularity; a refusal proves
neither singularity nor inaccuracy. Requests can still fail after readiness.

For numerical scaling `N=R B D`, normal requests use `N y=R b`, `x=D y`;
transpose requests use `N^T y=D b`, `x=R y`. Proof ordering maps normal RHSs by
`P`, transpose answers/error coordinates by `P^T`. Numerical scales and proof
weights are separate. Binary64 nearest arithmetic, gradual underflow, FMA and
adjacent outward rounding remain frozen, without reassociation. Coefficient,
witness and correction transforms must be finite and reversible. Only opted-in
primary RHS rounding permits guarded tiny/subnormal loss, enclosed against
the original equations. No research polynomial or offline exact reference is
installed in operational acceptance.

Forward accuracy remains **1e-10** and backward accuracy **1e-12**; all tighter
valid caller limits bind. Valid forward limits are `(0,1e-10]`, backward limits
`[0,1e-12]`: zero backward is valid, zero forward invalid. Answers and every
intermediate enclosure are checked in original supplied coordinates.

Unknown source confidence is Unavailable; Fixed is a caller assertion. A Box
claim needs whole-box nonsingularity and variation bounds for the supplied
coefficient/RHS radii, including structural zeros, correct transpose radii and
original-coordinate mappings. Malformed declarations are Invalid, valid
unproved boxes Unsupported, and declarations without an answer Unavailable.
Nominal point accuracy supplies no source-box guarantee.

## General sparse breadth remains insufficient

The parent specification and [ADR 0003](adr/0003-use-sparse-revised-simplex.md)
still require general sparse dual revised simplex. The retained policy's
sufficient comparison domain excludes legitimate nonsingular bases. The
polynomial theorem has no symmetry assumption, but its finite sparse proposal
and original-coordinate contraction remain restrictive. Its eligible dimensions
1–512 and row-32 representation are computational limits, not a promise of
proof availability; retained lifecycle examples extend to n1024 without
establishing general signed support.

| Actual evidence | Obstruction and implication |
| --- | --- |
| Ordinary signed paths/bands; natural and independently permuted n129 | Signed polynomial work resolves particular n129 nominal/tighter requests beyond 64, but not general bands. Original operational readiness remains unchanged. Zero-backward requests retain nonzero-residual refusals. |
| Retained independently permuted width-3 n128 | Both budget-0 directions fail polynomial contraction (`q≈1.61791`); charged work is 9,837,218 terms under a 16,710,144 ceiling. Ordering cannot manufacture the missing inverse approximation. Historical LU research successes remain in its union. |
| Nonnormal n96 and independent n73 | Retained n96 directions exhaust 4,742,912-term ceilings; independent nonnormal paths remain adverse evidence. This is proof availability/resource failure, not a backend defect or inaccurate supported answer. |
| Indefinite/saddle, orthogonal and connected rotations | Small special-family successes do not cover the connected saddle n70, rotations n66 or supplied orthogonal n128 challenges. Their accurate declined candidates remain visible. No positivity/coercivity or selected-block assumption is silently imposed on the product target. |
| Original-coordinate graded n256 | Both budget-3 directions fail contraction (`q≈1.000002 / 1.116279`) despite accurate actual candidates, including original-206 operations 1/3/5/7. Coordinate amplification/separation remains unresolved. |
| Original-coordinate graded n512 | Both budget-3 directions hit the 20,000,000-term ceiling before a certificate. Retain original LU amplification evidence; resource failure alone asserts no invalid bound or singularity. |
| Fill-producing grids n81/n144 and star n64 | Independent grids exhaust complete-operation limits; retained star work also exhausts its limit, preserving drops/partial products. Supplied sparsity, proof proposal fill and backend LU fill are distinct. |
| Tiny/subnormal inputs, separate row/column permutations and out-of-range controls | Unsafe proof seed or coefficient/witness/correction mappings still refuse. Guarded RHS success grants no broader transform or representability guarantee. |

All **206 original accurate full-union declines retain their exact identity
records**, not regenerated family examples. Ticket 52 corrects a historical
prose ambiguity using immutable records: graded n512 operations 1/3/5/7 in
that inventory are the accurate **budget-3** requests; corresponding budget-0
requests are inaccurate. No identity or historical capture changes here.
Larger caps, finite successes and renaming refusals NumericalFailure cannot
satisfy breadth. A materially narrower supported domain requires a separately
justified explicit architectural decision before permission.

## Integrated accuracy, availability and actual state

The reproducer first reruns ticket 57's complete original-system mathematical
assessment, including ticket 56's strict verifier, rather than accepting hashes
or prose verdicts as mathematical authority. Exact rational elimination and
substitution, continuant/coercivity references and independent original-equation
enclosures reconstruct supplied binary64 systems. Operational factors,
generating vectors, proof assertions and small residuals are not reference
authorities. Both initialization proofs are checked even for accepted sessions
with no later answer. All original historical guards remain enabled.

Retained readiness covers 1,275 initializations and 8,718 requests. The changing
basis audit covers 996 sessions, 31,488 operations, **19,353 answers**, 13,620
intermediate bounds, 1,536 identical-input updated/fresh pairs (1,269 jointly
accepted, 267 jointly failed), and 8,046 supplementary box corners. Whole-box
proofs, rather than corners alone, authorize confidence. Actual columns,
revision, proof/mappings, factors and eta state commit together on replacement;
rejection preserves the previous usable basis. Failed requests preserve state;
successful same-basis recovery may reset eta without rebuilding proof.
Rollback and subsequent normal/transpose continuation are checked explicitly.

The complete lifecycle outcomes, including warm-up and both historical modes,
are retained; the differing modes are not equivalent performance policies:

| Complete operation | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Initialization | 960 | 36 | 0 |
| Replacement | 2,256 | 60 | 0 |
| Request | 19,353 | 8,391 | 432 |

Per Combined round, confidence is 1,806 Supported, 2,542 Unavailable, 268 Invalid
and 80 Unsupported. Ticket 56 additionally checks 56 independent initializations:
24 accepted (eight without a later answer), 32 refused; its 336 requests yield
64 accurate answers, 80 numerical failures and 192 unavailable requests,
partitioned equally by direction. Independent arrow n73, separate permutations,
signed path n71, near-singular/singular, subnormal and range controls include
budgets 0/3, tighter limits and zero-limit distinctions.

Research outcomes are separate from operational answers. The complete 4,744
record research partition is preserved in the inventory:

| Cohort | Supported accurate | Rejected accurate / inaccurate | Unsupported accurate / inaccurate | No candidate / indeterminate |
| --- | ---: | ---: | ---: | ---: |
| Retained 2,908 | 418 | 0 / 0 | 2,067 / 177 | 246 / 0 |
| Ticket-47 independent 90 | 16 | 0 / 8 | 38 / 16 | 6 / 6 |
| Ticket-50 additional 1,728 | 144 | 9 / 15 | 387 / 255 | 918 / 0 |
| Ticket-53 independent 18 | 0 | 0 / 0 | 14 / 4 | 0 / 0 |

All 610 completed research bounds, including rejected bounds, pass independent
original-coordinate checks. Nine rejected candidates are accurate: sufficient
acceptance need not establish every accurate answer. Missing retained candidates
separate into 80 representable exact points, 38 out-of-range points and 128
singular systems; the ticket-50 partition is 534 / 240 / 144. Ticket-47 retains
six singular and six indeterminate references. Offline reference availability
does not imply an operational answer. Exact points outside binary64 do not
alone prove approximate impossibility. Retain proved forward/backward
separations and unresolved cases separately; ticket 56's fresh strict
forward-separation examples do not relabel historical unresolved cases.

The integrated accuracy gate passes **only for the checked supported domain**:
no inaccurate supported answer, invalid bound or stale usable state is found.
Any such defect would fail accuracy regardless of availability; it cannot be
offset by extra accepted requests. Availability and general breadth remain
separate and insufficient for planning.

## Complete costs, limits and measurement boundaries

Each initialization/replacement shares at most two proof orderings, 132 checks
and 128 passes. Initialization has zero raw solves and one LU attempt.
Replacement shares one raw solve and one fresh numerical attempt across
discarded eta work and fallback. Requests share three corrections, one fresh
attempt and `budget+4 <= 7` raw attempts; proof reuse cannot replenish them.
Failed transforms, witnesses, corrections and checks remain charged. There are
at most seven guarded mappings, 22 residual/defect passes and 39 coefficient
sweeps (40 with confidence). Confidence adds at most two inverse applications
and two visits per radius entry without numerical solves. After initialization
refusal with zero LU/raw work only, a separate diagnostic path has
`budget+2 <= 5` raw attempts and exposes no operational session.

Research work remains separate and bounded. The signed attempt shares
`min(20,000,000,128*(n+1)*(m+n))` logical terms and
`4*m+12*n*min(n,32)+64*n+64` logical slots across construction, products,
dropping, transformations and checking, including partial failures. Its union
charges inherited proof/driver work without resetting numerical budgets.
Observed combined limits reach 47,273,536 terms and 4,941,968 payload bytes;
actual combined work reaches 43,082,481 terms. These are logical work/payload
units, not CPU instructions or Python process allocations. Exact references
and exhaustive reference probing remain offline.

The retained operational totals include 65,526 raw solves, 822 corrections,
8,817 refactor attempts, 9,777 LU attempts, 19,626 proof checks, 12,852 passes,
3,558 orderings and 4,746 guarded mappings. Failed operations retain 24,174 raw
solves. Sparse proofs, transformations, owned columns and candidate temporaries
require `O(n+m)` logical storage; passes cost `O(n+m)`, ordering/copies at most
`O(n+m log n)`. Eta payload is at most `8*n*(cap-1)` bytes. These are finite
derived bounds, not allocator byte caps. Backend LU may have quadratic fill
and cubic factorization work; bounded call counts do not imply sparse backend
internal work/storage bounds.

Ticket 57 supplies sufficient source-matching retained cost evidence for
verified non-adoption. There is **no equivalent complete full/eta performance
cohort**: caps 1 and 8 cover different cases; caps 4/16 and a separate equivalent
full-refactorization cohort are absent. The 1,536 updated/fresh checkpoints
are partial correctness comparisons. Successor measurements are explicitly
inapplicable; no speculative integration benchmark is warranted.

Retained source, dependencies, actual executable, sequential `Par::Seq`, locked
release build, toolchain and platform are pinned: executable SHA-256
`42fabb8209cc9f1f0374715592f2334ff3a23cc133e6fc76bcc6c2122e149fcb`,
faer 0.24.4, rustc/Cargo 1.99.1, macOS 26.6.2 ARM64. The archive records r0
warm-up, repeated r1/r2 observations and reversed r1 mode order. Offline
concurrent validation here provides no new timing evidence.

All Combined operations per observation round retain the following phase sums
in **milliseconds**, converted from integer nanoseconds. Every round/mode/cap/
kind/outcome count, sum, min/median/max and variation remains in ticket 57's
complete inventory, including failures and historical controls:

| Observed timer | r1 ms | r2 ms |
| --- | ---: | ---: |
| Complete operation wall | 98.980455 | 98.947124 |
| Readiness proof construction | 3.387259 | 3.406252 |
| Original-system checking | 58.782841 | 58.643134 |
| Backend LU / solve kernels | 5.128392 / 3.558382 | 5.176761 / 3.575712 |
| Eta application | 0.489163 | 0.492300 |
| Scaling / unscaling | 4.402335 / 1.682764 | 4.435609 / 1.679674 |
| Mapping / source confidence | 0.121450 / 1.444793 | 0.118508 / 1.453076 |
| Recovery | 9.749329 | 9.827698 |

Phase timers overlap and cannot be added. Request proof reuse incurs zero new
readiness search, with surrounding work inside request wall. Complete operation
wall includes solve-with-confidence but excludes trace serialization and recorder
matrix/declaration preparation. All operation walls sum to 467,650,742 ns;
unsuccessful walls contribute 64,731,552 ns. Exact-child process wall is
2,312,527,792 ns, user/system CPU 1.275801 / 0.554318 s. The remaining
1,844,877,050 ns is unassigned process time, not measured serialization alone.
Offline references, audit and build costs are outside that numerical process.

Supplied/proposal nonzeros peak at 2,056; proposal counts include all 2,316
replacement candidates, including rejections. Original/scaled/eta payload
maxima are 90,112 / 57,632 / 57,344 bytes. The simultaneous recorded sum peaks
at 172,464 bytes, excluding proof/backend/temporaries. Process peak RSS is
13,844,480 bytes (`wait4`, macOS bytes), including recorder and temporaries.
Backend-only LU fill/bytes, allocator overhead, isolated proof capacity,
recorder-only time and isolated discarded-eta/transform-failure/reuse timing
remain unavailable. Neither supplied sparsity nor proposal fill measures backend
LU fill. There is no whole-solver competitiveness or backend-speed claim.

## Reproduction and next decision

Run from the repository root with assertions enabled and the exact frozen
release executable present. Do not replace the executable to bypass a pin
failure: a changed target needs a separate identity and affected-case replay.

```
python3 -B scripts/reassess_planning_permission.py --verify
python3 -B -m unittest discover -s scripts -p test_planning_permission.py -v
```

The first command freshly repeats the complete supplied-input mathematics,
readiness, transactional lifecycle, confidence, research and cost assessment,
then compares every published integrated field and authority/assessor pin.
Without `--verify`, an optional temporary JSON path writes a separate audited
result. It cannot re-freeze a changed operational target. Full test commands,
historical skips and separate review results are in the validation record.

**Retain the blocked gate.** The next concrete action is a separate architectural
review of the certification interface, preserving general sparse dual revised
simplex as the default requirement. A proposed alternative to mandatory uniform
componentwise basis-inverse certification must specify its replacement
correctness contract for pricing, ratio tests, updates, infeasibility/unboundedness,
degeneracy, recovery and warm starts. It needs independent original-model
primal/dual/status validation, adversarial directional/scaling tests,
differential LP evidence and complete costs before an explicit ADR decision.
This is a recommendation, not an adopted revision or later engine breakdown.

Alternatively demonstrate bounded cancellation-sensitive signed inverse action
and useful original-coordinate bounds on the **actual retained** n128/n129,
nonnormal, graded n256/n512 and fill obstructions, preserving accuracy,
confidence and complete work limits. A narrower comparison-dominant or selected
band target needs separately justified application coverage and an explicit
domain decision; the present evidence supplies neither.

Only after independently justified selection should a successor establish both
directional readiness, transactional changing-basis validation and every
affected independent original-case replay. Then require a source/executable/
dependency/platform-pinned sequential locked-release equivalent full/eta-cap
1/4/8/16 study, with warm-ups, repeats, failed work and complete/partial cohorts,
and reassess the integrated gate. Preserve [ADR 0008](adr/0008-start-with-eta-basis-updates.md),
provisional faer and experimental cap 8 pending such evidence. This ticket
publishes no later LP-engine breakdown, bindings, integer search or whole-LP
benchmarks.

## Standards

Independent fresh-context review of the scoped precommit diff against task-start
`90f721177133618acd0aa0c92c7a3424a826a8fc`: **0 documented-standard breaches,
0 actionable heuristic findings**. Supplemental review includes the final
inventory and validation record; five authority and two assessor pins match,
and the inventory equals integration of those authorities. Unrelated staging
is excluded. No worst Standards issue.

## Spec

Independent fresh-context review: **0 missing/partial requirements, 0 scope
creep, 0 incorrect implementation findings**. All five focused regressions pass
independently. Supplemental review verifies final integration equality, source/
authority/assessor/executable pins, complete counts, empty changes/replays and
all original decline identities. The reviewer did not duplicate the expensive
mathematical replay; the implementer's full replay and suites are recorded
separately. No worst Spec issue. Standards: 0 findings; Spec: 0 findings.
