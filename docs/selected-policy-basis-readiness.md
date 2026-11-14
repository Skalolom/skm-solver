# Selected policy basis readiness — selected-readiness-retained-v1

Ticket 48 completes its **no-successor branch**. Retain the explicit opt-in
`BoundedPolicy::adopted()`, `combined-comparison-rounded-v1`, with **zero
operational additions and zero losses**. [Ticket 47's independent challenge](signed-lu-defect-independent-challenge.md)
rejects general adoption of the LU-defect research candidate and explicitly
selects this branch. No new signed session, proof cache, numerical recovery or
source-confidence guarantee is justified. Historical `Default` and `revised()`
retain their separate identities. Faer 0.24.4 remains provisional, eta cap 8
experimental, and LP-engine planning blocked. The parent specification and
ADRs 0003/0008 are unchanged.

## Selection and remaining readiness restrictions

The challenged candidate is `sparse-lu-defect-componentwise-v1`; its research
union is `combined-comparison-rounded-energy-ordered-lu-defect-v1`. The union
still declines **206 accurate retained candidates**. Actual original-coordinate
graded width-1 n256/n512 inputs remain exclusions even when contraction is
below `6e-12`. Independently permuted width-3 n128 and nonnormal n96 research
successes are preserved, alongside independent natural n129 band declines,
subnormal nonfinite-majorant refusals and all historical unsuccessful outcomes.
Standalone LU certification also loses 232 earlier research successes.
Neither successful diagnostic candidates nor a finite family theorem establish
general sparse revised-simplex readiness.

Relative to the challenged candidate, **none of its research proof factorization,
defect enclosure, triangular majorants, union selection, work caps or retained
research state is installed**. Its standalone and union results remain under
their original identities and immutable captures. There is no signed readiness
construction or reuse cost to claim. Relative to the operational baseline,
acceptance, arithmetic, mappings, configuration, representations, confidence and
budgets change by **zero**. No historical independent case is affected by a
policy change; nevertheless the entire retained supplied-bit corpus is replayed.

The selected baseline requires sufficient weighted absolute-comparison proofs
in **both** directions. It cannot initialize arbitrary nonsingular signed bases:
cancellation, ordinary independent permutations, nonnormal/indefinite and
orthogonal structures can defeat its finite ordering/weight search. Grading
can make original-coordinate bounds unusable. Tiny/subnormal transformations,
near-singularity and out-of-range answers keep explicit failure paths.
Historical interval fill/width restrictions, energy/ordering failures and LU
majorant failures remain evidence about their distinct research policies;
they are not newly adopted baseline mechanisms.

The unresolved architectural choice is a stronger signed inverse-action
verifier with useful original-coordinate componentwise bounds and a complete
resource contract, or an explicit revision of the certification interface/domain.
This ticket authorizes neither choice and assumes no narrower LP domain.

## Frozen retained session contract

The [retained readiness theorem and complete contract](reusable-basis-readiness.md)
remain normative, supplemented by the [frozen handoff inventory](benchmarks/selected-readiness-inventory-v1.json).
`BoundedBasis::factor` owns the actual supplied original sparse columns, scaling,
checked policy, numerical basis and private `FreshProof`. Before any RHS it
strictly transforms coefficients, proves both directed comparison conditions
and attempts at most one numerical LU, with **zero raw RHS solves**. Refusal
returns diagnostics without a usable session. No proof or mutable configuration
can be substituted independently of that owned state.

For proof ordering `C=P B`, each `M=C` or `C^T` has positive weights `w`,
downward-enclosed `D[i]=abs(M[i,i])*w[i]` and upward-enclosed

```
q = max_i sum_(j!=i) abs(M[i,j])*w[j]/D[i] < 1
abs(M^-1 r)[i] <= w[i]*max_j(abs(r[j])/D[j])/(1-q).
```

Strict weighted diagonal dominance proves nonsingularity independently of an
RHS. Both proofs must pass, including for sessions whose later requests all
fail. Requests reuse the accepted ordering/weights without repeating proof
search. Initialization does not promise every later RHS is transformable,
representable or acceptable. Failed requests preserve the usable basis for
later continuation. Actual basis changes remain ticket 49's validation boundary.

Numerical scaling `N=R B D` maps normal requests to `N y=R b`, `x=D y`, and
transpose requests to `N^T y=D b`, `x=R y`. Proof ordering maps normal RHSs by
`P` and transpose solution/error coordinates by `P^T`. Proof weights and
numerical scales serve separate purposes. Every answer separately needs
original supplied-system relative forward error
`||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise backward error
`<= 1e-12`, including tighter valid caller limits. Backward limits in
`[0,1e-12]` are valid; forward limits in `(0,1e-10]` are valid and zero forward
is invalid configuration. No limit is silently loosened.

Arithmetic remains IEEE binary64 nearest rounding, gradual underflow, correct
FMA/adjacent-float operations and no reassociation. Coefficient, witness and
correction transforms remain finite and strictly reversible. Only the opt-in
primary-RHS transform may round finite tiny/subnormal inputs; the unchanged
original-equation enclosure must account for that loss and for witness and
answer mapping defects. A small residual or generating vector supplies no
readiness or accuracy authority.

Nominal supplied-bit accuracy remains separate from source input confidence.
Unknown is Unavailable; Fixed is a caller assertion. A Box declares finite
nonnegative original-coordinate coefficient radii (including structural zeros)
and directed RHS radii. A supported whole box additionally needs comparison
perturbation contraction below one, nonsingularity throughout the box, and an
outward variation enclosure including nominal error. Transpose uses transposed
coefficient radii and the owned proof mappings. Valid unproved boxes remain
Unsupported, invalid declarations Invalid, and valid declarations without an
answer Unavailable. Nominal readiness adds no box guarantee.

## Complete-operation budgets and storage

With dimension `n` and supplied nonzeros `m`, initialization permits at most two
proof orderings, 132 checks and 128 weight passes, each check/pass `O(n+m)`.
Sparse ordering/copy work costs at most `O(n+m log n)`. It strictly transforms
`m` coefficients and attempts one numerical LU, without RHS solves. Original,
scaled and ordered proof sparse copies, permutations, weights and construction
temporaries use `O(n+m)` payload apart from backend LU fill. These are finite
derivations, not a new configurable byte-allocation cap.

Each request has at most **three shared corrections, one numerical fresh
factorization attempt and `budget+4 <= 7` total raw solves**, including failed
transformations, checking, fallback and discarded work. Proof reuse and retry
cannot reset that request's budget. Separate later requests receive their own
bounded budgets. The retained checking derivation bounds seven guarded mapping
checks, 22 residual/defect evaluations and 39 coefficient sweeps (40 with input
comparison); bounded vector transformations cost `O(n)` per attempt. Confidence
adds at most two inverse-bound applications, two visits per radius entry and
fixed vector passes, with zero numerical solves.

Only after initialization refusal with zero initial LU/raw work may the separate
diagnostic path use `budget+2 <= 5` raw solves, one initial LU and one fresh
attempt. It exposes no session and is never appended to an operational request's
seven-solve budget. Exact references, cached offline factors and exhaustive
unit-RHS probing are excluded from operational acceptance.

Backend fill can be quadratic and factorization work cubic; backend-only fill,
allocator overhead and isolated backend memory remain unavailable. Captured
process RSS includes recorder and temporaries. Research proof reservations and
Python reference costs are separate from retained sparse/proof session storage.

## Reproducible validation and handoff

Fresh sequential locked-release ordering and retained-baseline lifecycle runs
use the original supplied binary64 inputs, one warm-up and two measured rounds.
The full ordering transcript matches the predecessor in every non-timing field,
including decisions, candidates, certificates, failures and counters. Independent
rational mathematics checks original-system answers, bounds and mappings;
generating vectors and numerical factors are not reference authority. Both
directional readiness proofs are independently checked for every accepted
initialization, including sessions returning no answer. Refusals expose no state.

The old exact-metadata guard correctly refuses the fresh ordering capture's
seven added research source entries. It is **not changed or re-frozen**. The
separate provenance-extension check verifies all 96 old source identities,
all seven additions against tickets 46/47, all 103 current source hashes, the
same actual release executable/dependencies/platform/build identity, the entire
non-timing transcript and the full 425-entry actual-input inventory. No removed
or changed historical source is allowed. The historical archived audit still
passes its original guard. All mathematical checks run unchanged after this
explicit extension check. The initial refusal and exact reproduction program
are retained in the [validation record](benchmarks/selected-readiness-validation-v1-2026-11-14.txt).

The new inventory freezes the actual basis/configuration/RHS identities, source,
executable, dependency, platform, contract, complete new captures/reference
outputs and immutable predecessor artifacts for **tickets 49 and 50**. It
preserves ticket 47's full LU-defect challenge and ticket 42's complete contract;
neither research support nor readiness is renamed. The lifecycle replay here
checks retention and confidence; ticket 49 still owns its own basis-change verdict.
Ticket 50 independently challenges this frozen target; any later correction
needs a distinct identity and affected-case replay. Ticket 51 alone owns the
subsequent planning reassessment.

## Validation result

All **621 accepted initializations** have both supplied-bit comparison proofs;
**30** subsequently return no answer. All **654 initialization refusals** expose
no usable session. The 425 distinct configurations and 2,906 requests per round
are identical across all three rounds: **1,275 initializations, 8,718 requests
and two inaccurate controls** remain visible. Each round preserves 1,120
operational answers, 118 failed requests and 1,668 unavailable requests, with
zero inaccurate support, invalid bounds or indeterminate references. Unknown
source confidence remains Unavailable on every ordering request.

Per round the retained 2,698-request cohort preserves 928 operational successes,
1,349 accurate diagnostic declines, 175 inaccurate diagnostic declines, 80 absent
candidates with exact representable points, 38 absent candidates with exact
points outside binary64, and 128 singular cases. The 208 additional requests
preserve 192 operational successes and 16 accurate diagnostic declines. Of the
38 out-of-range exact points, 36 prove approximate representability impossible
at the configured limits; **two remain unresolved**. Neither exact range overflow
alone nor an unavailable answer is relabelled as impossibility.

The fresh lifecycle audit covers 996 sessions / 31,488 events across the selected
Combined and historical Selected modes. It independently verifies 19,353 returned
answers, 13,620 intermediate enclosures and whole-box theorems; 8,046 supplementary
corners do not replace the whole-box proof. Per round Combined retains 160
accepted / six refused factorizations, 376 accepted / ten rejected replacements,
and 3,454 accepted / 1,170 failed / 72 unavailable requests. Its source-confidence
counts are 1,806 Supported, 2,542 Unavailable, 268 Invalid and 80 Unsupported.
These are request/declaration observations, not solved LP counts or a new
lifecycle adoption. Complete partitions and phase costs are frozen in the inventory.

The strict ticket-47 verification recomputes all 2,908 retained records and 90
independent requests, including full proofs, refusals, work and summaries.
All 2,586 completed bound vectors remain independently valid; zero inaccurate
support and the 206 accurate full-union declines preserve the rejection decision.

Validation passes 113 Rust tests and 71 enabled Python tests, with 73 existing
historical-capture-dependent skips explicitly reported. All seven baseline
lifecycle evidence tests and all seven ordering regressions execute. Typechecking,
rustfmt and Clippy pass; the existing unused `Infeasible` warning remains.

## Standards

Independent review found no documented-standard violations or baseline code
smells. Glossary vocabulary, tracker conventions and ADRs 0003/0005/0008 are
preserved. All 138 source, historical-artifact and compressed/decoded capture
identities match, and publication links resolve. The complete provenance
extension precedes unchanged mathematics. Total: **0 hard violations and
0 judgment findings**; no worst issue.

## Spec

Independent review found **0 findings**: no missing/partial requirements, scope
creep or incorrect implementation. Ticket 47 explicitly justifies the no-successor
branch. The reviewer independently checked all frozen hashes, actual-input
identities, the full ordering mathematical audit, accepted-initialization
directional proofs and resource/storage checks against the fresh archived
capture. The retained target and exclusions satisfy ticket 48's handoff without
adopting rejected research mechanisms. No worst issue.

Review fixed point: `864e775bd226310fcbb1e36d32a742b9f504ad2a`, scoped staged
review before commit. Separate fresh-context Standards and Spec agents; unrelated
user staging excluded. Totals: Standards **0**, Spec **0**.
