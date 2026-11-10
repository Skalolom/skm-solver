# LP-engine planning readiness — planning-readiness-v1

**Verdict: retain faer provisionally and keep LP-engine planning blocked.** The selected revised basis policy returns accurate supported answers, but its sufficient readiness class still declines benign nonsingular bases. The independent challenge's accuracy pass is preserved through integration; its availability failures are also preserved. This study does not authorize an LP-engine ticket breakdown, change the experimental eta cap 8, or demonstrate a backend defect warranting replacement.

## Selected policy and reconciliation

The evaluated policy is `BoundedPolicy::revised()`, identified as `ticket21-revised-at-4157175`. Its complete numerical-source, Cargo manifest and lockfile digest map is frozen in [the study fixture](benchmarks/planning-readiness-fixtures-v1.json). That map is identical to the numerical-source map frozen by ticket 22; this ticket changes recorder/evaluator code, not basis arithmetic. The original default policy and historical studies remain unchanged.

The selected contract adopts the justified ticket-18 bounded positive-weight/row-ordering proof, ticket-19 caller-declared whole-box uncertainty diagnostics, and ticket-20 zero-witness fallback. It preserves finite IEEE f64 supplied equations, round-to-nearest, fused multiply-add, gradual underflow and outward bounds without reassociation/fast-math. Both normal and transpose readiness must be proved. Each returned answer additionally needs original-system relative forward error <= `1e-10` and backward error <= `1e-12`; tighter configured limits remain binding. Known vectors, exact references and exhaustive unit probes are absent from operational acceptance.

Ticket 22 froze the fresh-request path, which generates diagnostic candidates before applying the sufficient enclosure. The lifecycle caches the same proof, checks candidates during bounded solving, can retain eta updates, and permits a zero witness after a failed witness solve. Uncertainty diagnostics follow nominal solving independently. These are different operation boundaries even with unchanged proof arithmetic, so matching source hashes alone is not used as a compatibility verdict.

This study replays **all 47 ticket-22 and all 29 ticket-18 matrices**, each with its exact supplied matrix, fixed scaling, RHS, direction and correction budget. Both supported and declined controls are retained. Across five rounds, all 1,270 challenge and 940 development requests that were supported by the frozen fresh policies remain accepted and independently accurate under the selected lifecycle. No replay gains or loses support. Unsupported fresh candidates become unavailable operational requests when basis initialization lacks a sufficient proof; they are not returned answers. Candidate-unavailable and accuracy-bound-rejected cases remain explicit numerical failures/unavailable requests. The complete comparison inventory is in the independent analysis.

## Study design and retained coverage

The locked release study uses explicit faer sequential execution. There are two warm-up rounds and three measured rounds. Each lifecycle round executes Full, Eta1, Eta4, Eta8 and Eta16 in a rotating order; odd rounds reverse case order. Every trial records its ID, round, position, phase, repeat, cap, mode and reversal. Session order and complete non-timing transcripts are frozen and verified.

The 37 lifecycle configurations contain all 27 ticket-21 configurations, all seven earlier dense-generated basis workloads, and the earlier sparse-storage sequences at dimensions 256/1,024/2,048. Coverage includes healthy and strongly scaled bases, sparse widths 3/9, the 128-row 64-update sequence, ordering-sensitive updates, triangular/Poisson cases, both retained 1,024-row cyclic schedules, rollback, scheduled refactorization, pivot recovery and normal/transpose eta overflow. Singular, unsupported rotation/Grcar/Hilbert/Vandermonde, unsafe coefficient transforms, unrepresentable answers, nearby subnormal requests, zero/tight budgets and stagnation remain controls. The retained cyclic case names record their ticket-21 origins; the integrated trial's cap overrides the old cap embedded in those names, as explicitly recorded per session.

After the 25 cap trials, five separately framed replay rounds exercise the exact ticket-18/22 fresh systems. Two nonfinite matrix imports are rejected before basis operations, retaining infinity/NaN bits and zero solve/probe work. Six additional inaccurate small-residual diagnostic candidates are explicitly non-operational.

There are **4,110 sessions, 80,430 operations and 63,320 normal/transpose solve requests**. These include 925 parent lifecycle sessions, 2,425 independently fresh checkpoint sessions, 4,850 updated/fresh request comparisons and 760 exact-system replay sessions. Repeated fixed-RHS controls retain the original RHS under every label; repeated observations are not additional distinct equations. Actual accepted bases are assembled independently from emitted supplied columns. Rejected replacements preserve the prior columns/proof/eta state; retries preserve the identical actual system and request. Every compared updated/fresh pair has the same basis, RHS, direction, uncertainty declaration, scaling and policy limits.

Timing totals are not directly comparable with ticket 17: that study used different policy/legacy/exhaustive modes, a different family inventory and repeat schedule, and different checking/diagnostic boundaries. Ticket 21 used a fixed-cap baseline/revised comparison; ticket 22 measured fresh diagnostic-candidate requests. Here cap comparisons share the selected operational contract, actual columns/RHSs and uncertainty workload. No percentage improvement against those historical totals is inferred.

The parent specification, prior reports and prior observations are preserved. Historical raw/reference captures and the earlier chunked numerical-readiness study are SHA-pinned. This integrates their findings without treating earlier heuristic or exhaustive f64 diagnostics as exact truth.

## Independent accuracy and uncertainty evidence

The streaming Python evaluator uses exact rational values reconstructed from supplied f64 bits. Every returned answer is checked against original equations through an exact point reference or an independently verified sufficient comparison enclosure. Both readiness directions, actual row mappings, arbitrary witnesses, residual rounding margins and component/relative/backward bounds are verified independently of LU/eta arithmetic. Small systems receive exact supplied-system solutions, with singular and outside-f64 categories retained. Larger supported answers receive sufficient original-equation bounds, not f64 differential-solve certificates.

All **55,235 returned operational answers** pass: 15,245 exact point references and 39,990 independently verified sufficient bounds. Maximum accepted point error is `1.364268984e-11`, maximum supplied-system sufficient upper bound `1.419664082e-11`, and maximum exact backward error `1.736661714e-15`. These finite-family observations do not prove a universal estimator guarantee.

Returned generating-vector error reaches `7.314801704e-6`. RHS-generation point error across all referenced systems, including declined ill-conditioned controls, reaches `2.928087704e1`; the largest sufficient RHS-generation upper bound is `1.227763596e-4`. These quantities concern different information and must not be read as accepted supplied-system errors. Direct-RHS records have `known=none`; generating-vector and RHS-generation errors are unavailable for those requests, and absent metrics do not mean zero. The analysis emits separately labeled per-request point/bound, backward, generating-vector and RHS-generation metrics for the first measured repeat of each cap/replay, while checking every repeat.

Of 8,085 requests without a returned answer, 3,945 have ordinary representable exact point references, 190 have outside-f64 references, 900 are singular, 320 retain unavailable general sparse references, and 2,730 have a sufficient basis proof without a returned-answer accuracy result. The last category does not assert the accuracy of an unavailable answer. Missing references never inherit an answer from another f64 solve. Nonfinite imports remain a separate `NonfiniteInput` category. All six non-operational diagnostic candidates remain inaccurate despite small backward errors.

Unknown input assumptions produce Unavailable confidence even when nominal solving succeeds. Fixed means the caller asserts real inputs equal the supplied bits. A Box means the caller supplies finite nonnegative absolute coefficient/RHS radii, including structural zeros, in original coordinates. A supported whole-box contraction proves nonsingularity and bounds every perturbed solution under those assumptions; it is not a probability or an automatically established import-error model. Invalid and unsupported boxes remain distinct from nominal solve failure. Normal/transpose variation and combined enclosures are checked independently, including 1,901 small-system perturbation corners. The hypothetical SmallBox/LargeBox fixtures do not establish measurement or decimal-import confidence. Confidence totals are 17,350 Supported, 37,270 Unavailable, 6,700 Invalid and 2,000 Unsupported; they remain separate from nominal operation outcomes.

## Complete operation outcomes

| Phase | Operation | Accepted | Numerical failure | Unavailable |
| --- | --- | ---: | ---: | ---: |
| Warm-up | Factor | 1,462 | 182 | 0 |
| Warm-up | Replace | 5,170 | 30 | 0 |
| Warm-up | Solve | 22,094 | 1,642 | 1,592 |
| Measured | Factor | 2,193 | 273 | 0 |
| Measured | Replace | 7,755 | 45 | 0 |
| Measured | Solve | 33,141 | 2,463 | 2,388 |

Totals are 71,815 accepted, 4,635 failed and 3,980 unavailable operations. Request failures and unavailable bases remain in every denominator. Operational answers are separate from the six diagnostic candidates. A completed investigation or accurate offline candidate never changes a refusal into support.

The fixed work limits are zero raw solves at initialization, at most one entering-column solve per replacement, and at most `R+4 <=7` attempted raw solves per request, including failed transforms/witness work. Each operation shares at most three corrections and one numerical fresh-factorization attempt after initialization. Proof discovery permits two orderings, 132 comparison checks and 128 proposal passes; cached request proofs require bounded additional original-equation checks. Observed maxima are seven request attempts, three corrections, one retry, two orderings, 66 comparison checks and 64 weight passes. Input boxes add zero numerical solves/refactors and at most one comparison, two inverse-bound applications and two visits per stored radius; observed maximum visits are 8,206. Every operational exhaustive-probe count is zero. Independent exact unit solves belong solely to offline references.

The verifier checks the complete ordered non-timing transcript for every session, including returned answers, witnesses, enclosures, confidence declarations, intermediate diagnostics, full failure text, actual columns, state changes and storage observations. It rejects missing/truncated/duplicate/altered evidence, invalid bounds, changed policy/history/provenance and exceeded work. Named timing fields may vary; timing-like text inside a quoted error remains evidence. It also verifies the independent operation inventory, matrix assembly, rollback, fresh comparisons, uncertainty theorems and work relationships. Assertions must be enabled.

## Equivalent cap comparisons and costs

Full uses the implementation's cap-1 scheduling branch: every accepted replacement freshly factorizes the actual candidate before any entering-column solve. Eta1 deliberately repeats that identical full-refactor path under the cap label. Neither stores etas. Full is an operational comparator under the same checking contract, not an independent accuracy oracle.

All 37 parent sequences have equivalent actual basis/RHS histories across caps. **Twenty-three** complete successfully for every cap and measured repeat. Their 345 measured samples form the complete comparison cohort. The other 210 measured samples are equivalent partial paths and remain separate; they are not treated as completed solves when comparing totals. The 230 complete and 140 partial warm-up samples are also separate. No diverged actual-input cohort was observed.

| Mode | Parent operation wall ms: min / median / max | Nominal total ms: median | Maximum eta f64 payload bytes |
| --- | ---: | ---: | ---: |
| Full | 90.013 / 90.241 / 90.479 | 86.962 | 0 |
| Eta1 | 90.196 / 90.533 / 90.701 | 87.229 | 0 |
| Eta4 | 81.618 / 82.345 / 82.841 | 79.040 | 49,152 |
| Eta8 | 82.979 / 83.156 / 83.250 | 79.858 | 114,688 |
| Eta16 | 85.057 / 85.185 / 85.306 | 81.880 | 196,608 |

The complete cohort includes the long-update, strong-scale, larger sparse, ordering and recovery sequences. The comparison sums parent operations only; independently fresh checkpoint sessions are retained and audited separately. Input confidence time is inside operation wall time and outside nominal numerical `total_ns`. Nested phase times must not be added twice. Per-case/phase/repeat totals, failures, memory and all measured phase spreads remain in `SEQUENCE` observations and the final audit JSON.

Phase values below are milliseconds per complete-cohort repeat: median [minimum, maximum].

| Phase | Full | Eta1 | Eta4 | Eta8 | Eta16 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Proof search | 3.516 [3.488, 3.520] | 3.495 [3.487, 3.514] | 5.819 [5.778, 5.919] | 6.556 [6.513, 6.562] | 7.180 [7.140, 7.202] |
| Original check | 48.322 [48.232, 48.696] | 48.545 [48.484, 48.721] | 48.678 [48.212, 48.847] | 49.015 [48.994, 49.200] | 49.143 [48.876, 49.267] |
| LU kernel factorization | 13.235 [13.219, 13.259] | 13.264 [13.233, 13.269] | 3.967 [3.953, 3.984] | 2.209 [2.189, 2.235] | 1.295 [1.295, 1.306] |
| LU kernel solve | 5.365 [5.329, 5.379] | 5.380 [5.369, 5.411] | 5.971 [5.897, 5.991] | 6.685 [6.673, 6.728] | 7.560 [7.534, 7.621] |
| Eta apply | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.532 [0.531, 0.537] | 1.606 [1.602, 1.607] | 3.680 [3.672, 3.683] |
| Scaling | 6.008 [5.975, 6.023] | 5.999 [5.974, 6.015] | 5.929 [5.887, 5.964] | 6.012 [5.993, 6.016] | 5.999 [5.992, 6.026] |
| Unscaling | 2.408 [2.386, 2.417] | 2.401 [2.396, 2.413] | 2.346 [2.343, 2.368] | 2.401 [2.394, 2.401] | 2.401 [2.394, 2.402] |
| Sparse import | 2.200 [2.197, 2.238] | 2.213 [2.205, 2.225] | 0.651 [0.646, 0.653] | 0.364 [0.354, 0.370] | 0.209 [0.207, 0.216] |
| Refinement | 0.003 [0.003, 0.003] | 0.003 [0.003, 0.003] | 0.003 [0.003, 0.004] | 0.004 [0.003, 0.004] | 0.004 [0.003, 0.004] |
| Recovery | 17.499 [17.479, 17.546] | 17.539 [17.492, 17.541] | 4.489 [4.470, 4.500] | 2.019 [2.017, 2.054] | 0.767 [0.766, 0.777] |
| Answer mapping | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.015 [0.014, 0.015] | 0.047 [0.046, 0.048] |
| Input confidence | 2.628 [2.626, 2.634] | 2.648 [2.638, 2.655] | 2.651 [2.616, 2.653] | 2.638 [2.636, 2.642] | 2.645 [2.639, 2.656] |

Eta-build time and declaration/RHS-construction time are not separately exposed by this recorder. Initial scaling-factor selection and corpus construction occur outside operation clocks, inside child elapsed; transformation with the fixed factors remains measured. Eta building is included in operation/checking totals; declaration/RHS construction, input formatting and output are included in trial/child elapsed time. LU fill/allocator/backend workspace and proof-cache allocation capacities are not exposed as owned storage counters. These unavailable measurements are not zero. No cap default is selected from overall elapsed time or offline-reference totals. This heterogeneous basis corpus and three repeats do not justify changing experimental cap 8.

Observed maxima for reserved original sparse storage, reserved scaled sparse storage and eta f64 payload are 180,224, 115,072 and 196,608 bytes, respectively; maxima need not coincide. Sparse counters include reserved column-vector headers and `(row,value)` capacity. Eta payload counts f64 components only, excluding eta headers, positions and spare capacity. The child peak RSS is 16,367,616 bytes (wait4, exact benchmark child), including backend, harness and temporary state. It is not owned basis storage. Host memory observations are retained separately. The child elapsed 11.925 seconds including emission of the complete multi-GB evidence. Operational trial wall spreads are retained by mode; these totals include harness construction/reporting and are not solver timings.

Independent exact answer/bound/input checks consumed 15.794 seconds of inner reference work. The complete evaluator took 57.118 seconds including streaming, hashing, inventory/state checks, replay compatibility and reporting. These offline costs are outside every operational timing above. Offline process-memory cost is not measured. No overall LP runtime, benchmark competitiveness or production cap recommendation follows.

## Gate assessment and next action

| Gate | Assessment | Consequence |
| --- | --- | --- |
| Breadth of basis support | Still restricted to sufficient absolute comparison proofs found by bounded ordering/weight search. Accurate saddle, reflection and graded/permuted-cycle candidates remain declined. | Blocks planning a general LP engine around the present acceptance interface. |
| General conditioning/acceptance reliability | Supported per-request bounds pass, but historical estimator misses and inaccurate exhaustive diagnostics remain unresolved as general estimators. | Keep the sufficient per-request contract; do not infer universal conditioning reliability or promote unsupported candidates. |
| Imported-input confidence | Conditional whole-box semantics and mappings pass. Absent assumptions remain Unavailable; hypothetical radii supply no real import model. | The diagnostic contract is usable only with caller-justified assumptions; it does not close a universal imported-input confidence claim. |
| Subnormal witness availability | Adopted zero-witness fallback supports the retained cyclic lifecycle requests under original-equation bounds. Strict primary transforms, unrepresentable answers and tight budgets still refuse some requests. | Retained witness blocker is addressed for the demonstrated domain; general subnormal availability remains restricted. |
| Backend suitability | Accepted answers and bounded recovery pass; no new independently demonstrated faer defect is exposed. Refusal is often due to our sufficient proof/search/transform contract. | Retain faer 0.24.4 provisionally. No evidence justifies backend replacement or a new backend contest. |

The actionable blocker is a justified wider operational acceptance strategy for benign nonsingular bases, including signed cancellation and greedy matching misses, with retained challenge replay and bounded cost. A second limitation is lossless primary transformation/representability availability for tiny requests and the lack of point references on some large declined cases. Any revised acceptance arithmetic must receive a new policy identity and replay the same actual corpus before claiming a gate pass. If a future case instead isolates a backend factor/solve limitation against independent original-equation references, evaluate that demonstrated limitation separately.

No architectural decision changes: ADR 0003's conditional sparse-LU direction, ADR 0008's eta-first design and ADR 0005's reference platform remain consistent with these observations. No LP-engine, bindings, integer-search or full-LP benchmark work is implemented or authorized by this negative assessment. A later evidence-backed positive planning verdict is still required before breaking down the LP engine.

## Reproduction and retained artifacts

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/planning-v1.txt --planning-readiness
python3 -B scripts/evaluate_planning_readiness.py /tmp/planning-v1.txt > /tmp/planning-analysis.txt
PLANNING_EVIDENCE=/tmp/planning-v1.txt python3 -B -m unittest discover -s scripts -p test_planning_readiness.py
```

The release recorder exits zero after complete capture, including intentional failures. Evaluator success means that evidence and accuracy checks passed; its explicit verdict remains negative for LP-engine planning. Debug builds decline this study. Reproduction requires matching source/fixture hashes; historical artifacts retain their original contracts and require their matching checkouts.

The retained raw directory contains ordered chunks of one XZ stream, with compressed and decoded lengths/SHA-256 values in its manifest. Pass that directory directly to the evaluator or `PLANNING_EVIDENCE`; it streams and verifies every chunk plus the decoded payload. Do not parse the chunks independently. The source-hashed recorder/evaluator reuse was also replayed against ticket 21's original six-test evidence suite.

Reference host: Apple M4, 10 logical CPUs, 25,769,803,776 bytes RAM, macOS 26.6.2 arm64; Rust/Cargo 1.99.1, faer 0.24.4, Python 3.14.6. The locked default release profile, environment overrides and toolchain commands are retained. The runner's combined sysctl read was sandbox-denied and remains in metadata; a separate authorized read confirmed those hardware values. Policy/review baseline is `41571759d06b6fa711a4b23c115f4b313b5b8a33`; final capture Git base is `37fbc39f1ec143f7ae24332debf2d4372a4cff12` with the subsequent metadata-parser refactor identified by all 51 source/fixture hashes. Executable SHA-256: `15e91ca1bf39f51d17cf388bd504dfdc8d75bd21357209ff5de39d2acf91e063`. The binary and every captured digest are checked against the final source checkout.

- [Complete chunked raw observations](benchmarks/planning-readiness-v1-2026-11-10/manifest.json).
- [Independent reference, compatibility, availability and phase analysis](benchmarks/planning-readiness-reference-v1-2026-11-10.txt.gz).
- [Frozen policy, historical evidence, inputs, decisions and transcripts](benchmarks/planning-readiness-fixtures-v1.json).
- [Validation and separate review record](benchmarks/planning-readiness-validation-v1-2026-11-10.txt).


Separate reviews found no Spec gap and one low Standards duplication in session
metadata parsing. That parsing is now shared. The Spec reviewer independently
replayed the initial retained XZ capture: all 80,430 events and 55,235 answers
passed, with published audit fields matching after excluding runtime counters.
The refreshed capture preserves all frozen inputs, outcomes and transcript
hashes; the metadata refactor changes no numerical policy. Final review results
are recorded in the linked validation record.

Final follow-up reviews report **0 outstanding Standards findings** and **0 Spec findings**. All 96 Rust tests, five integrated-verifier tests and six original lifecycle-verifier tests pass.
