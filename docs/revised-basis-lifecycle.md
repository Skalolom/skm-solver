# Combined basis policy — revised-lifecycle-v1

The selected `BoundedPolicy::revised()` combines the justified results of
tickets 18–20 across the basis lifecycle. It accepts the retained benign and
order-sensitive bases, returns original-coordinate answer and conditional input
enclosures, and completes the cyclic witness cases. Numerical and diagnostic
failures remain explicit. This supports the next independent challenge and
readiness assessment in tickets 22 and 23; it does not establish LP feasibility,
unboundedness, optimality or readiness to plan the LP engine.

## Selected contract and adoption

The numerical system always uses the actual supplied f64 columns and RHS,
with fixed numerical scaling. Operational arithmetic remains IEEE f64 with
round-to-nearest, FMA remainders, gradual underflow and outward next-up/down
margins, without reassociation/fast-math. Forward error relative to
`max(1, ||exact supplied-system answer||inf)` must be <= 1e-10; original
backward error must be <= 1e-12. Configured tighter limits remain binding.
Known generating vectors and exact references never enter acceptance.

| Investigation | Selected decision |
| --- | --- |
| 18: broader readiness | Adopt the bounded two-ordering positive-weight proof at initialization and each candidate replacement. |
| 19: input uncertainty | Adopt Unknown, Fixed and caller-declared absolute coefficient/RHS boxes, independently of nominal acceptance. |
| 20: subnormal witnesses | Adopt zero-witness enclosure fallback after a failed numerical witness; keep primary transformations strict. |

The historical `BoundedPolicy::default()` remains available for replay and is
the Baseline comparator. The Revised constructor selects both adopted numerical
options. Both use the same `BoundedBasis` implementation and optional
`solve_with_input` interface. Historical artifacts, parent specification,
ADRs, faer 0.24.4 and the default experimental eta cap 8 remain unchanged.

Readiness tries the supplied row order and at most 32 weight proposals per
direction, then one greedy row ordering and the same bounded search. A proposal
is accepted only by the existing outward-rounded weighted strict diagonal
dominance check in **both** directions. Greedy ordering and weight proposals
are heuristics for finding a sufficient proof. No claim covers all nonsingular
matrices or every usable ordering. Proof failure is an explicit unsupported
readiness rejection, without inferring singularity.

The accepted proof caches the exact row permutation, proof matrix and weights.
Numerical LU, etas and request RHSs retain the original system and numerical
scaling. For ordered matrix P*A, the normal error proof uses P*b and x; the
transpose proof uses b and P*x. Witnesses follow x. Transpose component bounds
and weights are mapped back to original coordinates. These mappings are shared
with the ticket-18 fresh study rather than independently reimplemented.

Every numerical witness is arbitrary for the enclosure theorem: bound the
full original-equation defect `b-M*x-M*z`, apply the sufficient inverse bound,
then add `abs(z)`. If a witness solve fails, record its failed work and try z=0.
Return the primary answer only if this complete enclosure proves both limits;
never apply the failed witness or its zero replacement as a correction.
Original dot-product bounds retain product-remainder underflow and lost low
terms. Quantized answer mappings retain their existing original-coordinate
guard. Lossy coefficient/primary-RHS transforms, unrepresentable answers and
unrepresentable or insufficient enclosures still fail explicitly.

## Updates, recovery and input diagnostics

For each replacement, build the candidate from supplied original columns and
compute its proof once. A deterministic missing proof cannot be repaired by
a fresh LU, so it is rejected before numerical replacement work. A valid proof
is committed only with the accepted eta update or fresh candidate factorization.
Rejected replacements retain the previous columns, proof and eta state.
The historical comparator retains its former check/retry order.

Scheduled update-limit refactorization uses the identical accepted candidate.
Numerical solve recovery attempts one fresh factorization of the identical
scaled current basis, then retries the same RHS and direction with the shared
correction budget. The fresh representation is committed only after successful
answer acceptance. Failed requests retain the prior usable representation and
proof. The recorder independently assembles its accepted actual basis and
records initial/fresh attempts, primary and witness outcomes and decisions.

`solve_with_input` first performs the nominal solve independently of its
declaration, then assesses input confidence:

- Unknown: confidence Unavailable, including when the nominal answer succeeds.
- Fixed: the caller asserts exact real inputs equal to the supplied bits;
  input variation is zero and the combined enclosure is the nominal one.
- Box: the caller asserts `abs(Delta A)<=E`, `abs(Delta b)<=d`, with finite
  nonnegative absolute radii. E is in original A coordinates, including
  structural zeros. Transpose requests use E transpose.

Malformed declarations are Invalid; valid declarations without a nominal
answer are Unavailable. A valid box without a sufficient finite contraction
bound is Unsupported, while an accepted nominal answer remains usable.
These outcomes do not loosen the nominal error limits.

For an accepted answer x with nominal error enclosure e and original-coordinate
positive weights w, form `E*w` and `d+E*(abs(x)+e)` in the requested direction.
The cached proof's inverse comparison is applied in original coordinates:
normal forcing is permuted by P; transpose results are unpermuted by P transpose.
Thus a finite beta<1 bounds the weighted norm of every `M^-1*Delta M`, proving
nonsingularity over the entire declared real box. Applying the same comparison
to the forcing and dividing outward by 1-beta encloses input-induced variation;
adding e encloses every perturbed answer around the returned x. This reuses
one comparison for both inverse-bound applications, including reordered bases.

The demonstration's SmallBox radii use the hypothetical multiplier 2^-30 and
include one structural-zero radius where available. LargeBox uses multiplier
4; Invalid supplies a negative RHS radius. None of these constructs establishes
an import-error model or probability statement. Callers must justify their
real input assumptions. Generating-vector and RHS-generation errors remain
separate from both nominal accuracy and declared input variation.

## Explicit work bounds

| Operation | Maximum numerical work |
| --- | --- |
| Initialization | Zero raw solves; one initial factorization; one proof search. |
| Replacement | One raw entering-column solve; one numerical fresh-factorization attempt; one candidate proof search. |
| Request with R<=3 shared corrections | R+4<=7 attempted raw solves, including failed transforms/witnesses; one numerical fresh-factorization attempt. |
| Unknown/Fixed input assessment | Zero extra solves, comparisons or inverse-bound applications. |
| Box input assessment | Zero extra solves/refactors; at most one comparison, two inverse-bound applications and two visits per stored radius. |

Each proof search has at most two orderings, 132 directional comparison checks
and 128 weight-update passes. Request assessments reuse the cached basis proof;
each assessment additionally performs one directional comparison and enclosed
original-equation checks, at most R+2<=5 times per request. Answer-mapping guards
are bounded by attempted raw solves. Sparse passes and temporary/cached proof
storage are O(nnz+n), excluding LU fill, radius storage and harness fixtures.
No exact arithmetic, known-answer check or exhaustive unit probe is operational.

Observed Revised maxima are 0/1/7 raw solves for initialization/replacement/request,
three shared corrections and one numerical fresh attempt. Search maxima are
two orderings, 66 checks and 64 passes, including failed work. Input assessment
uses at most 4,114 coefficient visits, one comparison and two inverse bounds.
These are work bounds, not wall-time guarantees.

## Corpus and independent evidence

The study has 27 chain configurations, 522 total sessions and 10,842 operations,
including separately recorded fresh checkpoint sessions. It runs one warm-up
and two measured rounds, reversing policy order in the middle round. Cases
include ordered-3, off-diagonal and changing-order 2x2 bases; triangular and
Poisson bases; healthy and strongly scaled 32-update sequences under max-norm
and binary scaling with budgets 0/3; both retained 1,024-row cyclic schedules;
rollback, pivot and both-direction eta-overflow recovery; subnormal controls,
unsafe coefficients, unrepresentable answers, stagnation, zero/tight budgets,
singular initialization and unsupported rotation/Grcar/Hilbert/Vandermonde bases.
Default cap 8 is retained; cap 1 is a deliberate cyclic fresh-factor control.

At checkpoints 1, 4, 8 and the final replacement, requests compare updated
and independently freshly factorized representations of identical actual
columns, scaling, RHS, direction and policy. Nonzero uncertainty and invalid
declarations are exercised across updates as well as at the session end.
Every attempted operation, accepted snapshot, rejected candidate, request,
proof mapping, confidence result, enclosure, retry, step and work/timing record
is retained. No missing answer becomes a zero vector.

The independent evaluator uses exact rational supplied bits. It audits both
directional readiness proofs, the full arbitrary-witness remainder, nominal
enclosures, actual equations, coordinate maps and entire uncertainty boxes.
Small bases receive exact point references; large accepted answers receive
sufficient original-equation error bounds, labeled OriginalEquationBound.
It additionally checks 2,182 small-system perturbation corners. Those corners
supplement the whole-box theorem and are not its justification.

Every one of **6,288 returned answers** passes. Maximum supplied-system point
error is **3.552714e-15**, large-system supplied-error upper bound **1.132449e-14**,
and original backward error **8.302538e-16**. Known-vector error reaches
**4.357352e-6**; RHS-generation point errors and separately labeled generation
upper bounds remain separate observations.

Six standalone Vandermonde diagnostic candidates have exact small residuals
but supplied-system errors exceeding 1e-10. They are explicitly operational=false,
outside answer counts and acceptance, with their own raw-work and cost records.
The corresponding unsupported readiness remains rejected by the combined policy.

## Availability and limits

Measured outcomes, including fresh checkpoint operations:

| Policy / operation | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Baseline initialization | 116 | 58 | 0 |
| Revised initialization | 164 | 10 | 0 |
| Baseline replacement | 468 | 4 | 88 |
| Revised replacement | 556 | 4 | 0 |
| Baseline request | 1,742 | 398 | 740 |
| Revised request | 2,450 | 310 | 120 |

Across all rounds, 8,244 operations are accepted, 1,176 fail numerically and
1,422 are unavailable. These totals include both policies; 4,192 measured and
2,096 warm-up operations return verified answers. Revised accepts 22/27 chain
initializations, versus 16/27 previously. Unsupported and singular starts remain
distinct explicit failures, and readiness alone does not guarantee every RHS.

Measured input-confidence outcomes are Supported/Unavailable/Invalid/Unsupported:
Baseline **572/1,888/348/72**, Revised **864/1,548/348/120**. Increased Unsupported
confidence partly reflects additional accepted nominal answers on which valid
but unproved boxes can now be assessed. Unknown remains visibly unavailable.

All 546 pairs with two returned answers have compatible independently checked
component enclosures; maximum relative disagreement is 9.547919e-15.
Three pairs, one per round, retain Baseline cyclic cap-8 availability differences:
the updated normal request at checkpoint 4 succeeds while its fresh counterpart
fails its strict witness transformation. Revised removes those disagreements.
Other pairs preserve both failures or both unavailable requests explicitly.
This demonstrates that fresh factorization alone does not establish availability.

The supported domain remains the bounded discovered comparison class, safe
coefficient/primary-RHS transforms, representable mappings and sufficient
per-answer enclosures. Rotation, Grcar, Hilbert and Vandermonde controls remain
unsupported. Strong-scale zero-budget requests, tight limits, unsafe inputs and
unrepresentable solutions retain explicit failures where the contract is not
established. Conservative failure is still an availability cost.

## Reproduction, costs and boundaries

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/revised-lifecycle-v1.txt --revised-lifecycle
python3 -B scripts/evaluate_revised_lifecycle.py /tmp/revised-lifecycle-v1.txt > /tmp/revised-lifecycle-analysis-v1.txt
REVISED_EVIDENCE=/tmp/revised-lifecycle-v1.txt python3 -B -m unittest discover -s scripts -p test_revised_lifecycle.py
```

The release recorder exits 0 when the complete capture finishes, including
explicit numerical failures. Debug builds decline the study. The evaluator
checks an independent schedule, all actual-input digests, state transitions,
failed work, fresh-system identity, proof/enclosure accuracy and source hashes.
It rejects corrupt answers, nominal/input bounds, valid-but-wrong permutations,
missing/duplicate lifecycle evidence and excess work. Historical fixture hashes
from tickets 18–20 are pinned unchanged. Exact references are never called by
the Rust policy. Re-evaluation requires the matching source checkout.

- [Complete raw observations](benchmarks/revised-lifecycle-v1-2026-11-10.txt.gz).
- [Exact audits, outcome counts and checking costs](benchmarks/revised-lifecycle-reference-v1-2026-11-10.txt.gz).
- [Input and outcome manifest](benchmarks/revised-lifecycle-fixtures-v1.json).
- [Validation and separate reviews](benchmarks/revised-lifecycle-validation-v1-2026-11-10.txt).

Measured checking costs in microseconds, median [minimum, maximum], over
accepted operations or supported confidence outcomes of the indicated kind.
These are heterogeneous populations; Fixed input assessment can take no
measurable timer tick.

| Checking phase | Baseline | Revised |
| --- | ---: | ---: |
| Readiness at initialization | 1.292 [0.084, 18.625] | 2.667 [0.208, 57.666] |
| Readiness/eta check at replacement | 4.208 [0.000, 57.167] | 5.542 [0.708, 102.916] |
| Original-answer enclosure | 13.792 [0.374, 3262.292] | 13.229 [0.416, 1006.166] |
| Supported input confidence (Fixed and Box) | 0.083 [0.000, 85.667] | 0.083 [0.000, 86.125] |

The reference report retains per-case/outcome operation-time distributions and
separate readiness, original-answer checking and input-checking distributions.
The raw capture retains internal numerical phases and enclosing request walls.
The input timer is separate from nominal numerical total; request walls include
both. Readiness/eta-check, mapping and recovery timers can overlap other phases.
The measured child includes fixture generation, shared scaling selection and
logging; compilation and metadata occur before it. Cached proof matrices and
weights add O(nnz+n) storage; whole-child RSS includes these, LU and the recorder.

Offline whole-evaluator time and cached exact nominal/input-audit time are
reported separately from the numerical child. The cached audit timer excludes
completeness/state and diagnostic-reference work, which remain in evaluator
total. Accepted populations differ between policies, so heterogeneous timing
medians do not establish a performance improvement or select an optimal eta cap.

This is a changed acceptance and diagnostic contract with additional requests,
proof caching and input checks. Historical solved counts and timings are not
direct comparisons. Failed starts keep their actual accepted basis and later
operations remain unavailable; they do not execute the Revised accepted chain.
Only linked fresh comparisons assert identical actual systems. Retain eta cap
8, the independent challenge in ticket 22 and the planning gate in ticket 23.
