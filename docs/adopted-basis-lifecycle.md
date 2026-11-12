# Adopted basis lifecycle — combined-comparison-rounded-v1

Adopt **`BoundedPolicy::adopted()`**, identity **`combined-comparison-rounded-v1`**,
as an explicit opt-in numerical policy. It retains ticket 23's selected
comparison readiness, original-equation accuracy enclosure and ticket 20's
zero-witness treatment, and enables ticket 25's `rounded-primary-v1` treatment.
Do not adopt ticket 24's `signed-schulz-v1`: its dense, dimension-limited fresh
experiment does not justify lifecycle readiness or input-confidence bounds.
`Default` and `revised()` retain their historical behavior. Keep faer
provisionally, experimental eta cap 8, and the LP-engine planning gate blocked.
Tickets 28 and 29 still own the independent challenge and planning reassessment.

## Selected contract

Operational arithmetic remains f64. A basis must have verified comparison
contractions in both directions, possibly after a deterministic row ordering
and positive weight search. Each returned answer additionally needs an
original-coordinate relative forward enclosure <= `1e-10` and normwise backward
bound <= `1e-12`, respecting both configured tighter limits. Relative error is
`||x-x_exact||inf / max(1,||x_exact||inf)`. Neither a small residual, an estimator,
a known generating vector nor an offline reference can grant acceptance.

Strict coefficient transformations, guarded answer mapping, arbitrary-witness
original-equation verification and transactional updates remain unchanged.
Only finite underflow rounding of the **primary computational RHS** is newly
permitted. Its loss stays inside the complete original-equation defect; the
supplied equations and caller uncertainty radii stay intact. Witness/correction
RHSs remain strict. A failed witness is recorded and may be replaced by zero
only if the full enclosure proves the requested limits. Failed witnesses are
never applied as corrections. Overflow, unsafe coefficients, unavailable primary
answers, stagnation and insufficient enclosures remain explicit refusals.

As in tickets 21 and 25, the comparison theorem bounds the defect of any
candidate and any witness using the supplied basis bits. It makes no accuracy
assumption about the LU or eta answer. Thus the new primary treatment remains
valid after eta updates: an answer is accepted only through the same original
system theorem. Numerical recovery retries the original caller RHS and
direction on the same actual basis; it does not substitute another problem.

Required arithmetic assumptions remain IEEE binary64 round-to-nearest, gradual
underflow, correct FMA and adjacent-float operations, and no fast-math
reassociation. The comparison proof remains sufficient rather than necessary;
saddles, reflections, rotations and other benign bases can still be unsupported.
This adoption does not make the historical condition estimator reliable or
establish universal availability for subnormal requests.

Unknown input assumptions produce Unavailable confidence even for a supported
nominal answer. Fixed is the caller's assertion of exact supplied inputs. Boxes
retain radii at the original coefficient positions and RHS coordinates;
transpose transposes coefficient uncertainty only. The retained comparison
inverse bound verifies box nonsingularity, variation and combined enclosures
where supported. Invalid and Unsupported declarations stay separate from
nominal solving; absence of input assumptions alone never rejects an answer.
The signed experiment supplies no inverse bounds to this path.

## Lifecycle and independent evidence

`--basis-adopted-lifecycle-probe` emits deterministic study **`adopted-lifecycle-v1`**.
It reuses the existing lifecycle recorder and numerical boundaries, with one
narrow addition for comparing an identical explicit RHS to a fresh basis.
The recorder owns supplied columns independently of numerical storage. On a
successful replacement it assembles the next actual basis from those columns;
on failure it retains the previous basis. Candidate certificates commit with
the numerical representation. Failed solves preserve usable columns,
certificates and eta state; successful fresh recovery resets the eta chain.

The 38-case corpus includes the previous 27 lifecycle families, eight tiny-RHS
chains, cancellation-rich cyclic equations and retained saddle/reflection
refusals. Both directions, ordering changes, repeated eta updates, caps 1 and
8, scheduled refactorization, pivot recovery, eta overflow recovery, singular
and lossy candidate rollback, continuation, strong scaling, ill conditioning,
zero/tighter budgets and inaccurate small-residual diagnostics remain visible.
Each tiny chain makes isolated/mixed/nearby/zero requests after initialization
and every replacement, including an exact singular candidate and subsequent
valid continuation. Known-vector and explicit tiny-RHS checkpoints compare
only identical actual matrices, RHS bits, direction, scaling and input model.

Three rounds include one warm-up and two measured repeats; policy execution
order reverses in the middle round. The selected ticket-23 policy and combined
policy receive identical inputs. The [fixture](benchmarks/adopted-lifecycle-fixtures-v1.json)
pins actual input digests, outcomes, execution order and every non-timing
session record, including complete errors, declined candidates, witnesses,
residual RHS bits, proof mappings, failed transforms, checking work and storage.
It also pins the ticket-23 historical evidence inventory and tickets 24/25's
fixtures and adoption reports. Historical artifacts and the parent spec are
preserved.

The [independent evaluator](../scripts/evaluate_adopted_lifecycle.py) reconstructs
accepted bases from supplied columns, verifies state transitions and both
comparison certificates against the actual basis, and checks all returned
answers in original coordinates. Small systems use exact rational point
references; larger systems use independently verified original-equation
enclosures. Singular, outside-f64 and unavailable point references remain
explicit. Supplied-system, generating-vector and RHS-generation errors are
reported separately. A reference outside f64 range alone is not classified as
proof that no finite candidate can meet the limits; representability uses the
ticket-25 sufficient lattice bounds or reports Unresolved.

Every combined intermediate enclosure, including declined candidates, is
checked independently. The verifier reconstructs the actual compensated/FMA
witness RHS bits, validates primary/answer transformation mappings, and audits
whole-box inverse and variation bounds. The tests reject missing, duplicate,
truncated and corrupted evidence, exceeded work, wrong-basis certificates,
false answers and invalid bounds. Direct mathematical corruption regressions
also run independently of the frozen transcript hashes.

## Bounds and observed results

For shared correction budget `0 <= R <= 3`, the **whole operation** permits at
most two primary attempts and `R+2` witness attempts: `R+4 <= 7` attempted raw
solves, including failed transforms and failed witnesses. At most one numerical
fresh-factorization attempt occurs. It reuses the accepted certificate, without
resetting correction or checking budgets. Initialization uses zero raw solves;
a replacement uses at most one.

At most `R+2 <= 5` original enclosure attempts occur. Seven raw attempts imply
at most seven guarded mapping checks and twelve **ordinary compensated residual
computations** (five ordinary metrics attempts plus seven mapping metrics).
The five enclosure attempts additionally charge ten rigorous residual/defect
passes, five comparison-construction passes and five backward-norm passes.
Thus the combined checking bound is **22 residual/defect evaluations**, or
**39 original-coefficient sweeps** including seven mapping-uncertainty
propagation passes and the enclosure comparison/norm work. Early failures
are conservatively charged the entire attempted pass. The evaluator derives
and verifies these bounds from primary, witness, correction, mapping and
enclosure-attempt evidence; a regression exercises their shared maxima and
rejects a sixth enclosure attempt. These bounds exclude the separately
bounded input-box radius work and scaled numerical checks below.

There are at most seven underlying numerical solve/check attempts and seven n-component RHS and
answer transformations. At most two primary transforms can take the new
rounding path. Basis proof search, only on factor/replacement operations, has
at most two orderings, 132 comparison checks and 128 weight passes. Input
diagnostics add at most one comparison, two inverse bounds and twice the
declared radius nonzero count in coefficient visits, with no raw solves.
Consequently nominal plus input-confidence checking uses at most
`40*nnz(B) + 2*nnz(radius)` coefficient visits per request, in addition to
the separately bounded seven scaled numerical solve/check attempts and vector
mapping work. The audit verifies the combined forty-pass bound as well.
These bounds include failed work across all adopted features.

Sparse original/scaled basis storage and eta payload are retained separately.
An eta chain has at most `cap-1` n-component update columns. Certificate storage
is sparse O(nnz+n); experimental trace vectors use O((R+2)n) text, plus at most
2n primary-rounding and 7n answer-rounding records per operation. The capture
reports reserved sparse bytes and eta payload; it does not claim to measure
faer allocator internals. These are finite work/storage bounds, not time limits.

The complete replay contains **31,488 operations, 996 sessions and 19,353
returned answers**. All returned answers pass independent checks. There are
1,536 identical-request representation comparisons, including refused pairs,
and 8,046 exact input-box corner checks. All 13,620 intermediate combined
enclosures are independently checked. Six diagnostic candidates independently
retain inaccurate-small-residual classification outside operational acceptance.

| Measured solves | Selected baseline | Combined policy |
| --- | ---: | ---: |
| Supported | 5,994 | 6,908 |
| Numerical failure | 3,254 | 2,340 |
| No accepted basis | 144 | 144 |

The combined policy adds **914 supported measured requests** (457 per round)
and loses none. Counts include repeated input-declaration variants and fresh
checkpoints, rather than distinct equations. Repeated accepted updates,
refactorization, rollback and continuation retain this availability change.
Retained cyclic witness solves stay available; signed-family refusals remain.

Maximum independently computed supplied-system point error is
`3.552714e-15`, large-system error bound `1.132449e-14` and backward error
`8.302537e-16`. The larger generating-vector discrepancy (`4.357352e-6`) and
RHS-generation errors remain visible separately and cannot grant acceptance.
Observed work reaches the full seven raw attempts and three shared corrections,
with one fresh attempt. Initialization/replacement maxima are zero/one raw
attempts; no solve performs a new readiness proof search.
Across the complete capture, totals include 65,526 attempted raw solves, 822
corrections, 8,817 numerical fresh attempts, 19,626 proof checks and 4,746
guarded mapping checks. Maximum reserved original/scaled sparse bytes are
90,112/57,632; maximum eta payload is 57,344 bytes. Failed work contributes
to the same totals and bounds as successful work.

The [raw capture](benchmarks/adopted-lifecycle-v1-2026-11-12.txt.gz) includes
source/executable digests, locked build, toolchain/platform/environment metadata
and exact-child resource observations. The [reference report](benchmarks/adopted-lifecycle-reference-v1-2026-11-12.txt.gz)
reports operational phase costs, input checking, failed work, storage, reference
checking and refusal classifications separately. Timings include recorder
serialization, overlap between nested phases, and short repeats; they do not
establish a solver speedup or permit summing overlapping phase medians.

## Reproduction and validation

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/adopted.txt --adopted-lifecycle
python3 -B scripts/evaluate_adopted_lifecycle.py /tmp/adopted.txt > /tmp/adopted-reference.txt
ADOPTED_EVIDENCE=/tmp/adopted.txt python3 -B -m unittest discover -s scripts -p test_adopted_lifecycle.py
cargo test --locked
cargo check --locked
cargo fmt --check
cargo clippy --locked --all-targets
```

The evaluator requires the source checkout matching the capture. Fixture
creation is a separate explicit offline `--freeze` action; operational code
never reads fixtures or references. A recorder exit of zero means capture
completion, not universal numerical success. The focused API regression covers
the combined policy with caps 1/8, zero corrections, both directions, failed
replacements, failed requests, confidence separation and continued solving.
See the [validation record](benchmarks/adopted-lifecycle-validation-v1-2026-11-12.txt)
for final checks and the two-axis review.
