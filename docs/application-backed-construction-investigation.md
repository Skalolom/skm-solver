# Application-backed sparse construction investigation — ticket 73

**Negative selection result: do not advance this chain to tickets 74–76.**
The investigated embedding supplies a new linear-solve argument, but not the
bounded original-model reconstruction/availability argument required by
[ticket 72](construction-architectural-disposition.md). Three complete Netlib
inputs were acquired; a representative application cohort with usable
candidate information was **not established**. No demonstrator was selected,
implemented or evaluated. This is a result about this investigation and
proposed bridge, not an impossibility theorem for sparse exact LP algorithms.

The [predeclared plan](benchmarks/application-construction-investigation-v1-plan.md)
predates external research. The [inventory](benchmarks/application-construction-investigation-v1.json)
records original input bytes, provenance, failed transfers, unavailable inputs,
retained negative identities and the stop decision. The
[validation record](benchmarks/application-construction-investigation-v1-validation.md)
contains reproduction and independent review. No research allowance may be
reopened during validation/review.

## Retained architecture and the new hypothesis

Retain `combined-comparison-rounded-v1`, provisional faer 0.24.4, experimental
eta cap 8, the parent specification and all ADRs. Keep LP-engine planning
blocked. Tickets 68–71's finite active-set/conic-prefix constructors, equality
probes, original declines, source confidence limitations and failed captures
retain their previous meanings. No diagnostic correction, larger cap,
relabeling of a static family or operational fallback is proposed here.

The investigated alternative is **homogeneous primal/dual embedding with
operator splitting, followed by original-bit rational reconstruction**. It
generates joint primal/dual candidates without enumerating vertices or conic
bases. The primary method targets approximate large conic solutions; that
scope must not be turned into an exact availability guarantee.
[O'Donoghue, Chu, Parikh and Boyd](https://web.stanford.edu/~boyd/papers/scs.html)
describe both direct and indirect projections and the accuracy tradeoff.
Their [embedding equations, §2.3](https://web.stanford.edu/~boyd/papers/pdf/scs_long.pdf)
also distinguish a dual-infeasibility direction from primal feasibility.

LP iterative refinement is a second possible bridge, not an installed oracle.
[Gleixner and Steffy, Definition 1 and §§2–4](https://optimization-online.org/wp-content/uploads/2019/12/7507.pdf)
give conditional exact algorithms using limited-precision LP oracles. Failure
is permitted, and the paper explicitly cautions that real solvers do not
guarantee the oracle residual conditions. Its rational-reconstruction results
need additional hypotheses beyond small residuals. We have neither implemented
that oracle nor proved that the embedding supplies it under our budgets.
The SoPlex [exact-mode documentation](https://soplex.zib.de/doc-4.0.0/html/EXACT.php)
is evidence that such approaches are substantive research directions, not
evidence for our proposed implementation or an external dependency selection.

These sources motivate the investigation. The deductions and counterexample
below are this investigation's own arguments; no theorem from either paper
is asserted for an unimplemented composition of the methods.

## Original application inputs and the missing evidence

The fixed acquisition list was AFIRO, ADLITTLE and SC50B. Complete compressed
MPS bytes, with original decimal coefficients, RHS and objective, are retained
in `benchmarks/application-construction-v1/`. Each archive's compressed and
decoded SHA-256 is in the inventory. The source URL uses a mutable branch;
the saved bytes and digests, **not that branch**, are the acquired identity.
The attempted GitHub commit-identity lookup was unavailable. No claim that the
mirror is byte-identical to Netlib's different compressed format is made.

| Acquired input | Constraint rows / columns / matrix entries | Row types | Provenance established here | Candidate information |
| --- | --- | --- | --- | --- |
| AFIRO | 27 / 32 / 83 | 8 equality, 19 upper | Saunders, Stanford SOL → Netlib → COIN-OR mirror | No primal/dual vector, active face, basis, feasible start or ray acquired |
| ADLITTLE | 56 / 97 / 383 | 15 equality, 40 upper, 1 lower | Saunders, Stanford SOL → Netlib → COIN-OR mirror | Same unavailable inputs |
| SC50B | 50 / 48 / 118 | 20 equality, 30 upper | Gould, Harwell collection → Netlib → COIN-OR mirror | Same unavailable inputs |

The [Netlib readme](https://netlib.org/lp/data/readme) establishes contributors,
counting conventions and minimization of the distributed versions. The
[COIN-OR data repository](https://github.com/coin-or-tools/Data-Netlib) supplies
the acquired MPS archives. Counts above exclude the objective row/entries;
Netlib's summary includes them. MPS has no BOUNDS or RANGES sections in these
three files: default variable bounds are zero to positive infinity, omitted
RHS values are zero, equality rows retain both sides, and the distributed
objective is minimized with zero offset. SC50B's objective-row name `MAXIM`
does not reverse Netlib's declared sense. No further scaling, synthetic rows,
known optimum, manufactured witness or application-specific box was added.

These are useful pre-existing sparse benchmark inputs with inequalities and
variable bounds; ADLITTLE exceeds 64 columns. That is insufficient to establish
representativeness for the intended general application domain. The reviewed
provenance does not establish their originating operational use, data semantics,
source uncertainty, or relevance to a maintainer's actual workloads. They do
not cover explicit upper/fixed/free variable bounds, general ranged rows,
vertex-free lineality, status diversity, or large-scale fill/conditioning.
Their inclusion is a **prospective benchmark screening set**, not a selected
representative application cohort. No domain narrowing is justified.

Published scalar objective summaries are not usable candidate vectors or
independently checked status proofs. The bounded candidate-source search
yielded no matching original-model candidate packet. It did not prove that
such packets do not exist elsewhere. Default Python 3.14.6 has no scipy,
numpy, highspy or pyscipopt, and `highs`/`scip` are absent from PATH. No reference
version, source/build pin, settings, solution, basis or ray was therefore
obtained or run. Installation/builds were outside this design investigation.
HiGHS and SCIP differential evidence is **Unavailable**, not agreement or
disagreement. No external answer enters construction.

## Intended contract and authority

The intended domain remains minimization/maximization of a linear objective
with offset, original two-sided rows and individual bounds, including free,
fixed and one-sided variables. Binary64 supplied bits are exact nominal input
to a rational research checker. Decimal MPS text is a source format: any future
evaluation must freeze and independently check its complete decimal-to-binary64
model conversion, names/orders and implied default bounds before claiming
original-bit results. No such import/candidate freeze is supplied here.

Candidate inputs would be the complete original model, revision, ordered
request(s), objective sense/offset, requested absolute/relative gap limit,
mapping and confidence declaration, and untrusted numerical primal/dual/
embedding vectors with their generation receipt. Candidate-free initialization
must itself be charged. A scalar objective or an external classification
cannot replace these vectors or fund a missing constructor stage.

Outputs would bind those identities and contain reduced rational primal `x`,
side multipliers `y`, and, when needed, ray `d`. Expand original sides as
`Gx <= h`, retaining free equality multipliers. For minimization:

- Exact feasibility of `x` proves `U = offset + cᵀx`.
- Nonnegative inequality multipliers and `c + Gᵀy = 0` prove
  `L = offset - hᵀy`. Equality multipliers are unrestricted.
- Both endpoints and `U=L` prove Optimal. Both endpoints and an exact
  nonnegative gap within the declared limit prove Gap. Otherwise an available
  endpoint may be reported separately; no uncertified gap is published.
- `Gᵀy=0`, valid signs and `hᵀy<0` prove Infeasible.
- Unbounded requires an exactly feasible start **and** recession direction
  with `Gd<=0` (equality derivative zero) and `cᵀd<0`.

Normalize max by negating cost/offset and restore endpoints as `[-U,-L]`;
an independently checked packet must traverse the complete original model.
No small residual, ray alone, singularity, missing reference or budget refusal
grants the requested mathematical status. A recession direction can coexist
with primal infeasibility. No LP conclusion establishes MILP unboundedness.

Unknown has nominal authority and source confidence Unavailable. Fixed is
conditional on supplied bits. Box has no whole-box proof here, including
zero-radius declarations: source Unsupported. Malformed input/declaration is
Invalid; unsupported mappings refuse; search/precision/solve failure is
Inconclusive; exhausted resources are ResourceLimit. A refusal after partial
work must retain its charges and identity if computed, with no requested-status
authority. A valid independent endpoint may survive only if checking and
encoding finish within the original shared allowance.

Four distinct claims remain separate: existence of a mathematical witness;
accuracy of numerical candidates; availability of a checked certificate within
finite construction allowances; and supported normal/transpose basis answers.
This investigation supplies no new instance of the last two. Exact LP packets
would not discharge the retained inverse-action error bounds, tighter/zero
limit rules, intermediate/original coordinate checks or transactional basis
lifecycle obligations in either direction.

## New linear-action argument and its limits

For the expanded inequalities (equalities may be represented by paired sides),
form the real skew-symmetric embedding matrix

```text
       [ 0    Gᵀ   c ]
Q  =   [-G     0   h ]
       [-cᵀ  -hᵀ   0 ] ,       Qᵀ = -Q.
```

For every real `z`, `zᵀQz=0`, hence
`||(I+Q)z||₂² = ||z||₂² + ||Qz||₂² >= ||z||₂²`.
Thus `I+Q` is invertible even when `G` is rank deficient, and its exact
inverse has 2-norm at most one. An exact residual for this shifted projection
therefore bounds **that projection's** error. This is materially different
from requiring a vertex or scanning a finite prefix of candidate bases.
The proof makes no positivity, diagonal-dominance, normality or definiteness
assumption on `G`. It survives independent row/column permutations by
orthogonal relabeling of the block variables.

It does **not** bound the contraction of the entire splitting iteration, the
number of iterations to a useful point, floating-point projection error or
conversion back to the original LP. For embedding scalar `tau>0`, the map
`x = u_x/tau` amplifies error as tau approaches zero. At tau zero the status
branch needs exact signs and a feasible-start construction for Unbounded.
There is no proved positive tau lower bound, quantitative original-coordinate
error bound or finite successful iteration count for the intended domain.
Forming normal equations or using an inexact Krylov projection does not inherit
the exact arithmetic bound without its own error analysis and checked residuals.

| Retained obstruction / structure | What the hypothesis changes | Missing obligation; disposition |
| --- | --- | --- |
| Vertex-free lineality | Embedding need not choose an original vertex. For min x₁ with x₁>=1 and x₂ free, (1,0) and multiplier 1 certify optimum 1 despite no vertex. | Exact finite reconstruction must choose a feasible representative of a possibly rank-deficient face. An approximate active set or arbitrary gauge can cut off valid points. Not established. |
| Graded / near-singular | Shifted projection remains nonsingular in exact arithmetic. | Embedding residual is not original-coordinate accuracy; division by tau, grading and exact face reconstruction remain. Not established. |
| Coupled feasible-start/ray prefix | Joint embedding avoids the rejected lexicographic basis prefix. | A dual-infeasibility ray supplies no start; the extra feasibility solve uses the **same** remaining allowance. No availability proof for either phase. |
| Signed, nonnormal, indefinite, saddle, orthogonal, rotation | Block skew-symmetry works for every such original matrix. | No inference that iteration contraction or rational reconstruction is uniformly good. Retain every original negative case. |
| Independent ordering / fill | Sparse Q action needs linear storage in supplied entries and vectors; the argument is permutation invariant. | Iteration counts and arithmetic growth may change; a direct resolvent factor can fill densely. No LU fill bound or sparse exact rank-reconstruction bound supplied. |
| Larger dimensions | Embedding is not intrinsically limited to n<=6 or n<=12; ADLITTLE has 97 columns. | No observed construction success at any new dimension. Exact bit height, workspace and full per-iteration costs can exhaust finite limits. |

### Explicit failure of the proposed reconstruction bridge

Here is a sparse original bounded-row obstruction, **not application evidence**.
Let `delta = 2^-1074` (an exactly representable nonzero binary64 coefficient),
use 17 free variables `x₀,...,x₁₆`, and minimize `x₁₆` subject to

```text
1 <= x₀ <= 2
0 <= xᵢ - delta*xᵢ₋₁ <= 1,      i=1,...,16.
```

Induction gives `xᵢ >= delta^i`. All lower sides attain equality at the unique
optimum `xᵢ=delta^i`. Lower-side multipliers `delta^(16-i)` for rows i=0,...,16
are nonnegative, cancel the objective exactly and give lower bound `delta^16`.
Thus the optimum and a certificate exist. The last coordinate is
`1/2^17184`, whose reduced denominator needs **17,185 bits**. A packet storing
each coordinate as a reduced numerator/denominator with a 16,384-bit cap cannot
represent this unique Optimal witness, irrespective of projection accuracy,
search order, arithmetic work or conditioning of `I+Q`. The example has 17
rows and 33 matrix entries, all original row sides finite. It is not a large
dense artifact. The near-feasible vector `(1,0,...,0)` violates a lower side
by only delta, showing why a tiny residual is not an exact certificate.

This disproves the proposed implication "well-behaved shifted solve implies
general exact reconstruction within that packet cap". It does **not** prove
that a useful partial-availability design cannot exist. Nonzero-gap requests
may admit other witnesses. Factored/exponent expression packets could change
this representation obstruction, but require a new checking/storage argument;
they are not reduced rational packets, nor a solution to candidate availability.
Raising the bit cap only moves this family to a longer chain. Restricting input
grading, dimensions, determinant height, lineality or explicit variable boxes
would be domain narrowing without the required application evidence/decision.

The two deficits are decisive together: this bridge lacks a bounded useful
availability argument, and the acquired screening inputs lack representative
application/candidate evidence to justify a narrower useful claim. We stop
without calling the shifted-system lemma a complete construction design.

## Finite demonstrator specification considered and rejected

The following is a falsifiable **prospective** envelope, not an implementation,
selected freeze, prediction of success or permission to run ticket 74. It makes
the missing obligations concrete. It cannot be increased during an evaluation.

Admission would allow n<=512, <=1,024 original rows, <=8,192 original nonzeros,
<=3,072 expanded sides and <=4 MiB raw **and** normalized input. One original
model and at most three ordered requests share all counters. Unsupported
inputs refuse before search, with admission/diagnostic work still counted.

| Shared allowance per model | Finite ceiling; included work |
| --- | --- |
| Mathematical work | 100,000,000 scalar operations/comparisons/bit-length checks across import, candidate search, failed/discarded projections, exact work, checking and encoding; additionally <=1,000,000,000,000 elementary bit operations, precharged using operand-length worst cases for integer multiply/gcd/reduction, not unit-time integer claims |
| Search / numerical solve | <=2,000 splitting projections/linear-solve invocations, <=64,000 total inner Krylov iterations and <=128,000 Q/Qᵀ actions; each also consumes scalar work; no active-set enumeration or direct-factorization fallback |
| Reconstruction | <=4 exact face/rank/reconstruction attempts across primal, dual, Farkas, feasible start and ray together; failed rank/sign cases consume an attempt; no secondary fresh budget |
| Checking | <=4 complete independent original-model calls, reserving <=10,000,000 scalar steps each **inside** the 100M allowance; a checker failure never returns that reservation to construction |
| Encoding | Reserve 8,388,608 of the shared steps before mathematical work; output <=4 MiB, checker input <=8 MiB; binding/hash and unsuccessful/discarded encoding remain charged |
| Arithmetic / logical storage | Reduced rational operands <=16,384 bits each, temporaries <=32,770 bits; pre-admit all live input/vector/reconstruction/checker slots at conservative byte costs, <=128 MiB total logical payload; reject before growth/allocation if the reservation cannot fit |
| Wall / failures | <=60 seconds enclosing per model, shared through all subprocesses; zero retries, restarts, delegated replenishment or fallback; preserve partial ledger on timeout/crash; no mathematical conclusion on failed capture |

These are intersecting ceilings, not independent allowances to sum or refill.
An attempt that needs more work/storage refuses. Sequential requests inherit
the remaining counters, as do an auxiliary feasible-start solve and all
checking/serialization. Returning to a caller or worker cannot reset them.
For a cohort, reserve <=32 distinct inputs, <=3.2B scalar steps and <=1,920
enclosing solve seconds, with each input's allocation assigned before launch.
Corrections require a distinct target freeze and affected-case replay; old
spent allowances and failed captures cannot be reused as fresh trials.

Logical payload and serialized bytes are not process memory. Matrix-free
projection avoids a direct LU in the proposed path; exact rank/face work can
still fill, so it must fit the same pre-admitted payload, including temporaries.
The retained faer backend's fill remains its previous separate, potentially
dense cost. Observed RSS would be reported in bytes per process and for the
process tree separately. A proposed 512 MiB hard process-tree ceiling needs a
demonstrated supervisor on the pinned platform before any hard-memory claim;
none exists here. Hard RSS/heap bounds, backend-fill measurements and aggregate
development/research/review memory are **Unavailable**. Thus even resource
enforcement is a demonstrator prerequisite, not a completed result.

## Falsification, reference boundary and stop decision

A future materially revised investigation would need a representative cohort
with full original inputs, intended use and candidate provenance first. A
demonstrator would then freeze source, executable, dependencies, platform,
imported-bit models, candidates, request/confidence/mapping declarations,
ordering, budgets and success criteria before evaluation. Development time and
offline references would be separate; neither could supply construction
answers. No current target has those pins.

The prospective screening criteria are:

1. Recheck every claimed endpoint/status independently against all original
   sides and objective bits. Any false status, bound, gap, source-confidence
   promotion, uncharged attempt or resource overrun fails the target.
2. Retain all original 61/28 LP captures and specifically the lineality,
   near-singular, graded/reordered, orthogonal, fill-arrow coupled-start/ray,
   original beyond-prefix and dimensions 13/65/66 negatives. Their exact record
   names/offsets/digests are in the inventory. Do not replace them by easier
   generated variants. Preserve the UTF-8 diagnostic failure separately.
3. Require certificate construction for the known retained lineality,
   near-singular, graded and coupled-prefix examples, and an original
   beyond-64 example, within the common envelope. A refusal remains a refusal
   and fails that availability objective. The new bit-height obstruction must
   refuse safely, never falsely claim Optimal. It is an analytic control,
   not an executed success or a substitute for applications.
4. For each selected application model, predeclare an intended status or useful
   two-endpoint gap target. One possible screening target is
   `U-L <= 10^-7 * max(1,abs(U),abs(L))`, evaluated exactly; actual workload
   requirements must justify this choice before selection. Missing candidates,
   results, import validation or reference evidence are visible Unavailable
   entries, excluded from successes, never silently dropped from denominators.
5. Freeze actual HiGHS **and** SCIP release/commit, executable hash, dependencies,
   settings, threads=1, resource limits, complete original model identity and
   returned vectors/rays/status. Compare original objective sense/offset and
   independently validate their outputs on the same bits. Distinguish parser
   decimal semantics from our nominal bits. Numerical agreement is secondary
   evidence; it supplies neither an exact proof nor a missing feasible start.
   No version/build pins or comparison runs are available in ticket 73.
6. Publish per-model outcomes and complete successful/failed/discarded/fallback
   costs, allocated/used work, wall phases/total, logical/encoded storage,
   reconstruction fill and observed/hard memory boundaries. Static LP results
   do not authorize basis lifecycle/readiness or whole-solver performance claims.

The investigation ended after the fixed source search and acquisition review:
the required application/candidate evidence and complete availability bridge
were missing. Validation does not reopen these searches. The original plan's
one-URL-attempt rule also incurred a recorded transport deviation: three
sandbox DNS failures were followed by required permission-escalated transport
continuations. All six invocations and their elapsed costs are retained;
there were three successful transfers, no substitute models and no numerical
attempts. This is not reported as a clean no-retry acquisition protocol.

**Tickets 74, 75 and 76 are inapplicable for this chain.** Their tracker status
is `wontfix` with this reason, not an assertion of completed evaluation,
independent construction challenge or adoption decision. Starting another
chain requires new application evidence and a defensible, quantitatively
bounded reconstruction/availability argument; rerunning unchanged rejected
constructors, repairing diagnostics or raising caps is insufficient.

No adoption, integration, production LP-engine breakdown, bindings, integer
search or whole-solver competitiveness claim follows. Operational additions,
losses, new supported basis answers and resolved historical declines are all
zero. Operational exact certification would reconsider ADR 0003 through a
separate explicit architectural decision; this investigation makes none.
