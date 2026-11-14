# Selected policy through basis changes — selected-changing-basis-retained-v1

Ticket 49 completes its **retained-baseline branch**. Ticket 47 rejected general
adoption of the LU-defect research candidate; [ticket 48](selected-policy-basis-readiness.md)
froze the unchanged explicit opt-in `BoundedPolicy::adopted()`,
`combined-comparison-rounded-v1`. Fresh changing-basis evidence validates that
target with **zero operational additions, losses or numerical corrections**.
No research certificate, signed session, cache or new confidence guarantee is
integrated. Historical `Default` and `revised()` remain distinct.

The [inventory](benchmarks/selected-changing-basis-inventory-v1.json) binds this
result to ticket 48's exact target, all 103 current source identities, the actual
release executable, immutable input/outcome fixture, and complete new captures.
The [validation record](benchmarks/selected-changing-basis-validation-v1-2026-11-14.txt)
contains commands and the complete provenance/inventory reproduction program.
Neither historical artifacts nor evaluators are changed or re-frozen.

## Actual basis ownership and transaction boundary

The [readiness contract](reusable-basis-readiness.md) and
[retained lifecycle contract](selected-policy-basis-lifecycle.md) remain
normative. Initialization owns the original sparse columns, scaling, checked
policy, numerical factors and private proof/mapping state. It proves both
normal and transpose weighted comparison conditions before any RHS, with zero
raw solves and at most one numerical LU attempt. Refusal exposes no usable
session; readiness does not promise an answer for every RHS.

`replace_sparse_column` constructs the actual candidate from the supplied
sparse column, strictly transforms its coefficients and builds both directional
proofs once before numerical updating. Accepted eta or fresh-factor paths
commit the original columns, proofs/mappings, numerical factors and eta state
together. Rejection preserves the preceding usable basis and chain. A failed
request also preserves that state. Successful numerical recovery may reset the
chain on the same actual basis, reusing its proof without a readiness search.

For proof ordering `C=P B`, normal RHSs map through `P`; transpose solution and
error coordinates return through `P^T`. Numerical scaling `N=R B D` maps normal
RHS/answer through `R`/`D` and transpose through `D`/`R`. Proof weights are
separate from numerical scales. The evaluator reconstructs every accepted
actual basis from its previous columns and supplied replacement, then checks
both directional proofs, including stored bases with no returned answer.
Rollback, continuation and fresh comparisons use the actual supplied bits.

## Accuracy, confidence and complete-operation limits

Every returned answer independently satisfies original supplied-system relative
forward error `||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise
backward error `<= 1e-12`, respecting tighter valid limits. Backward zero is
valid; forward zero is invalid configuration. All intermediate enclosures and
guarded mappings are checked. IEEE binary64 nearest rounding, gradual
underflow, correct FMA/adjacent-float operations and no reassociation remain
assumptions. Coefficient, witness and correction transformations remain finite
and strictly reversible. Only the opt-in primary-RHS path permits guarded tiny
rounding, charged to the original-equation enclosure.

Nominal supplied-bit accuracy remains separate from source confidence and
generating-vector discrepancy. Unknown remains Unavailable; Fixed is a caller
assertion. Boxes use finite nonnegative original-coordinate coefficient and RHS
radii, including structural zeros. Supported boxes require a whole-box
nonsingularity/contraction proof and outward variation plus nominal error
bounds, with the transposed radii and owned mappings for transpose requests.
Invalid declarations, valid unproved boxes and valid declarations without an
answer remain Invalid, Unsupported and Unavailable respectively. Supplementary
corner checks do not replace the whole-box theorem.

Initialization and each replacement permit at most two proof orderings, 132
checks and 128 weight passes. Each check/pass costs `O(n+m)`; sparse ordering
and copies cost at most `O(n+m log n)` for dimension `n` and supplied nonzeros
`m`. A replacement permits one raw solve and one fresh numerical factorization
attempt in total, including discarded eta work and fallback. It cannot rebuild
its proof or restart that numerical allowance on fallback.

Each request permits three shared corrections, one numerical fresh attempt and
`budget+4 <= 7` raw attempts over the complete operation. Failed transforms,
witnesses, checks and recovery consume the same budget. Readiness reuse adds no
proof search. Seven guarded mapping checks, 22 residual/defect evaluations and
39 coefficient sweeps (40 with input comparison) bound checking; bounded vector
transforms cost `O(n)`. Confidence adds at most two inverse-bound applications,
two visits per radius entry and fixed vector passes, without numerical solves.
Separate subsequent requests have their own bounded budgets.

The separate at-most-five-solve initialization-refusal diagnostic is permitted
only after zero initial LU/raw work, exposes no session and cannot extend an
operational request. The six inaccurate-small-residual lifecycle controls use
their separate at-most-two-solve diagnostic. Exact references and exhaustive
probing remain offline, with no operational acceptance authority.

Original/scaled/proof sparse payload, weights, mappings and candidate temporaries
use `O(n+m)` storage apart from backend LU. Eta payload holds at most `cap-1`
columns of length `n`. These are derived bounds, not a new byte cap. Backend
fill can be quadratic and factorization work cubic; backend-only fill/memory,
allocator overhead and isolated proof capacity remain unavailable. Process RSS
includes recorder and temporaries. New research-session costs are inapplicable.

## Fresh complete lifecycle result

The unchanged `adopted-lifecycle-v1` locked-release protocol runs sequentially
with faer `Par::Seq`, one warm-up and two measured rounds, reversing historical
mode order in the middle round. Its 38 cases include long chains, cap-triggered
refactorization, pivot/eta-overflow recovery, changed proof ordering, strong
scaling, singular/lossy replacement rejection, failed requests and subsequent
continuation. Tiny requests follow initialization and every replacement.

The [raw trace](benchmarks/selected-changing-basis-v1-2026-11-14.txt.xz) retains
all actual columns, RHSs, revisions, declarations, decisions, failures,
intermediate candidates, bounds, work, storage and build/platform provenance.
The [independent audit](benchmarks/selected-changing-basis-reference-v1-2026-11-14.txt.gz)
checks exact small-system points and independently justified large-system
enclosures from supplied bits, without treating backend factors or generating
vectors as reference authority. All fixed non-timing records match the
immutable fixture and every stable ticket-48 lifecycle audit field matches.

All **31,488 operations in 996 sessions**, **19,353 answers**, **13,620
intermediate enclosures**, **1,536 identical updated/fresh pairs** and **8,046
supplementary box corners** pass. Pairs include 1,269 jointly accepted and 267
jointly failed requests. Each pair has identical actual basis/RHS/direction,
configuration and declarations; internal numerical choices need not coincide.
No inaccurate supported answer, invalid bound or stale usable state is found.
Totals include both historical modes and all three rounds.

| Operations per round | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Combined initialization | 160 | 6 | 0 |
| Combined replacement | 376 | 10 | 0 |
| Combined request | 3,454 | 1,170 | 72 |
| Historical Selected initialization | 160 | 6 | 0 |
| Historical Selected replacement | 376 | 10 | 0 |
| Historical Selected request | 2,997 | 1,627 | 72 |

Combined is the retained adopted policy; Selected is the older strict-primary
policy. Their 457-answer per-round difference predates ticket 49. Combined
confidence per round remains 1,806 Supported, 2,542 Unavailable, 268 Invalid and
80 Unsupported. Complete failure, representability, reference, confidence and
trigger partitions remain in the audit and inventory; unresolved approximate
representability is not relabeled as impossibility.

Maximum supplied-system point error is `3.552714e-15`, independently justified
large-system forward bound `1.132449e-14`, and backward error `8.302537e-16`.
Generating-vector discrepancy `4.357352e-6` and RHS-generation point error
`5.457091e-8` remain distinct. Observed payload maxima are 90,112 original sparse
bytes, 57,632 scaled sparse bytes and 57,344 eta bytes, excluding proof/backend
storage as described above.

Source-matching verification checks all ticket-48 source/history/publication
pins, compressed and decoded captures, and ticket 47's frozen identity with its
transitive ticket-45 artifact pins. Fresh lifecycle metadata has the same
source and normalized build identity as ticket 48; the actual executable hash
also matches. No provenance extension or historical guard waiver is needed for
this lifecycle replay. All seven existing lifecycle evidence regressions run,
including direct mathematical corruption checks as well as inventory guards.

Per-operation numerical, proof, transformation, checking, confidence and storage
observations include failed/discarded work. Phase times overlap and must not be
added. Numerical capture runs before the offline evaluator and test load;
offline evaluation and focused tests overlap. These are validation observations,
not equivalent full/eta cost comparisons or whole-solver performance claims.

## Unchanged exclusions and handoff to tickets 50 and 51

The selected baseline still requires sufficient absolute-comparison readiness
in both directions. It cannot initialize arbitrary nonsingular signed bases.
Cancellation, independent permutations, nonnormal/indefinite/orthogonal
structures, original-coordinate grading and tiny/out-of-range mappings retain
explicit exclusions. The LU-defect research union still declines 206 accurate
retained candidates, including graded width-1 n256/n512 inputs. Its independent
permuted width-3 and nonnormal successes remain research evidence under their
original identities. Existing lifecycle successes through dimension 1024 do
not repair those readiness restrictions.

Relative to ticket 48, acceptance, arithmetic, representation, mappings/order,
transformations, work limits and confidence change by **zero**. Numerical
corrections and the integration-affected actual-case inventory are both `[]`.
`selected-changing-basis-retained-v1` identifies this validation, not a new
operational policy. Ticket 50 independently challenges the frozen ticket-48
target and this handoff. Any later correction needs a distinct identity and
every affected supplied basis/RHS/direction/configuration/declaration replay,
checking readiness, answer/intermediate bounds, mappings, rollback,
continuation, confidence and complete failed work before ticket 51 decides.

A stronger bounded signed inverse-action verifier with useful original-coordinate
componentwise bounds, or an explicit interface/domain revision, remains an
architectural decision. Retain provisional faer 0.24.4, experimental eta cap 8,
the parent specification and ADRs 0003/0008. LP-engine planning remains blocked;
ticket 51 alone owns reassessment. No speculative candidate integration, new
timing study, LP implementation, bindings or integer search follows here.

## Standards

No documented-standard violations or applicable heuristic smells. The independent
reviewer verified 245 source, predecessor and compressed/decoded capture hashes,
publication links, the embedded program and immutable fixture, reference-audit
equality and operation counts. Numerical/resource boundaries and retained
exclusions conform to ADRs 0003/0005/0008. Total: 0 hard violations, 0 judgment
findings; no worst issue.

## Spec

No missing/partial requirements, unrequested scope or incorrect implementation.
The independent reviewer reran the complete archived lifecycle mathematical
audit; all 20 stable fields match ticket 48 and this inventory, including actual
basis reconstruction, directional proofs, mappings, rollback/continuation,
bounds, confidence and whole-operation work/storage. Source, predecessor,
compressed/decoded capture, transitive research identity, executable/build and
embedded program checks pass. Total: 0 findings; no worst issue.

Review fixed point: `053dcb65addb825c803b6b6fa4222809b559b497`, scoped staged
precommit review by two separate fresh-context agents. Standards: 0 hard/0
judgment findings. Spec: 0 findings. Final verification passes 113 Rust and 71
enabled Python tests, with 73 explicit historical-capture-dependent skips;
all seven lifecycle evidence regressions execute. Typechecking, rustfmt and
Clippy pass with the existing unused `Infeasible` warning. Final artifact
integrity, publication links and diff checks pass.
