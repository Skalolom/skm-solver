# Dual revised simplex from a cold start

Run either algorithm on the same MPS file. The default remains primal. Ordinary solves default to eta updates. Benchmarks default to fresh LU. Pass an explicit basis mode to compare like with like.

```sh
cargo build --locked --release
mps=docs/benchmarks/mathematical-benchmark-v1/afiro.mps
target/release/skm-solver --solve-mps --algorithm=dual "$mps"
target/release/skm-solver --benchmark-mps --algorithm=dual --basis=eta "$mps"
target/release/skm-solver --benchmark-mps --algorithm=primal --basis=eta "$mps"
```

With `--reoptimize-mps --algorithm=dual original.mps changed.mps`, the first solve also starts with dual simplex. Only the RHS may change. The second solve reuses the first basis and always uses Dual Phase II. All row senses accept [finite signed RHS values](../mps-dual-regression-v1/README.md#signed-inequalities).

## Results

All 30 runs reached independently verified optima. Dual was slower on SC50B and ADLITTLE, and faster on AFIRO, STANDATA and STANDMPS by median time. On STANDMPS dual used more pivots and more LU factorizations despite taking less time. These five inputs give no general speed guarantee.

The times are medians in milliseconds over three runs. Counts were identical across repetitions. Dual pivots split into Phase I and Phase II. Full LU totals include initialization, replacements, recovery, verification and auxiliary factorizations.

| Model | Primal ms | Dual ms | Primal pivots / LU | Dual pivots / LU |
| --- | ---: | ---: | ---: | ---: |
| AFIRO | 0.6898 | 0.3836 | 40 / 7 | 8 + 11 = 19 / 4 |
| SC50B | 0.7173 | 1.7501 | 48 / 8 | 5 + 48 = 53 / 8 |
| ADLITTLE | 10.9708 | 16.7714 | 266 / 35 | 37 + 220 = 257 / 35 |
| STANDATA | 1630.2069 | 307.8984 | 470 / 61 | 0 + 97 = 97 / 14 |
| STANDMPS | 11242.3886 | 7194.1557 | 1562 / 197 | 0 + 1578 = 1578 / 199 |

## Validation

The Python checker imports each pinned MPS independently. It uses exact rational products of binary64 inputs and printed values. It checks all variable bounds and row activities, row price signs, reduced costs and the dual objective in original coordinates. Any unmatched negative reduced cost is charged against a finite implied upper bound. Both solutions must agree with the corresponding printed objective, the pinned reference and the same dual bound to absolute tolerance 1e-7. The two points can differ. The final column shows the larger of the two absolute primal-dual gaps.

| Model | Reference objective | Primal run violation | Dual run primal violation | Dual violation | Max gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| AFIRO | -464.753142857143 | 1.42e-14 | 1.42e-14 | 7.58e-17 | 1.23e-14 |
| SC50B | -70 | 5.68e-14 | 1.42e-14 | 3.85e-17 | 4.15e-14 |
| ADLITTLE | 225494.963162381 | 1.84e-13 | 1.56e-13 | 1.27e-13 | 1.84e-10 |
| STANDATA | 1257.6995 | 4.26e-14 | 4.26e-14 | 3.55e-15 | 2.01e-13 |
| STANDMPS | 1406.0175 | 1.04e-13 | 1.04e-13 | 1.07e-14 | 1.03e-11 |

## Reproduction

The [raw report](report.json) includes the revision, input hashes, build, machine, solution vectors, prices, outcomes and timings. The runner builds once in locked release mode and launches a fresh process for each solve, primal then dual, using eta updates. All three pairs count. The table uses `checked_solve_ns`, from the imported model through initialization, all pivots and original-model checks. It excludes file I/O, parsing, import, output and Python validation. The runner checks each process's reported algorithm and retains numerical failures.

```sh
python3 -B scripts/run_dual_cold_benchmark.py /tmp/skm-dual-cold-rerun --machine "Apple M4, Mac16,13, 10 CPU cores, 24 GiB RAM"
python3 -B scripts/run_dual_cold_benchmark.py docs/benchmarks/mps-dual-cold-v1 --verify
```

Use a new output directory and supply the actual machine description. The following medians are milliseconds, primal / dual. Process time includes startup, input, solving, printing and exit.

| Model | Parse | Import | Process |
| --- | ---: | ---: | ---: |
| AFIRO | 0.0189 / 0.0183 | 0.0244 / 0.0240 | 4.4674 / 3.6414 |
| SC50B | 0.0219 / 0.0220 | 0.0303 / 0.0310 | 4.0675 / 4.8570 |
| ADLITTLE | 0.0607 / 0.0525 | 0.1247 / 0.1064 | 14.7982 / 20.4909 |
| STANDATA | 0.2737 / 0.2815 | 3.0943 / 3.4089 | 1639.4427 / 316.4749 |
| STANDMPS | 0.3407 / 0.3343 | 4.0824 / 4.1616 | 11251.7763 / 7203.6609 |

## Initialization and reliability

The initial basis consists of slacks, surpluses and equality artificials fixed at zero. With zero logical costs the initial prices are zero. Nonnegative normalized costs skip Phase I, as on STANDATA and STANDMPS.

For negative costs, Dual Phase I uses the original objective with zero RHS and temporary unit caps on negative-cost variables. Starting those variables at their caps makes all reduced costs dual feasible for the auxiliary problem. The zero vector is feasible and any improving recession direction can be scaled into the caps. Dual pivots track which nonbasic variables are at their cap. Before removing the caps and restoring the RHS, the solver checks the original reduced costs on fresh factors. Phase II uses the same dual iterations as an RHS warm start. Both phases retry failed decisions after refactorization and share a 10,000-pivot budget per cold solve.

A negative auxiliary optimum requires an independently checked improving ray. A zero-cost dual feasibility search on the actual RHS must also produce a verified starting point before reporting unboundedness. Infeasibility requires a checked contradiction from the rows and bounds. An unreliable pivot or inconclusive certificate yields numerical failure.

## Additional numerical limits

A separate untimed check used 500 two-variable LPs with small integer data, nonnegative variables and up to five rows. The check used exact rational vertex enumeration and tested recession directions on the slice x + y = 1. Of these, 305 infeasible, 123 optimal and 67 unbounded results agreed with the independent check. Five returned numerical failure. None of the five contributed to the Netlib timings.

To reproduce the inputs, use Python 3.14 with one `random.Random(129)` instance. For each LP draw two objective coefficients with `randint(-3, 3)`, then the row count with `randint(1, 5)`. For each row draw two coefficients with `randint(-4, 4)`, an RHS with `randint(0, 6)` and the row sense with `choice(["L", "G", "E"])`. Keep the generated row and column order and use eta mode.

These are the five unresolved cases. Each minimizes the listed objective over nonnegative x and y. For the first two, the computed prices left a small negative reduced cost without a finite variable cap to bound its effect. For the remaining three, the solver found an improving ray but could not verify a feasible starting point with outward rounding. The last column gives the independent result.

| Objective | Constraints | Independent result |
| --- | --- | --- |
| x − 2y | 2x + 3y ≥ 4, 3y ≥ 0, x − 4y ≥ 1 | Minimum 15/11 |
| −3x + 3y | 3x − 2y ≤ 5, 2x − 3y ≤ 3, −2x − 4y ≤ 4 | Minimum −24/5 |
| −3x + 2y | 3x − 4y = 3, 4x + 4y ≥ 6 | Unbounded from (5, 3) along (4, 3) |
| −2x − 2y | 3x − 3y ≥ 4, 2x + 3y ≥ 2 | Unbounded from (2, 0) along (1, 0) |
| −y | −3x + 3y = 1 | Unbounded from (0, 1/3) along (1, 1) |
