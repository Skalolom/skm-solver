# Input uncertainty contract — input-uncertainty-v1

**Recommendation: evaluate the conditional whole-box contract through ticket 21.** The experiment supports joint coefficient and RHS uncertainty on the existing supported basis class, with an explicit sufficient nonsingularity bound for every real input in the declared box. All 1,328 supported enclosures pass independent exact-rational checks. A caller must justify the declaration against its data source before applying the enclosure to imported real-world inputs. This study supplies no automatic import-error model or probability interpretation.

## Caller contract and outcomes

The nominal system uses the actual supplied f64 coefficient and RHS bits, interpreted as exact real values. For a normal request M=A; for a transpose request M=A transpose. The existing supported basis policy computes an accepted answer and its original-coordinate solve-error bound independently of the input declaration.

- **Unknown:** no input model was supplied. Nominal solving remains available; input confidence is Unavailable.
- **Fixed:** the caller asserts that the real coefficients and requested RHS equal the supplied bits exactly. For an accepted nominal answer, input-induced variation is zero and the combined enclosure equals the nominal solve-error enclosure.
- **Box:** the caller declares finite, componentwise nonnegative absolute radii E and d such that abs(Delta A) <= E and abs(Delta b) <= d. The guarantee concerns every real matrix/RHS in that entire closed box. E is always expressed in original A coordinates, including positions where A has a structural zero; transpose requests use E transpose. The RHS radius d is expressed in the requested system's RHS coordinates, in either direction.

The source labels in the recorder are None, CallerAssertsExactInputs and CallerAssumedAbsoluteBox. They identify the required caller assertion, rather than a measurement/calibration method. A valid box has matching dimensions and finite, nonnegative radii; nonfinite coefficient arrays are rejected by the existing sparse constructor. Negative coefficient radii and bad dimensions are separately rejected by the declaration validator. Negative/nonfinite/mismatched RHS radii are Invalid declarations. Declaration validation is performed separately from nominal solving, so these outcomes preserve the nominal result and its diagnostics.

A valid declaration with no accepted nominal answer yields Unavailable confidence. A valid box with no sufficient finite perturbation bound yields Unsupported confidence; its accepted nominal answer remains usable under the original supplied-system contract. Supported means a finite whole-box enclosure and a sufficient nonsingularity argument. Input variation has its own magnitude; the nominal 1e-10 accuracy limit is not imposed on it.

The demonstration's nonzero relative boxes are caller-assumed absolute f64 radii computed using a binary multiplier 2^-30. This defines a reproducible hypothetical set. It does not establish that unknown coefficient import errors, input measurement errors or all RHS-generation rounding lie in that set. Actual source uncertainty remains unresolved when the caller cannot supply justified bounds. The generating vector used by a fixture never enters operational acceptance or sensitivity assessment.

## Sufficient whole-box bound

Let x* be the exact solution of the supplied nominal system, x_hat the accepted computed answer, and e its componentwise nominal error enclosure. Thus abs(x*) <= abs(x_hat)+e.

Use the existing positive comparison weights w. With a downward-enclosed diagonal magnitude D[i]=abs(M[i,i])*w[i] and an upward-enclosed contraction q<1, the nominal comparison theorem gives

    abs(M inverse r)[i] <= w[i] * max_j(abs(r[j])/D[j])/(1-q).

For normal requests let F=E; for transpose requests let F=E transpose. Form nonnegative outward-rounded bounds

    z = F*w
    h = d + F*(abs(x_hat)+e).

Apply the nominal inverse comparison bound to z and divide componentwise by w. Their maximum beta bounds the weighted infinity operator norm of M inverse Delta M for every coefficient perturbation in the declared box. Require finite beta<1. This proves that every M+Delta M in the box is nonsingular by the contraction/Neumann argument. Failure of this sufficient test does not by itself classify the perturbed systems.

Writing v=x_perturbed-x*, the exact equation is

    v = M inverse (Delta b - Delta M*x*) - M inverse Delta M*v.

Apply the same nominal comparison bound to h, then divide by a downward-rounded 1-beta to enclose abs(v). Add the nominal solve-error enclosure e with upward rounding to obtain a componentwise bound around x_hat for every solution in the declared box. The proof does not assume that a sampled corner is extremal or that another floating-point inverse is accurate.

Operational arithmetic remains f64 under the existing assumptions: finite IEEE operations, round-to-nearest, explicit next_up/next_down outward margins, fused mul_add and gradual underflow, without fast-math reassociation. Positive sum/product/division helpers preserve exact zeros and explicitly round nonzero underflow upward. Overflow or unavailable comparison evidence produces Unsupported confidence. The new code reuses the existing comparison theorem and adds no operational exact arithmetic or unit-RHS probing.

## Work bounds and numerical isolation

Every declaration uses the existing BoundedBasis policy, without ticket 18's broader experimental readiness rule. Its nominal correction budget remains at most three shared corrections, with one numerical fresh-factorization attempt and at most R+4 <=7 raw request solves. Nominal forward/backward limits remain 1e-10/1e-12. The declaration is never passed into nominal basis factorization, refinement or answer acceptance. Unknown, Fixed, valid, malformed and unsupported boxes therefore use identical numerical inputs and decisions.

Sensitivity assessment adds zero basis solves or refactorizations. Unknown/Fixed require no new comparison. A box performs at most one sparse nominal comparison check, two inverse-bound vector applications, two visits to each stored coefficient-radius entry (validation and propagation), and a fixed number of vector passes. Failed/partial work counts remain in the capture. Observed maxima are 384 coefficient visits, one comparison and two inverse-bound applications. Nominal requests use at most four raw solves in this corpus, within the retained seven-solve bound.

Additional sensitivity storage is a fixed number of n-vectors, conservatively bounded by twelve n-element f64 payloads, plus the retained original sparse input snapshot. For valid matching declarations, including declared sparse radii and RHS, storage is O(nnz(A)+nnz(E)+n), with no dense n-by-n operational sensitivity matrix. Logical payload excludes allocator bookkeeping and numerical LU factors. Dense matrices used to construct small experiment fixtures belong to the recorder, outside the sensitivity boundary. Declaration construction and recorder formatting are also outside the isolated sensitivity timer.

## Experiment and independent evidence

The 12 bases include scalar and diagonal hand-checkable systems, a healthy nonsymmetric 3x3 system, the retained healthy 64-row cyclic system, four strongly scaled 64-row fresh checkpoints (0,1,4,32), and unsupported, singular, unrepresentable and stagnation controls. Checkpoint coefficients are assembled from actual replacement columns, while numerical scaling stays fixed from the initial basis. This is an input-contract experiment on fresh checkpoints; lifecycle adoption remains ticket 21.

Each basis has normal/transpose requests, generated/alternate RHS labels, correction budgets 0/3 and 14 models: Unknown, Fixed, ZeroBox, RhsOnly, CoefficientsOnly, Joint, IndependentEntry, LargeBox, NegativeRhs, NonfiniteRhs, WrongRhsSize, NegativeCoefficient, WrongCoefficientSize and InfiniteRhs. Explicit-RHS controls repeat their specified RHS under both pattern labels. IndependentEntry includes uncertain nominally zero coefficients. LargeBox includes a singular matrix, so no whole-set nonsingularity claim can be made. All 732 matrix/system/declaration records are pinned by [the fixture manifest](benchmarks/input-uncertainty-fixtures-v1.json) and emitted as exact bits.

There are 96 nominal request configurations, each repeated under all 14 declarations, with one warm-up and three measured rounds: 5,376 trials. The evaluator verifies identical nominal status, candidate, witness, error bounds and numerical work across models and rounds. Invalid declarations are retained even when nominal solving is unavailable.

The independent evaluator uses exact rational arithmetic on emitted coefficient/RHS/radius bits. Every accepted nominal answer is checked against original-coordinate equations and its witness enclosure. Small systems receive exact point solutions or Singular/OutsideF64 classifications; larger accepted systems receive independently verified sufficient OriginalEquationBound enclosures. Exact rational re-evaluation of beta, forcing and componentwise variation establishes the entire declared set. The 320 exact corner checks for scalar/2x2 configurations provide additional examples; the whole-set argument supplies coverage.

Equivalent exact numerical records share cached reference checks: 96 nominal checks and 1,344 declaration/configuration checks cover all 5,376 trials. Cache keys include the numerical/enclosure fields that affect the proof; a changed enclosure is rechecked. Exact known-vector and RHS-generation errors are separate from supplied-system error. Larger generated systems use a separately labeled RHS-generation upper bound from their exact original-equation residual and the nominal comparison theorem.

## Results

| Confidence outcome | Warm-up | Measured |
| --- | ---: | ---: |
| Supported enclosure | 332 | 996 |
| Unavailable model or nominal answer | 348 | 1,044 |
| Invalid declaration | 576 | 1,728 |
| Unsupported perturbation bound | 88 | 264 |

For accepted nominal requests, Fixed, ZeroBox, RhsOnly, CoefficientsOnly and Joint each support all 180 measured trials. IndependentEntry supports 96 and declines 84 measured trials; LargeBox declines all 180. The Unknown declaration yields no input-confidence claim. The same nominal results remain present in every model, including Invalid and Unsupported rows.

Nominal outcomes, counted with declaration repetitions, are 3,360 Accepted, 672 NumericalFailure and 1,344 Unavailable basis requests. These are not distinct solved models. Maximum supported nominal small-system point error is 2.552917e-18 and maximum nominal supplied-error upper bound is 2.184773e-16. Known-vector error reaches 4.353959e-6 on retained strongly scaled systems despite supported supplied-bit accuracy. This preserves the distinction between numerical solve error and lost pre-request information.

The experiment establishes conditional coefficient/RHS confidence on this restricted comparison class. It does not justify automatic input-error inference, a universal sensitivity estimator or new LP-engine planning. Carry the explicit contract and supported/unsupported branches into ticket 21; preserve absent assumptions and rejected boxes. Ticket 23 retains the overall readiness decision. Parent specification, historical evidence, ADRs and eta cap 8 are unchanged.

## Costs, provenance and reproduction

Host: Apple M4, 10 logical CPUs, 25,769,803,776 bytes memory, macOS 26.6.2 ARM64; rustc/cargo 1.99.1, pinned faer 0.24.4 and locked dependencies, default Cargo release profile, faer explicitly sequential. The runner's combined sysctl request was denied by the sandbox and is preserved as such in metadata; a separately authorized sysctl read supplied the hardware identifiers in the validation record.

Measured sensitivity microseconds by outcome are:

| Outcome | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| Supported | 0.000 | 0.375 | 13.500 |
| Unavailable | 0.000 | 0.041 | 0.334 |
| Invalid | 0.000 | 0.041 | 0.208 |
| Unsupported | 0.166 | 1.625 | 3.291 |

Zero reported times reflect clock granularity. Complete per-case/direction/pattern/model/budget warm-up and measured setup, solve, sensitivity and total spreads are retained in the independent analysis. Different case sizes and early exits prevent interpreting aggregate medians as an LP solve cost. Reference evaluation runs in a separate Python process, outside numerical/sensitivity timers; its retained total includes parsing, provenance/structure checks, cached exact references and report formatting.

The benchmark child took 0.764746 seconds including fixtures, warm-up, measurements and reporting. Exact-child wait4 peak RSS was 4,210,688 bytes, covering the recorder, numerical backend, vectors and temporary allocations; it is not a measurement of owned sensitivity storage. Host memory observations have separate boundaries in the capture. No solver competitiveness or eta-cap recommendation follows from these measurements.

The review fixed point is 2b89ac9e5f8fea7d37e976f205347c4bb40cd89e. The final capture records implementation commit b45cf45bbd3ee1f29d0248ab3119f18147acf916 with the reviewed evaluator helper change identified by 38 source/fixture hashes. Executable SHA-256 is 03bc212158b78e15f2e54dcbc2fca4659c63403a549badd9168ac4b2f32b7b07. The starting SHA alone does not identify the measured uncommitted sources; the hashes do.

    python3 -B scripts/run_foundation_benchmark.py /tmp/input-uncertainty-v1.txt --input-uncertainty
    python3 -B scripts/evaluate_input_uncertainty.py /tmp/input-uncertainty-v1.txt > /tmp/input-uncertainty-v1-analysis.txt
    INPUT_EVIDENCE=/tmp/input-uncertainty-v1.txt python3 -B -m unittest discover -s scripts -p test_input_uncertainty.py

The evaluator checks source/fixture hashes against the current checkout. Historical replay requires matching sources. Debug builds decline the study. Successful research capture exits zero while retaining every invalid, unsupported, failed or unavailable observation; the independent evaluator supplies the verification verdict.

- [Complete raw observations](benchmarks/input-uncertainty-v1-2026-11-09.txt.gz).
- [Independent references, whole-box audit and phase spreads](benchmarks/input-uncertainty-reference-v1-2026-11-09.txt.gz).
- [Validation and review record](benchmarks/input-uncertainty-validation-v1-2026-11-09.txt).

Five Rust regressions exercise joint uncertainty, absent/fixed independence, direction mappings, malformed/unproved declarations and unavailable nominal answers. Six capture/evaluator tests cover complete evidence, missing/duplicate records, altered nominal answers, excess work, invalid contraction/variation/combined bounds, transpose misuse and outcome distinctions. Full Rust, formatting, typechecking and lint results are retained with the evidence.


## Standards

No documented-standard breaches or actionable heuristic smells remain. The initial review suggested sharing the evaluator’s duplicated matrix decoder; the reviewed helper now supplies both nominal and whole-box checks, with coefficient-radius transposition still explicit.

## Spec

No findings. Independent review replayed all 5,376 trials, verified 1,344 confidence configurations and 320 corners, and checked the whole-box argument, original-coordinate mappings, failure distinctions and deferred adoption. The helper refactor also passed a separate asymmetric 2x2 mapping recheck.

Final capture/evaluator tests pass, all 38 source/fixture hashes and the executable match, and all 12,830 non-timing study records match the initial reviewed capture. Both the [initial raw capture](benchmarks/input-uncertainty-initial-v1-2026-11-09.txt.gz) and [initial analysis](benchmarks/input-uncertainty-reference-initial-v1-2026-11-09.txt.gz) remain archived. Historical replay of those initial files uses the implementation commit’s matching evaluator. Review totals: Standards 0 / Spec 0 remaining findings.
