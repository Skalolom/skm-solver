# 141: Preserve fixed costs in dual bounds and verify multi-term overflow cancellation

**What to build:** Prevent a false optimal solution when a fixed variable contributes a nonzero amount to a row and rounding hides its objective cost in the dual bound. Solve MPS models where three overflowing products cancel exactly in the objective or a fixed equality. Verify both behaviours with primal and dual revised simplex, including basis warm starts after an RHS change.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce the false optimum with eta updates for all six orders of A, B and X. Fix A = 2²⁶ and B = 1, require X ≥ 0 and 2⁻²⁶A + 3X ≥ b, and minimize 2⁻²⁶A − 2⁵⁴B + 3·2⁵⁴X. At b = 2 the dual cold start and basis reuse after a primal start at b = 1.75 currently report objective 0 in every order.
- [x] Independently verify with rational arithmetic that at b = 2 the true minimum is 1 at X = 1/3. The nearest binary64 X gives objective 0, a gap of 1. Require numerical failure with no solution for this unverifiable point on both cold starts and after basis reuse. Never accept the zero optimum.
- [x] At b = 1.75 require both algorithms to verify X = 1/4 and objective −4503599627370495 in every order. Reuse each initial basis for b = 2 and verify that the failure concerns the changed LP. Keep column order identical within each pair.
- [x] For the overflow cases, let M be the binary64 value of 1e155, fix A = B = C = M and require X ≥ b with X nonnegative. In one LP minimize X + MA + MB − 2MC. In another minimize X with the extra equality MA + MB − 2MC = 0. Check independently that each product magnitude exceeds the binary64 range and their signed sum is exactly zero. Both algorithms currently fail on all 24 column orders for each LP.
- [x] For both LPs and all 24 orders, require both cold starts to return X = 1 and objective 1 at b = 1. Change b to 2 and require X = 2 and objective 2 from fresh solves and basis warm starts with either initial algorithm. Check named values, original constraints, objective and optimality gap within absolute tolerance 1e−7 using rational arithmetic on the binary64 inputs.
- [x] Change the fixed equality RHS from 0 to 1 and verify infeasibility with fresh solves and basis reuse. Remove one positive product from the overflowing objective and require numerical failure. All infeasible and numerical-failure outcomes must exit nonzero with the corresponding diagnostic and empty solution output.
- [x] Rerun Rust, MPS and RHS basis warm-start regressions, including the tolerance boundaries from #139 and the fixed-variable cases from #140. Compare both algorithms against the independent rational reference on 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Check the five Netlib models and seven RHS changes against the verified results from #140.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#nonzero-fixed-activity-and-cancellation-of-three-products). In all six column orders both algorithms now verify the initial optimum at b = 1.75 and reject the false zero optimum at b = 2, including with basis reuse. All 96 initial cold starts for the two three-product models failed before the change. They now pass, and the changed RHS matches a fresh solve. The conflicting equality and unmatched overflow controls return no solution. An additional 324 release checks passed with full LU.

Both algorithms matched the rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. The five Netlib models and seven RHS changes matched #140. All 161 Rust tests passed. Of 489 Python tests, 411 passed including a separate rerun of the process interruption test outside the sandbox, and 78 required separate evidence and were skipped.

Review added two regressions. A nonfixed variable at a finite lower bound could lose a unit of objective value even after preserving the fixed costs. The dual check now multiplies the parts of each reduced cost by the selected bound separately. The second example had a gap just above 1e−7 that rounded to 1e−7. Both cold starts and basis reuse now reject the excess and accept the boundary. The original and conflicting models share one set of test parameters, and warm-start checks verify that the changed LP produced the failure.

After review, all 149 MPS tests and 161 Rust tests passed. The reference cohorts, Netlib comparisons and 324 full LU checks also passed again. At the additional stress scale M = 2¹⁰²², the objective example still returns numerical failure in the basis solve because the backward-error scale overflows. The requested M = 1e155 examples remain verified.
