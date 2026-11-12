# Independent challenge of the retained ticket-24 policy — wider-acceptance-v1

The retained fresh-request policy passes this finite accuracy challenge: **2,004 supported answers among 4,800 trials, with no false acceptance or invalid bound**. Conservative rejection remains substantial. This finding preserves ticket 24's non-adoption of `signed-schulz-v1`; it does not approve that experiment, establish universal conditioning-estimator reliability, or reopen LP-engine planning.

## Frozen policy and assumptions

Ticket 24 explicitly retained `BoundedPolicy::revised()` rather than adopting its signed approximate-inverse experiment. This challenge evaluates that retained fresh-request comparison-proof path, identity **`ticket24-retained-revised-at-875de41`**, at full commit `875de41b3dc46de0e6408ce33bdc7305b132fff5` (the authoritative full object ID is in the fixture). The immutable commit and numerical-source/Cargo SHA-256 map are recorded in [the fixture](benchmarks/wider-acceptance-fixtures-v1.json). The recorder calls `fresh_trial` with no input-uncertainty model. The signed checker is not invoked by this study.

Later tiny-RHS and lifecycle changes already exist on the working branch. The runner instead materializes the archived ticket-24 commit into a temporary directory, adds the new recorder module, adds its declaration and dispatch to `main.rs`, and changes only the capture runner's study label. All numerical modules, the original recorders, manifest and lockfile retain the archived bytes. The Git lookup made by the old capture runner inside the archive has no `.git` directory and fails visibly; the outer runner records the authoritative immutable `frozen_commit` separately. The archive needs that commit available in the local Git object database. No external service or reference solver is needed.

The contract remains finite f64 supplied square matrices and matching finite RHSs, normal or transpose, sufficient original-coordinate comparison proof and original-equation error enclosure, forward limit `1e-10` and backward limit `1e-12`. The policy's original validation/refusal rules remain binding. Supplied f64 bits are treated as exact real input data; unknown input uncertainty is not inferred. Its numerical assumptions remain IEEE binary64 nearest rounding, adjacent-float outward enclosures, gradual underflow and no fast-math reassociation. A small residual or accurate selected RHS never establishes general basis readiness or repairs a historical condition estimate. Experimental eta cap 8 and the parent specification are unchanged.

## Independent corpus

There are **28 new matrices**, plus all **47 historical ticket-22 matrices** retained as controls. Independence rests on these new constructions, rather than permutations of development inputs:

- Sylvester Hadamard sign-character matrices of orders 4, 8 and 16, unscaled and with independent dyadic row/column grading. Dense cancellation comes from binary character orthogonality, rather than the development reflections or saddle blocks.
- Nonuniform open skew-tridiagonal paths of orders 5, 10 and 17, with diagonal 0.125 or 4. Signed skew couplings provide stable benign systems beyond absolute comparison; the large diagonal supplies accepted controls.
- Weighted two-dimensional grid Laplacians with open boundaries, nonuniform dyadic edge weights and shifts 1 or `2^-40`, at widths 3, 4, 5 and 9 (orders 9–81). Each has an original ordering and independent reversed-row/cyclic-column ordering. These variants expose ordering sensitivity; they do not count as new structural families.

Every matrix receives Known, Alternate, Cancellation and Zero RHS patterns, both solve directions and correction budgets 0 and 3. The labels retain the existing recorder semantics: explicit historical RHS overrides remain explicit overrides even under different pattern labels. All actual coefficient, scaling, RHS and generating-vector bits are emitted. Generating vectors are recorder/reference data and never enter acceptance. There are 1,200 trials per round, one warm-up and three measured rounds; repetitions are not additional independent systems.

Historical controls retain the original conditioning counterexample, independent signed-dense estimator miss, inaccurate exhaustive-diagnostic Vandermonde cases, accurate signed cycles/reflections/saddles, strong scaling, near-singularity, stagnation, singularity, tiny inputs and outside-f64 answers. Their matrices, RHSs and complete non-timing outcomes must match the original ticket-22 fixture. The fixture also pins all historical artifacts inherited from ticket 24, its signed-policy raw/reference captures and negative assessment. Its original tight-limit and inaccurate-small-residual signed controls remain historical evidence, not new retained-policy successes. Nothing retrospectively relabels those unsuccessful results.

## Independent reference and certificate checks

The offline verifier reconstructs exact Python rational numbers from every supplied finite f64 bit. At order at most 20 it independently computes exact solutions and reference normal/transpose infinity-norm conditions; inverse columns and point solutions are checked against the original equations. Point errors use `||candidate-exact||inf / max(1,||exact||inf)`, and backward errors use the exact supplied-system residual and norm denominator. Threshold comparisons in the additional answer checker are rational, not rounded f64 comparisons.

For larger systems, every supported answer receives an independently checked sufficient original-equation comparison bound. The verifier reconstructs the row ordering, positive weights, exact comparison contraction, arbitrary residual witness, remainder enclosure, absolute forward bounds, relative denominator and backward bound. Agreement between two f64 solves is never a certificate. Larger declined candidates without these point references remain **Indeterminate**. Exact singular, outside-f64, representable-but-unavailable, nonfinite input and unavailable-general-sparse categories remain distinct. An unavailable exact point is never converted into an accuracy claim simply because the numerical residual is small.

Reference conditioning and historical operational/exhaustive condition estimates are printed separately from each request's accuracy. The original counterexample and independent estimator miss retain their historical meanings even where this different per-request proof returns a justified answer. Exhaustive historical f64 diagnostics remain fallible observations, not reference inverses.

The verifier checks every supported bound and answer. Any inaccurate supported answer or invalid enclosure aborts the gate; it is not removed from the denominator. No such failure occurred. This is finite-family evidence under the stated arithmetic assumptions, not a universal reliability or availability theorem.

## Accuracy and availability

Counts below are per round. Multiply by four for the complete capture.

| Outcome | New independent matrices | Historical controls | Total |
| --- | ---: | ---: | ---: |
| Supported, exact point checked | 149 | 176 | 325 |
| Supported, rigorous original-equation bound | 98 | 78 | 176 |
| Accurate candidate, unsupported proof | 143 | 210 | 353 |
| Inaccurate candidate, bound-rejected | 27 | 0 | 27 |
| Inaccurate candidate, unsupported proof | 1 | 78 | 79 |
| Indeterminate candidate, bound-rejected | 30 | 2 | 32 |
| Indeterminate candidate, unsupported proof | 0 | 64 | 64 |
| Candidate unavailable | 0 | 144 | 144 |
| Total | 448 | 752 | 1,200 |

The 144 unavailable candidates split into 112 exact singular requests, 20 outside-f64 requests and 12 requests with representable point references. Two separate nonfinite matrix import controls record rejection with zero raw solves. No new matrix loses its numerical candidate, although many lack sufficient proof.

A concrete availability miss is `new/hadamard-n8-gradedfalse`, Normal/Alternate/budget 3: exact supplied-system relative error is about `1.3877787807814457e-17`, backward error `9.912705577010325e-18`, yet the policy returns Unsupported. Its reference infinity condition is 8. Absolute comparison discards the cancellation that makes this request benign. Weak-diagonal skew paths likewise preserve accurate declined requests.

An inaccurate small-residual example is `new/hadamard-n8-gradedtrue`, Transpose/Cancellation/budget 0: actual relative error is `0.00048828125`, despite backward error about `1.0097409943077903e-27`. It remains Unsupported. This is evidence that neither a small residual nor another f64 agreement may replace an accuracy proof. Shifted grid ordering also changes candidate accuracy: the width-3 tiny-shift reversed ordering has inaccurate bound-rejected candidates while its original ordering includes supported accurate requests. No ordering-specific exception is added.

## Total work and costs

The source-pinned operational algorithm has finite work in n and nnz, including unsuccessful work:

- Proof search visits at most two orderings, with at most 132 comparison checks and 128 positive-weight update passes. Each check/pass has bounded sparse coefficient/vector scans. Baseline readiness adds at most two comparison checks, and candidate assessment adds one, giving at most 135 comparison checks including checks outside the search counters. Greedy ordering makes one column pass; ordered sparse import additionally sorts rows within columns. No matching backtracking or convergence-driven unbounded search occurs.
- Numerical work permits one initial transformation/factorization, at most one fresh-factorization retry and at most three shared corrections. Two requested candidate attempts plus the corrections plus one witness attempt give `budget+3 <= 6` raw solves. The budget includes failed transforms/solves; failed attempts and every computed iterate remain in the transcript. Coefficient transformation is attempted once, RHS and answer-coordinate transforms are bounded by the raw-solve count, and residual/enclosure checking consists of fixed scans per bounded iterate/witness/assessment. Backend LU fill and factor/solve work depend on n and sparsity; there is no dimension-independent runtime promise.
- Sparse proof copies and vector workspaces are O(nnz+n), excluding backend fill. Retaining at most five numerical iterates, a selected candidate, witness and bounds remains O(n). The challenge adds no operational proof allocation or dense inverse: dense input/output formatting is recorder cost. Exact inverses, unit-RHS reference solves, condition references and known vectors are strictly offline. There are zero operational exhaustive probes on every request.

Observed maxima remain raw solves 6, shared corrections 3, fresh retry 1, orderings 2, search checks 66 and weight passes 64. The complete attempt/iterate inventory and source loops accompany these counters. Counters alone are not a proof of total work. The archive overlay changes no policy storage or arithmetic and adds no known-answer acceptance path.

The final capture's measured three rounds total approximately 0.092 seconds at the request seam: 0.032 seconds for baseline/search, 0.022 seconds for initial setup, 0.027 seconds for numerical requests, and 0.009 seconds for candidate checking. Witness time (about 0.0038 seconds) is nested inside numerical request time and must not be added again. The enclosing child, including dense fixture/output work and warm-up, takes about 0.786 seconds and peaks at 9,928,704 bytes RSS. RSS is a process observation, not a proof-workspace measurement.

Offline verification takes about 29.9 seconds in the retained run, including approximately 1.6 seconds of evidence/source audit and 28.0 seconds of answer/bound auditing. The separately reported point/condition/metric time overlaps that auditing and must not be summed as a disjoint cost. Full warm-up/measured counters and resource observations are retained in the raw/reference captures. Timings describe this sequential macOS arm64 release harness; they are not whole-solver or backend-competitiveness results.

## Reproduction and evidence integrity

```sh
python3 -B scripts/run_wider_acceptance.py /private/tmp/wider.txt
python3 -B scripts/evaluate_wider_acceptance.py /private/tmp/wider.txt
WIDER_EVIDENCE=/private/tmp/wider.txt python3 -B -m unittest discover -s scripts -p test_wider_acceptance.py
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
rustfmt --edition 2024 --check src/wider_acceptance_challenge.rs
```

The fixture freezes actual matrix/RHS hashes and the ordered non-timing result/iterate/failed-attempt evidence for all four rounds. Full quoted failure messages are retained, including timing-like tokens inside errors. The verifier rejects missing, truncated, duplicate and altered evidence, invalid certificates and exceeded budgets. Source/lockfile hashes and executable identity remain in provenance. Tests also supply a mathematically false zero enclosure for a wrong answer independently of capture hashes, and verify that an inaccurate supported answer fails the gate. Assertions must remain enabled.

Artifacts: [complete raw capture](benchmarks/wider-acceptance-v1-2026-11-12.txt.gz), [exact references, conditioning, findings and costs](benchmarks/wider-acceptance-reference-v1-2026-11-12.txt.gz), [versioned fixture](benchmarks/wider-acceptance-fixtures-v1.json), and [validation](benchmarks/wider-acceptance-validation-v1-2026-11-12.txt).

Retain the policy only for its explicitly proved requests. Benign signed cancellation, finite weight search, greedy matching, ordering sensitivity, strong grading, tiny transformations and incomplete references for larger declined systems remain concrete limitations. Preserve the original ticket-24 non-adoption finding. Any later numerical correction needs a distinct identity and replay on this same corpus before claiming to pass. Ticket 29 must reconcile this frozen assessment with later lifecycle/tiny-RHS choices; this challenge supplies no LP-engine planning approval.

## Standards review

Reviewed `950eda5...6765fe7` independently against AGENTS.md, domain guidance and ADRs 0003/0008. No documented-standard breaches were found. The reviewer noted one nonblocking judgment-call smell: positional request/count tuples (`key[:3]`, `key[4]` and composite counter keys) extend an existing evaluator pattern. Named records could reduce coupling if these tools grow; no extra abstraction was introduced for this bounded challenge.

## Spec review

The independent review found no missing or partial ticket-28 requirement, scope creep, mathematical discrepancy or incorrect implementation behavior. It checked the frozen-source isolation, all 47 historical controls, original-bit point references and sufficient bounds, full-work caps and absence of an operational known-answer/unit-RHS oracle.

Final review findings: Standards has one minor, nonblocking readability note and no documented-standard breaches; Spec has zero material findings. No policy correction or new adoption claim results from either review.
