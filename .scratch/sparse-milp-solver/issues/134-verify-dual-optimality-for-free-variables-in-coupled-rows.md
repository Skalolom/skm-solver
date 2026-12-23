# 134: Verify dual optimality for free variables in coupled rows

**What to build:** Resolve the numerical failure found in #133 when a free variable shares a constraint with another variable and the exact row price rounds in binary64. For the MPS model minimizing X + Y subject to 3X + Y = b, X free (`FR`) and Y ≥ 0, dual revised simplex should certify the optimum on cold starts and after RHS changes. The equality gives X + Y = b/3 + 2Y/3, so the optimum is b/3 even though X has no finite lower bound.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce the dual cold-start failure at b = 1 without adding any bounds or rows. Verify that primal and dual cold starts each return X = 1/3, Y = 0 and objective 1/3. Require the dual result to come from dual revised simplex without a primal fallback.
- [x] After either cold start, reuse the LP basis when b changes from 1 to −2 and in reverse. Compare each warm result with fresh solves of the changed LP. Verify X = b/3, Y = 0 and objective b/3.
- [x] Independently check the named values, original row, bounds and recomputed objective. For dual and warm results, verify the row price 1/3, reduced costs 0 for X and 2/3 for Y, and the primal-dual gap. Use absolute tolerance 1e−7. Account for price rounding using the coupled row and variable bounds. A small residual alone cannot certify optimality.
- [x] Guard against false optimality. At b = 0, change the objective to 3X + 0.999999999Y. The origin is feasible and the direction (−1, 3) strictly improves the objective despite a reduced cost smaller than the tolerance in magnitude. Reject any optimal result. Require a verified feasible point and improving ray before reporting unboundedness, and preserve numerical failure when verification is inconclusive.
- [x] Rerun the MPS and RHS warm-start regressions, including the original 500 dual LPs, the 877 signed-RHS variants and the 500 translated LPs. Compare the five Netlib models and seven RHS changes with their recorded outcomes.

## Comments

[Reproduce the fractional-price checks](../../../docs/benchmarks/mps-dual-regression-v1/README.md#fractional-prices-in-coupled-rows). The original dual cold start reported an unbounded dual residual. Both cold starts and the retained bases now give X = b/3, Y = 0 and price 1/3 for b = 1 and −2. The solver tries common denominators up to 128, verifies the full scaled bound and keeps the original 1e−7 gap tolerance. Both algorithms verified unboundedness on the improving-ray control.

All 500 original dual LPs, 877 signed-RHS variants and 500 translated LPs passed. The five Netlib models and seven RHS changes matched their archived outcomes, including the [cold primal numerical failure on the infeasible STANDMPS control](../../../docs/benchmarks/mps-reoptimization-v1/README.md#results-on-apple-m4).
