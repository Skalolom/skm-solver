# Rational original-model witnesses — ticket 63

**Propose `rational-original-model-witness-v1` for a bounded ticket-64 experiment;
do not adopt it.** Replace the rejected exact *point-binary64 LP witness* with
integer numerator/positive integer denominator witnesses. Keep numerical basis
answers and the operational `combined-comparison-rounded-v1` policy unchanged.
The [demonstration](benchmarks/rational-witness-demonstration-v1.json) contains
nonzero exact primal/dual conclusions, all twelve original decision controls,
adversarial residual controls, actual-corpus decode preflight, resource ledgers
and recursively pinned historical authorities. No original decline is resolved
by these constructed LPs. Ticket 62, prior evidence, specification and ADRs are
unchanged. Provisional faer 0.24.4, experimental eta cap 8 and blocked LP-engine
planning remain in force.

## Why this is a distinct proposal

[Ticket 62](certification-architectural-disposition.md) rejected
`candidate-original-model-gate-v1` unchanged. A finite binary64 value is dyadic:
if `x=p/2^k`, `3x=1` would imply `3p=2^k`, impossible over integers. Thus
`min x; 3x=1` has neither an exact binary64 primal witness nor its required
stationarity multiplier `-1/3`. The nearest binary64 `x` is
`6004799503160661/18014398509481984`, with exact `3x-1=-2^-54` even though
rounded multiplication returns 1. Increasing a checking allowance cannot fix
this representation.

For `t=2^-1074`, the minimum positive subnormal, `min x; 3t*x=t` still requires
`x=1/3`, and the multiplier is `-1/(3t)=-2^1074/3`, outside the finite binary64
range as well as nondyadic. This proposal represents both exactly. Inputs are
decoded from their actual bits, including `t`; neither decimal reinterpretation
nor flush-to-zero is allowed. A larger cap is not the reason these witnesses
exist. The added *representation and exact arithmetic* remove this particular
obstruction. Finite bit/fill/work limits can still prevent construction or
checking. There is no universal finite-budget availability claim.

The changed correctness obligation is explicit: numerical search may be
speculative, but irreversible conclusions require an independently checked
rational certificate for the original supplied-bit model. This adds proposed
operational exact certification, reconsidering the deferral in
[ADR 0003](adr/0003-use-sparse-revised-simplex.md) and the parent spec. No ADR is
amended here. [ADR 0008](adr/0008-start-with-eta-basis-updates.md) still supplies
the intended numerical eta/refactorization strategy; rational certificates do
not replace factors, select a backend, or select a production update cap.

## Three boundaries and their failures

| Boundary | Representation and authority | Failure and permitted use |
| --- | --- | --- |
| Private numerical Candidate | Original finite binary64 matrix/RHS/objective/bounds, owned factors and eta state, approximate vectors; no accuracy certificate | Search/pricing/ratio hints only. Cannot satisfy a supported basis request, certify LP feasibility, supply a node lower bound, or replace certified state |
| SupportedBasisAnswer, normal or transpose | Retained binary64 vector and original-coordinate component/intermediate enclosures; original basis/RHS/direction/configuration/declaration and revision binding | Retained Supported/Unavailable/Invalid/NumericalFailure semantics. The new LP checker neither manufactures a supported answer nor relaxes its limits |
| OriginalModelConclusion | Sparse original binary64 coefficients interpreted as exact rationals; canonical rational `x,y,d`; exact signed sums/comparisons and immutable complete model digest | Optimal, Gap, Infeasible or Unbounded only after the conditions below. Inconclusive is an unproved packet, ResourceLimit exhausted work/representation/storage, Invalid malformed/bad binding. None is an LP status |

No implication runs backwards from a valid LP packet to a supported basis
answer. A rational `x` can prove existence of a feasible point while its rounded
binary64 display violates an equality. The result must carry rational values
or proved enclosures and label any approximate display; it cannot claim that
the displayed binary64 vector is exactly feasible. `Optimal` here is exact
supplied-bit existence/optimality, not tolerance feasibility of an iterate.
`Gap` carries exact bounds and a caller-supplied nonnegative rational absolute
gap limit; it is not an exact optimum assertion. Numerical tolerance diagnostics
remain separately labelled diagnostics (initial future LP tolerances `1e-7`).

Proposed input ownership is immutable. A packet binds the version, full
original model including objective sense/offset, every finite/infinite bound,
sparse coefficient ordering and structural zeros by omission, plus the model
revision. The checker receives the intended model from the caller and recomputes
its canonical SHA-256; trusting a packet's own substituted model is insufficient.
SHA-256 is an engineering identity assumption, not a mathematical proof. Any
change to objective, bounds, structure, declaration or mapping requires a fresh
check. Immutable snapshots remain usable for their own historical revision.

The research CLI accepts minimization only. Maximization is mathematically
reduced by exact negation of objective and offset, with bound roles reversed on
return; v1's CLI rejects `max` until that adapter is implemented and checked.
No restriction on LP variable signs or on finite variable boxes follows.

## Original-model proof conditions

Write the minimization problem as

    minimize c0 + c^T x
    C x <= h, E x = f, L <= x <= U.

All original two-sided row bounds are expanded exactly: finite upper sides
become `a*x<=u`, lower sides `-a*x<=-l`; equal finite sides become one equality
with a free multiplier. Absent sides are omitted. Fixed variables similarly
give one equality; free variables contribute no bound constraints. Crossed
finite bounds give two inconsistent inequalities, not a silently repaired
model. The prototype appends variable bounds after row sides, in original
index order (upper, lower), and collapses equality sides. This canonical order
defines `y`; no multiplier is indexed by a numerical factor's permutation.

For a more general useful lower bound, let `alpha>=0` multiply row inequalities,
`beta` freely multiply equalities and `s=c+C^T alpha+E^T beta`. For every feasible
`x`, the Lagrangian gives

    c0+c^T x >= c0-h^T alpha-f^T beta + s^T x
             >= D = c0-h^T alpha-f^T beta + sum_j inf_[L_j,U_j] s_j x_j.

For nonempty variable intervals, each scalar infimum is `s_j L_j` for positive `s_j` with finite lower bound,
`s_j U_j` for negative `s_j` with finite upper bound, and zero for `s_j=0`.
Otherwise it is negative infinity. Consequently a free variable requires
`s_j=0`; a lower-only variable requires `s_j>=0`, an upper-only one `s_j<=0`.
A fixed variable contributes its fixed value times `s_j` without a stationarity
requirement. Crossed finite endpoints instead admit the direct infeasibility
certificate from their two bound inequalities. These are sufficient exact bounds without assuming all boxes
finite. The formula follows by pointwise minimization, not from a small residual.

The implemented conservative checker absorbs *all finite variable bounds* into
`C,E`, requires exact `c+C^T alpha+E^T beta=0`, and returns
`D=c0-h^T alpha-f^T beta`. This implements a subset of the support-function
formula, sufficient for rational primal/dual certificates in general LPs.
It does not implement nonstationary support corrections. In particular it
returns no lower bound for nonzero unchecked stationarity residuals.

A rational point satisfying all original constraints and bounds gives a valid
upper bound `P=c0+c^T x` and exact feasibility. A valid dual lower bound and
feasible point give `D<=opt<=P`; the exact nonnegative gap is `P-D`.
Zero gap proves optimality, including attained existence. The CLI uses equality
`P=D`; a positive permitted gap gives `Gap`. If only one side exists, it is a
one-sided bound, not an optimality conclusion; this initial checker declines
combined conclusions without both witnesses.

For infeasibility, including absorbed variable bounds, sufficient conditions are

    alpha>=0, C^T alpha+E^T beta=0, h^T alpha+f^T beta<0.

Any feasible point would make the left-hand signed combination zero and its
right-hand side negative, a contradiction. No primal point is needed and no
objective enters this proof. For unboundedness require a *feasible start* `x`
and ray `d` with `C*d<=0`, `E*d=0`, `c^T d<0`. Then `x+lambda*d` is feasible
for every `lambda>=0`, with objective tending to negative infinity. For finite
variable bounds the recession conditions force `d_j=0` when both sides exist,
`d_j>=0` for lower-only and `d_j<=0` for upper-only bounds; free variables are
unrestricted. A descent direction without a feasible start proves no status.

These conditions do not assert nonsingularity of any basis. For exact rational
data, feasible polyhedra contain rational points; attainable finite optima can
be chosen rational, and alternative/ray certificates can be rational. One way
to see representability is finite rational elimination of linear equalities
and inequalities and solving the resulting nonempty rational affine faces;
dual alternatives use the same rational operations. This is an *existence*
argument, with potentially enormous determinants and denominators. It supplies
neither a bounded construction algorithm nor an operational complexity theorem.

## Nonzero demonstration and controls

For `min x; 3x=1`, construct `x=1/3`, `y=-1/3` by exact scalar divisions
`b/a`, `-c/a`. Check `3*(1/3)=1`, `1+3*(-1/3)=0`,
`P=1/3=-1*(-1/3)=D`. The subnormal model uses the same `x` and
`y=-2^1074/3`; checking `3t*x=t`, `1+3t*y=0`, `-t*y=1/3` is finite integer
arithmetic (the multiplier needs 1,075 numerator bits, not a finite f64).
The constructor charges three binary64 decodes, two divisions and a sign
change, six new logical steps, before checking under the *remaining* allowance.
These are nonzero original-model primal and dual proofs. The runner also
charges the earlier binary64-to-rational encoding of its supplied point; each
new construction subtracts that work too before checking. Derived/copied
controls conservatively re-reserve their parent construction rather than
treating shared preparation as free.

[The reproducible runner](../scripts/demonstrate_rational_witness.py) adapts all
twelve frozen original controls without changing their point bits, and adds six
packets: rational third, rational subnormal third, misleading free stationarity,
misleading primal residual, a fixed-variable optimum and an exact positive gap.
The offline reference independently assembles equations/inequalities and uses
direct Fraction substitution, without the gate's canonicalization/arithmetic.
It checks every claimed conclusion; it is not used for gate acceptance or
witness construction. It is tiny and unbounded as an offline algorithm, not a
production reference guarantee. Both implementations rely on Python's exact
integer/Fraction arithmetic; independent integer-library validation remains open.

The original N and subnormal-N point packets remain unproved after their
unchanged binary64 values are merely encoded as rationals. This preserves the
failed target instead of silently repairing it. The two new witnesses explicitly
change the values and representation. Original P/I/U/F/D and degeneracy, fixed,
zero-equality, near-singular and graded/permuted controls retain their separate
identities. These are constructed probes, not historical production LPs.

Two decisive residual controls are retained: `min 2^-40*x` with `x` free has a
tiny stationarity residual at `y=[]`, but its true infimum is negative infinity,
so the putative lower bound zero is invalid. An equality `0*x=2^-40` has a tiny
primal residual at zero but is infeasible. Neither can yield Optimal. The
original rounded one-third point likewise fails exact primal feasibility.
The CLI regressions also corrupt model/objective/bound/revision bindings,
mapping identity, multiplier signs, ray recession, confidence shape, step and
representation limits. A legitimate resource refusal never certifies a status.

## Accuracy, transformations and confidence

Retained supported basis forward `1e-10`, backward `1e-12`, every tighter valid
caller limit, valid zero backward and invalid zero forward stay unchanged.
Original-coordinate and every intermediate bound stay required. There are no
new operational inverse proofs or solved original decline requests here.
The rational gate establishes a separate LP claim; it cannot substitute its
proof for a requested normal/transpose supported-answer enclosure.

Retained numerical maps stay `N=RBD`: normal `Ny=Rb, x=Dy`; transpose
`N^T y=Db, x=Ry`. Proof ordering `PB` maps normal RHS by `P` and transpose
answer/error by `P^T`. Primary RHS rounding remains guarded. Proposed rational
construction must use the original exact equations, or record and verify every
exact transformation/inverse mapping. Coordinate changes cannot certify the
rounded scaled equation as the original one. Lower-side negation, sparse
transpose and index mapping are exact and charged; fixed-variable elimination
must also restore variable values, row bounds and objective offset. Rank or
sign changes, preprocessing and reduced-cost mappings need proof before use.
The demonstration only accepts `mapping=Original`; scaled/preprocessed packets
must be explicitly lifted and rechecked. No adapter is assumed implemented.

Nominal claims concern the supplied bits. `Unknown` leaves source confidence
Unavailable while allowing an exact nominal conclusion. `Fixed` means
caller-asserted equality of real source data to those bits; a nominal conclusion
is FixedConditional, not a measurement-error statement. A valid `Box` describes
all allowed coefficient/objective/offset/row/variable-bound perturbations in
original coordinates, including uncertain structural zeros; nominal checking
still runs, but source confidence is Unsupported. This proposal offers no
whole-box LP theorem. Original retained basis Box proofs remain unchanged.

The CLI's Box declaration has finite nonnegative binary64 radius arrays `c`,
`row_lower`, `row_upper`, `lower`, `upper`, `offset` (lengths n,r,r,n,n,1) and
ordered sparse `[row,column,radius]` coefficients, including nominal zeros.
Radii on omitted infinite sides have no effect (infinity remains absent).
Malformed dimensions, radii or indices are Invalid; exhausted validation is
ResourceLimit. A valid declaration without a nominal conclusion has Unavailable
confidence. Even a zero-radius Box is conservatively Unsupported here. Sampled
corners or a successful nominal packet supply no theorem for all members.

## Complete finite limits and cost boundary

All retained shared numerical allowances remain intact: initialization at most
one LU attempt/no raw solve; initialization/replacement share two proof
orderings, 132 checks/128 passes; replacement shares one raw solve and one fresh
attempt across failed eta and fallback work. A request shares three corrections,
one fresh attempt and `budget+4<=7` raw solves, seven guarded maps, 22 residual/
defect passes, 39 coefficient sweeps (40 with confidence). Confidence adds two
inverse applications and two radius-entry visits, no new numerical solve.
Only the original zero-LU/zero-raw initialization refusal permits its separate
`budget+2<=5` diagnostic branch, exposing no usable session. Sparse logical
proof/transform payload remains O(n+nnz); eta payload `8*n*(cap-1)` bytes.
Exact certification cannot request additional uncharged numerical solves.

The proposed new allowance is separate and visible, not a relaxation of any
inherited counter. One packet trial shares **2,000,000 exact logical steps**
across construction, all attempted normal/transpose reconstructions, checking,
failed/discarded packets and fallback. No retries replenish it. At most one
packet reaches the checker. The standalone checker receives constructed
rational literals and reports zero construction work at that boundary; the
demonstration separately charges every binary64-to-rational conversion and the
two six-step scalar constructions before checking. JSON parsing, formatting,
hashing, imports and loops are not
CPU instructions in this step metric: bounded bytes/counts and enclosing
process measurements account for them separately. Exact work is not disguised
as offline reference work. Historical candidate production must add *both*
complete prior directional ledgers (conservatively full allowances for absent
phase counts), never just the maximum or zero because a candidate was imported.
The new tiny examples generate no numerical candidates/solves/LU/eta operations;
they make no complete-cost claim about historical candidate production.

| New boundary | Finite proposed limit and meaning |
| --- | --- |
| Input/model | 20 MiB total JSON; n<=2048, original rows<=8192, original nnz<=262144; canonical sorted nonzero sparse columns; no dense numerical matrix |
| Rational representation | Reduced signed p/positive q; each numerator/denominator <=16384 bits, <=4933 decimal digits each; no NaN/infinity/negative denominator. Temporary exact arithmetic <=32770 bits before reduction; over-limit result declines |
| Checking | Charge before each rational parse/decode, dot multiply/add and exact comparison; preprocessing metadata pre-reserved by scalar slots. Comparisons cross-multiply bounded integers; gcd is bounded by operand bits. A step is not a machine-time upper bound |
| Transformation/storage | Canonical expansion <=2*nnz+2*n coefficient occurrences. Reserve 16*(n+r+nnz+box_nnz+1) rational scalar slots, each conservatively 4112 logical bytes, <=256 MiB; Box nnz<=262144. Includes original/canonical copies, witness/vectors/temporaries; excludes Python objects, allocator, JSON and backend factors |
| Proposed generic construction for 64 | At most two exact sparse eliminations (normal and transpose), <=262144 live elimination entries, shared 2M step and 16384-bit limits plus the same 256 MiB payload cap; original entries and fill both count. No unit-RHS inverse reconstruction, second ordering, search retry or reference fallback. Generic constructor is not implemented in 63 |
| Search | One immutable supplied candidate/basis pairing per planned trial, no new speculative pivot search; any attempted numerical work consumes inherited allowance. No general rational reconstruction by denominator guessing is promised |
| Offline decode/reference | Per actual archive <=150000 records, 512 MiB decoded, 16 MiB per line; references n<=512, <=8M rational updates/reference, <=262144 fraction bits, <=262144 live entries; count failures and final substitution. Full trial count finite (140 requests+12 original controls+declared extra adversaries) |
| Experiment process | Ticket 64 at most 600 s per worker, 1800 s enclosing sequential run, one worker, sampled RSS at 50 ms with 1 GiB stop threshold; OS high-water RSS, failed/partial phases and supervisor overhead retained. Hard instantaneous memory and opaque backend fill remain Unavailable |

The Python CLI enforces byte/count/bit/step/logical payload limits, not hard RSS
or a real-time deadline. Operations are exact under the Python integer/Fraction
implementation; there is no floating-point rounding in proof sums. Model
hex decoding assumes faithful IEEE binary64 conversion. Finite operand bounds
make its individual arithmetic finite but do not replace external interruption.
The sample runner is an offline reproduction command, not the proposed
production process supervisor. Decoding an adversarial nested JSON may return
Invalid via the parser's recursion limit; this is no LP classification.

Backend LU may have quadratic fill/cubic work; bounding factorization calls
does not bound its bytes/time. No new backend fill is produced by this checker;
historical backend-fill measurements remain Unavailable. The logical rational
ceiling is not measured heap use. A production allocator/worker boundary and
generic sparse construction, including fill accounting, are unresolved.

The new streaming preflight actually decodes the four retained raw archives
under the declared limits and publishes records, decoded bytes and maximum
line sizes. It performs no new basis reference elimination. Ticket 61 already
reported peak 13,713-bit fractions and 3,978,726 aggregate rational updates
under its separate reference allowance; that observation does not prove the
new shared construction cap suffices. In particular the unchanged ticket-60
20,000-record limit still fails at record 20,001, preserving 30 tested/80
Unavailable. The new 150,000 cap is a separate decoding experiment, not a repair.
Hard memory, differential evidence and opaque backend fill stay Unavailable.

## Intended domain and operational consequences

General sparse dual revised simplex remains the intended domain. Rational
stationarity/substitution does not require positivity, coercivity, symmetry or
normality. Signed, nonnormal/indefinite/saddle/orthogonal/rotation matrices,
independent row/column ordering, graded coordinates, fill-producing grids/stars
and beyond-64 systems are mathematically eligible. Finite witnesses may exceed
the budgets; no general availability improvement has been demonstrated on
permuted width-3 n128, nonnormal n96/n73, graded n256/n512, saddle n70,
rotation n66, orthogonal n128, band n67, grids n81/n144 or star n64. The actual
140 retained request identities are authorities for 64, not generated substitutes.
Neither finite variable boxes nor dyadic optima are assumed. A product-domain
narrowing would require separate application evidence and an architectural
decision; resource refusal is not an adopted product-domain restriction.

Speculative pricing and ratio choices may lose intermediate primal/dual
feasibility or stall/cycle on degeneracy and ties. This proposal promises no
pivot progress, anti-cycling or primal/dual feasibility invariant for speculative
iterates. A pivot must be validated before publishing supported basis answers;
LP/node pruning, incumbent acceptance and optimality/infeasibility/unboundedness
decisions need the appropriate checked original-model certificate. An LP ray
alone never certifies an unbounded MILP.

Candidate basis/factor/eta/certificate state must be transactional. Construct in
private, bind to the active model and mappings, verify, then atomically publish
certified state; an interrupted/limited/failed update must leave the prior
certified snapshot intact and permit rollback/continuation. Refactorization or
recovery cannot reuse a certificate for a different basis/model revision. Warm
starts import a basis hint, not feasibility or optimality; validate dimensions,
rank and mappings, then recertify the requested conclusions. Static packets in
63 test none of changing-basis rollback, degeneracy handling, continuation,
recovery or warm starts. Those remain required successor evidence before any
integration planning permission.

## Frozen bounded protocol for ticket 64

1. Freeze this exact identity, source/executable/dependencies/platform, model
   encoding, declaration/mapping semantics and full inherited/new budgets before
   any retained run. Freeze the constructor too; no tuned denominator search or
   changed cap after seeing failures. Record raw packets, rejection traces and
   every failed phase, source hashes and retained producer ledgers.
2. Use the manifest's reproducible authority paths/fields for all 110 original
   planned requests, 30 additional independent requests, 206 original declines
   and twelve original controls. The ticket-61 records bind each actual basis,
   RHS, direction, partner, limits and original configuration/declaration; the
   recursive freeze pins original raw archives. Keep every original identity
   even when a new construction is unavailable. Do not synthesize missing LPs:
   equality LPs built from actual basis bits are labelled constructed probes.
3. Preflight actual decode and reference costs first. Decode failures remain
   Unavailable, not zero work; construction/search/proof limits remain separately
   ResourceLimit. The demonstrated actual archive sizes fit the *new decode*
   limits, not a whole-run time, hard-memory or exact reconstruction theorem.
   Run normal and transpose constructions on actual original bits, not numerical
   factors or generating vectors. Build one packet only, sharing all costs.
4. Independently check original-model conclusions by exact supplied-bit
   substitution or justified enclosures. Any supported basis answers still need
   independent forward/backward/component/intermediate verification, tighter and
   zero-limit controls. Preserve Fixed/Unknown/Box meanings and invalid cases.
   Include all twelve old controls plus both new rational examples, misleading
   residuals, fixed/free and one-sided variables, crossed bounds, degeneracy/
   tied ratios, singular/near-singular and original scaling/ordering probes.
   Pinned differential evidence is required where available; otherwise label
   it Unavailable, without claiming original historical LPs were solved.
5. Reject the accuracy gate on any false status, lower/upper bound, confidence
   claim or supported basis enclosure. Reject completeness/cost claims on an
   erased identity, missing partner/failure cost, replenished counter, violated
   limits or fabricated hard-memory/backend-fill evidence. Report exact counts
   of supported, inaccurate/accurate declined candidates, impossible versus
   unresolved approximate representability, singular/indeterminate references,
   construction limits and Unavailable cases; never infer accuracy from refusal.
6. Passing tiny controls is necessary, not sufficient. All planned identities
   must be accounted for; a clean, fully costed run with nonzero retained
   conclusions may merit the frozen-target independent challenge in 65.
   Partial/negative availability is a valid result with no integration permission.
   If the representation itself fails, publish the counterexample and stop this
   branch; do not invent a replacement or repeat unchanged rejected-v1 readiness/
   lifecycle/cost studies. Adoption would require a separate maintainer decision
   after independent breadth/accuracy/availability/resource evidence. Any later
   successor gate still needs both-directional readiness, transactional changing-
   basis correctness, affected-original-case replays and a pinned sequential
   locked-release equivalent full-refactorization/eta-cap 1/4/8/16 study with
   warm-ups/repeats/failures and complete/partial cohorts.

Reproduce the demonstration with
`python3 scripts/demonstrate_rational_witness.py /private/tmp/rational-witness.json`.
For one case, save its `input` object and run
`python3 scripts/rational_witness.py check INPUT.json`; stdout status and ledger
are the public boundary, and refusal is a normal successful CLI invocation.
Run regressions with
`python3 -m unittest discover -s scripts -p test_rational_witness.py`.
The user confirmed this seam before tests were written. No production engine
breakdown, bindings, integer search or whole-LP benchmark is published.
