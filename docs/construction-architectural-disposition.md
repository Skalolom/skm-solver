# Construction architectural disposition — ticket 72

**Retain `combined-comparison-rounded-v1` and keep LP-engine planning blocked.
Do not seek architectural adoption of these constructors.** Tickets 67–71
correct a research reporting boundary and demonstrate finite small-LP
construction, but leave useful general sparse construction and the retained
signed inverse-bound obligation unresolved. Operational additions and losses
are both zero. No architecture is adopted or submitted for approval here.
Successor-only readiness, lifecycle and equivalent-cost work is inapplicable.

Preserve [ticket 66](replacement-architectural-disposition.md),
[ticket 62](certification-architectural-disposition.md),
[ticket 58](lp-engine-planning-permission-retained.md), the parent
specification and ADRs. Faer 0.24.4 remains provisional and eta cap 8
experimental. Completing investigations supplies evidence, not adoption.
The [machine inventory](benchmarks/construction-disposition-v1.json) pins the
authorities, exact request/control identities, corrections and replay locations.
The [validation record](benchmarks/construction-disposition-validation-v1-2026-11-20.md)
records checking and the independent Standards/Spec reviews.

## Reconciled evidence and correctness obligations

| Evidence | Established result | Remaining architectural consequence |
| --- | --- | --- |
| 58 / 66 retained baseline | Conditional supported basis accuracy, both directional readiness and transactional numerical lifecycle; comparison-domain exclusions remain | Retain the explicit opt-in policy; these experiments install no fallback or new operational guarantee. |
| 63–65 equality witnesses | Rational representation proves 134 constructed equality-LP optima, 114 nonzero; six orthogonal storage refusals; no new supported basis answers | Exact one-third/subnormal point representation is resolved for rational witnesses. These are constructed equality LPs, not recovered historical general LPs. |
| 67 corrected gap boundary | All 219 inventoried records replayed under the distinct final v3 freeze; four uncertified gaps removed; 420 final CLI calls | A gap requires both original-model endpoints. Reporting correction supplies no construction theorem. Original negative/failed captures remain unchanged. |
| 68 `bounded-active-set-v1` | 29 records: 13 Optimal (12 nonzero), two positive Gap, seven Inconclusive, four Invalid, three ResourceLimit | Numerical active-side search plus exact reconstruction works on small vertex LPs. Lineality, near-singularity, finite prefixes, storage and dimensions cause real losses. |
| 69 `bounded-status-construction-v1` | 33 records: 12 Infeasible, nine Unbounded, five Inconclusive, four Invalid, three ResourceLimit | Exact conic search constructs Farkas and feasible-start/ray witnesses; known rays can remain beyond the shared prefix. An LP certificate establishes no MILP status. |
| 70 shared-budget evaluation | 61 records: 20 nonzero Optimal, two Gap, 12 Infeasible, ten Unbounded, 12 Inconclusive, four ResourceLimit, one Invalid | 44 certified records: 34 inequality-row, seven fixed-zero contradictions, one equality-only, two variable-bounds-only. This is record coverage, not 44 independent general constructions. |
| 71 independent challenge | All 61 original results pass supplied-bit mathematics and deterministic constructor replay; 28 new LPs yield eight nonzero Optimal, nine Infeasible, five Unbounded, five Inconclusive, one ResourceLimit | 22 new small-LP certificates substantiate finite usefulness; maximum certified dimension is five. Independent existence proofs substantiate the availability failures. No general sparse theorem or application justification emerges. |
| Diagnostic failure | UTF-8 input of 360,222 bytes expands to 1,080,242 ASCII-normalized bytes; producer's 327,680-step unbound ResourceLimit is rejected by its verifier | Known public diagnostic inconsistency, with no mathematical authority. Preserve input/output/cost evidence; a diagnostic repair would require a separate freeze/replay and would not establish general construction. |

For minimization, expand original upper/lower row and variable sides as
`G*x <= h`, with nonnegative inequality multipliers and free equality
multipliers. Exact primal feasibility proves `U = offset + c^T*x`.
Exact stationarity `c + G^T*y = 0` proves `L = offset - h^T*y`.
Weak duality gives `0 <= U-L`; zero proves Optimal and a gap within the
declared limit proves Gap. Max normalization negates cost/offset and reverses
the restored endpoints. A free variable's small stationarity residual cannot
prove a finite lower bound. Exact zero combined coefficients and strictly
negative combined RHS prove Farkas infeasibility; unboundedness needs both
an original-model feasible start and an improving recession ray.

These are useful exact original-bit guarantees, including nondyadic and
minimum-subnormal witnesses. For `3*x=1`, a binary64 point is dyadic and
cannot equal 1/3; rational witnesses resolve that representation obstruction.
They do not bound `B^-1*r`, establish accurate binary64 basis answers or
supply a useful finite-budget constructor for general sparse LPs. The new
correctness obligation would add exact operational construction/checking
before relevant irreversible conclusions; it cannot erase the existing
numerical or source-confidence obligations. Witness existence, numerical
candidate accuracy, bounded certificate availability and supported basis
availability remain four distinct questions.

Ticket 71 derives mathematics directly from binary64 sign/exponent/significand
bits and original sides, without importing constructors, predecessor
mathematical verifiers, factors, saved answers or the cohort generator.
Hash/association checks are separate from mathematical authority. Python
integers/Fraction, JSON and IEEE decoding infrastructure remain shared trusted
dependencies; arithmetic-kernel independence is not claimed. Pinned HiGHS/SCIP
differential evidence is Unavailable, as are general availability, whole-box
confidence and replacement lifecycle evidence. These remain unresolved.

## Exact final target and changed-case inventory

The final research target is exactly ticket 70's `construction-breadth-v2`
[freeze](benchmarks/construction-breadth-v2-frozen.json), SHA-256
`473eaeb098e882b9e47d010b6999cd0801d5f20c74368df3c43fc101c0786541`.
Ticket 71's independent v2 [freeze](benchmarks/construction-independent-challenge-v2-frozen.json),
SHA-256 `38bf75dec0f0bfbeb0ec59939e2a638d966eb440e091d1d263a44fea4c23de92`,
binds that exact target and capture. Ticket 72 changes neither research nor
operational target; its assessment identity is not a successor policy.

| Category | Proposed research target relative to retained architecture | Final versus independently challenged target |
| --- | --- | --- |
| Acceptance/status | Separates private numerical candidates, supported basis answers and exact LP conclusions; corrected two-endpoint gap publication; distinct Optimal/Gap and status constructors | No change |
| Confidence | Unknown nominal/source Unavailable; Fixed caller-conditional; valid Box nominal/source Unsupported, including zero radii; malformed declarations Invalid | No change; no whole-box theorem |
| Arithmetic | Original binary64 input bits; binary64 active-set search then exact reconstruction in 68; exact auxiliary conic search in 69 | No change; Python int/Fraction trust retained |
| Representations | Complete original model, one to three ordered declared requests, reduced rational packets and shared-budget receipts | No change |
| Transformations | Original row/variable sides, lower-side negation and exact objective-sense/offset restoration | No change; no scaling/preprocessing adapter |
| Mappings | Original only; explicitly reordered complete original models supported, transformation declarations refuse | No change |
| Configuration/declarations | Binds revision, objective, bounds, request order, candidate/Gap limits, mapping and confidence/Box data; preserves historical authorities by association | No change; historical declarations do not transfer to new LPs |
| Source/build | Separate research constructors/evaluator/verifiers, pinned source/executable/stdlib/native-library/macOS ARM64 identities; no Rust/Cargo change | No change; independent audit remains separate |
| Intended/supported domain | General sparse dual revised simplex intended; 68: n<=12, rows<=24, sides<=64; 69: n<=6, rows<=12, sides<=24 | No change; no product narrowing adopted |
| Complete budgets | <=2M shared steps/LP across all attempts, encoding and status controls; 16,384-bit operands, 32MiB logical payload; 1M public checking reservation shared across attempts | No change; audit allowances never fund construction |

Both target source maps and all 52 operational/specification/ADR pins still
match. Current corrections and affected operational readiness/lifecycle/
whole-box cases are empty **in both directions**. This is demonstrated by
unchanged source identities and absence of research call paths into retained
operational code, not by treating static LP checking as a lifecycle theorem.

Preserve the earlier ticket-64/65 corrections and unsuccessful evidence pinned
by ticket 66, including the preflight failure, independent sandbox failure,
original one-third/subnormal packets and negative rounded-third output. The
new corrections and replay obligations are:

1. **67:** preserve unexecuted v1, discarded partial v2, source snapshots,
   progress/stdout/stderr and costs. Final v3 expands dependency binding and
   corrects the harness's affected-case inventory and independent output
   boundary. Exactly `control-small-primal-residual`,
   `probe-replay-small-primal-residual`, `probe-rounded-third` and
   `probe-wrong-denominator` lose their historical gaps (`0`, `0`,
   `-1/54043195528445952`, `-1/12`). All stay Inconclusive with a valid lower
   bound and no upper/gap. Replay all 219 records, retaining six packetless
   storage and two singular refusals without construction retry. Tickets 70
   and 71 replay all four corrections and reject restored old gaps.
2. **68:** prefreeze fixes address composed storage, candidate reservation,
   bounded verifier reads and exclusive run acquisition. Preserve unexecuted
   v1 and its source snapshot. V2 isolates the Box regression at n=8 rather
   than n=12 and changes the demonstration/evidence version only; capture all
   29 final successful/failed cases and ten corruptions. No v1 trial allowance
   was spent and no frozen construction mathematics changed.
3. **69:** serialization reservation and failed-launch accounting were fixed
   before freezing. No frozen target correction or failed frozen operational
   capture; retain prefreeze failed tests and missing development costs.
4. **70:** v1 finishes all 61 LPs/69 attempts and 123 public calls, then fails
   on a duplicate `result` key in correction replay. Preserve freeze, source
   snapshot, journal, outputs and failed-RSS Unavailable. V2 projects only the
   four named saved inputs to model/packet; rechecks all 61 byte-identical LP
   results and finishes controls. Zero construction attempts repeated; prior
   reservations and failed time carried forward without allowance reset.
5. **71:** preserve v1's 237 calls and 24 new Invalid sparse-order results.
   V2 sorts coordinates after cyclic permutation for the three requests
   (`cyclic-optimal`, `free-row-contradiction`, `coupled-ray`) in each of
   signed-path, signed-band, nonnormal, indefinite, saddle, orthogonal,
   fill-arrow and graded. The exact 24 names are in the inventory; rotation
   and dimension66 were unaffected. V2 also strengthens independent phase/
   work/storage/declaration checks and corrects false diagnostic refusals.
   Replay all 61 originals, all 28 new LPs and every control under the new
   audit freeze, carrying v1 work into explicit combined caps. Constructors,
   evaluator, acceptance and original results stay unchanged.
6. **72:** no target correction, new construction or operational replay.
   Any later relevant correction needs a new freeze, exact successful/failed
   original basis/RHS/direction/partner/configuration/declaration/control
   identities, and post-correction replay before relying on changed-target
   evidence. Preserve every negative/failed/unavailable capture.

## Breadth, identities and the decisive gap

The inventory retains all **110 original requests, 30 additions and 206
original declines**, both partners, exact matrix/basis, RHS, candidate, limits,
operation/direction, original input/context digests and full configuration/
declaration authority pointers. All 140 unique associations match ticket 66
and ticket 71. It preserves twelve original decision-control identities within
the 21 controls, two singular refusals and 52 historical public probes.
New 61/28 LP inputs, 25/45 public corruptions and four corrected-gap controls
have separate names, input digests and capture offsets. Neither absent
historical LPs nor ticket 60's 80 Unavailable requests is reconstructed from
new examples. **Zero new supported basis answers; zero original declines
resolved.** Retained equality successes are not counted as new bounded-row
construction or operational answers.

| Structure | Genuine LP evidence in 70 / independent 71 | What remains unresolved |
| --- | --- | --- |
| Signed path/band | Small reversed/cyclic Optimal and Farkas successes; band rays and independent path rays exhaust the 1,024-column prefix | General signed inverse action and useful coupled-ray availability |
| Nonnormal, indefinite, saddle, rotation | Small nonzero Optimal, contradictions and coupled rays succeed under altered coefficients/orders | General noncoercive/cancellation breadth, larger bases and simplex progress |
| Orthogonal | Optimal successes; 70 Farkas/ray and 71 ray exhaust prefixes | General construction; six retained n128 equality probes still refuse storage |
| Graded | Both 70 optimality orders and 71 cyclic optimality fail after 20 active combinations; simple contradictions/rays succeed | Exact usable candidate generation and original-coordinate amplification; retained n256/n512 exclusions unchanged |
| Independently ordered | Reversal in 70, cyclic row/column orders in 71 | Two finite ordering patterns are no general ordering theorem |
| Fill-producing | Small arrow Optimal; 70 Farkas/ray fail; independent Farkas succeeds but start search exhausts 1,024 singular bases before any ray search | General construction/fill/storage availability; constructor workspace is not backend LU fill |
| Beyond 64 | Dimensions 13/65 in 70 and 66 in 71 refuse before search despite independently proved optima | No certified dimension above five in genuine LP cohorts; retained equality probes up to n512 are a distinct result |
| Degenerate, near-singular, lineality | Duplicate/discarded active candidates covered; known near-singular optimum and vertex-free lineality optimum remain Inconclusive | Progress, anti-cycling, nonvertex construction and reliable candidate generation |

The independent audit derives 41 retained existence proofs from original bits,
including the near-singular optimum, lineality optimum, dimensions13/65 and
the ray beyond the finite prefix. New start/ray witnesses also exist for failed
searches. Refusal thus establishes bounded unavailability, not nonexistence,
singularity or a backend defect. Easy fixed-zero contradictions in 70 and
scalar free-row contradictions in 71 remain narrower than arbitrary Farkas
construction. Finite families supply no application evidence for narrowing
to small vertex LPs, equality systems, dyadic optima, comparison-dominant
matrices or finite variable boxes. Such narrowing needs separate application
evidence and an explicit architectural decision; none is supplied.

The decisive gap is **application-justified, bounded general sparse candidate
generation and certificate construction**, in addition to the unresolved
retained inverse-bound and integration obligations. Exact representation and
the corrected gap boundary solve different problems. More unchanged static
families, larger caps or diagnostic repairs cannot discharge this gap.

## Resource implications and unavailable evidence

The retained operational budget is unchanged: initialization zero raw solves/
one LU; initialization/replacement at most two proof orderings, 132 checks,
128 passes; replacement shares one raw solve/one fresh attempt across eta
failure/fallback. Requests share three corrections, one fresh attempt and
`budget+4<=7` raw attempts, seven guarded maps, 22 residual/defect passes,
39 coefficient sweeps (40 with confidence). Confidence adds two inverse
applications/two visits per radius entry, no numerical solves. Only zero-LU/
zero-raw initialization refusal permits the separate `budget+2<=5` diagnostic
branch, without usable state. Sparse proof/transform payload remains
`O(n+nnz)`, eta payload `8*n*(cap-1)` bytes; backend LU can have quadratic fill
and cubic work without hard byte/time bounds. No retry resets allowances.

Construction adds operational exact search, reconstruction, encoding,
checking and rational storage. Ticket 68 caps 256 numerical active sets and
16 reconstructions; 69 caps 1,024 shared start/ray column attempts. Under 70,
one <=2M allowance includes a 327,680-step encoding reservation and delegated
status controls; a separate 64-block envelope reporting allowance cannot fund
search. At most three ordered requests share it. Input must fit **both** raw
UTF-8 and ASCII-normalized 1MiB limits; result <=4MiB. Verification input
<=8MiB and its shared 1M reservation includes 262,144 encoding steps.
Sequential attempts use the maximum admitted rational payload reservation,
not their sum; 32MiB logical rational payload and 16,384-bit operands are not
hard Python heap/process bounds. Failed/singular/discarded/fallback work stays
charged. Offline answers never enter construction.

| Scope | Work and measured enclosing boundary |
| --- | --- |
| 67 successful/failed replays | 730 calls; 6,521,677 producer steps; 722,000,384 independent reserved steps; 47.987588668s enclosing; preserve discarded/unexecuted scopes |
| Direct 68 | 251,159 steps; 358 active combinations/397 numerical solve attempts; 19 reconstructions including discard; 39M checking reservation; 68 calls; 2.323459667s run; 0.990163625s separate freeze |
| Direct 69 | 11,098,248 steps plus 2,112 control blocks; 4,004 column attempts, 3,728 singular; 54M checking reservation; 87 calls; 3.114141916s run; setup/replay separately retained |
| 70 failed v1 + v2 | 221 calls, 69 constructor attempts charged once; 34,398,974 construction/envelope steps plus 425 correction steps; 155M public checking reservations; 8.742519959s enclosing, including 5.100302709s failed v1 |
| 70 work detail | 1,007 combinations/1,214 numerical solves; 24 reconstructions; 10,093 columns/7,776 singular; 3,904 separate reporting blocks; 130.5M held mathematical allowances |
| 71 audit v1 + v2 | 474/768 calls; 373M/512M constructor, 286M/512M public-checker, 4.612B/8B static-audit reservations; 101,697,358 scoped construction/correction/diagnostic steps; 19.954559334s/600s enclosing |
| 71 elapsed detail | 19.096886591s public CLI, 0.117366488s static checks; decode/reference/bookkeeping enclosed by run; setup/hash/freeze and later verification/tests/reviews separate |
| Inherited 64/65 | Ticket 66 retains exact construction, original numerical producers/failed gates, offline references, both audits and lost sandbox measurements; no recovered complete historical aggregate |

These are distinct scopes and units, not a single total or equivalent timing
repeats. Direct predecessor runs are sunk work; 70 imports 61 results once,
whereas both 71 audit runs repeat complete searches and pay for them.
Reservations are not observed CPU instructions, and overlapping command/run/
phase intervals must not be summed. See the pinned original ledgers for every
prelaunch/terminal receipt, failed/discarded attempt and cumulative phase.

70 peaks: 1,076-bit operands, 20,247,488-byte admitted logical reservation,
44,080,640-byte refused request (never an admitted allocation), 4,071 dense
scalar slots; 45 serialized packets/15,716 bytes, maximum783 bytes. V2 worker/
child high-water RSS is 42,319,872/25,296,896 bytes; failed-v1 RSS Unavailable.
71 v1 worker/child RSS is 192,757,760/27,623,424 bytes and v2 is
206,684,160/27,590,656 bytes. These are per-process observed high-water marks,
not simultaneous process-tree or hard instantaneous memory bounds.
Logical payload, serialized proof bytes, rational bits, dense workspace,
sparse/proof/eta storage and RSS have separate meanings. No sparse backend
or eta work is invoked in these construction probes; backend LU fill is
Unavailable, not inferred from dense constructor slots.

70 preflight bounds archives to128MiB/file,1GiB total and selected decoded
references to96MiB/file (270 files/354,636,368 encoded bytes; largest decoded
68,373,373 bytes). 71 keeps those decode/archive caps and separately bounded
static traversals (2M operations,16,384-bit intermediates, n<=128, rows<=256,
32,768 stored nonzeros,1,024 sides). Expanded independent audit caps do not
enlarge constructor domains or replenish their allowances. Setup, offline
existence derivation, decoding, checking, tests and reviews remain separate
measured or explicitly Unavailable work. Internal phase wall times, hard
memory, complete historical/development aggregates, lost sandbox/failed-run
measurements and pinned differential comparisons remain **Unavailable**.
No complete lifecycle cost or whole-solver comparison follows.

## Bounded next investigation and conditional successor gates

Do not initiate another readiness/lifecycle/cost cycle for this unchanged
rejected proposal. A concrete permitted next investigation is to obtain an
**application-backed general sparse candidate-generation/construction design**:
identify representative original bounded-row/variable-bound LPs and usable
candidate information; explain mathematically how the design addresses
vertex-free lineality, graded/near-singular reconstruction, coupled start/ray
prefix exhaustion and larger dimensions; predeclare finite shared search/
checking/storage/failure budgets. Freeze a materially new target and challenge
it on these negative cases and independent application models, with pinned
original-model primal/dual/status and HiGHS/SCIP differential evidence. Refusal
and complete costs must remain visible. If no such design/argument exists,
stop at that negative result. A signed inverse-action alternative must first
explain the missing cancellation/contraction argument on retained obstructions.
This permits bounded research, not a production implementation breakdown.

Seeking adoption becomes justified only with precise replacement guarantees,
mathematical justification, useful intended-domain availability, independent
original-model and pinned differential evidence, confidence/failure semantics,
candidate/certified-state boundaries, complete resource implications and
explicit migration risks/remaining validation. On present evidence that
conditional proposal is inapplicable; no unconditional adoption proposal is
published. Operational exact construction would reopen
[ADR 0003](adr/0003-use-sparse-revised-simplex.md)'s f64/deferred-exact-
certification scope and the parent specification. Sparse dual revised simplex,
[ADR 0004](adr/0004-use-two-sided-row-and-variable-bounds.md)'s general bounds
and [ADR 0008](adr/0008-start-with-eta-basis-updates.md)'s eta/refactorization
direction remain. Only a **separate explicit maintainer architectural decision**
can adopt revisions or authorize integration. Approval of tickets 67–72 is
not that decision.

After justified selection, a separate successor-validation breakdown becomes
appropriate. Adoption/integration additionally needs that explicit decision.
The conditional gates are:

1. Both directional readiness, preserving forward `(0,1e-10]`, backward
   `[0,1e-12]`, all tighter valid limits, valid zero backward/invalid zero
   forward, every original-coordinate/intermediate bound and Unknown/Fixed/
   Box obligations unless that separate decision explicitly revises them.
   For `N=RBD`, normal maps `Ny=Rb,x=Dy`; transpose maps `N^Ty=Db,x=Ry`.
   Proof ordering `PB` maps normal RHS by P and transpose answer/error by
   P^T. Guarded RHS loss, original-coordinate radii and structural zeros
   remain enclosed. Nominal proofs and sampled corners supply no Box theorem.
2. Transactional changing-basis correctness: private candidate state cannot
   overwrite certified basis/factor/eta/model state. Failed requests/updates/
   fallback roll back and permit normal/transpose continuation. Validate
   recovery, degeneracy/progress and revision-aware warm starts. Static
   stale-state probes prove none of this. Only appropriate checked original-
   model bounds/status authorize relevant irreversible LP/node decisions;
   Inconclusive grants no requested status authority, and an LP ray alone
   cannot establish MILP unboundedness. A valid two-endpoint gap may remain
   visible on Inconclusive above-limit requests without granting that status.
3. Every affected original basis/RHS/direction/partner/limit/configuration/
   declaration/control replay after relevant corrections, preserving all
   failures/unavailable cases. Include all affected 110+30 requests,206
   declines, original/current controls, singular/public probes and original
   retained readiness/lifecycle/ticket-56/whole-box cases in both directions.
   Old-target successes cannot silently authorize changed acceptance.
4. An independent frozen-target challenge, comparing all categories above,
   original-model mathematics, breadth, accuracy, availability, confidence,
   transformations, failure semantics and complete costs. Enumerate every
   correction and replay before relying on changed-target evidence.
5. Before any later integrated planning reassessment, the source/executable/
   dependency/platform-pinned **sequential locked-release equivalent full-
   refactorization and eta-cap 1/4/8/16 study**, with warm-ups, repeats, complete
   successful/failed/discarded/fallback work and complete/partial cohorts.
   Report total/phase variation, proof reuse, transformations/checking,
   sparse/proof/eta/backend-fill storage and process memory, with explicit
   units, measurement boundaries and Unavailable measurements. Unequal
   cohorts and partial paired correctness studies do not substitute for it.

Planning permission requires independent breadth, accuracy, availability and
complete-cost evidence. It remains blocked. This disposition publishes no
production LP-engine breakdown, bindings, integer search, whole-LP benchmark,
backend-defect claim or whole-solver competitiveness claim.

## Reproduction

Run `python3 -B scripts/run_construction_challenge.py verify` for checking-only
replay of frozen source/target identities, independent original-model
mathematics, associations, public controls and conserved costs. Run
`python3 -B -m unittest discover -s scripts -p test_construction_challenge.py`
for the existing packet/evidence CLI regressions. These are additional
offline validation, not new construction/performance samples. Never overwrite
freezes, journals or captures. No new executable behavior/test seam is added.

Ticket 70's `run_construction_evaluation.py verify` compares the entire
historical directory to its freeze. Later ticket-71 artifacts make that exact
directory-set check fail (`changed after preflight`), although every pinned
file still matches. Its original validator passes in a hash-checked temporary
snapshot containing only the frozen source/history set and v2 freeze,
preflight, capture and journal; link unchanged src, Cargo and original issue/
ADR authorities read-only. The validation record gives the complete snapshot
procedure and current results. This preserves the original validator/target,
not a relaxation of its identity guard. Current inventory pins can separately
be checked with the published association-checking snippet there; those hashes
do not replace independent mathematics.
