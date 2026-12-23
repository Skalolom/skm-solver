# 133: Support free MPS variables (`FR`)

**What to build:** Let callers declare a continuous variable with no lower or upper bound using an MPS `FR` record. Reuse #132’s signed-variable representation for primal and dual cold starts and RHS basis warm starts. Report each original variable once and preserve the original objective and row prices.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Accept an `FR` record with a bound set and variable name and no numeric value. Reject malformed or duplicate records, unknown variables, multiple bound sets and conflicts with `LO`, `UP` or `FX` in either order. Preserve existing defaults for other variables.
- [x] With each algorithm, declare X free and use rows to impose −3 ≤ X ≤ 5. Minimize X and verify X = −3 with objective −3. Minimize −X and verify X = 5 with objective −5. Also minimize 2X + Y with X free, X + Y = 1 and 0 ≤ Y ≤ 3. Verify X = −2, Y = 3 and objective −1.
- [x] Independently check named primal values, original rows, variable bounds and objective. For dual and warm solves, check row price signs, zero reduced cost for each free variable and the primal-dual gap including contributions from bounded variables. Use absolute tolerance 1e−7 and allow different optimal points.
- [x] Minimize free X subject to X ≥ b and X ≤ 3. After either cold start, reuse the LP basis when b changes from −2 to 1 and in reverse. Verify X = b and objective b against fresh solves of each changed LP. Raising b to 4 must give verified infeasibility.
- [x] With each algorithm, verify infeasibility for free X subject to X ≥ 4 and X ≤ 3. Verify unboundedness in both directions by minimizing X and then −X with only an `FR` record and no constraint rows. Require a feasible point and a strictly improving ray for each unbounded result. Infeasible and unbounded solves must exit nonzero with empty solution output. Preserve numerical failure when verification is inconclusive.
- [x] Rerun the MPS and RHS warm-start regressions, including the original 500 LPs, the 877 signed-RHS variants and the 500 translated LPs from #132.

## Comments

[Reproduce the free-variable checks](../../../docs/benchmarks/mps-dual-regression-v1/README.md#free-variables). Both cold starts and retained bases matched the expected results. The original 500 dual LPs, 877 signed-RHS variants and 500 translated LPs passed. The five Netlib models and seven RHS changes matched their archived outcomes, including the [cold primal numerical failure on the infeasible STANDMPS control](../../../docs/benchmarks/mps-reoptimization-v1/README.md#results-on-apple-m4).

An additional primal run on the original 500 LPs matched 499 outcomes. Case 340, which has no free variables, gave the same numerical failure as on the previous revision `e297f62`. The dual solver verified unboundedness.
