# 137: Prevent false optima from repeated MPS objective coefficients

**What to build:** When an MPS file contains multiple objective entries for the same variable, solve the LP using their verified sum. If rounding or overflow prevents a reliable sum, report numerical failure without returning a solution. Both primal and dual cold starts currently report a zero optimum for two models where cancellation hides an objective coefficient of −1.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce both false optima with primal and dual revised simplex using eta updates. Minimize over nonnegative X with successive objective entries 1e16, −1 and −1e16 for X. Independently verify that the exact sum is −1. The current solver reports X = 0 for X ≤ 1 and X = 1 for X ≥ 1, each with objective zero.
- [x] For X ≤ 1, verify the minimum of −1 at X = 1 against the original entries and bounds within absolute tolerance 1e−7. For X ≥ 1, verify unboundedness from X = 1 along direction +1. If the coefficient cannot be verified, require an explicit numerical failure. Never accept a zero optimum for either model.
- [x] Check permutations of the three entries. With the exactly summable order 1e16, −1e16, −1, require both algorithms to match the bounded and unbounded results of a single −1 entry. No ordering may silently change the objective or classification.
- [x] Cover overflow from two finite objective entries of 1e308 for X. Require numerical failure when the sum cannot be represented. For numerical failure and unboundedness, require a nonzero exit, the corresponding diagnostic and empty solution output.
- [x] Rerun the Rust, MPS and RHS basis warm-start regressions, including the row coefficient safeguards from #136. Check both algorithms against the independent rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Compare the five Netlib models and seven RHS changes with the verified outcomes from #136.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-dual-regression-v1/README.md#repeated-mps-objective-entries). Before the fix, four of the six permutations produced false optima for both LPs and both algorithms. All six now match the single −1 entry. Overflow and the unrepresentable finite sum 2⁵³ + 1 produce numerical failure with empty solution output.

Both cold starts matched the independent reference on all 500 original LPs, 877 signed-RHS variants and 500 translated LPs. The five Netlib models and seven RHS changes matched #136, including the verified infeasible STANDMPS control with both cold starts and basis reuse.
