# 132: Support explicit MPS variable lower bounds

**What to build:** Let the MPS solver apply finite `LO` bounds, alone or with `UP`, in primal and dual cold starts and RHS basis warm starts. Report named variable values, objective values and available row prices in the original model’s coordinates.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Accept positive, zero and negative lower bounds. Read `LO` and `UP` in either order. Treat equal endpoints as a fixed variable and detect a lower bound above its upper bound. Preserve existing defaults, including a negative `UP` without `LO`. Reject duplicate bounds on the same side, conflicting `FX` records, unknown variables, multiple bound sets and nonfinite values explicitly.
- [x] With each algorithm, minimize X and then −X over −5 ≤ X ≤ −2. Verify X = −5 with objective −5 and X = −2 with objective 2, respectively. Also minimize 3X + Y with X ≥ 2 from `LO`, X + Y = 5 and Y ≥ 0. Verify X = 2, Y = 3 and objective 9.
- [x] Compare with equivalent models shifted to nonnegative variables, accounting for the objective constant. Independently check named values, original rows, variable bounds and objective. For dual and warm solves, verify row price signs, reduced costs at both bounds and the primal-dual gap including bound contributions. Use absolute tolerance 1e−7 and allow different optimal points.
- [x] Minimize X with −3 ≤ X ≤ 2 and a separate row X ≥ b. After either cold start, reuse the LP basis when b changes from −4 to 1 and in reverse. Compare with fresh solves and verify the optimum moves between −3 and 1 and the row price between 0 and 1. Raising b to 3 must give verified infeasibility.
- [x] With each algorithm, verify infeasibility for `LO` X = 2 and a row X ≤ 1. Verify unboundedness when minimizing −X with only `LO` X = −3, using a feasible point and a strictly improving ray. Require nonzero exit and empty solution output for both outcomes. Preserve numerical failure when verification is inconclusive.
- [x] Rerun the MPS and RHS warm-start regressions, including the original 500 LPs and all 877 signed-RHS variants.

## Comments

[Reproduce the lower-bound tests and 500 translated LPs](../../../docs/benchmarks/mps-dual-regression-v1/README.md#explicit-variable-lower-bounds). Both algorithms matched all 500 exact outcomes. The original 500 LPs and 877 signed-RHS variants passed unchanged. The five Netlib models and seven RHS changes matched their archived outcomes, including the [cold primal numerical failure on the infeasible STANDMPS control](../../../docs/benchmarks/mps-reoptimization-v1/README.md#results-on-apple-m4).
