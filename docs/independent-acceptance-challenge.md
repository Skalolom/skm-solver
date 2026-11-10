# Independent fresh-request acceptance challenge — independent-acceptance-v1

**Assessment: the frozen ticket-18 fresh-request contract passes this finite accuracy challenge, with substantial availability limitations.** All 1,016 supported answers have independently justified original-system accuracy. No false acceptance or invalid bound was observed. Another 840 accurate candidates are declined because sufficient readiness is unavailable. This does not establish a universal estimator guarantee, general matrix support, lifecycle readiness or an LP-engine planning verdict; ticket 23 retains that decision.

## Frozen policy and assumptions

The policy identity is `ticket18-fresh-request-at-87b0427`, pinned to starting commit `87b0427d5ab20de949cae70bb3d549baf7a547c9` and the numerical-source/manifest/lockfile SHA-256 map in [the versioned fixture](benchmarks/acceptance-challenge-fixtures-v1.json). This challenge changes no numerical source beneath `src/simplex/basis_probe`. It calls `fresh_trial` directly, supplying no input-uncertainty model and no known vector to acceptance. References, exact inverses, generating vectors and historical condition estimates remain offline.

Relative to the original ticket-18 implementation (`530b21b`), the starting checkout has mechanically extracted its ordered assessment into `FreshProof::assess` and exposed comparison helpers for later lifecycle work. The fresh-call arithmetic and numerical refinement path are unchanged. This report identifies the exact evaluated checkout rather than silently calling a later implementation the original binary. Any subsequent numerical correction requires a separately named policy and replay of this same corpus. The observed limitations are retained without correction here.

The contract requires sufficient weighted absolute comparison proofs in **both normal and transpose directions**, using supplied order or one greedy row order and at most 32 weight proposals per direction/order. An arbitrary correction witness plus outward-rounded original-equation residual enclosures supplies a per-request absolute error bound. Relative normalization uses a lower bound on the exact solution norm. Support requires supplied-system forward upper bound <= `1e-10` and backward upper bound <= `1e-12`. Proof readiness alone does not return an answer.

Assumptions are finite supplied IEEE f64 coefficients/RHS, round-to-nearest arithmetic, fused `mul_add`, gradual underflow, and no fast-math/reassociation. Numerical scaling is fixed for each case and never changes the supplied equations. Most new cases deliberately use unit numerical scaling; retained strong/stagnation controls preserve their earlier scaling. The contract concerns supplied rounded equations, not pre-import input uncertainty. It does not repair heuristic inverse-norm estimates or turn exhaustive f64 diagnostics into exact references.

## Independent corpus

The recorder shares ticket 18's capture format and direct request adapter. New matrix construction is separate from its development corpus:

- 24 signed cyclic matrices: dimensions 7, 11, 19 and 37; gains 1/8, `1-2^-20` and 1; native and independently row/column-permuted representations. Permuted entries additionally have row/column binary grading with exponents from -40 to 40. Signed closure, changed orderings and grading challenge both availability and original-coordinate mapping.
- Three signed dense reflections (dimensions 7/11/19), whose cancellations are discarded by absolute comparison, and three symmetric indefinite saddle matrices (dimensions 6/10/18) with zero diagonal blocks.
- Four two-by-two near-singular blocks with gaps `2^-12`, `2^-30`, `2^-48`, `2^-52`; two sparse signed stars at dimensions 37/64.
- Eleven retained controls: the original five-by-five conditioning counterexample, independent signed-dense miss, all four inaccurate historical Vandermonde exhaustive-diagnostic cases, singular and tiny-input cases, outside-f64 answer, strong-scale checkpoint and stagnation.

There are 47 finite matrices and two separate nonfinite import controls (infinity and NaN). Nonfinite matrices are rejected before factorization, with actual bits, zero work and `NonfiniteInput` reference status retained; they cannot issue ordinary basis requests.

Every finite case has normal and transpose requests, four RHS labels (generated, alternating direct decimal, cancellation-generating, zero), correction budgets 0/3 and four rounds (one warm-up, three measured). Generating vectors, actual rounded RHSs, scaling and coefficients are emitted as exact f64 bits. Explicit-RHS controls repeat their fixed RHS under all four labels; these repetitions are not distinct equations. Total: 376 labeled supplied systems, 752 requests per round, 3,008 trials. The 11 retained controls are not counted as new structural families.

Historical captures and their independent analyses are SHA-pinned without modification. All six earlier explicit fixture matrices are checked bit-for-bit against this corpus; their exact condition numbers are independently recomputed and matched. The original retained counterexample is also replayed, with its prior capture pinned. Fresh RHS patterns differ from the earlier conditioning study; the earlier actual requests, decisions and estimates remain available through its pinned evidence.

## Independent references and evidence integrity

The evaluator reconstructs exact rational values from emitted supplied bits, using Python's standard library. For dimension <=20 it computes exact point solutions, verifies their original equations, and classifies singular and outside-f64 solutions explicitly. Exact inverses are separately checked against every original unit equation to obtain normal/transpose reference condition numbers. These offline unit solves never enter operational counters or decisions.

Every operational enclosure is audited using exact original-coordinate equations, actual proof order, positive weights and arbitrary witness, including both readiness directions. The evaluator verifies that the emitted contraction, absolute bounds, relative upper bound and backward upper bound dominate exact rational quantities. For point-referenced systems it also checks that the exact solution lies inside every returned component enclosure. For larger supported systems an independently verified sufficient bound is labeled `OriginalEquationBound`; this is not a point-error measurement. Larger declined cases retain `UnavailableGeneralSparse` rather than borrowing an f64 solve as truth. Generating-vector error, supplied-system error and RHS-generation error/bounds remain separate.

The fixture freezes actual matrix/RHS hashes and every non-timing result field, including candidate/witness bits, proof, bounds, stop and failed-work counters. It additionally freezes the complete non-timing result/iterate/attempt transcript (3,445 records per round), including nonselected intermediate values and full failure messages. An explicit RHS-pattern enum prevents unknown labels from silently selecting different equations. The verifier rejects altered answers even if another accurate answer could have been substituted. It rejects missing/duplicate matrices, RHSs, trials, iterates, attempts, metadata, invalid controls or summaries; invalid bounds; invalid ordering; missing provenance; changed historical evidence or policy sources; and exceeded work limits. Source/executable hashes identify the raw capture. Assertions must be enabled. A failed accuracy/bound assertion makes the audit fail; the original raw observations remain evidence and must not be relabeled as a passing policy.

## Accuracy and availability

| Phase | Supported | Accuracy-bound rejection | Proof unsupported | Candidate unavailable |
| --- | ---: | ---: | ---: | ---: |
| Warm-up | 254 | 2 | 352 | 144 |
| Measured | 762 | 6 | 1,056 | 432 |
| Total | 1,016 | 8 | 1,408 | 576 |

All supported trials pass: 704 have exact point references, and 312 have independently verified sufficient original-equation bounds. Maximum supported point error is `1.364268984e-11`, maximum supplied-system upper bound `1.364268984e-11`, and maximum exact backward error `1.334077776e-15`. Generating-vector error reaches `7.314801704e-6`; an accurate supplied-bit solve does not recover the generating vector.

The 1,408 proof-unsupported trials split into **840 accurate point-referenced candidates**, **312 inaccurate point-referenced candidates**, and **256 candidates without an ordinary point reference**. The eight accuracy-bound rejections are strong-scale zero-budget requests; their point references remain unavailable in this challenge. Their rejection must not be described as proof of actual inaccuracy or accuracy. The 576 unavailable-candidate trials split into 448 singular references, 80 outside-f64 references and 48 representable point references. Those last 48 show numerical unavailability even when an ordinary answer exists. Nonfinite import controls are separate from these trial totals.

Concrete availability counterexamples remain:

1. Saddle blocks contain `[[3,1],[1,0]]`. Greedy matching takes row 0 for column 0 and leaves column 1 unmatched. Swapping rows would give `[[1,0],[3,1]]`, admitting normal weights `[1,4]` and transpose weights `[4,1]` (each contraction 3/4). The frozen policy declines accurate candidates. A focused regression retains this miss in both directions without expanding the search.
2. Dense reflections and graded/permuted cycles retain accurate declined requests. Representation and numerical scaling seeds can affect proof availability even though all supplied equations are unchanged by the proof's exact row mapping.
3. The one-ULP nonsingular block (`2^-52` gap) retains unsupported outcomes, and a supplemental focused regression retains an exact zero candidate. Outward rounding cannot establish the necessary strict margin. A second focused regression retains this boundary.
4. The 37-row gain-one cycle remains outside the proved domain with unavailable point references; small gain-one cycles in this corpus are singular. Absence of proof is not a singularity test.

The signed-dense historical estimator miss now receives supported accurate fresh answers under this different per-request contract. Its historical missed condition gate remains a miss. The original counterexample and inaccurate exhaustive-diagnostic Vandermonde cases retain unsupported fresh outcomes. Their exact conditions and historical operational/exhaustive estimates are printed separately in the analysis. An exhaustive f64 inverse diagnostic is not used as a reference certificate.

## Work and cost boundaries

The theoretical proof-search caps remain two orderings, 132 comparison checks and 128 positive-weight update passes. Each pass visits sparse coefficients; permutation import additionally sorts row indices within columns. Proof storage/temporary sparse copies are O(nnz+n), excluding LU fill and dense harness fixtures. The old-readiness baseline adds up to two checks outside search counters. Each candidate assessment separately recomputes one comparison check, encloses residual expressions and accumulates row norms in fixed sparse passes.

Numerical candidate generation permits at most three shared corrections, one numerical fresh-factorization attempt after the initial factorization, and `budget+3 <=6` raw solves including witness work. Failed attempts count. Observed maxima are six raw solves, three corrections, one retry, two orderings, 66 comparison checks and 64 weight passes. Exhaustive operational probing is zero on every trial. Source inspection and the complete iterate/attempt inventory accompany counter checks; a counter alone is not an implementation proof.

Measured phase times in microseconds (minimum / median / maximum):

| Phase | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| Baseline plus proof search | 0.209 | 1.250 | 95.791 |
| Initial import/scaling/factorization | 0.584 | 2.666 | 18.417 |
| Numerical request including witness | 1.125 | 3.667 | 28.916 |
| Witness portion of request | 0.000 | 0.709 | 7.916 |
| Per-candidate enclosure | 0.000 | 0.042 | 14.542 |
| Seam total | 2.292 | 12.750 | 131.667 |

Unsupported/unavailable cases contribute short enclosure timings; the aggregate median is not a supported-request cost prediction. Full per-case/direction/pattern/budget spreads and all failed work remain in the analysis. Nested phase times must not be summed twice. Exact condition references took 0.125 seconds; answer-reference/bound auditing took 7.290 seconds; total evaluator time was 7.711 seconds. These are offline costs outside the child timings. The child took 0.431 seconds including fixture/report work, with wait4 peak RSS 8,929,280 bytes. RSS includes the harness/backend and is not owned sparse-basis storage. No whole-solver performance claim follows.

Host: Apple M4, 10 logical CPUs, 25,769,803,776 bytes memory, macOS 26.6.2 arm64; Rust/Cargo 1.99.1, faer 0.24.4, Python 3.14.6, locked default release profile, sequential faer. The runner's combined sysctl read was sandbox-denied and remains visible in metadata; the authorized separate read confirmed those hardware values. The refreshed capture records Git base `a4e92bdb1e2a76c70abd27a1bd22794b09baaabe` with subsequent verifier changes identified by hashes. Metadata records environment overrides, all 45 source/fixture hashes and executable SHA-256 `e97e308ad088250815c1d29572ca8e6b95077b70d3190e025588be33e0753f17`.

## Reproduction, recommendation and remaining risks

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/acceptance-v1.txt --acceptance-challenge
python3 -B scripts/evaluate_acceptance_challenge.py /tmp/acceptance-v1.txt > /tmp/acceptance-analysis.txt
ACCEPTANCE_EVIDENCE=/tmp/acceptance-v1.txt python3 -B -m unittest discover -s scripts -p test_acceptance_challenge.py
```

The release recorder exits zero after complete research capture, including declines; evaluator exit zero supplies the finite-family accuracy verdict. Debug builds decline this study. Provenance checks require the matching source checkout; a changed numerical policy cannot silently replay under this identity. The shared original ticket-18 recorder/evaluator was also replayed to verify compatibility.

Retain this contract for its explicitly proved supported requests. General nonsingular support remains unestablished: signed cancellation, greedy matching, search truncation, scaling seeds and near-boundary rounding restrict availability; tiny representable requests can remain unavailable; and large declined cases have incomplete reference accuracy information. Historical estimator reliability, imported-input confidence, subnormal witness semantics and lifecycle compatibility remain separate assessments. Ticket 23 must compare this frozen fresh policy with the selected lifecycle and replay any arithmetic corrections before using this evidence for planning.

- [Actual inputs, answers, bounds, failed work and timings](benchmarks/acceptance-challenge-v1-2026-11-10.txt.gz).
- [Independent accuracy, conditioning, availability and cost analysis](benchmarks/acceptance-challenge-reference-v1-2026-11-10.txt.gz).
- [Frozen policy, history, inputs and result signatures](benchmarks/acceptance-challenge-fixtures-v1.json).
- [Validation and review record](benchmarks/acceptance-challenge-validation-v1-2026-11-10.txt).


Separate reviews of the initial implementation found one low Standards judgement
(pattern strings could silently select alternate equations) and one medium Spec
gap (nonselected iterates/failure text could be altered). The recorder now uses
explicit patterns, and the verifier pins the complete non-timing transcript. A
new corruption regression was observed failing before that verifier correction
and passes afterward. All numerical policy hashes, supplied matrix/RHS hashes
and all 752 frozen result signatures are unchanged in the refreshed 3,008-trial
replay. This is a correction to evidence verification, not to the evaluated
numerical policy. The initial evidence remains in implementation commit `0f7d270`.

A final regression also retains quoted failure text containing timing-like
tokens: error text is preserved byte-for-byte and only named timing fields in
the header are excluded. All 13,780 transcript signatures remain unchanged.
Final separate reviews report **0 outstanding Standards findings** and
**0 outstanding Spec findings**. Six challenge-verifier tests, four original
compatibility-verifier tests and all 96 Rust tests pass.
