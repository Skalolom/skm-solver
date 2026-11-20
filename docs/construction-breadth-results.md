# Ticket 70: construction breadth and complete scoped costs

The finite evaluation supports independently checked small-LP construction,
with substantial availability losses. It does **not** establish general sparse
LP construction, operational basis readiness or architectural adoption.
Ticket 71 can challenge the frozen evidence; LP-engine planning remains blocked.
Ticket 66, the parent specification, ADRs, provisional faer and experimental
eta cap 8 remain unchanged.

## Frozen target and evidence

The [protocol](construction-breadth-evaluation.md) reconciles two distinct,
unchanged constructors: ticket 68's numerical active-side search followed by
exact reconstruction (n<=12, rows<=24, sides<=64, 256 combinations and 16
reconstructions), and ticket 69's exact auxiliary conic search (n<=6,
rows<=12, sides<=24, 1,024 column attempts shared by feasible-start/ray search).
Both use ticket 67's corrected original-model certificate boundary. They are
not an integrated successor solver. Requests contain models and declared
candidate/search plans, never offline exact answers or final witness packets.

The new envelope tries up to three predeclared claims sequentially under one
<=2M-step LP allowance, including a 327,680-step encoding reservation and
ticket 69's control charges. Each attempt gets only the remaining allowance.
Independent checking has one 1M-step reservation per call shared by all
attempts. Source, executable, native dependencies, macOS platform, arithmetic,
representations, mappings, confidence, declarations and complete budgets are
bound in the [v2 freeze](benchmarks/construction-breadth-v2-frozen.json), SHA-256
`473eaeb098e882b9e47d010b6999cd0801d5f20c74368df3c43fc101c0786541`.

The [capture](benchmarks/construction-breadth-v2.json) contains every LP input,
offline worked expectation, result, independent check, per-attempt/phase ledger,
raw invocation and source association. The [journal](benchmarks/construction-breadth-v2-journal.jsonl)
records allowances before launch and terminal outputs/errors afterward. The
independent envelope verifier imports neither constructor nor evaluator;
original-model mathematics uses the independent predecessor verifiers.
Producer and verifier still share Python int/Fraction as an explicit trust
dependency; this is not an independently implemented arithmetic kernel.

## Outcomes and coverage limits

All 61 LP results were independently checked and compared with original-input
mathematics. There were no incorrect certified status/bound claims. Refusals
verify absence of authority, not impossibility of finding a witness.

| Result | Cases | Interpretation |
| --- | ---: | --- |
| Optimal | 20 | All have nonzero objective; exact primal and dual bounds agree |
| Gap | 2 | Positive original-model min/max intervals |
| Infeasible | 12 | Exact original-side Farkas contradictions |
| Unbounded | 10 | Exact feasible starts and improving recession rays |
| Inconclusive | 12 | Unsupported by the finite search; no status authority |
| ResourceLimit | 4 | Shared work, payload or dimension refusal |
| Invalid | 1 | Unsupported Scaled mapping adapter |

Of 44 certified results, 34 have inequality rows, seven are fixed-zero
contradictions, one has equality-only rows and two use variable bounds only.
The 12 Farkas results comprise seven fixed-zero simplifications, one equality
contradiction and four mixed inequality-row records (including repeated
confidence/classification controls). These are record counts, not 12
independent demonstrations of general infeasibility construction. No zero
objective Optimal result is counted as useful nonzero construction.

| New family | Optimal / reversed order | Farkas | Coupled ray |
| --- | --- | --- | --- |
| Signed path | Optimal / Optimal | Infeasible | Unbounded |
| Signed band | Optimal / Optimal | Infeasible | Inconclusive |
| Nonnormal | Optimal / Optimal | Infeasible | Unbounded |
| Indefinite | Optimal / Optimal | Infeasible | Unbounded |
| Saddle | Optimal / Optimal | Infeasible | Unbounded |
| Rotation | Optimal / Optimal | Infeasible | Unbounded |
| Orthogonal | Optimal / Optimal | Inconclusive | Inconclusive |
| Fill arrow | Optimal / Optimal | Inconclusive | Inconclusive |
| Graded path | Inconclusive / Inconclusive | Infeasible | Unbounded |

For each family matrix M, the LP has genuine two-sided rows
`M*ones <= M*x <= M*ones+1`, free variables and objective `7+M[0]*x`.
The independent reference is the first lower-row inequality, attained at
x=ones. It is not supplied to the constructor. Reversing original rows and
columns tests sensitivity to order, but is only one deterministic permutation
pair, not comprehensive ordering evidence. The Farkas challenge fixes x=0,
contradicting a positive lower row; this is deliberately reported separately
from general infeasibility breadth. The ray challenge adds a free column
equal to minus column 0 and minimizes its negative coordinate: start(ones,0)
and direction(e0,1) prove existence independently. Construction must find
both start and coupled ray; an isolated empty-column ray is not substituted.

The band, orthogonal and fill-arrow ray searches exhaust the 1,024-column
prefix despite those known witnesses. Orthogonal/fill-arrow Farkas searches
also exhaust it. Graded optimality searches perform 20 numerical attempts
without reconstructing a usable candidate. Dimensions 13 and 65 have exact
optimum 8 by the same row argument but refuse all three construction paths
before search. Maximum certified dimension is five. The fill family challenges
construction structure only; no sparse backend fill measurement is implied.

Retained controls cover nontrivial mixed rows and active variable bounds,
free/fixed/one-sided variables, inconsistent equalities, duplicate/degenerate
active candidates, nondyadic one-third/subnormal arithmetic, near-singularity,
lineality without a vertex, discarded exact candidates, misleading residuals,
objective offsets and both senses. The mixed min LP has exact optimum 2/3
and Gap interval [2/3,1]; the max case has interval [-1,-2/3]. Rounded-third
retains lower=1/3 with no feasible upper bound or gap. Near-singularity,
lineality and an existing ray beyond the search prefix remain Inconclusive.
The 500k shared-budget control refuses after failed Optimal search; the same
LP succeeds as Infeasible with the larger shared allowance. A three-claim
plan constructs Unbounded only after charging two failed searches.

Only complete Original models are supported; Scaled and other unsupported
transformation adapters do not gain authority. Exact max restoration is
supported. Certified source confidence is Unavailable for 41 nominal records,
FixedConditional for one, and Unsupported for two Box records. None supplies
a whole-box theorem or MILP conclusion.

## Correction replay and preserved evidence

All four ticket-67 affected cases reproduce Inconclusive with the original
valid lower bound, no upper bound and no gap. Reinserting each historical
uncertified gap is rejected through the public verifier. Another 25 public
probes reject stale/rebound model, plan, mapping, confidence and integer fields,
status/scope/gap inflation, budget replenishment, receipt/result splicing,
tiny stationarity/Farkas residuals, sign errors, missing/infeasible starts,
illegal rays and objective changes. Rebound hashes force mathematical checks
where applicable. These checking replays are not construction successes.

The [v1 freeze](benchmarks/construction-breadth-v1-frozen.json),
[source snapshot](benchmarks/construction-breadth-v1-source-snapshot.json),
[failed journal](benchmarks/construction-breadth-v1-journal.jsonl) and
[setup log](benchmarks/construction-breadth-v1-setup-cost.json) remain intact.
V1 completed all 61 LPs/69 constructor attempts and their independent checks,
then one correction producer call, before a harness duplicate-`result` keyword
failure. V2 projects the four saved replay inputs to model/packet only.
Evaluator, constructors, independent verifiers, cohort and all LP results
are byte-for-byte unchanged. All 61 results are rechecked with source-record
hashes. Zero construction attempts are repeated and no allowance is reset.
The single completed v1 correction call is retained and charged as well.

The freeze/preflight pins ticket 66's full inventory: 110 original requests,
30 additions, 206 declines, both directions/partners, basis/RHS/limits/
configuration/declaration associations, 21 decision controls, two singular
refusals and 52 original public probes. New constructed LPs remain separate
from absent historical LP models. All historical failures, original
one-third/subnormal counterexamples and unsuccessful captures are preserved.
No operational Rust/Cargo/specification/ADR file changes; the affected
readiness/lifecycle/whole-box case inventory is empty in both directions.
Zero new supported basis answers and zero resolved original declines result.

## Complete scoped costs

These totals include the failed v1 attempt and v2 checking continuation.
Per-attempt input/result ledgers retain cumulative phase endpoints, failed
searches, singular/discarded candidates, reconstruction and checking. Logical
steps are arithmetic/control/encoding reservations, not CPU instructions.

| Resource | Combined v1/v2 evaluation |
| --- | ---: |
| Constructor attempts, charged once | 69 (34 ticket 68, 35 ticket 69) |
| Shared construction/envelope work | 34,398,974 steps |
| Envelope encoding / delegated work / delegated control | 19,988,480 / 14,408,254 / 2,240 steps |
| Separate envelope report controls | 3,904 blocks |
| Correction producer work, including v1 partial call | 425 steps |
| Mathematical allowances held before launch | 130,500,000 / 256,000,000 steps |
| Independent calls / full reserved work | 155 / 155,000,000 steps (cap 256M) |
| Public calls | 221 (123 inherited, 98 new; cap 512) |
| Numerical combinations / solve attempts | 1,007 / 1,214 |
| Exact reconstructions | 24, including discarded work |
| Exact column attempts / singular attempts | 10,093 / 7,776 |
| Ticket-69 final exact status checks | 22 |
| Peak rational operand | 1,076 bits (cap 16,384) |
| Peak admitted logical payload reservation | 20,247,488 bytes (cap 33,554,432) |
| Refused logical payload request | 44,080,640 bytes, not an admitted allocation |
| Maximum dense construction workspace | 4,071 scalar slots |
| Serialized final packets across all delegated attempts | 45 packets; 15,716 bytes total, 783 bytes maximum |
| Serialized LP inputs / evaluation results | 63,070 / 140,790 bytes total; maxima 12,074 / 4,557 bytes |
| Construction / correction CLI elapsed | 2.823057171 / 0.171553417 s |
| Independent CLI elapsed, including rejections | 5.582011669 s |
| Combined enclosing run | 8.742519959 s (cap 300) |
| Failed v1 / new v2 enclosing portions | 5.100302709 / 3.642217250 s |
| V2 worker / child process high-water RSS | 42,319,872 / 25,296,896 bytes |

CLI elapsed includes startup, parsing, work and serialization; enclosing time
adds bookkeeping after identity setup and before final capture serialization.
The [setup log](benchmarks/construction-breadth-v2-setup-cost.json) records
the complete enclosing commands separately: preflight 0.880433625 s, freeze
1.391419792 s, run 4.886606791 s and post-capture verification 1.092648958 s.
These command times overlap the internal intervals and must not be added
again as independent work. Post-capture verification performs another 94
independent mathematical checks, reserving <=94M steps, with zero construction
calls. Tests/reviews and subsequent replay are separate validation work below.

Preflight measured 270 historical files totaling 354,636,368 encoded bytes;
largest 68,147,392, below 128MiB/file and 1GiB total. Four selected JSON
references decoded within the 96MiB/file cap; largest was 68,373,373 bytes.
Internal preflight time was 0.827634542 s and worker RSS 363,249,664 bytes,
below the 512MiB observed limit. V1 preflight RSS is separately retained;
failed-v1 run RSS is **Unavailable**. Observed high-water marks are sampled
stops, not hard instantaneous or aggregate process-tree bounds.

Logical payload/proof reservations, serialized artifact bytes, dense workspace,
operand bits and RSS have distinct units. Sparse/eta work is none invoked;
backend LU fill, internal phase wall times and hard process memory bounds are
Unavailable. Offline references are worked original-input arguments, not
operational inputs; their complete development cost is Unavailable. No missing
measurement becomes zero. Failed pre-freeze development/testing intervals and
complete historical aggregate costs remain Unavailable.
Serialized sizes above use UTF-8 `json.dumps(sort_keys=True)` with default
separators, counting each result/packet once, including the rounded-third
Gap packet whose primal obligation fails and whose result is Inconclusive.
They exclude pretty-print indentation,
duplicate journal/stdout copies and evidence metadata. They are observed
payload sizes, not hard heap/proof-size bounds. Maximum input row storage is
193 nonzeros, in the refused dimension-65 model; larger sparse LP construction
was not established by admitting its encoded input.

Direct inherited ticket-68/69 runs are separate sunk work: respectively
251,159 and 11,098,248 construction steps, 39M and 54M independent reservations,
68 and 87 public calls, and 2.323459667 and 3.114141916 s enclosing time.
Ticket 69 additionally reserved 2,112 control blocks. Their phase, payload,
RSS and unavailable measurements are retained in preflight's `inherited`
section and their original captures/results. Historical correction and older
cost ledgers remain pinned, not flattened into a falsely complete aggregate.
The bounded v1/v2 shared caps apply to this evaluation, not retroactively to
those independently frozen predecessor experiments.

HiGHS/SCIP differential evidence is **Unavailable**: preflight found neither
executable nor highspy/pyscipopt binding. No unpinned substitute, disagreement
classification or external performance claim is fabricated. First usable LP
release differential obligations remain open.

Independent review identified one encoding-boundary limitation outside the
admitted normalized-input domain. The producer CLI limits raw files to 1MiB,
and `evaluate()` additionally limits default ASCII-escaped `json.dumps` bytes
to 1MiB. A compact UTF-8 input with `revision='é'*180000` passes the raw check
(360,222 bytes) but expands to 1,080,242 normalized bytes. The producer returns
an unbound ResourceLimit after reserving 327,680 steps; the verifier recognizes
only the zero-step unbound refusal and rejects it. This is a public diagnostic
consistency failure, with no mathematical authority, not a certified status
failure or a frozen-cohort success. The exact
[input](benchmarks/construction-breadth-v2-oversize-input.json) and
[reproduction/cost record](benchmarks/construction-breadth-v2-oversize-diagnostic.json)
are retained as separate post-capture evidence. Both byte limits must be
observed for admitted inputs; the frozen protocol's short `Input<=1MiB`
statement alone does not distinguish them. No frozen source is repaired in
place. Ticket 71 should retain this limitation; reconciling that diagnostic
requires a separately frozen correction and affected-boundary replay.

## Reproduction and ticket-71 obligations

Run `python3 scripts/run_construction_evaluation.py verify` to validate frozen
identities, unchanged predecessor results, cohort mathematics, public outputs,
corruption rejections, correction replay and cost conservation. It performs
checking only and should be charged separately. Exclusive `freeze`/`run`
artifacts prevent overwrite/retry under the same identity. A new target or
platform requires a distinct freeze and affected-case inventory; retain both
initial and corrected freezes and the failed source snapshot. Full validation
and independent Standards/Spec reviews are in the
[validation report](benchmarks/construction-breadth-v2-validation-2026-11-20.md).

Ticket 71 should challenge the 44 finite certified results and honest
refusals, public association/budget checking, supplied-bit references,
source/executable/dependency trust and scoped cost conservation. Outstanding
obligations include general sparse availability, graded/near-singular and
lineality failures, feasible-start/ray prefix losses, larger dimensions,
nontrivial infeasibility breadth beyond fixed-zero controls, broader ordering,
transformation adapters, encoding-limit diagnostic consistency,
source/whole-box confidence and pinned differential evidence.
Small-domain success cannot narrow the intended general domain
without separate application evidence and an explicit decision.

Both directional supported basis answers still require forward (0,1e-10],
backward [0,1e-12], tighter valid caller limits, valid zero backward/invalid
zero forward and original-coordinate/intermediate enclosures. Rational status
packets replace none of those obligations. Unknown, Fixed and Box retain
their distinct authority; candidate diagnostics cannot authorize irreversible
LP/node decisions. Operational exact construction would reconsider ADR 0003's
deferral only by a separate maintainer decision. Successor readiness/lifecycle
work remains inapplicable. This is not the later equivalent full-refactorization/
eta-cap cost study, production integration, bindings, integer search, whole-LP
benchmark, backend-defect claim or whole-solver competitiveness claim.
