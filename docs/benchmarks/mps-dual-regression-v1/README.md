# Primal and dual cold starts on 500 two-variable LPs

Run from the repository root with Python 3.14 and the Rust toolchain.

```sh
python3 -B scripts/run_dual_regression.py
```

The command builds the locked release binary and runs the same LPs with primal and dual revised simplex. Each solve starts a fresh process with eta updates. The command prints a separate report directory under `target` for each algorithm. Each JSON report records every zero-based case number, expected and actual outcome, algorithm, basis mode and optimality checks where applicable. A mismatch or numerical failure leaves the MPS input beside the report and makes the command exit unsuccessfully.

## Results

The input digest pins the concatenated MPS bytes generated in [ticket 129's original order](../mps-dual-cold-v1/README.md#additional-numerical-limits) with seed 129. Running the same checker against the previous solver at `1f2da2e` reproduced all five numerical failures. All 495 previously verified outcomes were preserved.

| Verified outcome | Dual before #130 | Dual #130 | Primal before #135 | Primal #135 | Dual #135 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Infeasible | 305 | 305 | 305 | 305 | 305 |
| Optimal | 123 | 125 | 125 | 125 | 125 |
| Unbounded | 67 | 70 | 69 | 70 | 70 |
| Numerical failure | 5 | 0 | 1 | 0 | 0 |

For the 125 optima the largest absolute primal violation was 1.78e−15, the largest dual violation was 4.44e−16 and the largest primal-dual gap was 2.54e−14. The maximum absolute objective error against the independent optimum was 1.78e−15. Each check uses an absolute tolerance of 1e−7.

## Independent checks

Every nonempty feasible region in this cohort has a vertex because the variables are nonnegative. The Python checker enumerates independent pairs of boundary lines, including both axes, and tests the intersections using rational arithmetic. It checks feasibility before searching for improving recession directions on x + y = 1. This slice contains a positive multiple of every nonzero nonnegative direction.

For optimal LPs, the checker uses the original generated coefficients to recompute activities and costs from the printed variables. For both algorithms it compares the reported and recomputed primal objectives with the exact minimum. For dual simplex it also checks the dual objective, signs of row prices, reduced costs and the gap using exact products of the binary64 values. For a negative reduced cost it independently maximizes that variable by vertex enumeration and charges the residual against the resulting cap. A missing finite cap fails verification. Different optimal points are allowed.

## Repeated MPS objective entries

Ticket 137 covers repeated objective entries for the same variable. In all six orders of 1e16, −1 and −1e16, both algorithms minimize −X. With 0 ≤ X ≤ 1 they return X = 1 and objective −1. With X ≥ 1 the ray from 1 in direction +1 proves unboundedness. The tests sum these entries independently using rational arithmetic.

The importer retains the small terms during cancellation and checks the resulting coefficient against the original binary64 entries before solving. It reports numerical failure with no solution if the accumulation overflows or the final coefficient cannot be represented exactly, as with 2⁵³ + 1. The [row coefficient checks from ticket 136](../mps-reoptimization-v1/README.md#standmps-infeasibility-after-ticket-136) still require every intermediate addition to be exact.

```sh
python3 -B scripts/test_solve_mps.py -k repeated_objective
cargo test --locked test_repeated_objective
```

## Fractional starts for primal unboundedness

Before #135, primal simplex tried a scaled feasible point only when the model contained split variables. On case 340 it found an improving ray but failed to certify a start. Both algorithms now verify unboundedness for the original MPS input. The point (0, 1/3) satisfies −3X + 3Y = 1 exactly. The ray (1, 1) preserves the row and nonnegativity and decreases −Y. Adding Y ≤ 1 gives a minimum of −1, while Y ≤ 0 makes the LP infeasible.

The tests also check (1, 2, 1/3) and direction (1, 3, 0) against 3X − Y = 1 and 3Z = 1 using exact fractions. Changing the second row to 131Z = 1 exceeds the denominator search. Both algorithms return numerical failure in this control.

```sh
python3 -B scripts/test_solve_mps.py -k fractional_start -k rescaled_ray
```

## Recovery limits

- In cases 33 and 499, rounding left a negative reduced cost without a finite variable cap. After a fresh factorization the solver can propose prices slightly inside the basic dual constraints. It checks the dual bound against both the reported objective and the original cost products to avoid hiding an excessive gap through rounding. The verified minima are 15/11 and −24/5.
- In cases 219, 305 and 340 the solver had verified a strictly improving ray but lacked a verified feasible point. It can now test a candidate p/q by checking A p against q b for positive integer q up to 128, including bound rows. The scaled RHS must be exact. This verifies (0, 1/3) for −3x + 3y = 1 without rounding the fraction to a binary64 point.

These are bounded recovery attempts. Inconclusive checks still produce numerical failure.

## Signed inequalities

Ticket 131 adds a separate regression for both primal and dual cold starts.

```sh
python3 -B scripts/run_dual_regression.py --signed-rhs
```

In the original case and row order, each inequality with a positive RHS produces one variant. Negate both coefficients and the RHS, exchange `L` and `G`, and leave the other rows unchanged. This gives 428 negative `L` rows and 449 negative `G` rows across 877 LPs. The default command still checks the original 500 inputs byte for byte.

The runner writes a separate report for each algorithm and retains unresolved inputs. Both algorithms matched the exact rational reference on all 877 LPs, with 620 infeasible, 169 optimal and 88 unbounded. The largest objective error was 1.78e−15. For dual cold starts, the largest primal-dual gap was 2.54e−14. The same absolute tolerance of 1e−7 applies.

The solver keeps the original row senses and prices. A slack always has coefficient +1 and a surplus always has coefficient −1, so a change in RHS sign leaves the basis columns intact. Primal simplex starts an artificial at the absolute RHS when the slack or surplus would be negative. Dual simplex can start with a negative basic value.

Eight variants of original cases 184, 342 and 384 exposed rounding in primal Phase I. For example, combining twice `X − 3Y ≥ −1` with three times `−4X + 2Y ≥ 3` gives `−10X ≥ 7`, impossible for nonnegative X. When the initial cost bound is inconclusive, the solver can now use the same certificate check as dual simplex. It tries multipliers with common denominators up to 128 and verifies each contradiction with outward rounding.

## Explicit variable lower bounds

Ticket 132 adds finite MPS `LO` bounds. An explicit lower bound can precede or follow `UP`. Equal endpoints fix the variable and crossed bounds prove infeasibility. Without `LO`, the default remains zero unless a negative `UP` leaves the variable unbounded below.

Run the cold-start checks and the RHS change that moves the optimum between a variable bound and a row.

```sh
python3 -B scripts/test_solve_mps.py -k ColdStartTests
python3 -B scripts/test_reoptimize_mps.py -k negative_variable_floor
```

The independent test translates the 500 original LPs by setting X = P − 3 and Y = Q − 2 for nonnegative P and Q. For a row with coefficients a and b, subtract 3a + 2b from the RHS. Subtract the same expression using the cost coefficients from the exact reference optimum. Both algorithms verified 305 infeasible, 125 optimal and 70 unbounded models. Checks use the translated variables, including lower-bound contributions to the dual objective.

The solver reflects wholly negative intervals and represents variables spanning zero as a difference of nonnegative parts. Opposite columns keep the original RHS unchanged, even when adding a large offset would lose a small demand. A retained basis keeps this representation across RHS changes. Only original variable names and row prices appear in the results.

## Free variables

Ticket 133 supports `FR B X` in the MPS `BOUNDS` section. This removes both bounds on X. Omit the numeric value and use no other bound record for X. Other variables retain their usual defaults.

```sh
python3 -B -m unittest discover -s scripts -p 'test_*mps*.py' -k free
python3 -B scripts/test_solve_mps.py -k invalid_variable_bound_records
```

Both cold starts and retained bases use X = P − N with P and N nonnegative. The tests move the optimum from −2 to 1 and back by changing a row RHS, then check infeasibility above the cap of 3. With no constraints, the origin and a unit ray in the improving direction certify unboundedness for either sign of the objective.

The independent checker recomputes reduced costs and the objective in the original coordinates. A free variable contributes no bound multiplier. For a rounded row price such as 1/3 in 3X = 1, the solver checks both the original gap and the gap after bounding the possible improvement using a row containing only X. Both gaps and the reduced cost must be within 1e−7. If a nonzero residual has no verified bound in the improving direction, verification fails.

## Fractional prices in coupled rows

Ticket 134 covers minimizing X + Y subject to 3X + Y = b, X free and Y ≥ 0. The rounded price 1/3 leaves a small positive reduced cost on X, which has no lower bound. Multiply the objective by three and substitute the equality to get 3(X + Y) = b + 2Y. The lower bound on Y proves the optimum b/3 at (b/3, 0). Both cold starts and retained bases give this result when b changes between 1 and −2.

```sh
python3 -B -m unittest discover -s scripts -p 'test_*mps*.py' -k coupled
```

When a free variable has a residual that a single-variable row cannot bound, the solver tries common denominators up to 128. Each candidate fraction must round back to the reported price. The solver bounds all scaled reduced costs with outward rounding, requires zero on every free column and includes contributions from finite variable bounds. It checks the original and recovered gaps against the same absolute tolerance of 1e−7. The independent Python check reconstructs prices separately and evaluates the bound with exact fractions.

An inconclusive check still gives numerical failure. For example, simply ignoring a small residual could miss an improving ray. At b = 0 with objective 3X + 0.999999999Y, both algorithms verify unboundedness from the origin along (−1, 3).
