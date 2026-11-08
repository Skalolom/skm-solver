# Bounded multi-start conditioning acceptance — conditioning-v1

Ticket 10 strengthens the integrated sparse basis-solve policy. The retained
conditioning counterexample is now rejected operationally without a tolerance
change, fixture-specific multiplier, exhaustive unit probing, or reference
answers inside the numerical seam. **The estimator remains heuristic.** This
does not approve LP-engine planning or resolve the other numerical gates.

## Policy and rationale

For each original solve direction, retain the existing Hager-style scalar
inverse-norm search but run it from four starts: the historical uniform vector
and three reproducible sign vectors. Each search permits at most four paired
inverse/transpose-inverse steps. The historical alternating-ramp probe remains.
Take the maximum observed inverse norm and apply the unchanged original-coordinate
conditioning and request/refinement criteria. Start zero reproduces the former
search, so its estimate is retained whenever all searches complete successfully.
Any unusable extra search is an explicit failure, rather than silently ignored.

The goal is to explore additional sign patterns that a single start can miss.
Multiple starting columns are also the motivation for the block approach in
[Higham and Tisseur's norm-estimation paper](https://eprints.maths.manchester.ac.uk/321/1/35608.pdf).
This implementation uses independent scalar searches, not that block algorithm,
and claims no probabilities or guarantees from its experiments.

The three sign starts use SplitMix64 arithmetic with initial state
`0x243f6a8885a308d3 XOR start`, for starts 1, 2, and 3. Each generated sign is
divided by the basis dimension. Seeds and the four-start budget are fixed,
independent of matrix contents; neither was searched or adjusted after observing
the new test outcomes. There is no runtime randomness or per-fixture reseeding.
Only a constant number of dense work vectors is needed; no dense inverse is
stored. This is a bounded experimental search budget, not a universal optimum.

The original example has actual supplied-system normal condition approximately
500,000. Its old uniform search finds inverse infinity norm 10, giving condition
about 333,333. The new searches find normal inverse norms **10, 15, 15, 14**.
The maximum gives condition about **500,000**, exceeding the unchanged rounding
gate, since `500000 * EPSILON` is about `1.110223e-10 > 1e-10`. Operational and
exhaustive modes both reject it. The accurate answers that the former policy
returned for its particular tested RHSs remain historical evidence: this was a
missed conditioning-policy rejection, not an observed inaccurate returned answer.

The maximum of these searches is a lower estimate in exact arithmetic, not a
certified upper bound on inverse norm or forward error. Fixed starts can still
miss an adverse direction. Passing the heuristic forward indicator never
establishes a certificate. The public diagnostics document that uncertainty,
retain every completed search result, and distinguish numerical failure from
accepted requests. `SEARCH` records show direction, search index, inverse norm,
and `heuristic=true`; repeated groups within an operation reflect fresh retries.

## Bounds and unchanged contracts

At most `4 * (2 * 4) + 1 = 33` raw solves estimate an inverse norm per direction.
Four fixed original-equation probes plus both estimates bound a basis validation
by **70** raw solves, independently of dimension. The former bound was 22.

| Operation | Operational hard bound | Exhaustive hard bound |
| --- | ---: | ---: |
| Initial factorization | 70 | `2n + 4` |
| Replacement, including eta failure and one fresh attempt | 141 | `4n + 9` |
| Requested solve, including one fresh attempt and shared corrections | 77 | `2n + 11` |

Replacement includes at most one entering-column solve and two basis validations.
A request allows two requested attempts, at most five shared corrections, and
one fresh basis validation: `70 + 2 + 5 = 77`. With default three corrections,
75 suffices; the public bound covers the permitted maximum. Default-budget
exhaustive requests similarly need at most `2n + 9`. Invalid input can fail
earlier; these are attempt bounds, not successful-answer counts or wall-clock
latency bounds. Every solve still depends on dimension, fill, and eta length.
No operational path enumerates all unit RHSs as a function of dimension.

Backward limit **1e-12**, forward/independent accuracy limit **1e-10**, stricter
configured limits, shared correction budgets, one numerical fresh-factorization
attempt per operation, and default eta cap **8** are unchanged. Scaling,
subnormal transformation policy, sparse ownership, and transactional acceptance
remain unchanged. Accepted replacements refresh conditioning; rejected candidates
preserve the previous actual basis and its cached quality.

## Reproduction and evidence

From the repository root, with assertions enabled for Python:

```sh
cargo run --locked --release -- --basis-conditioning-probe > /tmp/conditioning-v1.txt
python3 scripts/evaluate_conditioning.py /tmp/conditioning-v1.txt > /tmp/conditioning-v1-analysis.txt
```

The probe intentionally exits **1** after completing all cases, because retained
numerical failures and unavailable requests remain. Run the evaluator after that
exit. A successful evaluator exit verifies reference accuracy, expectations,
completeness, retry bounds, and paired modes; it does not turn failures into
solved systems. The evaluator uses Python's standard library and exact rational
elimination of emitted IEEE-754 inputs outside the operational seam.

- [Complete retained raw observations](benchmarks/conditioning-v1-2026-11-08.txt.gz).
- [Independent reference evaluation and cost summaries](benchmarks/conditioning-reference-v1-2026-11-08.txt.gz).

The raw metadata records toolchain, platform, source/executable SHA-256 hashes,
build settings, and the pre-implementation Git base. Measurements use Apple M4,
10 logical CPUs, 24 GiB RAM, macOS 26.6.2 (25G83), Rust 1.99.1, faer 0.24.4,
default locked release profile, `f64`, and explicit `Par::Seq`. The recorded
Rust flags and optimization/LTO overrides were unset. This is one deterministic
replay without warm-up, repeated-trial inference, core affinity, or thermal
control. The later integrated reassessment owns repeated policy comparisons.

All previous raw observations and reports remain intact. The safeguards command
now identifies **sparse-safeguards-v2**. The repeated benchmark and its wrapper
identify **foundation-v2-conditioning-v1** so changed checks cannot emit new
observations under the historical foundation-v2 label; no new repeated study
is claimed here. The evaluators select policy-specific bounds and expectations,
so old records retain their original missed-gate interpretation. For the full
historical foundation-v2 reproduction and its strict source-hash checks, use
the historical checkout at commit `c6d7291`; mixing current numerical sources
with that study's provenance is intentionally rejected.

## Corpus and exact validation

The new command replays the original seven controls, the four ticket-08 larger
sparse cases, all recovery/refinement/rollback/failure fixtures, and the original
conditioning counterexample. It adds **200 family cases**: four fifth-diagonal
levels, five cyclic row shifts, five independent cyclic column shifts, and both
original and transposed matrices. These are not all possible permutations.
The leading 4-by-4 rounded block is unchanged from the retained counterexample.
The large independent fifth diagonal controls the original matrix norm.

| Fifth diagonal | Exact normal condition, approximately | Exact transpose condition, approximately | Accepted in each mode |
| ---: | ---: | ---: | --- |
| 20,000 | 300,000 | 260,000 | Yes |
| 30,000 | 450,000 | 390,000 | Yes |
| 30,200 | 453,000 | 392,600 | No |
| 100,000 / 3 | 500,000 | 433,333 | No |

Transposition swaps the two condition numbers; permutations preserve them.
The unchanged threshold corresponds to condition about **450,359.963**.
The two middle levels deliberately straddle it. The offline evaluator computes
condition numbers from exact rational inverses of the actual rounded matrices,
rather than trusting these idealized values or the operational estimate. Both
modes accept all 100 lower-condition variants and reject all 100 higher-condition
variants. Every accepted normal/transpose answer faces exact supplied-system,
known-vector, and backward-error checks. Family maxima are supplied-system error
`3.961e-16`, known error `4.441e-16`, exact backward error `2.384e-21`.

A separate two-mode sequence accepts an eta replacement at diagonal 20,001,
refactors at cap 2 for diagonal 30,000, and rejects a candidate at 100,000/3.
All later normal/transpose solves use the still-accepted 30,000 basis and pass
independent equations. The original pivot and eta-overflow fixtures additionally
exercise numerical recovery and continued updates. Tightened requests retain
the prior stagnation failures and shared budgets.

Across **3,240 operations**, **2,089** are accepted, including **1,402 returned
solve answers**. There are **269 numerical failures** and **882 unavailable
operations**; none is counted as solved. All returned answers pass the external
equations/known checks, and all **476 accepted small references** pass exact
supplied-system and backward checks. Of **908** reference records, 900 are finite
nonsingular systems; four are exactly singular and four contain nonfinite input.
Unavailable or rejected requests retain no returned answer, even when an offline
reference exists. All declared scenario expectations pass. Maximum observed
operational raw-solve counts are 46 for factorization, 77 for replacement, and
43 for requests, below the hard bounds above; operational exhaustive counts are
zero.

The remaining **51 outcome disagreements** all concern the known 1,024-row
cyclic subnormal-transform case. Extra starts encounter its conservative
transform rule on all sixteen candidates, versus eight in foundation-v2.
Operational initialization and returned solves remain independently accurate;
exhaustive initialization remains rejected. Broader probing therefore reduces
availability on this case, rather than resolving ticket 11. No paired returned
values disagree above 1e-10. Strong-scale and other retained failures remain
visible; this ticket does not repair them.

## Cost and limitations

Selected operational observations in microseconds; values are median [min,max]
over operations of the indicated kind in this one replay, not repeated samples
of unchanged inputs. Failure groups are partial work, not completed-work speedups.

| Case / operation / outcome | Count | Conditioning us | Basis checks us | Total us | External oracle us |
| --- | ---: | ---: | ---: | ---: | ---: |
| estimator-blind-spot / factor / NumericalFailure | 1 | 17.667[17.667,17.667] | 21.458[21.458,21.458] | 27.459[27.459,27.459] | 0.000[0.000,0.000] |
| condition-replacement / replace / Accepted | 2 | 17.729[17.208,18.250] | 20.438[19.875,21.000] | 22.667[22.500,22.834] | 0.000[0.000,0.000] |
| condition-replacement / replace / NumericalFailure | 1 | 36.041[36.041,36.041] | 41.583[41.583,41.583] | 45.125[45.125,45.125] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Blocks8 / factor / Accepted | 1 | 538.750[538.750,538.750] | 614.417[614.417,614.417] | 744.584[744.584,744.584] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Blocks8 / replace / Accepted | 16 | 614.208[507.875,790.500] | 693.979[574.708,878.667] | 764.833[685.167,955.042] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Blocks8 / solve / Accepted | 34 | 0.000[0.000,0.000] | 0.000[0.000,0.000] | 20.854[16.792,26.292] | 6.188[5.333,6.666] |

Conditioning includes raw solves, mapping, and inner checks. Basis checks also
include fixed original-equation probes. Recovery/fresh-path time overlaps LU,
import, and validation; outer operation totals include other glue/copy/failed
work. External oracle time follows the operation and excludes offline rational
analysis. The sums are not an additive decomposition. The complete evaluation
retains LU, eta, scaling, original checks, refinement, recovery, total and oracle
costs for every case/mode/kind/outcome, including partial failures and unavailable
requests. Extra searches consume real checking work; no speedup over the former
policy, cap recommendation, or whole-solver competitiveness is inferred.

The original counterexample and tested family now meet the intended acceptance
policy. This is not evidence that no future missed rejection exists: fixed
signs are not permutation invariant in general, finite searches are lower
estimates, and the family shares a leading block. New unrelated conditioning
families and independent validation remain necessary in later evaluation.
The subnormal and strong-scale gates remain open. ADR 0003's conditional backend
evaluation and ADR 0008's eta/refactorization direction are unchanged, as are the
parent spec and default cap. LP-engine planning remains gated by the subsequent
integrated reassessment.

## Validation

The retained-counterexample regression was observed failing with the original
single-start policy and passing after the change. Focused basis-solve regressions
cover the 200 family variants and conditioning-triggered rollback/continuation.
Typechecking, formatting, Clippy, the full unit suite (58 passed), independent probe evaluation,
and completeness-negative checks are recorded with the ticket completion notes.


Separate Standards and Spec reviews found no remaining issues. The optional
repeated CSC setup in conditioning tests was consolidated into a private test
helper; fixture values and independent assertions remain explicit. After that
cleanup, the twelve focused safeguard tests, typecheck, formatting, Clippy, and
the refreshed raw/reference replay pass. The report's cost rows use that final
replay. All measured source and executable hashes match its retained metadata.
