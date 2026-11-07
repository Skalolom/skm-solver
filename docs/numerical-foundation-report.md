# Numerical foundation assessment — basis-v1

Measured 2026-11-07. This completes ticket 04's synthetic numerical-prototype
study; it is not an LP benchmark or a production solver release.

## Verdict

**Retain `faer` 0.24.4 for the next numerical-scaling stage, with further
validation required before approving the LP foundation.** Its normal/transpose
LU solves, eta updates, and bounded refactorization/recovery work on the six
accepted sequence workloads and the recovery scenarios tested here. The
strongly row-scaled workload fails the forward-accuracy criterion even with
full refactorization. This blocks unconditional backend adoption and shows
that refactorization plus a small backward error cannot alone establish a
reliable answer. There is no evidence here that replacing `faer` would repair
that conditioning/rounded-RHS issue.

The direction remains consistent with ADR 0003 (conditional `faer` evaluation),
ADR 0005 (Apple Silicon reference measurements), and ADR 0008 (eta updates plus
refactorization). No ADR is changed. The parent spec is unchanged.

## Reproduction and retained data

From the repository root, build and run with the committed lockfile:

```sh
cargo run --locked --release -- --basis-benchmark
```

**Expected exit code for this retained study: 1**, because the strongly scaled
workload remains unreliable. Do not raise a tolerance or discard that workload
to make the command pass. All workloads and repetitions still run, including
paths whose full-refactorization preflight fails. Older correctness commands
remain available: `--basis-probe` and `--basis-recovery-probe`.

[Complete retained output](benchmarks/basis-v1-2026-11-07.txt) includes metadata,
all warm-up outcomes, all individual measured samples, failed attempts, recovery
reasons, and per-phase min/median/max summaries. It is authoritative for exact
numbers; report tables round measurements. The executable's version tag is
`basis-v1`; changing generators, safety checks, timing boundaries, or trial
procedure requires a new version for subsequent comparative studies.

Environment: Apple M4, 10 CPUs, 24 GiB RAM (25,769,803,776 bytes), macOS 26.6.2
(25G83), `aarch64-apple-darwin`; Rust 1.99.1
(`58cf8f9c3`, 2026-10-13), LLVM 23.1.1, Cargo 1.99.1
(`5f94df478`, 2026-08-27). Default Cargo release profile, no extra flags;
`RUSTFLAGS`, `CARGO_ENCODED_RUSTFLAGS`, release optimization and LTO overrides
were unset. Backend `faer` is pinned to 0.24.4 with Rayon disabled; numerical
execution explicitly uses `Par::Seq`, `f64`, and one thread. Runtime toolchain
metadata describes installed tools; rebuild with the stated toolchain rather
than assuming it identifies an arbitrary prebuilt binary. Build from ticket
03 baseline `5244b1711a037a6cbe2c2a57ff7fdd489528c308` plus ticket 04's committed
instrumentation and benchmark source. See `Cargo.toml`/`Cargo.lock` for the exact
dependency and profile settings.

## Workload definitions

No RNG, downloads, Netlib parsing, or full LP engine is involved. All bases and
actual entering columns are generated before their measured trials.

- `permuted-3` is the hand-checked nonidentity/permutation case from ticket 02:
  start rows `[0,2,0]`, `[0,0,3]`, `[4,5,6]`; replace `(0,[1,1,4])`,
  `(2,[1,-2,3])`, `(0,[2,0,1])`, `(1,[-1,3,2])`. Known solution `[1,-2,3]`.
  Intermediate determinants are `-3,-7,16,25`.
- Generated cases are named `cyclic-N-widthW-stepsL-scale-powerS`. Tuples
  `(N,W,L,S)` are `(16,3,8,0)`, `(64,3,32,0)`, `(128,3,64,0)`,
  `(64,9,32,0)`, `(64,3,32,1)`, `(64,3,32,2)`. Nonzeros are respectively
  48, 192, 384, 576, 192, 192, including after replacements. Together with
  the three-dimensional case, these vary dimensions, sparsity, scale, and chain
  length.
- With zero-based row `i`, set `q(i)=10^(S*((i mod 7)-3))` and
  `d(i)=2*W+1+(i mod 5)/10`. Initially `B[i,i]=q(i)*d(i)` and
  `B[i,(i+k) mod N]=q(i)*(-1)^k/(k+1)` for `k=1..W-1`; other entries zero.
  At step `s=0..L-1`, position `p=(7*s+floor(s/3)) mod N` gets an actual column
  with `q(p)*(d(p)+(s mod 7+1)/20)` at row `p` and
  `q(r)*0.25*(-1)^k/k` at row `r=(p+k) mod N`, `k=1..W-1`.
  Before row scaling, every intermediate matrix is strictly row diagonally
  dominant: its diagonal exceeds both possible sets of incoming off-diagonals.
  Positive row scaling preserves nonsingularity. Known solution entry `i` is
  `((3*i+1) mod 11)/2 - 2.5`. This does not prove good conditioning after scaling.
- Eight recovery workloads reuse the **same fixture definitions** as ticket 03,
  including continued updates after recovery and three explicit failed requests.
  Their matrices, literal stress RHSs, known answers, policies, and expected
  triggers are detailed in [the prototype notes](numerical-prototype.md#deterministic-scenarios-and-initial-observation--2026-11-07).

Every sequence is run with limits **1 (full refactorization), 4, 16, and
unlimited (`usize::MAX`)**. A limit factors the candidate before accepting the
replacement that would reach that count. Every path performs the same unit-RHS
validation after a full factorization. Normal and transpose solves use the same
independently assembled actual basis and known RHS after initialization and
every accepted replacement. Each successful sample must pass finite checks,
backward error `<=1e-12`, known-solution error `<=1e-10`, and, when available,
normalized disagreement `<=1e-10` against the independently validated
full-refactorization preflight. Agreement alone is not the oracle. Definitions
of norms and residuals remain in the prototype notes. The deliberate recovery
accuracy-failure fixture retains its explicit zero backward-error threshold.

## Trial and timing procedure

Each case/path gets **two complete warm-up trials**, then **seven measured
trials**, recreating the basis and replaying its replacements every time. Path
order rotates across trials. A full-refactorization preflight establishes
comparison values before warm-up; its timings are retained but excluded from
summaries. Reference failure is retained, and all four paths are still measured
against original equations; missing comparisons are explicit errors.

No failure is filtered out of raw samples or timing summaries. A failed trial
stops at its first unreliable equation or failed operation, so its timings are
partial and must not be compared as if it completed the workload. Healthy
sequence totals include initial import/validation, replacements, requested
solves, RHS generation, independent checks, allocations, and trial bookkeeping.
They exclude workload generation and console reporting. Experiment total also
includes generation, metadata, preflight, warm-ups, reporting, and failed trials;
it excludes compilation and external shell redirection overhead.

Times use `Instant` wall-clock durations. Internal instrumentation adds timer
cost and can quantize very small components to zero. Min/median/max show within-
process variation, not confidence intervals or independent-process statistics.
No isolated core affinity, thermal control, peak-memory measurement, or real LP
basis distribution is claimed.

The raw phase fields distinguish:

| Field | Boundary |
| --- | --- |
| `initial_lu` | Initial symbolic + numeric sparse LU, excluding sparse conversion. |
| `initial_wall` | Owned matrix copy, initial sparse import, LU and unit-RHS validation; overlaps `initial_lu` and validation. |
| `normal_lu`, `transpose_lu` | Successful requested backend solves, including returned-matrix allocation. |
| `normal_eta`, `transpose_eta` | Eta application during successful requested solves, zero with no etas; excludes ndarray solution copy. |
| `update_transform` | Successful entering-column LU solve plus eta application, before pivot construction. |
| `update_build` | Successful norm/pivot checks, eta allocation/storage and actual-column copy, excluding transformed solve and validation. |
| `refactor_lu` | Completed triggered symbolic + numeric sparse factorizations. |
| `refactor_wall` | Update-limit sparse conversion + LU + unit-RHS validation; overlaps `refactor_lu` and validation. |
| `recovery_wall` | Whole numerical-triggered operation: failed initial attempt, candidate/current refactorization and validation, and requested retry where applicable; overlaps other phases. |
| `internal_validation` | Successful solve residual checks plus all initial/fresh unit-RHS validation, including the latter's LU solves and residuals. |
| `independent_validation` | External actual-matrix residual, known-answer and full-path disagreement checks. |
| `operations_wall` | Entire replacements/requested solves, including internal checks and recovery; overlaps component fields. |
| `total` | Entire trial as defined above. |

Component fields are **not an additive decomposition**: wall fields overlap
components; glue/copy/timer costs remain in totals. On numerical errors,
component timers returned only on successful operations omit failed partial
solve/build work; `recovery_wall` retains the full failed/retried operation.
Failed unit validation time and completed LU factorization time are retained.
Independent validation and internal safety-probe costs are visible rather than
being mistaken for numerical-kernel performance.

## Repeated sequence results

Total time in **milliseconds**, median `[minimum, maximum]` over seven trials.
Each complete trial includes both directions at every step.

| Workload | Full refactor | Limit 4 | Limit 16 | Unlimited |
| --- | ---: | ---: | ---: | ---: |
| permuted-3 | 0.029 [0.028, 0.029] | 0.018 [0.017, 0.019] | 0.014 [0.014, 0.014] | 0.014 [0.014, 0.017] |
| cyclic-16-width3-steps8-scale-power0 | 0.222 [0.221, 0.239] | 0.094 [0.092, 0.098] | 0.054 [0.052, 0.057] | 0.053 [0.052, 0.057] |
| cyclic-64-width3-steps32-scale-power0 | 11.499 [11.463, 11.633] | 3.485 [3.458, 3.529] | 1.480 [1.467, 1.503] | 0.846 [0.843, 0.865] |
| cyclic-128-width3-steps64-scale-power0 | 183.758 [180.760, 187.139] | 50.282 [49.376, 51.798] | 17.681 [17.265, 18.181] | 7.324 [7.215, 7.449] |
| cyclic-64-width9-steps32-scale-power0 | 13.757 [13.739, 13.802] | 4.095 [4.073, 4.151] | 1.697 [1.690, 1.704] | 0.930 [0.918, 0.939] |
| cyclic-64-width3-steps32-scale-power1 | 11.647 [11.602, 11.667] | 3.498 [3.479, 3.509] | 1.489 [1.480, 1.502] | 0.851 [0.846, 0.863] |
| cyclic-64-width3-steps32-scale-power2 | Failed 7/7, partial | Failed 7/7, partial | Failed 7/7, partial | Failed 7/7, partial |

Maximum accuracy diagnostics across all measured successful paths/repeats:

| Workload | Absolute residual | Backward error | Known-solution error | Full-path disagreement |
| --- | ---: | ---: | ---: | ---: |
| permuted-3 | 1.599e-14 | 5.329e-16 | 1.184e-15 | 1.332e-15 |
| cyclic-16-width3-steps8-scale-power0 | 7.105e-15 | 1.845e-16 | 3.553e-16 | 5.329e-16 |
| cyclic-64-width3-steps32-scale-power0 | 1.421e-14 | 3.568e-16 | 7.105e-16 | 8.882e-16 |
| cyclic-128-width3-steps64-scale-power0 | 1.421e-14 | 3.568e-16 | 7.105e-16 | 7.105e-16 |
| cyclic-64-width9-steps32-scale-power0 | 6.395e-14 | 6.233e-16 | 1.243e-15 | 1.421e-15 |
| cyclic-64-width3-steps32-scale-power1 | 1.091e-11 | 2.910e-16 | 4.286e-11 | 4.526e-11 |

The strongest scaling (`S=2`, row factors `1e-6..1e6`) fails at the **initial
transpose solve**, before any replacement, on every path in all seven measured
trials. Full-refactorization preflight shows residual about `1.86e-9`, backward
error `5.10e-17`, but known-solution error **`8.39e-6`**, exceeding `1e-10`.
The other paths have the same failure. All 28 failed trials, their partial
results, and missing reliable comparisons are retained. The 168 measured
healthy sequence trials pass. This is a limitation of the tested unscaled
system/accuracy gate, not proof that `faer` is incorrect: conditioning and RHS
rounding can amplify small backward errors. Fresh factorization does not repair
it. The code reports failure rather than silently accepting the backward-error
result or relaxing forward accuracy.

### Timing interpretation and update-limit tradeoff

Representative `N=128`, width 3, 64-replacement workload: phase **medians in
milliseconds**, with per-phase variation retained in the raw report.

| Phase | Full | Limit 4 | Limit 16 | Unlimited |
| --- | ---: | ---: | ---: | ---: |
| initial_lu | 0.0215 | 0.0210 | 0.0211 | 0.0199 |
| normal_lu | 0.0646 | 0.0655 | 0.0684 | 0.0759 |
| normal_eta | 0.0000 | 0.0107 | 0.0512 | 0.2225 |
| transpose_lu | 0.0562 | 0.0571 | 0.0618 | 0.0762 |
| transpose_eta | 0.0000 | 0.0089 | 0.0407 | 0.1743 |
| update_transform | 0.0000 | 0.0546 | 0.1077 | 0.2865 |
| update_build | 0.0000 | 0.0032 | 0.0043 | 0.0040 |
| refactor_lu | 1.0803 | 0.2747 | 0.0701 | 0.0000 |
| refactor_wall | 177.3621 | 43.6893 | 10.9446 | 0.0000 |
| internal_validation | 178.6031 | 47.3074 | 15.1571 | 4.4499 |
| independent_validation | 1.3035 | 1.3012 | 1.2835 | 1.3074 |
| total | 183.7583 | 50.2820 | 17.6808 | 7.3242 |

The four paths perform 64, 16, 4, and 0 triggered refactorizations respectively.
Larger caps reduce repeated LU and especially the prototype's expensive
all-unit-RHS checks. More etas increase application and transformed-column cost;
the component table makes that cost visible. The lower total times for larger
caps are observations **for this validation-heavy prototype**, not universal
speedups or evidence of competitive whole-solver performance. The unlimited
path remains accurate over at most 64 replacements here; that does not justify
an unbounded production chain. Limit 16 is worth evaluating in the next scaled
experiments; neither 4 nor 16 repairs the failed initial strongly scaled solve.
Keep numerical checks and bounded recovery, and do not change the existing
experimental default of 8 on this limited evidence.

## Recovery results, including failures

All eight scenario expectations pass in all seven measured trials. Three
requests remain numerical failures in every repetition: **21 failed operations
are preserved**, even though their failure-handling expectations pass. No
failed request is counted as a solved system. Per-trial median times in
microseconds `[min,max]`; zero means no trigger of that type.

| Scenario | Attempts / completed LU per trial | Numerical failures across 7 | Scheduled refactor wall us | Numerical recovery wall us |
| --- | ---: | ---: | ---: | ---: |
| recovery-normal | 0 / 0 | 0 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| recovery-update-limit | 1 / 1 | 0 | 1.959 [1.917, 3.250] | 0.000 [0.000, 0.000] |
| recovery-singular | 1 / 1 | 7 | 0.000 [0.000, 0.000] | 1.834 [1.791, 2.000] |
| recovery-pivot | 1 / 1 | 0 | 0.000 [0.000, 0.000] | 2.459 [2.416, 2.500] |
| recovery-normal-overflow | 1 / 1 | 0 | 0.000 [0.000, 0.000] | 2.209 [2.167, 2.375] |
| recovery-transpose-overflow | 1 / 1 | 0 | 0.000 [0.000, 0.000] | 2.250 [2.167, 2.292] |
| recovery-accuracy-failure | 1 / 1 | 7 | 0.000 [0.000, 0.000] | 1.958 [1.750, 3.167] |
| recovery-nonfinite-failure | 1 / 1 | 7 | 0.000 [0.000, 0.000] | 1.750 [1.750, 1.833] |

Fresh factorization repairs the unusable relative pivot and the normal/transpose
eta intermediate overflow cases, and subsequent updates pass original equations.
It does not repair a singular candidate, the artificial zero-tolerance accuracy
failure, or a requested solution outside finite `f64` range. Recovery is bounded
to one fresh-factorization attempt per operation without tolerance changes.
Raw event rows retain original errors, triggers, attempts and resulting outcomes.

Total measured experiment elapsed time, including warm-ups/preflight/reporting: **3.142 s**. There are 252 measured trials (196 sequence-path trials plus 56 recovery trials), 72 warm-up trials, and seven sequence reference preflights.

## Work required before the LP engine

1. Evaluate reversible row/column scaling and unscaling through this same
   basis-solve seam, including transpose answers. Determine how to distinguish
   small residuals from unreliable forward accuracy; investigate conditioning
   diagnostics or refinement against independently computed equations. The
   retained strongly scaled failure is the acceptance case for that next work.
2. Replace dense reference storage and exhaustive unit-RHS checks with an
   appropriate sparse production representation and measured numerical checks,
   while preserving an independent validation path. Benchmark larger and more
   representative basis sequences, longer chains, and conditioning/stagnation
   cases before choosing a production update cap or recovery threshold.
3. Only then break down the LP engine around general bounds/initialization,
   dual revised simplex, and independently validated primal/dual results.
   Python/C++, integer search, Netlib/full-LP comparisons, and cross-platform
   release validation remain later milestones.

This study completes the requested evidence gathering. It leaves a concrete
numerical-scaling gate, rather than treating prototype measurements as settled
production policy or claiming all tested bases are reliable.

## Validation and review

`cargo check --locked`, the focused existing basis regressions,
`cargo test --locked` (20 tests), `cargo fmt --check`,
`cargo clippy --locked --all-targets`, both earlier release correctness probes,
and the original sample passed. Only the pre-existing unused `Infeasible`
variant warning remains. The repeated benchmark completed all workloads and
returned the documented exit code 1 for the retained strongly scaled failures.
Separate Standards and Spec reviews found no remaining issues and checked the
reported counts and timing tables against the retained raw output.
