# 139: Verify MPS objectives and fixed rows independently of column order

**What to build:** Make primal and dual revised simplex return the same verified result when large products from different variables cancel in the objective or in a constraint containing only fixed variables. Cover cold starts and basis warm starts after an RHS change.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce both failures with eta updates. Let M be the binary64 value of 1e154. Fix A, B, C and D at M and require X ≥ b with b = 1. In the first LP minimize X + MA + MB − MC − MD. In the second minimize X subject also to MA + MB − MC − MD = 0. Keep X last and permute the four fixed columns. For each LP and each algorithm, 8 of 24 orders currently give numerical failure and 16 give the correct optimum.
- [x] Independently verify using rational arithmetic on the binary64 inputs that each product is within range, two positive products exceed the largest finite binary64 value when added, and all four terms sum to zero. For both LPs and all 24 orders, require both cold starts to return optimal with X = 1 and objective 1 within absolute tolerance 1e−7. Check the named fixed variables and original constraints.
- [x] For each order and each initial algorithm, change b from 1 to 2 while keeping column order identical within the pair. Reuse the basis and compare with a fresh solve. Both must give X = 2 and objective 2 within 1e−7 for both LPs.
- [x] Change the fixed equality RHS from 0 to 1 in the second LP. Its left side is exactly zero. Require infeasible for all orders with both cold starts and with basis reuse from the feasible model, a nonzero exit and empty solution output.
- [x] Preserve numerical failure with a nonzero exit and empty solution output when the final objective cannot be represented within tolerance or a result cannot be verified. Include a control where the two positive products remain without cancelling terms. Keep the existing safeguards for product residuals and repeated MPS coefficients.
- [x] Rerun the Rust, MPS and RHS basis warm-start regressions. Compare both algorithms against the independent rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Check the five Netlib models and seven RHS changes against the verified results from #138.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#cancellation-across-fixed-variables). Before the fix, 8 of 24 orders failed for each LP and each algorithm. Both cold starts and the retained basis now agree in every order. The fixed equality at RHS 1 gives infeasible. Without the negative products, objective overflow gives numerical failure. A separate check that permuted X as well verified all 480 release cold starts against the original models.

Both algorithms matched the rational reference on all 500 original LPs, 877 signed-RHS variants and 500 translated LPs. The five Netlib models and seven RHS changes matched #138. All 159 Rust tests and 405 Python tests passed. Another 78 Python tests requiring separate evidence files were skipped.

Review exposed an objective error that rounded down to the allowed tolerance after cancellation. Both algorithms now reject errors of ±10 times the binary64 value 1e−8 and accept the boundary values ±1e−7.
