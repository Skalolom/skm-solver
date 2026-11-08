# Numerical foundation reassessment — foundation-v3

This is ticket 13's integrated assessment of the conditioning, answer-mapping,
and strong-scale work from tickets 10–12. Workloads are synthetic basis
experiments, not full LPs or a production solver benchmark.

## Verdict

**Retain faer provisionally; do not approve LP-engine planning yet.** The retained
conditioning counterexample and its tested family now receive consistent
rejection, and the 1,024-row cyclic inverse-tail sequence is supported in both
checking modes. The strong-scale online-reliability gate remains unresolved.
Accurate offline-validated refinement candidates do not establish an operational
acceptance policy, and no method solving the fixed rounded RHS can restore its
lost generating-vector information to the requested threshold.

The next numerical decision is a justified online supplied-system accuracy and
input-sensitivity policy for that strongly scaled family. It must demonstrate
when an operational answer is supported, preserve explicit failure otherwise,
and keep offline references outside acceptance. More unrelated conditioning
stress is also needed to assess the finite estimator's blind spots. This study
does not justify replacing the LU backend alone, loosening a tolerance, or
promoting a small computed residual into an accuracy certificate.

| Prior gate | Integrated outcome | Practical limit |
| --- | --- | --- |
| Missed conditioning rejection | The retained case and all 200 tested permutation/transpose/threshold variants have their expected outcomes in both modes | Four deterministic searches remain heuristic lower estimates; this is not a universal condition bound |
| Subnormal inverse-tail availability | Both modes complete the actual cyclic and block sequences, including all sixteen replacements and both solve directions | Coefficients and incoming RHSs remain strict; other conservative transformation failures remain possible |
| Strong-scale reliability | The existing joint basis gate rejects the strong family; bounded refinement improves diagnostic supplied-system accuracy | Diagnostic values remain unaccepted operationally, and generating-vector error remains visible |

ADR 0003's conditional backend direction, ADR 0008's eta/refactorization choice,
and ADR 0005's Apple Silicon reference platform remain appropriate. No ADR or
parent spec is changed. Keep experimental cap 8; cap comparisons below describe
this corpus rather than a universal production threshold.

## Reproduction and provenance

From the repository root, with the committed lockfile and Python assertions:

```sh
python3 scripts/run_foundation_benchmark.py /tmp/foundation-v3.txt
python3 scripts/evaluate_foundation_benchmark.py /tmp/foundation-v3.txt > /tmp/foundation-v3-analysis.txt
```

The wrapper builds `cargo build --locked --release`, records metadata, then
executes the benchmark as a separate child. **Expected exit code: 1**, because
the corpus deliberately retains failed and unavailable operations. Run the
evaluator after that exit. A successful evaluation verifies the retained study;
it does not classify failed requests or diagnostic candidates as solved.

- [Complete raw observations](benchmarks/foundation-v3-2026-11-08.txt.gz).
- [Independent evaluation and repeated summaries](benchmarks/foundation-v3-analysis-2026-11-08.txt.gz).
- [Native progress log](benchmarks/foundation-v3-progress-2026-11-08.txt).
- [Separate offline evaluator timing](benchmarks/foundation-v3-analysis-timing-2026-11-08.json).

Measured 2026-11-08 at 10:52 UTC on Apple M4, 10 logical CPUs, 24 GiB RAM
(25,769,803,776 bytes), macOS 26.6.2 (25G83), arm64 / aarch64-apple-darwin.
Rust 1.99.1 (`58cf8f9c3`, 2026-10-13), LLVM 23.1.1, Cargo 1.99.1
(`5f94df478`), Python 3.14.6. Default Cargo release profile; all recorded
Rust/build/target overrides were unset. faer is pinned to **0.24.4**, Rayon is
disabled, and numerical work explicitly uses **Par::Seq, f64, one thread**.
The raw archive contains **230,461,746 uncompressed bytes**.

The [measured analyzer snapshot](benchmarks/foundation-v3-measured-analyzer-2026-11-08.py.gz)
preserves the exact pre-measurement analyzer source. After measurement the
offline postprocessor added a fixed full-case/operation manifest, returned-answer
record coverage checks, and explicit recovery-header coverage checks. It verifies
that archive against the original metadata hash and emits both analyzer hashes
as `ANALYZER_VERSION`. All other measured sources must match directly; no native
numerical source, executable, or observation changed after measurement.

Raw metadata records all measured Rust sources, Cargo metadata/lockfile, the
runner and all evaluator dependencies with SHA-256 hashes, plus the release
executable hash and installed tool output. The Git base is ticket 12's final
commit `9506fb8`; source hashes identify this ticket's additional integration.
The evaluator checks those hashes against the retained measurement sources.
A different toolchain need not reproduce the executable hash.

All previous reports, raw observations, fixture definitions and explicit
failure evidence remain intact. Current standalone conditioning/subnormal/
strong-study commands retain their own meanings. Full historical source-hash
checks require their matching checkout. Direct timing ratios against basis-v1
or foundation-v2 would conflate changed checks, availability, corpus and
measurement boundaries; status/accuracy comparisons use the preserved actual
inputs instead.

## Corpus and repetition procedure

The primary suite contains the seven unchanged original definitions, including
the permutation case and cyclic tuples `(n,width,replacements,scale-power)`
`(16,3,8,0)`, `(64,3,32,0)`, `(128,3,64,0)`, `(64,9,32,0)`,
`(64,3,32,1)`, `(64,3,32,2)`. Both scaled controls also retain fresh actual
snapshots at replacements 1, 4 and 32. Unavailable sequential operations are
not presented as completed candidate updates.

Direct sparse cases retain the foundation-v2 dimension/initial-width/length/
pattern combinations: 64/2/40/Cyclic, 256/2/24/Cyclic,
1024/2/16/Blocks8, 1024/2/16/Cyclic, 256/2/128/Blocks8,
512/7/64/Blocks16, and 2048/2/16/Blocks8. Original formulas and literal
entering columns are unchanged. They vary dimension, nonzeros, scale, fill
structure, and replacement-chain length without claiming real LP provenance.

Every cap replay additionally includes all 200 conditioning variants and the
conditioning replacement/refactor/rejection sequence, plus answer-quantization,
meaningful-tiny-RHS rejection, coefficient rollback, rounded-correction and
zero-allowance cases. Earlier singular, nearly singular, rounded-RHS, pivot,
eta-overflow, nonfinite, refinement-budget and stagnation fixtures remain.
The updated corpus is checked as a complete manifest, not merely sampled.

Caps **1, 4, 8 and 16** each receive two warm-up suite replays followed by five
measured replays: **28 primary trials**. Cap 1 refactors every candidate
replacement. Cap order rotates each round; mode order reverses every other
round, so each measured cap has both mode orders. The cap overrides the
dedicated conditioning sequence's usual cap 2 during these comparisons;
validators check the corresponding scheduled-refactor expectations. Shared
equilibration is selected separately for fourteen generated cases per trial.

Then run the complete strong-recovery study for two warm-ups and five measured
replays, **seven supplemental trials**. Each preserves the sixteen legacy
controls and all ticket-12 checkpoint/scale/budget combinations, both operational
modes, every diagnostic iterate/attempt, and stagnation/singular/unrepresentable
controls. This section keeps its fixed profile/mode order and is not used to
rank caps. The final legacy-control set remains outside all repeated samples.

No RNG, downloaded corpus, LP engine, binding, or integer search is involved.
Scaling factors are fixed within each instance. Input fingerprints check
equivalent actual bases/RHSs for completed cap paths; supplemental original
input bits are checked across replays. Failed paths remain separate when their
accepted basis histories differ. Fingerprints are consistency checks, not
cryptographic proof; source/executable hashes supply provenance.

## Acceptance, independent validation and complete outcomes

Policies remain backward error at most **1e-12**, forward/independent reporting
threshold **1e-10**, default shared correction budget **3**, one numerical fresh
attempt per operation, and experimental eta cap **8** outside cap overrides.
Operational estimation uses four fixed scalar starts, four paired steps each,
plus the historical ramp. New answer rounding is checked through sparse actual
original equations with a minimum-subnormal allowance; coefficient/RHS checks
and strict zero-tolerance behavior remain in force.

Every returned normal/transpose answer is checked outside the numerical seam
using flat original-coordinate equations and known vectors where available.
Small supplied-bit systems and all strong checkpoint systems additionally use
exact rational offline references, exact backward errors, and separate
generating-vector/RHS-generation errors. Pair agreement is not the accuracy
oracle. Large sparse cases use original equations and known vectors, not a
dense exact inverse.

| Phase | Events | Accepted operations | Accepted solves | Numerical failures | Unavailable | Oracle failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Warm-up (8 trials) | 36,400 | 27,648 | 18,448 | 2,096 | 6,656 | 0 |
| Measured (20 trials) | 91,000 | 69,120 | 46,120 | 5,240 | 16,640 | 0 |
| All primary trials | 127,400 | 96,768 | 64,568 | 7,336 | 23,296 | 0 |

Each trial has **236 case names**, both modes, and 4,550 operations. There are
zero paired outcome disagreements and zero returned-value disagreements above
`1e-10`. The estimator counterexample now rejects in both modes. Each tested
conditioning family has 100 accepted and 100 rejected basis variants per mode;
this agreement does not certify unseen matrices. The cyclic 1,024-row sequence
completes all sixteen replacements and 34 solves per mode at every tested cap.
Moderately and strongly scaled controls and their snapshots still reject.

All **64,568** returned primary solves pass the external original-equation and
known-answer checks. Among the **46,120 measured** answers, maximum known error
is `1.332268e-15`, reported original backward error `5.414254e-16`, and forward
indicator `9.992076e-11`. Maximum absolute residual `8.740017e183` belongs to
the deliberately enormous overflow fixture; its normalized checks still pass.
The raw `ANSWER` records retain each residual/backward/forward/known error;
`ANSWER_ACCURACY` reports per-trial maxima. These exclude supplemental diagnostic
candidates and the legacy backward-only controls.

Each trial has **942** small supplied-system reference records: **934** finite
nonsingular references (502 accepted answers), four exactly singular systems,
and four nonfinite inputs. Across all 28 trials this is **26,376** records,
**26,152** finite references and **14,056** accepted-reference answers, plus
112 singular and 112 nonfinite records without an ordinary nonsingular solve
reference. All accepted references meet supplied-system/known error `1e-10`
and exact backward error `1e-12`. Missing records fail validation.

Failed operations and unavailable requests remain unsolved. Deliberate
failure-handling expectations do not change those classifications. Higher-
condition variants, scaled controls and snapshots, and invalid/unrepresentable
requests are retained in both warm-up and measured counts. Zero-duration
unavailable operations are not speedups. Accepted operations include basis
factorizations and replacements as well as returned solve answers; these are
operation counts, not independent LP solved rates.

Supplemental recovery replays keep operational outcomes separate from offline
diagnostic accuracy:

| Phase | Systems | Basis gates | Failed gates | Operational answers | Unavailable requests | Diagnostic trials | Returned candidates | Accurate supplied-system candidates | Inaccurate candidates | Missing candidates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Warm-up (2 replays) | 48 | 192 | 96 | 96 | 96 | 224 | 208 | 184 | 24 | 16 |
| Measured (5 replays) | 120 | 480 | 240 | 240 | 240 | 560 | 520 | 460 | 60 | 40 |
| All supplemental replays | 168 | 672 | 336 | 336 | 336 | 784 | 728 | 644 | 84 | 56 |

These replay counts repeat the same **24** systems, not 168 distinct inputs.
All operational answers are healthy controls; all strong initial gates fail,
leaving their requests unavailable. Each replay's eight missing diagnostic
candidates include four singular paths and four paths whose exact answers
cannot be represented in f64. There are two distinct singular reference systems
and two outside-f64 reference systems per replay (14 observations each overall).
For the strong transpose family, all twelve budget-3 candidates per replay pass
the supplied-system limit; all twelve budget-0 candidates fail it. The bounded
candidate path uses at most five raw solves, three shared corrections and one
fresh retry. No diagnostic candidate counts as an operational answer.

The sixteen legacy backward-only controls repeat inside each recovery replay,
plus one final set outside the replay samples: **128** control answers,
**64** normal accuracy passes and **64** transpose `AccuracyFailure` results.
They are excluded from primary and operational-supplemental solve counts.

Diagnostic candidates are selected by computed original residual, never by the
offline error. They never set an operational accepted flag. The refined strong
transpose candidates can match the actual rounded-system solution while still
missing the generating vector by roughly 3e-6 to 4e-6; all such distinctions
remain in the reference output. Joint original-basis conditioning still rejects
these instances before a reliable operational request can run.

Missing cases, reference records, paired modes, mapping examples, attempt stops,
benchmark observations, trial boundaries or warm-up/measured coverage fail
evaluation. Validators check raw-solve/correction/refactor bounds and absence
of exhaustive operational probing. The standalone legacy inputs are matched
against foundation-v2, and all failed/unavailable outcomes remain explicit.

## Cap and phase timings

Times are milliseconds, median [minimum, maximum] across five measured replays
of the indicated completed path. They are within-process observations, not
confidence intervals or independent-process statistics. No core affinity,
thermal isolation or other-process exclusion is claimed.

| Complete operational workload | Cap 1 | Cap 4 | Cap 8 | Cap 16 |
| --- | ---: | ---: | ---: | ---: |
| permuted-3 | 0.103 [0.099, 0.105] | 0.102 [0.099, 0.103] | 0.101 [0.100, 0.102] | 0.101 [0.099, 0.102] |
| cyclic-16-width3-steps8-scale-power0 | 0.381 [0.358, 0.387] | 0.378 [0.364, 0.380] | 0.397 [0.386, 0.406] | 0.399 [0.398, 0.403] |
| cyclic-64-width3-steps32-scale-power0 | 3.633 [3.598, 3.647] | 3.549 [3.532, 3.564] | 3.708 [3.691, 3.727] | 4.001 [3.990, 4.042] |
| cyclic-128-width3-steps64-scale-power0 | 11.403 [11.395, 11.485] | 11.312 [11.240, 11.430] | 12.014 [11.942, 12.218] | 13.816 [13.768, 13.923] |
| cyclic-64-width9-steps32-scale-power0 | 5.648 [5.534, 5.746] | 4.798 [4.742, 4.844] | 4.752 [4.689, 4.817] | 4.953 [4.935, 5.016] |
| sparse-64-width2-steps40-Cyclic | 4.057 [4.008, 4.130] | 3.914 [3.890, 3.948] | 4.091 [4.050, 4.135] | 4.446 [4.391, 4.464] |
| sparse-256-width2-steps24-Cyclic | 7.201 [7.169, 7.307] | 7.138 [7.097, 7.169] | 7.595 [7.560, 7.627] | 8.463 [8.384, 8.490] |
| sparse-1024-width2-steps16-Blocks8 | 14.435 [14.112, 14.460] | 14.128 [13.819, 14.197] | 15.226 [14.947, 15.323] | 17.184 [16.742, 17.257] |
| sparse-1024-width2-steps16-Cyclic | 16.485 [16.353, 16.502] | 16.347 [16.305, 16.518] | 17.704 [17.649, 17.857] | 20.493 [20.033, 20.662] |
| sparse-256-width2-steps128-Blocks8 | 31.489 [31.310, 32.035] | 31.218 [30.947, 31.325] | 33.086 [32.874, 33.249] | 37.315 [37.209, 37.781] |
| sparse-512-width7-steps64-Blocks16 | 44.665 [44.314, 45.755] | 39.506 [39.433, 39.973] | 40.925 [40.457, 40.998] | 44.312 [43.846, 44.694] |
| sparse-2048-width2-steps16-Blocks8 | 28.236 [28.147, 28.564] | 27.710 [27.002, 28.000] | 29.503 [29.129, 29.755] | 33.551 [33.290, 33.981] |

Cap 4 has the lowest median for most generated sparse/width-3 sequences here;
cap 8 slightly favors the 64-row width-9 case. Cap 1 is close to 4 on several
sparse cases, while cap 16 has no consistent advantage. For the 2,048-row case,
operational wall medians at caps 1/4/8/16 are 28.236/27.710/29.503/33.551 ms.
This supports retaining caps 4 and 8 as study candidates, with default 8
unchanged pending broader workloads and policy work. It supplies no universal
eta cap. The stronger estimator and mapping policy change operational work;
foundation-v2 timing ratios would combine different contracts and availability.

The primary operation-wall sum includes initial external sparse input conversion
and complete API calls, numerical checks, diagnostic copies, errors and bounded
recovery. It excludes actual-model/RHS generation, shared factor selection,
fingerprinting/storage inspection, independent oracle, formatting and reporting.
Cap selection is evaluated from completed operational paths, not exhaustive
totals, partial failures, or time dominated by the independent oracle.

Representative **complete 2,048-row Blocks8 sequence, cap 8**, initialization
plus sixteen replacements and both solve directions:

| Phase, ms | Operational | Exhaustive |
| --- | ---: | ---: |
| Input/storage conversion | 0.176125 [0.170377, 0.180625] | 0.171124 [0.167333, 0.175834] |
| Scaling transforms | 3.324179 [3.286672, 3.333277] | 324.046871 [323.625923, 324.617430] |
| Answer unscaling | 4.072271 [4.060495, 4.078835] | 403.953349 [403.492685, 404.447930] |
| LU | 0.602957 [0.600833, 0.617749] | 0.602709 [0.593291, 0.616166] |
| LU solves | 7.722642 [7.148699, 7.870460] | 764.817213 [731.767506, 773.838992] |
| Eta application | 3.568199 [3.555969, 3.570955] | 344.570532 [344.456597, 344.768703] |
| Eta building | 0.016919 [0.016667, 0.017081] | 0.017207 [0.016749, 0.018250] |
| Kernel sum | 11.910717 [11.342730, 12.075747] | 1110.000382 [1076.834143, 1119.029607] |
| Scaled backward checks | 4.513912 [4.444337, 4.522921] | 434.916822 [432.419510, 436.629401] |
| Original checks | 0.877672 [0.865831, 0.880826] | 593.991684 [593.354984, 596.056297] |
| Conditioning | 22.101917 [21.680043, 22.294044] | 3036.809166 [3003.593625, 3042.697417] |
| Basis checks | 24.995585 [24.546293, 25.212879] | 3039.720875 [3006.475043, 3045.637121] |
| Exhaustive unit checks | 0.000000 [0.000000, 0.000000] | 3036.808167 [3003.592459, 3042.696623] |
| Mapping guard | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |
| Refinement | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |
| Refactorization/recovery wall | 2.914542 [2.877043, 2.971333] | 315.413583 [309.821291, 315.978417] |
| Independent validation | 0.428294 [0.425250, 0.434372] | 0.425458 [0.422207, 0.428041] |
| Operation-wall sum | 29.502707 [29.129166, 29.755419] | 3044.307250 [3010.980914, 3050.181335] |

Import combines external CSC construction with completed backend input
conversion. Transform and unscaling times split the historical combined scaling
field. Kernel fields cover completed LU, raw solves, eta application/building;
failed partial kernel work can be absent from components while remaining in
operation totals. Original/scaled checks, conditioning, basis validation,
mapping guards, refinement and fresh recovery overlap their nested kernels.
The phases are not an additive decomposition.

Mapping-guard time includes its original residual check and sparse propagation,
overlapping original checks and the enclosing conditioning/refinement/recovery
operation. Exhaustive time identifies unit probing, and is zero operationally.
Refinement time includes correction solves/addition; fresh-path time includes
factorization, validation and retry as applicable. External oracle time follows
the numerical operation and excludes offline exact arithmetic.

Shared setup for that same case/cap is outside both mode operation sums:

| Shared setup phase | Median [min, max], ms |
| --- | ---: |
| Temporary selection CSC | 0.067083 [0.065750, 0.071333] |
| Equilibration selection | 0.016208 [0.015792, 0.016708] |
| Shared setup total | 0.083791 [0.081583, 0.087791] |

The partial operational refinement/stagnation fixture at cap 8 takes
0.103373 [0.099834, 0.108790] ms, including failed requests and continuation.
Correction work is 0.004750 [0.004667, 0.004874] ms and fresh-path work
0.066668 [0.065583, 0.068625] ms. These overlap and are not completed-solve
comparisons. All other partial paths remain in the per-case summaries.

The recovery section separately reports repeated initial-gate, requested-solve
and diagnostic snapshot/correction/fresh-path costs. Its startup excludes harness
input construction and separately selected factors; request time includes
retained-iterate copies. It never contributes diagnostic accuracy passes to
the primary operational counts or cap comparisons.

For the strong 64-row checkpoint-4 transpose case with binary scaling and
budget 3, diagnostic initial factorization takes
0.012667 [0.012500, 0.012833] ms. Subsequent bounded recovery takes
0.023708 [0.023666, 0.024125] ms, including fresh-path
0.017291 [0.017125, 0.017417] ms and refinement
0.005083 [0.005043, 0.005251] ms. Its returned candidate is independently
accurate for the supplied system, with `BudgetExhausted` stop; this is no
operational availability claim. Under default MaxNorm operational checks,
that strong checkpoint's rejected initial gate takes
0.082500 [0.082333, 0.093208] ms; a healthy MaxNorm checkpoint-4 transpose
request takes 0.002208 [0.002166, 0.002250] ms. Their full phase summaries
remain separate in `RECOVERY_SUMMARY`.

| Suite wall population | Samples | Median [min, max], ms |
| --- | ---: | ---: |
| Primary warm-up trials, across caps | 8 | 6506.985875 [6006.323000, 7588.934584] |
| Primary measured trials, across caps | 20 | 6551.751875 [6028.177916, 7652.241167] |
| Supplemental warm-up replays | 2 | 108.869896 [107.555958, 110.183833] |
| Supplemental measured replays | 5 | 107.065833 [106.840958, 109.579791] |

These suite walls include model/RHS construction, exhaustive work, independent
native checking, fingerprints and output; mixed-cap medians do not rank caps.
Rust study wall is **187.934846 s**, exact-child process wall **188.307706 s**,
user CPU 186.663954 s and system CPU 1.250104 s. The cached release build
(0.035801 s) and metadata capture precede the child. Separate offline evaluation
takes **38.486125 s** in one observed process, including raw/history I/O, exact
references, checks, formatting and output; it is not a repeated timing estimate
or numerical-operation cost.

## Storage and available memory

| Workload | Cap | Maximum original bytes | Maximum scaled bytes | Maximum combined column bytes | Maximum eta payload bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512 / width 7 / Blocks16 | 1 | 77,824 | 69,632 | 147,456 | 0 |
| 512 / width 7 / Blocks16 | 4 | 77,824 | 69,632 | 147,456 | 12,288 |
| 512 / width 7 / Blocks16 | 8 | 77,824 | 69,632 | 147,456 | 28,672 |
| 512 / width 7 / Blocks16 | 16 | 77,824 | 69,632 | 147,456 | 61,440 |
| 2048 / Blocks8 | 1 | 180,224 | 114,832 | 294,912 | 0 |
| 2048 / Blocks8 | 4 | 180,224 | 114,896 | 294,912 | 49,152 |
| 2048 / Blocks8 | 8 | 180,224 | 114,992 | 294,912 | 114,688 |
| 2048 / Blocks8 | 16 | 180,224 | 115,168 | 294,912 | 245,760 |

Maxima can occur at different operations; original/scaled maxima need not add
to the observed combined maximum. The 2,048-row cap-8 path has at most 4,104
actual original nonzeros. Storage inspection follows the accepted basis after
rejections and is outside numerical timers.

Column storage sums original/scaled sparse heap capacities, including column
descriptors and reserved row/value entries. Eta bytes count f64 payload entries,
not reserved allocation. Neither measure includes allocator bookkeeping, backend
fill, scaling/work vectors, transient imports/candidates, or harness copies.
Dense work and eta vectors remain; sparse basis ownership does not imply that
all algorithmic storage is sparse.

`wait4` records the exact Rust child: **14,958,592 bytes (14.265625 MiB)**
peak RSS, 1,116 minor faults and zero major faults. Darwin's current
[getrusage source manual](https://github.com/apple/darwin-xnu/blob/main/bsd/man/man2/getrusage.2)
defines `ru_maxrss` in bytes; raw metadata explicitly retains that unit. This
lifetime maximum includes the runtime, harness, retained pairs, backend and
transient copies. It excludes the earlier compiler and later Python evaluator.

Host `vm_stat` uses **16,384-byte pages**. Free pages before/after are
17,751 / 4,121 (277.36 / 64.39 MiB), inactive pages
428,925 / 435,918 (6,701.95 / 6,811.22 MiB). The full raw snapshots retain
speculative, wired, compressed and swap counters; physical RAM is 24 GiB.

Host snapshots are system-wide, not benchmark allocation or a single precise
available-RAM value. Free, inactive, speculative and compressed pages can change
because of concurrent activity and reclamation. No per-cap RSS, solver-only
peak, backend-fill allocation, or per-operation heap peak is inferred.

## Validation and review

The existing basis-solve regressions cover all three policies. The full unit
suite passes **67 tests**, with typecheck, formatting and Clippy passing apart
from the pre-existing unused `Infeasible` warning. Augmented cap-1/cap-4 preflights
and recovery-block verification pass. Historical conditioning evaluation remains
byte-identical. Complete-study independent evaluation and negative completeness
checks are recorded with the ticket's completion notes.

Separate Standards and Spec reviews are complete. Standards found no documented
rule violations or ADR conflicts and two optional duplication cleanups: the
round-to-phase/repeat mapping in the two replay loops, and the recovery identity
field names repeated in sample/summary formatting. These cosmetic changes are
deferred; the measured runtime and independently reproduced analyzer are kept
at their documented hashes.

Spec review found no missing, partial, incorrect or out-of-scope requirement.
It independently reproduced the **10,531,844-byte** analysis byte for byte,
verified all 22 source-hash entries (including the documented analyzer archive)
and the executable hash, recounted the complete raw archive, and matched all
48 cap-table numbers, 36 representative phase entries, eight storage rows,
suite-wall distributions and reference/recovery counts. No blocking review
findings remain.
