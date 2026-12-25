# 135: Verify fractional feasible points for primal unboundedness

**What to build:** Resolve the remaining primal cold-start numerical failure on case 340 of #129’s original 500 LPs. When minimizing −Y subject to −3X + 3Y = 1 and X, Y ≥ 0, primal revised simplex should verify unboundedness from a fractional feasible point. Make the original regression cohort reproducible for both algorithms.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce case 340 with the original MPS input and eta updates. Confirm primal and dual cold starts each report unboundedness using the requested algorithm, with a nonzero exit and empty solution output.
- [x] Independently verify a feasible starting point and a strictly improving ray against every original row and variable bound. For case 340, (0, 1/3) satisfies the equality and adding any nonnegative multiple of (1, 1) preserves feasibility while decreasing the objective. A rounded approximation to 1/3 alone cannot establish feasibility.
- [x] Cover a fractional start with a rescaled ray. Minimize −Y over nonnegative X, Y and Z with 3X − Y = 1 and 3Z = 1. Verify unboundedness from (1, 2, 1/3) along (1, 3, 0). Retain a separate numerical failure control where verification remains inconclusive.
- [x] Guard against false unboundedness. Adding Y ≤ 1 to case 340 gives a minimum of −1. Adding Y ≤ 0 instead makes it infeasible. Reject a proposed ray that violates a bound or row, even when its activity rounds to zero. Preserve numerical failure whenever the solver cannot verify a conclusion.
- [x] Run both cold-start algorithms on the same 500 pinned LPs and compare each result with the independent rational reference. Require 305 infeasible, 125 optimal and 70 unbounded per algorithm. Report results separately, retain failing inputs and fail the regression on any mismatch or numerical failure.
- [x] Rerun the MPS and RHS basis warm-start regressions, including both algorithms on the 877 signed-RHS variants and 500 translated LPs. Compare the five Netlib models and seven RHS changes with their archived outcomes.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-dual-regression-v1/README.md#fractional-starts-for-primal-unboundedness). Before this change, the primal method reported numerical failure on case 340. With eta updates, each algorithm now matches all 500 exact classifications, all 877 signed-RHS variants and all 500 translated LPs. The tests check both fractional witnesses against the original models and retain numerical failure for an unverified start and a ray with a hidden positive row activity.

One release run per algorithm on each of the five Netlib LPs and one warm/cold comparison per RHS change matched the archived outcomes. The [infeasible STANDMPS control](../../../docs/benchmarks/mps-reoptimization-v1/README.md#results-on-apple-m4) still gives a numerical failure on a cold primal start and verified infeasibility with basis reuse.
