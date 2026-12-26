# Dual revised simplex after an RHS change

Run `skm-solver --reoptimize-mps [--basis=eta|full] [--algorithm=primal|dual] original.mps changed.mps` to solve the first LP and reuse its basis for the second LP in the same process. The parser must yield the same ordered rows, row senses, variable names, matrix, bounds and objective. Only the numerical RHS may change. All row senses accept [finite RHS values that can cross zero](../mps-dual-regression-v1/README.md#signed-inequalities). Primal initialization and eta updates are the defaults. Use `--basis=full` for fresh LU on each exchange.

The solution on stdout describes the **changed** LP. Its pivot count covers reoptimization only. A JSON line on stderr gives the initial and warm solve statistics and row prices in original MPS row order. An unsuccessful warm solve emits no solution and appends the error after the metrics. The command keeps a basis in memory for a single RHS change.

## Overflow in normal and transpose basis solves

Ticket 143 uses M = 2¹⁰²³. Each model has nonnegative variables and changes b from 1 to 2. Tests run both column orders with primal and dual initialization, eta updates and full LU. They compare two fresh solves and a basis warm start against the original binary64 data using rational arithmetic.

| Model | Initial optimum | Changed optimum |
| --- | --- | --- |
| Minimize X with MX − MY = 0 and Y = b | X = Y = 1, objective 1 | X = Y = 2, objective 2 |
| Minimize 2Y with MX = b and −MX + Y = b | X = 1/M, Y = 2, objective 4 | X = 2/M, Y = 4, objective 8 |

In the first model, the dual start scales the artificial column of the homogeneous equality when a unit pivot in another row would be too small relative to the transformed column. The original coefficients and pivot threshold stay unchanged. If a fresh LU solve produces nonfinite values, the solver retries once after dividing the RHS by a power of two. It requires the scaling to be reversible, restores the solution and checks the original equations. A failed eta chain still goes through refactorization first.

In the second model the row prices are (2, 2). The first transpose equation contains 2M − 2M. When an ordinary residual calculation overflows, the solver recomputes that equation with the compensated product sum also used for LP checks. The overflowing terms must cancel exactly. Checking MX = b in the original units catches an incorrect zero for the subnormal value 1/M.

Reversing the two rows can produce an intermediate reduced cost of 2M before the final exchange. The dual ratio test can retry with a common power-of-two divisor for all prices, costs and absolute tolerances. It requires exact round trips for each input. The final prices and feasibility checks stay in the original units.

The basis check and LP feasibility check serve different purposes. Changing the first model to MX − MY = 1 with Y = 2 gives X = 2 + 1/M, which rounds to 2. The backward error is only 1/(4M + 2), but the original row violation is 1. Both fresh solves and basis reuse reject the rounded solution.

```sh
cargo test --locked test_basis_overflowing
python3 -B scripts/test_reoptimize_mps.py -k extreme -k initial_solve
```

## Extreme basis solves and initial failures

Ticket 142 checks the original equations for both Bx = b and Bᵀx = b. The denominator of the normwise backward error is ‖B‖∞ ‖x‖∞ + ‖b‖∞, using the norm of Bᵀ for the transpose solve. If an absolute row sum overflows, the solver recomputes the norm with a power-of-two scale chosen from the basis dimension. It applies the same factor to the RHS norm and compensates for it in the final ratio. If the denominator overflows, the solver divides the residual norm and both terms of the denominator by the larger of the two factors in the product.

The residual is always evaluated in the original equations. A nonfinite residual or a norm that remains nonfinite fails validation. A nonzero residual whose ratio underflows is reported at the smallest positive binary64 value, so a zero tolerance still rejects it. The default limit remains 1e−12.

For M = 2¹⁰²³, the equations MX + MY = M and MY = M/2 give X = Y = 1/2. Both the first row and the second column have absolute sum 2¹⁰²⁴. The solver now verifies the objective X + 2Y = 1.5 and then 1.25 when the second RHS changes to M/4.

For X ≥ b and X ≥ 0, minimizing X now gives X = 2¹⁰²³ after changing b from 1 to 2¹⁰²³. Minimizing 2¹⁰²³X instead gives objectives 2¹⁰²² and 2¹⁰²³ at b = 0.5 and 1. The three-product objective below also passes at M = 2¹⁰²² in all 24 column orders. Fresh solves and basis warm starts agree for both algorithms with eta updates and full LU. The tests check the original bounds, rows, objectives and gaps with rational arithmetic and absolute tolerance 1e−7.

When the initial solve fails, `mps_cli.invoke` returns the status prefixed with `initial solve: `, the measured `end_to_end_ns` and an empty solution. No warm solve took place. For 0 ≤ X ≤ b and b changing from −1 to 1 the initial status is infeasible. For the large objective coefficient above, changing b from 2 to 1 gives an initial numerical failure because 2¹⁰²⁴ is unrepresentable. Reversing the change gives a numerical failure during reoptimization, with both sets of metrics available. Both stages of failure produce exit code 1 and empty stdout.

```sh
cargo test --locked test_basis_overflowing
python3 -B scripts/test_reoptimize_mps.py -k extreme -k initial_solve -k warm_failure_requires
```

## Nonzero fixed activity and cancellation of three products

Ticket 141 fixes A = 2²⁶ and B = 1. The row 2⁻²⁶A + 3X ≥ b reduces to 1 + 3X ≥ b. The objective 2⁻²⁶A − 2⁵⁴B + 3·2⁵⁴X is exactly 1 + 2⁵⁴(3X − 1). Rounding the reduced cost of A before multiplying by its fixed value lost the first unit in the dual bound. The solver now carries each part of the reduced cost into the bound separately.

At b = 1.75, both algorithms verify X = 1/4 and objective −4503599627370495. At b = 2 the true minimum is 1. The nearest binary64 value to 1/3 gives objective 0. Previously the dual cold start and a basis warm start after primal initialization both accepted zero in all six column orders. Both algorithms now reject this point with numerical failure on cold starts and after the RHS change.

The same rule applies when the reduced cost selects a finite lower or upper bound. A regression with B ≥ 2²⁶ checks that the contribution of 2⁻²⁶ in B's reduced cost survives multiplication by its lower bound. The primal correction and dual gap checks include the tolerance in the compensated sum. This rejects the exact product of 10 and the binary64 value of 1e−8, which rounds down to the allowed 1e−7, while accepting the boundary itself.

For A = B = C = M = 1e155, the three products in MA + MB − 2MC overflow individually but sum to zero. The solver scales both factors of each overflowing product by 2⁻⁶⁰⁰, retains the multiplication and addition residuals and checks that every remaining part is zero. A nonzero remainder leaves the sum unverified. Finite products stay in their original units.

Across all 24 column orders, the objective and fixed equality cases both give X = 1 at b = 1 and X = 2 at b = 2 with matching objectives. Fresh solves and basis reuse agree. Changing the fixed equality RHS to 1 gives infeasible. Removing a positive product from the objective gives numerical failure.

```sh
python3 -B scripts/test_reoptimize_mps.py -k preserves_small_cost -k three_overflowing -k fixed_pair -k fixed_cost_gap
cargo test --locked test_overflowing_products
```

## Fixed products in mixed rows and beyond binary64 range

Ticket 140 fixes A = B = M and minimizes X over nonnegative X. For M = 1e8 and 1e154, the row MA − MB + X ≥ b reduces to X ≥ b. Both cold starts previously failed for all six column orders at both scales. The solver now removes the nonzero fixed variables' coefficients from a working row when their combined contribution is exactly zero. The RHS stays unchanged, so the same basis can serve a new RHS. The original rows and bounds remain available for validation.

At M = 1e155, even one product M² overflows. Two further LPs impose X ≥ b. One minimizes X + MA − MB. The other minimizes X with the extra equality MA − MB = 0. Ticket 140 verified pairs of overflowing products by exact magnitude and opposite sign. Ticket 141 extends the check to groups of products.

For all six orders of A, B and X, primal and dual cold starts give X = 1 and objective 1 at b = 1. Changing b to 2 gives X = 2 and objective 2 with fresh solves and basis reuse. The tests check original rows, bounds, objectives and warm-start prices using rational arithmetic on the binary64 inputs. Changing the fixed equality RHS to 1 gives infeasible. Removing the negative objective product or changing its coefficient by one binary64 step gives numerical failure.

The dual check also omits the verified zero contribution when pricing fixed variables. Otherwise a large row price can erase a small fixed cost before cancellation. For example, with A = B = 2²⁶, the row 2²⁶(A − B) + 3X ≥ 1 and objective 2⁻²⁶A − 2²⁸B + 3·2⁵⁴X give a minimum of 1. The nearest binary64 value to X = 1/3 gives objective 0. Both cold starts and a basis warm start from RHS 0.75 now report numerical failure because the gap exceeds 1e−7.

```sh
python3 -B scripts/test_reoptimize_mps.py -k fixed_pair -k large_product
cargo test --locked test_overflowing_products
```

## Cancellation across fixed variables

Ticket 139 checks products from different columns. Set M to the binary64 value of 1e154 and fix A, B, C and D at M. Each product in MA + MB − MC − MD fits in the binary64 range. Two positive products together exceed that range, yet the complete sum is exactly zero. The tests verify this with rational arithmetic on the binary64 inputs.

Both LPs require X ≥ b. One minimizes X + MA + MB − MC − MD. The other minimizes X with the extra equality MA + MB − MC − MD = 0. Before the fix, both algorithms reported numerical failure for 8 of the 24 orders of A, B, C and D in each LP.

If adding two finite terms overflows, the solver keeps both terms, the rounding residuals and the remaining products. It retries the sum once, pairing large terms of opposite signs. An unverifiable product or a second overflow still causes numerical failure.

In all 24 orders, both algorithms now return X = 1 and objective 1 at b = 1. At b = 2, fresh solves and basis warm starts agree on X = 2 and objective 2. Changing the fixed equality RHS to 1 gives infeasible. Removing both negative products from the objective gives numerical failure with no solution.

The objective check includes each tolerance boundary in the compensated sum. For an objective near 1e16, adding the binary64 value 1e−7 leaves an error exactly at the allowed limit. Adding ten times the binary64 value 1e−8 exceeds that limit even though the product rounds to 1e−7. Both signs of the excess produce numerical failure.

```sh
python3 -B scripts/test_reoptimize_mps.py -k large_product
cargo test --locked large_product
```

## Repeated MPS entries

Ticket 138 applies the same import rules to cold starts and to both models used for basis reuse. Each row accepts one RHS assignment, including an explicit zero. Omitted rows default to zero. A second assignment on the same line or another line reports the row name and exits unsuccessfully with no solution. Previously, reversing two assignments of −1 and 1 to the upper bound on nonnegative X changed the result from optimal to infeasible.

The importer sums repeated coefficients separately for each variable and row, including the objective. It orders the terms to cancel large values of opposite signs, retains rounding residuals, and verifies the final binary64 coefficient against all terms before checking bounds. An unverifiable sum, including 1e308 + 1e308 or 2⁵³ + 1, produces numerical failure with no solution.

For the constraint aX ≤ −1, rational addition gives a = −1 for all six permutations of 1e16, −1 and −1e16. Both algorithms minimize X at 1 in every order. Changing the order and setting the RHS to −2 gives X = 2 and objective 2 with both a fresh solve and the retained basis.

```sh
python3 -B scripts/test_solve_mps.py -k duplicate_rhs -k distinct_rhs -k repeated_
python3 -B scripts/test_reoptimize_mps.py -k duplicate_rhs -k repeated_row
cargo test --locked row_
```

## STANDMPS infeasibility after ticket 136

The original STANDMPS failure below is resolved. With the LY....T1 upper bound set to 0.9, both cold starts now report infeasibility before the first pivot. Reusing the original basis also gives infeasible. KIN1..T1 is fixed at 1 and KIN3..T1 and KIN5..T1 are nonnegative, so their sum is at least 1.

Cold starts check each original row against the variable bounds. For each side written as a·x ≤ b, the solver rounds the minimum activity downward and requires a strict contradiction. A tight or inconclusive bound leaves the decision to simplex. The regression independently checks the changed row with rational arithmetic.

```sh
python3 -B scripts/test_reoptimize_mps.py -k standmps_infeasible
python3 -B scripts/test_solve_mps.py -k minimum_row_activity
```

In a release run with eta updates, the five original Netlib models and all seven RHS changes retained every previously verified classification and optimum. STANDMPS at RHS 1 and 1.1 gave 1406.0175 with both cold starts. The warm solve at 1.1 agreed. The maximum primal violation was 1.04e−13 and the largest absolute primal-dual gap was 1.03e−11 across these STANDMPS solves, within the 1e−7 tolerance.

## Results on Apple M4

These are the archived measurements from ticket 128, including the original failed cold start.

All five feasible changes reached matching optima on every run. With a basis already available, the five warm reoptimizations took **29 pivots and 6 LU factorizations** in total. Cold solves took **2,248 pivots and 290 LU factorizations**. The sums of per-model medians were 23.42 ms warm, 12,946.50 ms cold and 12,928.43 ms for obtaining the original bases. No warm median exceeded its cold counterpart. Most of the difference comes from STANDMPS, where the changed row leaves the basis optimal. These edits illustrate specific cases and do not estimate speedups for arbitrary RHS changes.

Both extra changes are provably infeasible. In LY....T1 the term KIN1..T1 is fixed at 1 and the other terms are nonnegative, so the activity cannot be at most 0.9. The independent checker reproduces this contradiction from the original variable bounds. Warm solves classified both cases correctly. Cold solves confirmed STANDATA but **failed numerically on STANDMPS** in all three repetitions after 984 pivots, reporting no reliable leaving pivot. The final cold timing below measures that failed attempt.

Each row reports median milliseconds across three runs. The last three columns count pivots / completed LU factorizations per run. Initial is the cost of obtaining the original optimum. Warm is the additional cost of solving the changed LP from this basis. Cold is the cost of solving the changed LP independently with the existing primal method. A caller starting from scratch pays both initial and warm costs. The two infeasible cases are separate classification checks.

| Case | Initial ms | Warm ms | Cold ms | Initial pivots / LU | Warm pivots / LU | Cold pivots / LU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 0.5396 | 0.0607 | 0.5471 | 40 / 7 | 1 / 1 | 40 / 7 |
| SC50B | 0.7113 | 0.0488 | 0.7214 | 48 / 8 | 0 / 0 | 48 / 8 |
| ADLITTLE | 9.5730 | 1.9128 | 8.5654 | 266 / 35 | 27 / 4 | 236 / 31 |
| STANDATA | 1579.8965 | 13.4059 | 1491.6112 | 470 / 61 | 1 / 1 | 441 / 57 |
| STANDATA-infeasible | 1516.7115 | 3.5088 | 302.3291 | 470 / 61 | 0 / 0 | 249 / 33 |
| STANDMPS | 11337.7051 | 7.9874 | 11445.0535 | 1562 / 197 | 0 / 0 | 1483 / 187 |
| STANDMPS-infeasible | 11439.9667 | 5.1363 | 7758.8306 | 1562 / 197 | 0 / 0 | 984 / 124 |

## Independent checks

The validator imports the changed MPS separately and uses exact rational products of its binary64 values and the printed variables and prices. It checks every name, row and variable bound. For minimization, the price of an upper row must be nonpositive and that of a lower row nonnegative. It computes reduced costs from the original objective and matrix, assigns each residual to the appropriate finite variable bound and measures unmatched residuals at infinite bounds. The checker charges every unmatched negative reduced cost against an implied upper bound derived from the changed rows. A missing finite bound leaves the dual objective unverified. It compares both primal objectives with this common lower bound and with each other at absolute tolerance 1e-7. The two solutions may use different optimal points. The last column is the larger absolute primal-dual gap of the two solutions.

| LP | Changed objective | Warm primal violation | Cold primal violation | Dual violation | Max gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| AFIRO | -457.98781671159 | 2.63e-14 | 7.82e-14 | 1.11e-16 | 5.3e-14 |
| SC50B | -68.25 | 2.13e-14 | 2.84e-14 | 5.79e-17 | 7.09e-14 |
| ADLITTLE | 256865.328477574 | 2.91e-14 | 8.33e-14 | 4.58e-12 | 2.44e-10 |
| STANDATA | 1257.6995 | 4.26e-14 | 4.26e-14 | 2.58e-15 | 2.46e-12 |
| STANDMPS | 1406.0175 | 1.04e-13 | 1.04e-13 | 7.11e-15 | 5.8e-12 |

## Experiment

The [raw report](report.json) records the release build, revision, toolchain, input hashes, timings, outcomes, prices and named values. The runner uses the pinned Netlib inputs from ticket 126. Each edit replaces the first RHS value. AFIRO changes X50 from 310 to 279, SC50B changes ROW00001 from 300 to 270, ADLITTLE changes ....02 from 52.6 to 47.34 and both STAND models change LY....T1 from 1 to 1.1. The two additional infeasible cases reduce LY....T1 to 0.9.

Each repetition starts a fresh process for the original solve plus warm reoptimization and a second process for the changed cold solve. Both use eta mode. All three repetitions count, with no excluded warm-up. Timings exclude loading, parsing, process startup, printing and independent validation. All three solve timings above include original-model checks. The cold figure uses checked_solve_ns. The raw cold solve_ns excludes that last check for compatibility with ticket 126. Small timings can vary substantially. Reproduce in a clean checkout with a new output directory and the actual hardware description.

```sh
python3 -B scripts/run_reoptimization_benchmark.py /tmp/skm-dual-rerun --machine "Apple M4, Mac16,13, 10 CPU cores, 24 GiB RAM"
python3 -B scripts/run_reoptimization_benchmark.py docs/benchmarks/mps-reoptimization-v1 --verify
```

## Input and process timings

Median milliseconds. Total times include file loading, both streams and process startup and exit. The pair process reads both files and solves twice. The cold process reads only the modified file. Parse splits input into MPS records and fields. Import validates and converts these into the solver model. Each group of three input timings follows the order original, changed for warm, changed for cold.

| Case | Pair total | Cold total | Parse original | Parse warm | Parse cold | Import original | Import warm | Import cold |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 4.0893 | 3.3838 | 0.0185 | 0.0108 | 0.0197 | 0.0233 | 0.0153 | 0.0236 |
| SC50B | 4.1372 | 3.6067 | 0.0220 | 0.0142 | 0.0221 | 0.0295 | 0.0221 | 0.0295 |
| ADLITTLE | 15.1862 | 12.1497 | 0.0529 | 0.0409 | 0.0533 | 0.1057 | 0.0995 | 0.1059 |
| STANDATA | 1608.5084 | 1499.1466 | 0.2675 | 0.2417 | 0.2617 | 3.0493 | 3.0168 | 3.1051 |
| STANDATA-infeasible | 1531.7181 | 309.5567 | 0.2710 | 0.2389 | 0.2595 | 3.0797 | 3.0417 | 3.0696 |
| STANDMPS | 11361.0091 | 11453.8882 | 0.3272 | 0.2974 | 0.3254 | 4.1000 | 4.0699 | 4.1182 |
| STANDMPS-infeasible | 11459.0205 | 7770.2094 | 0.3223 | 0.2949 | 0.3211 | 4.1100 | 4.0405 | 4.1086 |

## Pivot and recovery policy

For a fixed matrix and costs, the solver reuses the Phase II factors and recomputes basic values and prices. It checks reduced costs and chooses the lowest-index violating basic variable. It uses the smallest dual ratio, breaking ties by variable index. When a candidate pivot is numerically unusable, a later candidate must respect the earlier column's dual slack. The next iteration rechecks dual feasibility. Eta chains follow the update limit and recovery policy from ticket 127. The dual loop has its own 10,000-pivot budget.

A missing candidate prompts a Farkas check on the equivalent nonnegative system, including slack and bound columns. The solver requires a strictly negative upper bound on the weighted RHS and nonnegative lower bounds on all weighted columns except artificials, which are fixed at zero. Rounded multiples of the candidate row may recover a certificate with small integer coefficients. Each candidate must pass the same outward-rounded checks. If no reliable conclusion is available, the solver reports numerical failure.
