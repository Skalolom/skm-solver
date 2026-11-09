# Broader fresh basis acceptance — fresh-acceptance-v1

**Recommendation: evaluate the restricted extension through ticket 21 and independently challenge it in ticket 22.** The experiment establishes sufficient readiness for 25 of 29 retained bases, compared with 15 under the previous fixed-weight, supplied-order comparison rule. It supports ten additional bases without changing the supplied coefficient/RHS bits or numerical solve path. This is a fresh-checkpoint experiment; lifecycle acceptance and the general conditioning estimator are unchanged. LP-engine planning remains subject to ticket 23.

## Contract and construction

The proposed rule supplements the sufficient supplied-system accuracy contract introduced by the online-accuracy study. It does not repair the historical heuristic condition estimate or reinterpret that estimate as an upper bound. Basis readiness requires an outward-rounded comparison proof in **both** directions; each candidate additionally requires its own forward/backward error enclosure.

Try the supplied row order first, starting normal weights from the numerical column factors and transpose weights from the numerical row factors. For each direction, test the seed and at most 32 successive positive-weight proposals. For the corresponding matrix M, propose

    w_next[i] = seed[i] + sum(j != i, abs(M[i,j])/abs(M[i,i]) * w[j]).

These are ordinary f64 proposals, with no assumed convergence or accuracy. Every proposed vector faces the existing outward-rounded sufficient comparison check. Overflow, absent diagonals, unsuccessful search and unusable weights remain unsupported outcomes. Search arithmetic is never itself a proof.

If the native order fails, try one greedy row ordering. Process columns in supplied order, choosing the largest-magnitude coefficient in an unused original row; ties choose the smallest row index. No augmenting search or backtracking is performed. An unmatched column means unavailable proof, rather than a singularity claim. The ordering can miss usable alternatives. Repeat the same bounded weight search on this ordered matrix.

With ordered row i corresponding to original row p[i], normal proof equations use P b and the unchanged candidate x. Transpose proof equations use P x and unchanged b. Witnesses follow the candidate mapping; transpose component bounds and weights are mapped back by P transpose. All returned candidates, witnesses and bounds use original coordinates. Row reordering moves exact coefficient bits; it does not numerically rescale or round them. LU and refinement continue to use the original supplied system with its original fixed numerical scaling.

For positive weights w, let d[i] = abs(M[i,i])*w[i] and q = max_i sum(j != i, abs(M[i,j])*w[j])/d[i]. Strict q < 1 implies nonsingularity and bounds the weighted infinity norm of M inverse applied to r by max_i abs(r[i])/d[i]/(1-q). Operational d rounds downward; nonnegative sums, ratios and propagated bounds round upward. Existing enclosed original-equation dot products use TwoSum/FMA remainders and explicit subnormal allowances. The arithmetic assumptions remain finite IEEE f64, round-to-nearest operations, fused mul_add and gradual underflow, without reassociation/fast-math.

A witness v is arbitrary: its solve is not trusted. Enclose b-M*x-M*v, apply the comparison bound to that remainder, and add abs(v) to obtain an absolute error bound on x. This retains cancellation without rounding x+v. Normalize conservatively by max(1, norm(x)-norm(error_bound)). Acceptance requires forward upper bound <= 1e-10 and backward upper bound <= 1e-12. Known vectors and exact references never enter this decision.

## Bounded work and scope

Proof search performs at most two orderings, 132 direction-specific comparison checks and 128 weight-update passes. The separate old-readiness baseline adds at most two comparison checks. Per-candidate assessment separately recomputes its direction’s comparison check once, encloses two residual expressions and accumulates row norms in fixed sparse passes; these are outside the search counters. Each search/check pass visits sparse coefficients; the one permutation import sorts each column by its new row indices. Proof storage and temporary sparse copies are O(nnz+n); this excludes LU fill and harness dense fixtures.

Candidate generation reuses the existing diagnostic refinement path: at most three shared corrections, one numerical fresh-factorization attempt and R+3 <= 6 raw solves, including the witness. The initial factorization is separate from the single numerical retry. Failed work is counted. Observed maxima are 64 weight passes, 66 comparison checks and six raw solves; no exhaustive unit-RHS probe occurs. A successful proof can coexist with an unrepresentable answer; proof readiness alone never returns an answer.

The supported class remains restricted to bases for which one of these two orderings and bounded searches establishes the weighted comparison conditions. General nonsingular matrices, full H-matrix recognition and universal conditioning bounds are not established. Imported-input uncertainty and cyclic subnormal witness availability remain separate tickets. Existing optional fixed-coefficient RHS sensitivity semantics are reused, but this study supplies no uncertainty model and makes no imported-input confidence claim.

## Corpus and independent validation

The 29 cases include all seven original workload initial bases, healthy and strongly scaled 64-row checkpoints 1, 4 and 32, retained triangular families at dimensions 8/16/20 and binary scales +/-400, two 64-row Poisson cases, Grcar/Hilbert controls, the original permuted basis, a new ordered example, the previously rejected off-diagonal 2x2 basis, stagnation, computed-zero, singular, unsupported rotation and unrepresentable cases. Actual supplied matrices, scaling factors, RHSs and known vectors are pinned by [the fixture manifest](benchmarks/fresh-acceptance-fixtures-v1.json) and emitted as exact f64 bits in the capture.

Each case has normal/transpose requests, generated/alternate RHSs and correction budgets 0/3: 232 requests per round, with one warm-up and three measured rounds, totaling 928 trials. Explicit-RHS failure controls retain that RHS under both pattern labels; they are repeated observations, not additional distinct systems. The numerical scaling for retained updated checkpoints is selected from the initial basis, matching the earlier experiments; each checkpoint is then freshly factorized, without applying etas in this experiment.

The independent Python evaluator uses exact rational arithmetic on emitted bits. Small systems (dimension <=20) receive exact point solutions or explicit Singular/OutsideF64 reference classifications. Every emitted enclosure is independently recomputed using the exact ordered equations, the actual weights and witness, and both readiness conditions. Returned small-system answers must also enclose their exact point solution. Larger supported answers use independently verified sufficient original-equation error bounds, labeled OriginalEquationBound; these are upper bounds, not point-error measurements. Larger declined requests without point references remain UnavailableGeneralSparse. Point and bound categories are kept separate.

Supplied-system error, error relative to a known generating vector and RHS-generation error are separate fields. For larger supported generated systems, exact original-equation residuals plus the sufficient inverse bound give a separately labeled RHS-generation upper bound. A supplied-bit answer does not recover pre-import information.

## Results

| Phase | Supported | Rejected by accuracy bound | Unsupported proof | Unavailable candidate |
| --- | ---: | ---: | ---: | ---: |
| Warm-up | 188 | 4 | 24 | 16 |
| Measured | 564 | 12 | 72 | 48 |

Every one of the 752 supported answers passes the independent enclosure audit. Maximum small-system supported point error is 8.635165e-12; maximum supported supplied-error upper bound is 1.332076e-11; maximum exact backward error is 1.899501e-16. Known-vector error reaches 4.353959e-6 on strongly scaled systems and remains distinct from supplied-system accuracy.

The ten additional ready bases are the original permuted-3, ordered-3, off-diagonal-2, five triangular cases, unshifted 64-row Poisson and the stagnation control. All eight requests per round for each additional basis are supported. The 32-pass search is enough for this Poisson case; it is not a dimension-independent availability guarantee for larger Poisson systems.

Grcar, Hilbert and the nonsingular rotation retain unsupported proof outcomes. Singular and out-of-f64 controls retain unavailable candidates. Four strong-scale, zero-correction requests per round remain rejected despite backward-valid candidates; they are not promoted by accurate offline diagnostics. Readiness includes the unrepresentable basis, so the 25 ready bases must not be read as 25 fully solved cases.

## Costs and provenance

Reference host: Apple M4, 10 logical CPUs, 25,769,803,776 bytes memory, macOS 26.6.2 ARM64; rustc/cargo 1.99.1, faer 0.24.4, locked dependencies and the default Cargo release profile. Solving explicitly uses faer sequential parallelism. The runner's combined sysctl command was denied inside the sandbox; the hardware identifiers above were read separately with the authorized sysctl command and retained in the validation record. Metadata preserves the original command failure rather than substituting a success.

Across all measured requests, phase microseconds are:

| Phase | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| Baseline and proposed proof | 0.542 | 6.916 | 173.000 |
| Initial scaling/import/factorization | 1.250 | 14.917 | 134.250 |
| Candidate/refinement/witness request | 2.042 | 15.021 | 575.333 |
| Per-candidate enclosure | 0.041 | 13.292 | 86.125 |
| Seam total | 5.042 | 79.437 | 638.667 |

The report is a small fresh-checkpoint experiment with heterogeneous cases; these aggregate medians do not predict an LP solve cost. Complete per-case/direction/RHS/budget warm-up and measured phase spreads are retained in the independent analysis. Witness time is inside request time, and setup/request totals contain their internal numerical work. The outer wall time additionally includes adapter input construction. Exact-reference validation is a separate Python process outside all operational phase timings. Its runtime is not an algorithm performance claim.

The measured child process took 0.758039 seconds including fixture generation, warm-up, measurement and reporting. Exact-child wait4 peak RSS was 8,503,296 bytes; it includes the harness, backend, work vectors and temporary copies and is not owned sparse-basis storage. Host memory observations remain separate in the capture. No new eta-cap choice or backend replacement follows from these timings.

The capture records starting commit f70734900dd362e0674dc46a95364463c4903c79 with the ticket-18 working changes identified by all 36 source/fixture hashes. Executable SHA-256 is 0d4c7f49eacf33ac9dc1b11f95b237614d76a6b6054da81bea40ce5344c47558. The recorded git SHA alone does not identify the uncommitted source; the hashes do. Historical reports, parent specification, ADRs and eta cap 8 remain unchanged.

## Reproduction and evidence

    python3 -B scripts/run_foundation_benchmark.py /tmp/fresh-acceptance-v1.txt --fresh-acceptance
    python3 -B scripts/evaluate_fresh_acceptance.py /tmp/fresh-acceptance-v1.txt > /tmp/fresh-acceptance-v1-analysis.txt
    FRESH_EVIDENCE=/tmp/fresh-acceptance-v1.txt python3 -B -m unittest discover -s scripts -p test_fresh_acceptance.py

The evaluator checks source/fixture hashes against the current checkout, so reproducing historical captures requires the matching sources. Debug builds decline this study. The release command exits zero when the research capture completes, including retained rejected/unavailable cases; independent evaluation supplies the accuracy verdict.

- [Complete raw observations](benchmarks/fresh-acceptance-v1-2026-11-09.txt.gz).
- [Independent references, counts and phase spreads](benchmarks/fresh-acceptance-reference-v1-2026-11-09.txt.gz).
- [Validation record](benchmarks/fresh-acceptance-validation-v1-2026-11-09.txt).

Observed red/green tests cover row ordering, positive-weight discovery and missing evidence. Focused seam regressions retain unsupported, singular and unrepresentable requests. Capture tests reject missing/duplicate inputs, results, iterates, attempts and summaries; altered candidates/bounds/orderings; and excessive raw solves, probes, corrections, retries or search work. Full Rust validation and the two-axis review are recorded with the evidence.

Separate Standards and Spec reviews against the implementation’s starting fixed point report **0 findings each**. Spec checked both-direction mappings, mathematical acceptance, bounded work, evidence completeness and deferred adoption. The final documentation clarification separates proof-search counters from baseline and per-candidate checking work; numerical sources and retained captures are unchanged.
