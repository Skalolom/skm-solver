# Revised numerical foundation assessment — foundation-v2

Measured 2026-11-08 on macOS Apple Silicon for ticket 09. This is a repeated
synthetic basis experiment, not a full LP benchmark or a usable LP library.

## Verdict and subsequent gates

**Retain faer 0.24.4 provisionally; do not approve LP-engine planning yet.**
The integrated sparse, scaled seam returns accurate normal and transpose answers
on the completed sequences, with bounded recovery, rollback, and correction
budgets. Operational checks avoid exhaustive unit probing, and finite update
caps trade repeated factorization against eta work. However, three unresolved
numerical-policy gates prevent treating this as an approved LP foundation:

1. The bounded inverse-norm estimator misses the retained conditioning
   rejection: about 333,333 operationally versus about 500,000 by exact
   supplied-system and exhaustive evaluation. Its tested answers are accurate;
   the missed gate remains a concrete limitation of the acceptance policy.
2. Conservative subnormal coordinate transformations reject decaying inverse
   tails in a well-conditioned 1,024-row cyclic basis. Operational and exhaustive
   paths differ in availability; fresh factorization does not remove the rule.
3. The strongly scaled transpose control still fails both supplied-system and
   generating-vector accuracy. Equilibration improves normal accuracy but does
   not consistently improve transpose accuracy. Integrated checks reject these
   bases before requests, so no successful integrated refinement is claimed.

Resolve and independently retest these policies through the same basis-solve
seam before a later LP-engine breakdown. There is no evidence here that changing
the LU backend alone repairs them. Keep bounded recovery, the existing limits,
and experimental default cap **8**. Caps **4 and 8** are useful further-study
candidates; neither is a universal threshold. No production-policy or
whole-solver competitiveness claim follows from synthetic sequences.

The conditional backend evaluation in [ADR 0003](adr/0003-use-sparse-revised-simplex.md),
eta/refactorization direction in [ADR 0008](adr/0008-start-with-eta-basis-updates.md),
and reference platform in [ADR 0005](adr/0005-benchmark-on-macos-apple-silicon.md)
remain appropriate. No architectural decision or parent spec is changed.

## Reproduction and retained evidence

Run from the repository root with the committed lockfile and a Rust 2024 toolchain:

```sh
python3 scripts/run_foundation_benchmark.py /tmp/foundation-v2.txt
python3 scripts/evaluate_foundation_benchmark.py /tmp/foundation-v2.txt > /tmp/foundation-v2-analysis.txt
```

The first command builds `cargo build --locked --release`, records metadata,
then runs `--basis-foundation-benchmark` in a separate child. **Expected child
and wrapper exit code: 1**, because failures remain in the corpus. Run the
second command even after that exit. Its successful exit validates completeness,
equations, references, retry bounds, and the reported summaries; it does not
reclassify failed requests as solved. Python uses only its standard library.
Keep assertions enabled when running the evaluators.

- [Complete raw output, gzip](benchmarks/foundation-v2-2026-11-08.txt.gz):
  110,703,692 uncompressed bytes, including every warm-up, failure, unavailable
  request, diagnostic step, actual small reference system, setup, and timer.
- [Independent evaluation and repeated summaries, gzip](benchmarks/foundation-v2-analysis-2026-11-08.txt.gz):
  per-trial counts, every case/cap/mode sample, per-phase median/minimum/maximum,
  comparable completed paths, and exact strong-control references.
- [Child progress log](benchmarks/foundation-v2-progress-2026-11-08.txt).
- [Archived analysis-tool snapshot](benchmarks/foundation-v2-measured-analyzer-2026-11-08.py.gz)
  preserves the tool source hashed before measurement. The final offline
  postprocessor fixes parsing of the header's bare `f64` token and checks this
  archive against that original hash. `ANALYZER_VERSION` records both hashes.
  All runtime Rust sources, the runner, manifest, lockfile, and earlier oracle
  helpers are checked against the raw metadata's SHA-256 values. No measured
  runtime source or observation was changed by that offline correction.

The raw `METADATA` captures tool output, environment, executable hash, and source
hashes. Its Git HEAD is the starting ticket-08 commit
`ec5f02a776ebf256d2da62fb161e637ed06cbdfa`; the working-tree source hashes identify
this ticket's additional measured code. A rebuild need not produce the same
executable hash on another toolchain or platform.

Environment: Apple M4, 10 logical CPUs, 24 GiB physical RAM
(25,769,803,776 bytes), macOS 26.6.2 (25G83), arm64,
`aarch64-apple-darwin`; Rust 1.99.1 (`58cf8f9c3`, 2026-10-13), LLVM 23.1.1,
Cargo 1.99.1 (`5f94df478`, 2026-08-27), Python 3.14.6. Default Cargo release
profile; recorded Rust flags, target-directory/target overrides, optimization,
LTO, codegen-unit, and debug overrides were unset. faer is pinned to **0.24.4**,
with Rayon disabled. Numerical work explicitly sets `Par::Seq`, uses `f64`,
and executes single-threaded.

All earlier reports, generators, commands, and retained observations remain
intact, especially [basis-v1](numerical-foundation-report.md) and
[sparse-safeguards-v1](sparse-numerical-safeguards.md). Direct timing ratios against
them are inappropriate: basis-v1 uses dense actual storage and exhaustive
validation, different caps and repetition boundaries; ticket 08 is a single
replay without warm-up. This version includes sparse storage, integrated
conditioning/refinement checks, explicit import/unscaling instrumentation,
repeated trials, order changes, and larger cases.

## Deterministic corpus and procedure

There is no RNG or downloaded LP corpus. The seven original `basis-v1`
definitions are reused directly from `benchmark_workloads`: `permuted-3` and
the six cyclic `(dimension,width,replacements,scale-power)` tuples
`(16,3,8,0)`, `(64,3,32,0)`, `(128,3,64,0)`, `(64,9,32,0)`,
`(64,3,32,1)`, `(64,3,32,2)`. Their exact formulas and literal permutation
fixture are unchanged and recorded in the original report. Row factors span
`1e-3..1e3` and `1e-6..1e6` in the two scaled controls. Their later actual
matrices are also factored at checkpoints 1, 4, and 32, even when an initial
factor was rejected. Unavailable sequential updates never masquerade as replayed
candidate bases.

Direct sparse workloads are:

| Dimension | Initial width | Replacements | Pattern | Provenance |
| ---: | ---: | ---: | --- | --- |
| 64 | 2 | 40 | Cyclic | Ticket-08 control |
| 256 | 2 | 24 | Cyclic | Ticket-08 control |
| 1024 | 2 | 16 | Blocks8 | Ticket-08 control |
| 1024 | 2 | 16 | Cyclic | Retained tail-underflow failure |
| 256 | 2 | 128 | Blocks8 | Longer chain |
| 512 | 7 | 64 | Blocks16 | Different sparsity |
| 2048 | 2 | 16 | Blocks8 | Larger sparse basis |

For zero-based column `j`, row factor is `q(i)=2^((i mod 5)-2)`.
Width-2 initial columns contain diagonal `4*q(j)` and
`-0.25*q(neighbor(j,1))`. Width-7 columns contain diagonal `15*q(j)` and
`(-1)^k/(k+1)*q(neighbor(j,k))` for `k=1..6`. Cyclic neighbors wrap around
the dimension; Blocks8/Blocks16 wrap within the containing block. At step `s`,
position `p=7*s mod n` gets diagonal `(5+s/16)*q(p)`, coefficient
`0.5*q(neighbor(p,3))`, and on odd steps `-0.125*q(neighbor(p,7))`.
The known vector is `(i mod 7)/4 - 0.5`. These are actual supplied columns,
not reconstructed eta columns.

Small fixtures reuse ticket 08: successful refinement followed by tightened
stagnation and zero-correction failures; candidate rollback and continuation;
singular, empty, and duplicate-index candidates; pivot recovery; normal and
transpose eta overflow; nonfinite requests and unrepresentable answers;
scaling-rounded singular originals; near singularity; rounded RHSs; strict
zero backward tolerance; and the estimator counterexample. Literal systems,
policies, and expected outcomes remain in `safeguards_probe.rs` and the prior
report. A cap-1 path may avoid an eta-overflow trigger by refactoring first;
it remains a valid equivalent-equation comparison, not an identical recovery
trace.

Every cap **1, 4, 8, 16** receives two complete warm-up suite replays, then
five measured suite replays: **28 trials**, 31 case names per trial, both
operational and exhaustive checking modes. Cap 1 refactors each candidate
replacement. Cap order rotates each round; mode order reverses on alternate
rounds. Each measured cap has both mode orders. Factors are fixed for an
instance, including replacements and recovery; changing equilibration requires
a new instance. Shared equilibration is measured separately for all fourteen
generated cases each trial. Stress fixtures supply explicit factors.

Normal and transpose RHSs are assembled from external actual columns before
requests. Successful complete paths have identical ordered input fingerprints
across repetitions and caps; source SHA-256 values and unchanged generators
provide the reproducibility basis. The fingerprints are noncryptographic
consistency checks. Failure paths can retain different accepted bases and are
excluded from completed cap comparisons. No recovery-dependent RHS sequence is
silently treated as the same completed work.

## Accuracy, reliability, and all outcomes

Limits are unchanged: backward error **1e-12**, forward indicator and external
known/supplied-system error **1e-10**, default corrections **3**, bounded
estimator **4 paired steps**, one fresh-factorization attempt per operation,
and the existing relative-pivot/transformation rules. Deliberately stricter
fixtures retain their own limits. The operational path never enumerates every
unit RHS: the evaluator checks `exhaustive_solves=0` and the existing hard raw
solve bounds on every operational event. Exhaustive mode independently exercises
the validation policy; both modes share numerical kernels.

External flat-coordinate multiplication checks every returned answer in the
original normal or transpose equations. Known vectors stay outside the seam.
The Python oracle additionally solves small **actual rounded** systems with
exact rational elimination from emitted IEEE-754 bits, including after accepted
updates, rejection/rollback, and recovery. It also recomputes exact original
backward error and the conditioning counterexample. Backend agreement is not
the accuracy oracle. Large cases use independent original equations and known
vectors, not a high-precision full inverse.

| Phase | Events | Accepted operations | Accepted solves | Numerical failures | Unavailable | Oracle failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Warm-up (8 trials) | 26,256 | 21,952 | 14,656 | 464 | 3,840 | 0 |
| Measured (20 trials) | 65,640 | 54,880 | 36,640 | 1,160 | 9,600 | 0 |
| All trials | 91,896 | 76,832 | 51,296 | 1,624 | 13,440 | 0 |

All **51,296** returned trial solve answers pass their external checks. Across
measured accepted answers, maximum known error is `1.333e-15`, original
backward error `5.415e-16`, and reported forward indicator `8.882e-11`.
Absolute residual reaches `8.741e183` on the intentionally enormous overflow
fixture's RHS near `1e200`; its normalized backward/known checks still pass.
For the 512-row width-7 and 2,048-row block cases, respective maximum absolute
residuals are `2.873e-14` and `2.276e-15`, with known errors `6.662e-16`
and `2.221e-16`. These maxima exclude failed/unavailable requests and the
separate backward-only strong controls below.

Every trial has 92 small reference records: 84 finite nonsingular systems
(62 accepted), four exactly singular systems, and four nonfinite inputs.
Across all trials this is 2,576 records, including 1,736 accepted references.
Every accepted reference passes the same supplied-system, known-answer when
present, and exact backward limits. Unreturned values remain absent; singular
and nonfinite systems have no ordinary nonsingular reference. Missing records,
paired modes, summaries, setup observations, or excess retries fail evaluation.

All declared failure-handling expectations pass, but **1,624 failures remain
unsolved operations**. They include rejected scaled controls and their fresh
snapshots; eight rejected candidates per replay in the operational 1,024-row
cyclic case; tightened refinement/zero-budget failures; candidate rollback;
nonfinite/unrepresentable requests; singular/near-singular/rounded-RHS/strict
fixtures; and exhaustive rejection of the estimator counterexample. The
13,440 unavailable operations are subsequent requests without an accepted
basis; they have no solved answer.

There are **54 outcome disagreements per trial**, 1,512 overall (432 warm-up,
1,080 measured), all from the two previously retained roots: the estimator
counterexample (three) and cyclic-tail policy (51). There are zero paired
returned-value disagreements above `1e-10`. The moderate and strong row-scaled
controls and their fresh snapshots remain rejected in both integrated modes.
Normal/transpose overflow and pivot recovery complete and continue with valid
requests. The refinement fixture includes successful one-correction solves,
followed by bounded failures under stricter requests; a passing scenario
expectation is never counted as a passing failed solve.

## Strong scaling: supplied system versus generating vector

Outside all repeated timing samples, sixteen backward-only controls replay
the original scale-power-2 case independently at checkpoints 0, 1, 4, and 32,
in both directions with scaling `None` or `RowsAndColumns`. Each replay starts
from the original basis, avoiding cross-request recovery clearing its eta chain.
All original input/RHS/output bits are retained. Exact rational supplied-system
solutions separate algorithmic solve error from loss during RHS generation.
Eight normal controls pass; **eight transpose controls are AccuracyFailure**.
Small backward errors alone do not establish forward accuracy.

| Scaling | Checkpoint | Direction | Supplied-system error | Generating-vector error | RHS generation |
| --- | ---: | --- | ---: | ---: | ---: |
| None | 0 | Normal | 5.889e-13 | 5.890e-13 | 1.613e-16 |
| None | 0 | Transpose | 5.715e-06 | 8.394e-06 | 4.354e-06 |
| None | 1 | Normal | 4.986e-13 | 4.986e-13 | 1.613e-16 |
| None | 1 | Transpose | 8.399e-06 | 8.394e-06 | 4.354e-06 |
| None | 4 | Normal | 5.276e-13 | 5.276e-13 | 1.323e-16 |
| None | 4 | Transpose | 1.178e-05 | 1.180e-05 | 4.354e-06 |
| None | 32 | Normal | 2.129e-11 | 2.129e-11 | 1.088e-16 |
| None | 32 | Transpose | 7.875e-06 | 6.509e-06 | 3.329e-06 |
| RowsAndColumns | 0 | Normal | 2.849e-16 | 3.553e-16 | 1.613e-16 |
| RowsAndColumns | 0 | Transpose | 1.119e-05 | 1.387e-05 | 4.354e-06 |
| RowsAndColumns | 1 | Normal | 2.480e-16 | 3.553e-16 | 1.613e-16 |
| RowsAndColumns | 1 | Transpose | 8.437e-06 | 1.136e-05 | 4.354e-06 |
| RowsAndColumns | 4 | Normal | 3.075e-16 | 3.553e-16 | 1.323e-16 |
| RowsAndColumns | 4 | Transpose | 8.437e-06 | 1.136e-05 | 4.354e-06 |
| RowsAndColumns | 32 | Normal | 3.538e-16 | 3.553e-16 | 1.088e-16 |
| RowsAndColumns | 32 | Transpose | 1.276e-05 | 1.609e-05 | 3.329e-06 |

Errors are infinity-norm relative to `max(1, ||reference||∞)`; generating error
uses the generating vector as reference. `RHS generation` compares the exact
solution of the supplied rounded system against that vector. They need not
add, since their error directions differ. At checkpoint 0, scaling reduces
normal supplied error from `5.889e-13` to `2.849e-16`; at checkpoint 32 from
`2.129e-11` to `3.538e-16`. Transpose supplied errors stay around `1e-5`,
sometimes improving and sometimes worsening with scaling, above `1e-10` in
all cases. RHS-generation error is itself around `3e-6..4e-6` in transpose.
Neither source of error is hidden behind the other.

These legacy controls accept small backward error and do not implement the
integrated forward/refinement gate. The integrated instance rejects the basis
at initial checks, including fresh snapshot checks, before a request can be
refined. Therefore this evidence shows no integrated refinement repair for
strong scaling. Successful refinement elsewhere does not close this gate.

## Repeated timings and cap evidence

Times below are milliseconds, **median [minimum, maximum]** across five measured
complete replays for each cap/mode. They are within-process variation, not
confidence intervals or independently restarted process statistics. No core
pinning, thermal isolation, or other-process exclusion is claimed. Do not
compare partial failed timings or zero-time unavailable requests as speedups.

The operation-wall sum includes initial external sparse input conversion and
complete API calls, checks, copies, refactorization/recovery, diagnostics, and
error construction. It excludes RHS/model generation, shared equilibration,
fingerprinting/storage inspection, independent oracle, formatting, and reporting.
This is the relevant integrated operational comparison, not the suite wall
dominated by exhaustive checks and output.

| Complete operational workload | Cap 1 | Cap 4 | Cap 8 | Cap 16 |
| --- | ---: | ---: | ---: | ---: |
| permuted-3 | 0.053 [0.047, 0.054] | 0.049 [0.045, 0.050] | 0.048 [0.045, 0.048] | 0.048 [0.045, 0.048] |
| cyclic 16 / width 3 / 8 steps | 0.192 [0.169, 0.196] | 0.171 [0.158, 0.176] | 0.177 [0.166, 0.179] | 0.171 [0.165, 0.177] |
| cyclic 64 / width 3 / 32 steps | 1.736 [1.707, 1.754] | 1.560 [1.530, 1.570] | 1.597 [1.582, 1.611] | 1.721 [1.694, 1.727] |
| cyclic 128 / width 3 / 64 steps | 5.479 [5.435, 5.568] | 4.966 [4.929, 4.989] | 5.152 [5.091, 5.165] | 5.940 [5.901, 5.942] |
| cyclic 64 / width 9 / 32 steps | 3.181 [3.042, 3.185] | 2.236 [2.166, 2.268] | 2.100 [2.052, 2.130] | 2.115 [2.064, 2.120] |
| sparse 64 / Cyclic / 40 steps | 1.896 [1.822, 1.913] | 1.649 [1.609, 1.666] | 1.687 [1.650, 1.692] | 1.780 [1.764, 1.791] |
| sparse 256 / Cyclic / 24 steps | 3.390 [3.365, 3.396] | 3.066 [3.052, 3.082] | 3.200 [3.190, 3.209] | 3.508 [3.438, 3.530] |
| sparse 1024 / Blocks8 / 16 steps | 7.204 [7.053, 7.240] | 6.452 [6.372, 6.467] | 6.566 [6.548, 6.671] | 7.370 [7.314, 7.406] |
| sparse 256 / Blocks8 / 128 steps | 14.836 [14.762, 15.240] | 13.194 [13.134, 13.216] | 13.746 [13.672, 13.839] | 15.280 [15.112, 15.474] |
| sparse 512 / width 7 / Blocks16 / 64 steps | 25.643 [25.280, 25.919] | 19.524 [19.454, 19.678] | 19.373 [19.204, 19.396] | 20.337 [20.223, 20.537] |
| sparse 2048 / Blocks8 / 16 steps | 14.258 [14.206, 14.361] | 13.382 [13.323, 13.572] | 13.256 [13.031, 13.446] | 14.624 [14.574, 14.911] |

Complete-path operational medians favor cap 4 for the 128-row width-3 and
256-row long-chain cases, while cap 8 slightly favors the 64-row width-9,
512-row width-7, and 2,048-row block cases. Variation and synthetic structure
limit the conclusion. For example, the 2,048-row kernel-only medians for
caps 1/4/8/16 are 6.300/4.658/4.968/6.415 ms, while integrated wall favors
8 slightly over 4. Kernel-only cost excludes substantial safety and mapping
work. No cap is selected using exhaustive-mode totals or external-oracle time;
cap 16 has no consistent benefit here. The default remains unchanged.

Representative complete 2,048-row block sequence, cap 8; both directions at
initialization and after each of sixteen replacements:

| Phase | Operational | Exhaustive |
| --- | ---: | ---: |
| Input/storage conversion | 0.184 [0.182, 0.190] | 0.188 [0.183, 0.190] |
| Scaling transforms | 1.362 [1.357, 1.382] | 325.751 [324.879, 326.303] |
| Answer unscaling | 1.241 [1.232, 1.251] | 316.900 [316.552, 317.474] |
| LU | 0.613 [0.606, 0.621] | 0.615 [0.611, 0.629] |
| LU solves | 2.933 [2.720, 3.130] | 758.918 [755.442, 764.462] |
| Eta application | 1.406 [1.405, 1.412] | 344.060 [343.924, 344.279] |
| Eta building | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.017] |
| Kernel sum | 4.968 [4.759, 5.164] | 1103.741 [1100.347, 1109.050] |
| Scaled backward checks | 1.957 [1.932, 2.027] | 501.288 [452.921, 502.131] |
| Original checks | 0.802 [0.789, 0.843] | 546.842 [546.792, 548.083] |
| Conditioning | 6.042 [5.888, 6.163] | 2960.061 [2917.396, 2963.346] |
| Basis checks | 8.797 [8.573, 8.968] | 2962.852 [2920.142, 2966.142] |
| Exhaustive unit checks | 0.000 [0.000, 0.000] | 2960.060 [2917.395, 2963.345] |
| Refinement | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Refactorization/recovery wall | 1.351 [1.326, 1.406] | 300.891 [295.912, 302.412] |
| Independent validation | 0.410 [0.407, 0.421] | 0.413 [0.409, 0.423] |
| Operation-wall sum | 13.256 [13.031, 13.446] | 2967.444 [2924.700, 2970.702] |

Phase definitions and overlap:

- `input_import_ns` constructs external CSC input from flat coordinates;
  `lu_import_ns` validates owned columns and converts them to backend sparse
  factor input for completed factorizations. Their sum is `import_ms`.
- `transform_ns` measures matrix/column/RHS transformations;
  `unscaling_ns` measures returned-answer transformations. Both include
  validation of the transformation. The legacy combined `scaling_ns` equals
  their sum. Shared factor selection is separate.
- `lu_ns` is completed symbolic plus numeric LU, including fresh attempts;
  `lu_solve_ns`, `eta_ns`, and `eta_build_ns` are successful kernel phases,
  including internal probes/corrections as applicable. `kernel_ms` adds only
  these four fields; it is not total numerical-seam cost.
- `scaled_check_ns` covers inner scaled backward checks;
  `original_check_ns` covers compensated original residual/norm checks.
  `condition_ns` includes estimator or exhaustive solves. `basis_check_ns`
  includes fixed probes and conditioning; `exhaustive_ns` overlaps condition,
  raw solves, mapping and original checks, and is zero operationally.
- `refinement_ns` covers correction solves/additions, overlapping raw phases
  and transformations; the next residual is in original checking.
  `recovery_ns` covers both scheduled and numerical fresh paths, overlapping
  LU/import/validation. Raw `trigger` distinguishes the reason.
- Inner `total_ns` stops before diagnostic/error return construction; outer
  `wall_ns` includes it. Failed raw import/kernel phases without a successful
  report can omit partial components, but both total boundaries retain failed
  work. Detailed `factor_wall_ns` and `raw_wall_ns` also remain in raw events.
- `oracle_ns` is external equation/known-answer checking after each returned
  solve; it excludes offline rational elimination. Component fields overlap;
  adding them does not reconstruct the wall sum.

Shared setup for the 2,048-row case at cap 8 is reported separately:

| Shared setup phase | Median [min, max], ms |
| --- | ---: |
| Temporary selection CSC | 0.081208 [0.080583, 0.082666] |
| Equilibration selection | 0.015625 [0.015417, 0.015875] |
| Shared setup total | 0.097167 [0.096208, 0.098125] |

The refinement/stagnation fixture is deliberately partial. At operational cap
8 its complete fixture replay takes 0.058083 [0.052251, 0.061793] ms, including
successful continuation and failed requests. Correction work is
0.004790 [0.004666, 0.004874] ms and fresh-path work
0.029001 [0.027543, 0.033375] ms. These overlap; none is a completed-solve
speed comparison. Full per-case/per-cap summaries retain all other partial
failures and unavailable counts.

Whole measured-suite trial walls range from 4.936496 to 6.272456 seconds
(median across different caps 5.506707 seconds; not a cap comparison).
The Rust study total, including all trials, warm-up, controls, generation and
reporting, is **155.037430 seconds** (`STUDY_END`). Exact-child process wall is **155.570247
seconds**, user CPU 154.325890 s, system CPU 0.697862 s. Compilation (2.323966 s)
and metadata capture precede that child; offline rational analysis follows it.
These totals include the exhaustive path and output overhead and cannot justify
an operational update cap.

## Storage and available memory observations

Storage inspection is outside operation timers and follows the actual accepted
basis, including after failed candidates. `basis_bytes` sums original and scaled
owned sparse-column heap capacities (column-vector descriptors plus reserved
row/value slots). It excludes allocator bookkeeping, LU factors/fill, temporary
CSC/candidate copies, dense work vectors, scaling vectors, and eta payloads.
`eta_bytes` is the stored eta-entry count times eight, a payload observation
rather than reserved allocation or peak process memory.

| Workload | Cap | Maximum column bytes | Maximum eta payload bytes |
| --- | ---: | ---: | ---: |
| 512 / width 7 / Blocks16 | 1 | 147,456 | 0 |
| 512 / width 7 / Blocks16 | 4 | 147,456 | 12,288 |
| 512 / width 7 / Blocks16 | 8 | 147,456 | 28,672 |
| 512 / width 7 / Blocks16 | 16 | 147,456 | 61,440 |
| 2048 / Blocks8 | 1 | 294,912 | 0 |
| 2048 / Blocks8 | 4 | 294,912 | 49,152 |
| 2048 / Blocks8 | 8 | 294,912 | 114,688 |
| 2048 / Blocks8 | 16 | 294,912 | 245,760 |

The 2,048-row cap-8 basis peaks at 4,104 actual original nonzeros; column storage
is 294,912 bytes for original plus scaled representations, and eta payload at
114,688 bytes. Sparse ownership is not a claim that all algorithmic storage is
sparse: eta and work vectors remain dense, and backend fill is additional.

`wait4` measures the **exact Rust benchmark child**, excluding the earlier
compiler and metadata subprocesses: peak RSS **14,417,920 bytes (13.75 MiB)**,
1,081 minor faults and zero major faults. Darwin's current
[getrusage source manual](https://github.com/apple/darwin-xnu/blob/main/bsd/man/man2/getrusage.2)
defines `ru_maxrss` in bytes; the runner records platform units explicitly.
This is a process-lifetime maximum including harness, references, retained
paired answers, runtime, and backend allocation. It is not per-cap RSS,
solver-only memory, or evidence that dense work/fill is absent.

Host `vm_stat` before/after snapshots use 16,384-byte pages. Free pages were
24,044 before and 17,419 after (about 375.69 and 272.17 MiB); inactive pages
453,369 and 452,233 (about 7,083.89 and 7,066.14 MiB). The full raw snapshots
include speculative, wired, compressor and swap counters. These are system-wide
observations, not benchmark allocations or a single reliable "available RAM"
number; concurrent activity and reclaimable/compressed pages prevent attributing
the change to this process. Physical RAM is 24 GiB. No per-operation peak heap,
backend fill allocation, or memory-pressure control is measured.

## Validation and review

`cargo check --locked`, the new storage-observation regression, the full
`cargo test --locked` suite (**56 passed**), `cargo fmt --check`, and
`cargo clippy --locked --all-targets` pass. Only the existing unused `Infeasible`
variant warning remains. The sample and all six earlier correctness probes
retain their documented exits; the refreshed ticket-08 probe passes its exact
evaluator and all non-timing event/reference/step/detail/mode/summary records
match the retained ticket-08 evidence. Missing benchmark/event observations,
missing strong controls, and a truncated study are rejected by negative checks.
The complete 28-trial analysis passes. Numerical failures remain explicit gates
for subsequent work.

Separate Standards and Spec reviews covered the implementation and retained
evidence. Standards found no documented-rule violations and one optional
duplicated IEEE-754 output helper; consolidating that harness helper is deferred
to avoid changing the measured runtime sources for a cosmetic cleanup. Spec
review independently reproduced the analysis byte for byte and found one
incorrect whole-suite median population in this report. It is corrected above
to use only the twenty measured trials; cap comparisons and the verdict are
unchanged. No blocking review findings remain.
