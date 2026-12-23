# Dual cold starts on 500 two-variable LPs

Run from the repository root with Python 3.14 and the Rust toolchain.

```sh
python3 -B scripts/run_dual_regression.py
```

The command builds the locked release binary, runs each LP in a fresh process with dual revised simplex and eta updates, and prints the location of a new report directory under `target`. The JSON report records every zero-based case number, expected and actual outcome, algorithm, basis mode and optimality checks where applicable. A mismatch or numerical failure leaves the MPS input beside the report and makes the command exit unsuccessfully.

## Results

The input digest pins the concatenated MPS bytes generated in [ticket 129's original order](../mps-dual-cold-v1/README.md#additional-numerical-limits) with seed 129. Running the same checker against the previous solver at `1f2da2e` reproduced all five numerical failures. All 495 previously verified outcomes were preserved.

| Verified outcome | Previous solver | Ticket 130 |
| --- | ---: | ---: |
| Infeasible | 305 | 305 |
| Optimal | 123 | 125 |
| Unbounded | 67 | 70 |
| Numerical failure | 5 | 0 |

For the 125 optima the largest absolute primal violation was 1.78e−15, the largest dual violation was 4.44e−16 and the largest primal-dual gap was 2.54e−14. The maximum absolute objective error against the independent optimum was 1.78e−15. Each check uses an absolute tolerance of 1e−7.

## Independent checks

Every nonempty feasible region in this cohort has a vertex because the variables are nonnegative. The Python checker enumerates independent pairs of boundary lines, including both axes, and tests the intersections using rational arithmetic. It checks feasibility before searching for improving recession directions on x + y = 1. This slice contains a positive multiple of every nonzero nonnegative direction.

For optimal LPs, the checker uses the original generated coefficients to recompute activities and costs from the printed variables. It compares the reported and recomputed primal objectives and the dual objective with the exact minimum. It checks the signs of row prices, reduced costs and the gap using exact products of the binary64 values. For a negative reduced cost it independently maximizes that variable by vertex enumeration and charges the residual against the resulting cap. A missing finite cap fails verification. Different optimal points are allowed.

## Recovery limits

- In cases 33 and 499, rounding left a negative reduced cost without a finite variable cap. After a fresh factorization the solver can propose prices slightly inside the basic dual constraints. It checks the dual bound against both the reported objective and the original cost products to avoid hiding an excessive gap through rounding. The verified minima are 15/11 and −24/5.
- In cases 219, 305 and 340 the solver had verified a strictly improving ray but lacked a verified feasible point. It can now test a candidate p/q by checking A p against q b for positive integer q up to 128, including bound rows. The scaled RHS must be exact. This verifies (0, 1/3) for −3x + 3y = 1 without rounding the fraction to a binary64 point.

These are bounded recovery attempts. Inconclusive checks still produce numerical failure.
