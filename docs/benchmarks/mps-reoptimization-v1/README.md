# Dual revised simplex after an RHS change

Run `skm-solver --reoptimize-mps [--basis=eta|full] original.mps changed.mps` to solve the first LP with the two-phase primal method and reuse its basis for the second LP in the same process. The parser must yield the same ordered rows, row senses, variable names, matrix, bounds and objective. Only the numerical RHS may change. Existing MPS input restrictions apply, including nonnegative RHS values on inequalities. Eta updates are the default. Use `--basis=full` for fresh LU on each exchange.

The solution on stdout describes the **changed** LP. Its pivot count covers reoptimization only. A JSON line on stderr gives the initial and warm solve statistics and row prices in original MPS row order. An unsuccessful warm solve emits no solution and appends the error after the metrics. The command keeps a basis for a single RHS change. It provides no cold dual initialization or on-disk basis format.

## Results on Apple M4

All five feasible changes reached matching optima on every run. With a basis already available, the five warm reoptimizations took **29 pivots and 6 LU factorizations** in total. Cold solves took **2,248 pivots and 290 LU factorizations**. The sums of per-model medians were 16.88 ms warm, 12,785.52 ms cold and 12,771.09 ms for obtaining the original bases. No warm median exceeded its cold counterpart. Most of the difference comes from STANDMPS, where the changed row leaves the basis optimal. These edits illustrate specific cases and do not estimate speedups for arbitrary RHS changes.

Both extra changes are provably infeasible. In LY....T1 the term KIN1..T1 is fixed at 1 and the other terms are nonnegative, so the activity cannot be at most 0.9. The independent checker reproduces this contradiction from the original variable bounds. Warm solves classified both cases correctly. Cold solves confirmed STANDATA but **failed numerically on STANDMPS** in all three repetitions after 984 pivots, reporting no reliable leaving pivot. The final cold timing below measures that failed attempt.

Each row reports median milliseconds across three runs. The last three columns count pivots / completed LU factorizations per run. Initial is the cost of obtaining the original optimum. Warm is the additional cost of solving the changed LP from this basis. Cold is the cost of solving the changed LP independently with the existing primal method. A caller starting from scratch pays both initial and warm costs. The two infeasible cases are separate classification checks.

| Case | Initial ms | Warm ms | Cold ms | Initial pivots / LU | Warm pivots / LU | Cold pivots / LU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 0.5569 | 0.0517 | 0.6818 | 40 / 7 | 1 / 1 | 40 / 7 |
| SC50B | 0.7263 | 0.0300 | 0.7284 | 48 / 8 | 0 / 0 | 48 / 8 |
| ADLITTLE | 9.6421 | 1.5447 | 8.5863 | 266 / 35 | 27 / 4 | 236 / 31 |
| STANDATA | 1558.3748 | 10.0265 | 1505.9435 | 470 / 61 | 1 / 1 | 441 / 57 |
| STANDATA-infeasible | 1554.0407 | 3.3488 | 308.9063 | 470 / 61 | 0 / 0 | 249 / 33 |
| STANDMPS | 11201.7874 | 5.2284 | 11269.5845 | 1562 / 197 | 0 / 0 | 1483 / 187 |
| STANDMPS-infeasible | 11014.6604 | 4.6913 | 7805.0857 | 1562 / 197 | 0 / 0 | 984 / 124 |

## Independent checks

The validator imports the changed MPS separately and uses exact rational products of its binary64 values and the printed variables and prices. It checks every name, row and variable bound. For minimization, the price of an upper row must be nonpositive and that of a lower row nonnegative. It computes reduced costs from the original objective and matrix, assigns each residual to the appropriate finite variable bound and measures unmatched residuals at infinite bounds. It compares both primal objectives with the same dual objective and with each other at absolute tolerance 1e-7. The two solutions may use different optimal points. The last column is the larger absolute primal-dual gap of the two solutions.

| LP | Changed objective | Warm primal violation | Cold primal violation | Dual violation | Max gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| AFIRO | -457.98781671159 | 7.82e-14 | 7.82e-14 | 1.11e-16 | 1.01e-14 |
| SC50B | -68.25 | 2.84e-14 | 2.84e-14 | 5.79e-17 | 1.61e-14 |
| ADLITTLE | 256865.328477574 | 1.06e-13 | 8.33e-14 | 4.58e-12 | 2.33e-10 |
| STANDATA | 1257.6995 | 4.26e-14 | 4.26e-14 | 2.58e-15 | 1.22e-13 |
| STANDMPS | 1406.0175 | 1.04e-13 | 1.04e-13 | 7.11e-15 | 4.38e-13 |

## Experiment

The [raw report](report.json) records the release build, revision, toolchain, input hashes, timings, outcomes, prices and named values. The runner uses the pinned Netlib inputs from ticket 126. Each edit replaces the first RHS value. AFIRO changes X50 from 310 to 279, SC50B changes ROW00001 from 300 to 270, ADLITTLE changes ....02 from 52.6 to 47.34 and both STAND models change LY....T1 from 1 to 1.1. The two additional infeasible cases reduce LY....T1 to 0.9.

Each repetition starts a fresh process for the original solve plus warm reoptimization and a second process for the changed cold solve. Both use eta mode. All three repetitions count, with no excluded warm-up. Timings exclude loading, parsing, process startup, printing and independent validation. The initial and warm timers include original-model checks. The cold timer follows ticket 126 and ends just before the final original-model violation check. Small timings can vary substantially. Reproduce in a clean checkout with a new output directory and the actual hardware description.

```sh
python3 -B scripts/run_reoptimization_benchmark.py /tmp/skm-dual-rerun --machine "Apple M4, Mac16,13, 10 CPU cores, 24 GiB RAM"
python3 -B scripts/run_reoptimization_benchmark.py docs/benchmarks/mps-reoptimization-v1 --verify
```

## Pivot and recovery policy

For a fixed matrix and costs, the solver reuses the Phase II factors and recomputes basic values and prices. It checks reduced costs and chooses the lowest-index violating basic variable. It uses the smallest dual ratio, breaking ties by variable index. When a candidate pivot is numerically unusable, a later candidate must respect the earlier column's dual slack. The next iteration rechecks dual feasibility. Eta chains follow the update limit and recovery policy from ticket 127. The dual loop has its own 10,000-pivot budget.

A missing candidate prompts a Farkas check on the equivalent nonnegative system, including slack and bound columns. The solver requires a strictly negative upper bound on the weighted RHS and nonnegative lower bounds on all weighted columns except artificials, which are fixed at zero. Rounded multiples of the candidate row may recover a certificate with small integer coefficients. Each candidate must pass the same outward-rounded checks. If no reliable conclusion is available, the solver reports numerical failure.
