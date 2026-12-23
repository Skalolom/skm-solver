# 130: Resolve dual cold start numerical failures on 500 LPs

**What to build:** Make the MPS solver correctly classify all 500 two-variable LPs from ticket 129 using dual revised simplex from a cold start with eta updates. Turn the independent comparison into a reproducible regression suite. The current solver agrees with the reference on 495 LPs and reports numerical failure on the five below. All examples minimize the stated objective over nonnegative x and y.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

| Objective | Constraints | Independently checked result |
| --- | --- | --- |
| x − 2y | 2x + 3y ≥ 4, 3y ≥ 0, x − 4y ≥ 1 | Minimum 15/11 |
| −3x + 3y | 3x − 2y ≤ 5, 2x − 3y ≤ 3, −2x − 4y ≤ 4 | Minimum −24/5 |
| −3x + 2y | 3x − 4y = 3, 4x + 4y ≥ 6 | Unbounded from (5, 3) along (4, 3) |
| −2x − 2y | 3x − 3y ≥ 4, 2x + 3y ≥ 2 | Unbounded from (2, 0) along (1, 0) |
| −y | −3x + 3y = 1 | Unbounded from (0, 1/3) along (1, 1) |

- [x] Reproduce ticket 129’s 500 LPs using its documented Python 3.14 generation order and seed 129. Provide one command that runs the dual cold starts and independently checks each result using exact rational vertex enumeration and recession directions on x + y = 1. Check feasibility before classifying an LP as unbounded.
- [x] Recover both optima despite small negative reduced costs on variables without finite upper bounds. Independently verify primal and dual feasibility, the reported objective and the primal-dual gap against the original LP at absolute tolerance 1e−7. Allow alternative optimal points. Retain a regression where ignoring a small negative reduced cost would hide a material improvement.
- [x] Report unboundedness for both cases with integer starting points. Verify a feasible starting point and a strictly improving ray against every original row and variable bound, even when the first computed point rounds.
- [x] Report unboundedness for the fractional case. Verify that y − x = 1/3 can be satisfied and that the ray preserves the equality. A rounded approximation alone cannot prove feasibility.
- [x] Include bounded and infeasible controls that reject false unboundedness. Preserve numerical failure whenever verification is inconclusive.
- [x] Verify all 500 results individually, with 305 infeasible, 125 optimal and 70 unbounded. Identify the algorithm used, retain every mismatch or numerical failure with its input, and fail the suite on any unresolved case. A primal fallback cannot count as a dual success.

## Comments

[Reproduction command, verified results and numerical recovery limits](../../../docs/benchmarks/mps-dual-regression-v1/README.md)
