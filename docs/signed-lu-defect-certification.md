# Broader signed certification: bounded point-LU defect proof

Ticket 46 produces **`sparse-lu-defect-componentwise-v1`**, a bounded fresh-request
research candidate suitable for ticket 47's independent challenge. It certifies
actual retained independently permuted width-3 n128 and nonnormal n96 blockers
in both directions. It does **not** justify general adoption: ordinary accurate
declines, factor-fill restrictions and loose original-coordinate bounds remain.
LP-engine planning stays blocked; there is no reusable readiness or changing-basis
integration. Keep operational `combined-comparison-rounded-v1`, provisional faer
and experimental eta cap 8. The parent specification and ADRs are unchanged.

## Starting point and material difference

[Ticket 45's verified negative assessment](lp-planning-permission.md) retains
zero operational additions/losses after tickets 40–44. Interval elimination loses
dependency information on ordinary connected signed bands. The energy proof
resolves natural width-3 n128 but excludes ordinary permutations and nonnormal
systems; two ordering/equilibration proposals add no support and can amplify
original-coordinate bounds. Larger caps or a special-family theorem alone do
not resolve this decision.

This candidate constructs **point** sparse LU factors with partial row pivoting,
then encloses the signed dot products of their defect. Interval uncertainty is
not recursively propagated through elimination. Neither positive symmetric-part
energy nor row-maximum matching is required. A componentwise triangular inverse
majorant converts a verified small factor defect into a sufficient contraction.
Its absolute triangular paths can still lose cancellation: the retained natural
width-3 n128 case fails this new check even though the independent energy proof
certifies it. These are complementary sufficient proofs, not interchangeable
general theorems.

The broader literature also studies sparse verification without forming dense
inverses. Rump's [*Verified Error Bounds for Sparse Systems, Part I*](https://www.tuhh.de/ti3/paper/rump/sparselss_I_final.pdf)
uses factor splitting and verified singular-value bounds. That is background
and a possible future direction, **not** the algorithm implemented here or an
external validation of this prototype. The sufficient theorem below is derived
directly and independently checked on the actual supplied systems.

## Theorem, domain and arithmetic

Supplied finite binary64 bits define the exact real square matrix `A`, RHS `b`
and untrusted approximate answer `x`. The supported experimental dimension is
`1 <= n <= 512`; sparse row indices are unique and valid. No symmetry, positive
definiteness, diagonal dominance or bandedness is assumed. A successful bounded
proof, not a small residual or a generating vector, authorizes nominal support.

Let a row permutation `P` and point unit-lower/upper factors `L,U` be given,
with every point diagonal of `U` nonzero. Compute an entrywise nonnegative
enclosure `D >= |E|`, where `E = P A - L U`. All these factors are interpreted
as exact real values of their stored binary64 bits; they need not be accurate
LU factors. Define the nonnegative triangular operators

```
M_L = (I - |strict_lower(L)|)^-1
M_U = (diag(|diag(U)|) - |strict_upper(U)|)^-1
H   = M_U M_L           >= |U^-1 L^-1|
Ht  = M_L^T M_U^T       >= |L^-T U^-T|
```

These positive operators are evaluated by two triangular sweeps; no inverse
matrix is constructed. Their inequalities follow by forward/back substitution
and the triangle inequality. Nonzero diagonal plus triangularity proves the
point factors invertible even before a successful defect check.

For normal requests use `G=H D` and `r=P(b-Ax)`. For transpose requests use
`G=Ht D^T`, `r=b-A^T x`, and unknown `y=P x`, since `(P A)^T y=b`.
In either case let `J` denote the appropriate `H` or `Ht`. Construct
`w=max(1, upward(J*1))` componentwise, `t>=J|r|`, `h>=G w`, and
`q>=max_i(h_i/w_i)`. There is one deterministic weight, with no search or
iteration. If `q<1`, the weighted infinity norm bounds the preconditioned defect
by `q`; the Neumann argument proves the original system nonsingular. Its error
satisfies `|e| <= t + G|e|`. With `beta=max_i(t_i/w_i)`, first obtain
`|e| <= beta*w/(1-q)`, then the sharper componentwise enclosure

```
v = upward(t + h * upward(beta / downward(1-q))).
```

For normal requests `v` is already in original answer coordinates. For transpose
requests return `P^T v`, implemented by `bounds[order[i]]=v[i]`. Coefficients
and answers undergo no numerical scaling, equilibration or column permutation;
the only proof mapping is this exact row permutation. Thus there is no lossy
coefficient transform and no multiplication by a single worst grading scale.
This does not guarantee useful bounds on graded inputs: the triangular absolute
majorant and original-coordinate interval residual may themselves be too wide.

The prototype assumes IEEE-754 binary64 nearest arithmetic, gradual underflow,
correctly rounded elementary operations and adjacent-float `nextafter`. Each
nontrivial multiply/add/divide is widened outward; exact zero/unit/sign and
opposite-point cancellation identities are handled explicitly. Overflow or
nonfinite bounds refuse. Underflow is enclosed by adjacent subnormal values.
Point elimination can round, underflow or choose poor pivots: the independently
enclosed factor defect must still justify the final proof. No claim relies on
the numerical factor construction being backward stable.

## Candidate to acceptance and input confidence

The runner reads the immutable ticket-41 archive, selects **all** round-1 actual
sessions/requests plus both inaccurate-small-residual controls, and copies their
original supplied coefficients, RHS, configuration and retained numerical
candidate bits. It never regenerates a family, recomputes a numerical answer,
uses a generating answer, or requests another correction. Numerical candidates
come from the preserved sequential locked-release capture and retain that build's
provenance. The proof itself is a separate Python binary64 research experiment.

For each request the complete path is: validate dimensions/finite data/caller
limits; construct bounded point factors and `P`; enclose `P A-L U`; enclose the
original residual; apply the directional positive triangular operator three
times (`t`, `w`, `h`); check contraction; map componentwise errors; check the
original forward/backward limits. Every completed certificate, including a
Rejected one, is checked offline. Unsupported is distinct from a completed
certificate whose bounds fail the accuracy limits.

Let `a=max(bounds)`. Nominal support requires

```
relative_upper = upward(a / max(1, downward(||x||inf-a))) <= forward_limit
backward_upper = upward(||original_residual||inf /
                        downward(||directed(A)||inf*||x||inf+||b||inf))
               <= backward_limit.
```

The reverse triangle inequality makes the relative denominator safe. The
original directed row norm and full backward denominator are rounded downward.
Retain nominal forward `1e-10`, backward `1e-12`, valid tighter forward limits
`(0,1e-10]` and backward limits `[0,1e-12]`. Zero forward is invalid configuration;
zero backward remains valid and is not relaxed. A nonzero residual with no
positive representable denominator refuses. No approximate representability or
source-confidence promise is inferred from a nominal certificate.

All ordinary source declarations in this retained corpus are Unknown. Every
new record explicitly reports `nominal_only=true`, `confidence=Unavailable`.
No Fixed assertion or uncertainty-box theorem is invented. Operational Fixed,
Unknown, Invalid, Unsupported and Unavailable contracts remain exactly as
assessed in ticket 45; this fresh research checker supplies no new box support.

The distinct **research union** is
`combined-comparison-rounded-energy-ordered-lu-defect-v1`: retain an operational
answer first, then the ticket-41 research result, then the unchanged candidate
only if this proof supports it. It preserves every previous success by selection.
It is not an adopted `BoundedPolicy`, session, cache or fallback extension.

## Actual evidence and independent checks

The [capture](benchmarks/signed-lu-defect-v1-2026-11-13.jsonl.xz) contains all
2,908 request/control decisions, proof factors, permutations, defect majorants,
weights, inverse-action majorants, contractions, componentwise error vectors,
failures, counters and source/interpreter/platform identity. Each record hashes
the full original session, matrix, request, numerical result and previous-union
decision. The coefficients/RHS bits remain in the pinned immutable ticket-41
archive; the new capture references those actual inputs by case/op and hash.
The [inventory](benchmarks/signed-lu-defect-inventory-v1.json) pins both captures,
the independent [evaluation](benchmarks/signed-lu-defect-reference-v1.json),
selected decisive identities and the source scope. It does not overwrite any
historical manifest, unsuccessful policy or actual counterexample.

| New proof decision | Accurate candidate | Inaccurate candidate | No candidate |
| --- | ---: | ---: | ---: |
| Supported | 2,047 | 0 | 0 |
| Rejected | 336 | 131 | 0 |
| Unsupported | 102 | 46 | 246 |

The two extra inaccurate controls are included in Rejected/Inaccurate. The
246 no-candidate requests comprise 80 representable exact points, 38 exact
points outside binary64 range and 128 singular systems. These remain unavailable
and receive no new numerical attempt. Ticket 45's impossible versus unresolved
approximate-representability findings remain unchanged. No indeterminate exact
references arise in this bounded replay.

The proof adds **789** successes over ticket 41's research union; the new union
supports **2,279** retained requests, adding **1,159** over the 1,120 operational
answers in this round (928 retained baseline plus 192 predecessor additions).
There are zero union losses. Standalone LU-defect support declines 232 earlier
research successes, so replacing the union with this proof would lose support.
Selected operational additions/losses are **0/0**.

| Actual retained cases, both budgets and directions | New proof result |
| --- | --- |
| Independently permuted connected width-3 n128 | All 16 candidates Supported and independently accurate. |
| Nonnormal n96 band | All 16 candidates Supported and independently accurate. |
| Natural connected width-3 n128 | All 16 candidates Unsupported: sufficient defect contraction fails; earlier energy success is retained. |
| Graded width-1 n256, and separately n512 | Each: 8 Supported/accurate, 4 Rejected/accurate, 4 Rejected/inaccurate. Coordinate restrictions remain explicit. |
| Permuted rotations, saddle/orthogonal controls, n37 cycles and other connected progressions | Every actual direction/RHS/budget is replayed; complete family decisions remain in the evaluation rather than inferred from a family label. |

For a concrete complete success, actual
`r1/extension:connected-n128-w3-independent:b0/Revised/chain`, operations 1/5
(Normal/Transpose), yields contractions about `4.00e-13`/`3.95e-13` and forward
bounds `1.56e-12`/`1.41e-12`. The same operations on the actual natural width-3
n128 input refuse with a contraction upper bound about `1.29e11`. This is a
failure of this sufficient majorant, not a lower bound on the true condition
number, singularity claim or proof that all signed methods must fail. Graded
n512 op 1/5 yields contractions below `6e-12` but forward bounds about
`31.1`/`0.486`, correctly refusing even where the retained candidate is accurate.

The independent evaluator uses exact rationals constructed from supplied bits.
It verifies every emitted factor defect by exact signed multiplication; checks
triangular majorants, weights, contraction and error-bound inequalities; verifies
both original-coordinate mappings and acceptance normalization; and separately
solves the **original** directed systems by independent rational elimination and
exact substitution. It does not trust the proposed point factors as a reference.
All 2,514 completed error-bound vectors, including declined ones, enclose the
exact original-coordinate error. No inaccurate support or invalid bound is found.
Exact factors/points, exhaustive probing and reference caches are offline only.

## Finite complete-operation work and storage

For supplied `m=nnz`, declare factor-entry cap `F=min(n²,12m+4n)`, defect-entry
cap `Dcap=min(n²,16m+8n)`, complete logical-term cap
`T=min(20,000,000,64(n+1)(m+n))`, and logical live-storage ceiling
`S=4m+8F+4Dcap+64n+64` scalar/index slots. Counters include stored zero entries.
These constants and all mathematical/arithmetic/mapping choices belong to the
new identity, not a silent revision of the retained policy. There is one partial
row-pivot factor proposal, no proof retry, no ordering/equilibration search,
no inverse, no exhaustive unit-RHS probes and no numerical correction/fallback.

The matrix arrives as owned sparse rows, with `n` available before coefficient
scans. The dimension guard precedes metadata scanning. Logical charges precede
vector scans, copying, sorting, pivot scans, elimination visits, product-defect
visits, triangular sweeps, residual and bound checking. Insertion checks the
corresponding live-entry limit before inserting. Term exhaustion refuses before
excess charged work; failed partial construction and checking retain all spent
counters. Factor/defect allocation is bounded by the entry caps, temporary
copies/triangular views by `S`; there is no hidden dense matrix or inverse.
Worst-case row pivot scans are quadratic, and sparse update/product work can
grow with factor fill: this is a bounded experiment, not an `O(nnz)` guarantee.

There are 128 contraction refusals, 16 factor-fill refusals, four invalid-limit
refusals and 246 absent-candidate refusals. The largest observed complete counters
are 1,229,806 terms, 6,280 factor entries, 6,280 defect entries and a declared
317,176 logical slots. All failed work is included. The complete-operation cap
is shared across construction/application/checking; no component can reset it.

Logical terms are charged visits/arithmetic groups, not CPU instructions. Slots
bound numerical/index payload, not Python object or allocator bytes. Backend LU
fill, backend-only memory and operational timing are unavailable here. Proof
factor fill is not supplied sparsity or faer fill. Capture elapsed times measure
one Python research pass without warm-ups; they are not a repeated locked-release
kernel benchmark. JSON recording, input decoding and exact reference checking
are outside the proof's timed boundary and identified separately.

Retained numerical limits remain at most three shared corrections, one fresh
numerical factorization attempt and at most seven raw solves per operational
request. The separate at-most-five-solve diagnostic path still applies only
after zero-LU/raw initialization refusal. This replay spends **zero new raw
solves**: its one additional point factor construction is explicitly proof work,
uses its own complete charged budget and never generates an answer. This is
not permission to attach extra numerical attempts to an operational request.

## Reproduction and decision

From the repository root, use ordinary non-optimized Python with binary64 IEEE
semantics. No third-party Python dependency is needed:

```
python3 -B scripts/run_signed_lu_defect.py /private/tmp/signed-lu-defect-replay.xz
python3 -B scripts/evaluate_signed_lu_defect.py /private/tmp/signed-lu-defect-replay.xz
python3 -B scripts/evaluate_signed_lu_defect.py /private/tmp/signed-lu-defect-replay.xz --controls
```

A separate repeat has identical metadata and all 2,908 complete records after
removing only elapsed times. Source-equivalent later commits may also differ in
observational Git revision. The evaluator strictly reproduces every complete
proposal/refusal/work record before independently checking its rational proof
and original-system reference. Evaluation never updates its input authority. Forty
targeted validation probes cover both directions, false factors/defects/action/
weights/contractions/bounds/mappings/normalizations, changed resource ceilings,
term exhaustion at three limits, tighter forward, zero backward and invalid
zero forward. The [validation record](benchmarks/signed-lu-defect-validation-v1-2026-11-13.txt)
contains final checks and the independent two-axis review.

**Decision:** pass this distinct bounded candidate and union to ticket 47 for
independent challenge against all retained exclusions. This resolves ticket 45's
next mathematical decision with real ordinary-blocker successes and explicit
refusals. It establishes neither general breadth nor an adopted interface.
Ticket 47 should particularly challenge triangular-majorant cancellation,
original-coordinate grading, factor fill, tight limits and full failed-work
accounting before any readiness proposal. Do not narrow the sparse LP target
to the successful finite cohort or reclassify ordinary proof exclusions as a
kernel defect. No architectural revision, backend replacement, lifecycle
integration or LP-engine planning permission is adopted by this ticket.
