# Reusable basis readiness — reusable-readiness-retained-v1

Ticket 42 completes the negative-predecessor branch: retain the explicit opt-in
`BoundedPolicy::adopted()`, `combined-comparison-rounded-v1`. Operational support
changes by **zero additions and zero losses** against ticket 39. Neither ticket
40 nor ticket 41 justifies adopting a new candidate. No energy/signed session,
cache or input-box guarantee is introduced. Historical `Default` and `revised()`
remain distinct. Retain faer provisionally, experimental eta cap 8, the parent
specification and ADRs 0003/0008. LP-engine planning remains blocked.

## Selection and concrete blocker

[Ticket 39](connected-signed-planning-gate.md) retains the comparison/rounded
policy after the connected interval experiment's non-adoption.
[Ticket 40](dependency-controlled-certification.md) introduces research proof
`sparse-energy-gershgorin-v1` and union
`combined-comparison-rounded-energy-v1`. It resolves all 48 retained natural
width-3 n128 requests across three rounds, but excludes ordinary permuted and
nonnormal/graded bases. [Ticket 41](bounded-ordering-equilibration.md) evaluates
`ordered-equilibrated-energy-v1` and union
`combined-comparison-rounded-energy-ordered-v1`. Its two finite ordering and
exact power-of-two equilibration proposals add no support beyond ticket 40.
Both predecessors explicitly select non-adoption.

The energy union's 370 retained additions per round are accurate diagnostic
candidates, not initialized session answers. Against ticket 39's historical
connected-interval research union, it adds 66 and loses 760 requests per round.
These research differences do not change the selected operational policy.
Signed-Schulz, block-32 and connected-interval policies, complete historical
evidence and counterexamples remain separate and unchanged.

The concrete blocker persists: symmetric-part Gershgorin positivity is not
general signed inverse-action certification. Independent permutations can
defeat the row-maximum bijection, two-pass equilibration need not make the
symmetric part positive, and original-coordinate output scaling can destroy
the usefulness of a transformed bound. All graded width-1 n256/n512 requests
remain declined by the energy union, including the verified accurate bound
rejections. Permuted width-3 n128, dimension-37 cycles, rotations and selected
saddle/orthogonal systems retain ordinary proof exclusions. Star n64 successes
do not repair the historical interval fill limitation. Larger caps and finite
selected-RHS successes cannot establish general sparse revised-simplex breadth.

There is therefore no justified new candidate to initialize, bind or retain.
Conditional new-session demonstrations in this ticket are inapplicable. The
next mathematical/architectural decision concerns a bounded signed
inverse-action proof with useful original-coordinate componentwise bounds,
or reconsideration of the certification interface. A narrower LP domain would
require an explicit decision; none is assumed here.

## Exact retained initialization and request contract

`BoundedBasis::factor` owns the actual supplied original `SparseColumns`,
numerical `Scaling` and checked `BoundedPolicy`. It strictly transforms
coefficients, constructs comparison proofs for both directed systems, then
attempts one numerical LU factorization. It performs **zero raw RHS solves**.
Failure returns diagnostics without a usable session. Initialization proves
nonsingularity and sufficient reusable comparison bounds before any RHS;
it does not promise every RHS can be transformed, represented or accepted.

For proof ordering `C=P B`, each directed matrix `M=C` or `C^T` has positive
weights `w`, downward-enclosed `D[i]=abs(M[i,i])*w[i]` and upward-enclosed

```
q = max_i sum_(j!=i) abs(M[i,j])*w[j]/D[i] < 1
abs(M^-1 r)[i] <= w[i]*max_j(abs(r[j])/D[j])/(1-q).
```

Strict weighted diagonal dominance proves nonsingularity independently of a
selected RHS. Both direction-specific proofs must pass. `FreshProof` privately
owns the ordered original sparse matrix; its row ordering and directional
weights live inside the enclosing session. Numerical row/column scaling and
proof weights have separate roles. There is no externally importable proof,
mutable configuration setter or transferable cache. Requests select their
direction's weights and cannot substitute a different basis/scaling/policy.
Replacement must prove the actual candidate basis before committing its state;
new changing-basis work belongs to ticket 43.

For numerical scaling `N=R B D`, normal requests solve `N y=R b` and map
`x=D y`; transpose requests solve `N^T y=D b` and map `x=R y`.
For proof ordering `C=P B`, normal RHSs become `P b` with unchanged solution
coordinates; transpose RHSs stay fixed and `P^T` maps ordered solution/error
coordinates back. The retained comparison checker applies the owned weights
without restarting the ordering/weight search.

Every answer separately needs original supplied-system relative forward error
`||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise backward error
`<= 1e-12`, including tighter valid caller limits. The retained configuration
accepts backward limits in `[0,1e-12]` and forward limits in `(0,1e-10]`;
a zero forward limit is invalid configuration, not silently relaxed.
Witness defect, numerical
answer mapping and permitted primary-RHS rounding must be enclosed in the
original equations. A small residual, generating vector, alternative f64 solve
or fresh energy proof cannot authorize readiness or an operational answer.
Failed requests preserve the initialized basis and allow later continuation.

Arithmetic remains IEEE binary64 nearest rounding, gradual underflow, correct
FMA/adjacent-float operations and no fast-math reassociation. Coefficients and
witness/correction RHSs retain strict finite reversible transforms. Only the
opt-in primary-RHS path may round finite tiny/subnormal values, subject to the
unchanged original-equation enclosure. Out-of-range answers, unsafe transforms,
singular/near-singular cases, inaccurate small-residual candidates and exhausted
or zero budgets retain explicit refusals.

## Conditional source input confidence

Nominal supplied-bit accuracy, generating-vector discrepancy and RHS-generation
rounding are different quantities. Neither fixture generation nor nominal
readiness supplies an import-error model. [The retained input contract](input-uncertainty-contract.md)
remains conditional: Unknown is Unavailable; Fixed is a caller assertion that
the real system equals the supplied bits. Missing input assumptions do not
discard an otherwise justified nominal answer.

A Box declares absolute nonnegative finite coefficient radii `E` in original
`B` coordinates, including structural zeros, and RHS radii `d` in the requested
system's coordinates. Transpose requests use `E^T`. With nominal solution
enclosure `e`, the comparison bound applied to `E*w` must prove weighted
perturbation contraction `beta<1`, hence nonsingularity throughout the box.
Applying it to `d+E*(abs(x)+e)` and dividing outward by `1-beta` encloses
variation; adding `e` encloses every perturbed solution around the answer.
The transpose uses the transposed radii and appropriate proof permutation.
Valid unproved boxes remain Unsupported, invalid declarations Invalid, and
valid declarations without a nominal answer Unavailable. No energy/signed box
claim follows from nominal research support. The exact whole-box mathematics
and transpose mappings are checked in the retained baseline replay.

## Finite combined work and storage

Let `n` be dimension and `m` supplied nonzeros. Retained initialization considers
at most two proof orderings, 132 comparison checks and 128 weight passes. Each
check/pass costs `O(n+m)`; greedy ordering visits supplied entries and the
ordered sparse copy sorts column entries, costing at most `O(n+m log n)`.
Numerical initialization strictly transforms `m` coefficients and attempts at
most one LU, with no raw RHS solve. Original, scaled and proof sparse matrices,
ordering and weights retain `O(n+m)` payload apart from backend LU fill.
Construction temporaries are also `O(n+m)`; these are finite dimension/sparsity
derivations, not a new configurable byte-allocation cap on the old baseline.

Each request reuses the proof without initialization search. At most three
shared corrections, one fresh numerical attempt and `budget+4<=7` raw solves
cover the whole request, including failed attempts and fallback. The retained
[checking derivation](adopted-basis-lifecycle.md) bounds seven guarded answer
mapping checks, 22 residual/defect evaluations and 39 coefficient sweeps,
40 with optional input comparison. Transforms and vector checks cost `O(n)`
per bounded attempt. Input confidence adds at most two inverse-bound
applications, two visits per radius entry and fixed vector passes, with zero
numerical solves. Repeated requests receive their own bounded solve budget;
none may restart initialization or reset a single request's correction budget.

Only after initialization refusal with zero initial LU/raw work may the
separate diagnostic path use at most `budget+2<=5` raw solves, one initial LU
and one fresh attempt. It exposes no initialized session and is never appended
to the operational seven-attempt budget. Operational exact references and
exhaustive unit-RHS probing remain excluded.

Ticket 40's energy reservation `E=m*(bit_length(m)+16)+24*n+64` and ticket 41's
two-proposal ceiling `3*n+2*(E+32*m+80*n)`, no-fill cap `m` and live-payload
ceiling `128*m+512*n+64` stay research-only. Their failed/discarded work remains
charged in the frozen trace. New signed/energy construction, retained storage
and reuse costs are inapplicable under non-adoption. Sparse/proof payload is
distinct from possible quadratic backend fill and cubic factorization work;
backend-only fill/RSS and allocator overhead remain unavailable. Process RSS
includes backend, recorder and temporaries, and is not sparse session storage.

## Validation and frozen handoff

The [ticket-41 fixture](benchmarks/ordering-equilibration-fixtures-v1.json) and
[complete original trace](benchmarks/ordering-equilibration-v1-2026-11-13.txt.xz)
pin all supplied matrix/RHS bits, numerical/proof scaling, ordering, limits,
certificates, decisions, full failures, work counters and source/executable/
dependency/platform identities. Ticket 42 replays that exact protocol in
locked release mode, with one warm-up and two measured rounds sequentially.
Every non-timing record must match the predecessor, including additional cases.
The independent rational evaluator checks every returned answer, original
enclosure and completed research mapping; it uses neither generating vectors
nor numerical backend factors as authority.

An additional existing independent audit checks both readiness proofs for
every successful initialization, including those returning no answers, and
zero initialization raw solves, refused-session unavailability, reuse budgets
and owned sparse storage. A separate fresh `adopted-lifecycle-v1` execution
checks the unchanged selected baseline's independent normal/transpose requests,
strict/rounded mappings, zero/tight limits, failed-request continuation and
conditional boxes. This validates retention; it adopts no new lifecycle policy.
Existing corruption/budget regressions are reused at their established seams;
this documentation/evidence-only branch introduces no new behavioral test seam.

The [frozen handoff inventory](benchmarks/reusable-readiness-inventory-v1.json)
identifies the exact selected policy source, immutable predecessor input and
outcome inventories, and these fresh validation captures. It is the ticket
43/44 handoff, including the retained baseline after non-adoption. Relative to
ticket 39 there are **no changes** in operational acceptance, arithmetic,
transformations, representations, limits or supported requests, so no historical
independent case is affected by a policy change. All retained cases are still
replayed; research differences and failures remain visible rather than being
renamed as baseline support.

Complete counts, initialization audit, provenance, operational construction/
reuse phase observations, recorder/reference boundaries, validation commands
and two-axis review are in the [validation record](benchmarks/reusable-readiness-validation-v1-2026-11-13.txt).
The actual fresh traces and exact reference output are linked by the handoff
inventory. No fixture regeneration is used to validate retention.

Ticket 43 may validate the selected policy through basis changes; ticket 44
independently challenges the frozen contract. This negative readiness result
grants neither general sparse breadth nor LP-engine planning permission;
ticket 45 owns the later gate reassessment.


## Validation result

All 621 accepted initializations have both supplied-bit comparison proofs;
30 returned no answer. All 654 initialization refusals expose no session.
The 8,718 requests and two inaccurate controls preserve every predecessor
non-timing record, with zero inaccurate support, invalid bounds or indeterminate
references. Each round has 1,120 operational answers, 118 failed requests and
1,668 unavailable requests. The exact baseline lifecycle/box audit also passes.
The handoff inventory records complete research and representability partitions.

Validation passes 113 Rust tests and 59 Python tests, with 73 unrelated
historical-capture tests explicitly skipped. All seven retained-baseline evidence
tests and all seven ticket-41 regressions execute. Typechecking, rustfmt, Clippy,
archive/source/executable/input-digest integrity, local links and diff checks
pass; Clippy retains the existing unused `Infeasible` warning.

## Standards

No findings. The independent reviewer checked tracker conventions, glossary/ADR
vocabulary, local links, 109 source/history/capture hashes and the frozen input
inventory. No documented breaches or applicable baseline code smells.

## Spec

No findings. The independent reviewer verified the negative-predecessor scope,
retained contract, concrete blocker, confidence semantics and frozen handoff,
and reran the initialization audit against the fresh compressed capture.
Review fixed point: `0a84e8156aedbd00d2004c105dea07fd1d2a15ef`, scoped staged review
before commit. Totals: Standards 0 findings; Spec 0 findings.
