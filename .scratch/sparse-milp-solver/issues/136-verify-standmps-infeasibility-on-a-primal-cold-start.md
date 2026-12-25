# 136: Verify STANDMPS infeasibility on a primal cold start

**What to build:** Resolve the numerical failure on the infeasible STANDMPS variant from #128. When the upper bound of row LY....T1 changes from 1 to 0.9, primal revised simplex should verify infeasibility from a cold start using the original row and variable bounds. Dual cold starts and basis warm starts already classify this LP correctly.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce the failure on the archived STANDMPS model with only the LY....T1 RHS changed to 0.9 and eta updates enabled. Require the primal cold start to report infeasible with a nonzero exit and empty solution output, without switching to dual simplex or reusing a basis.
- [x] Independently verify the contradiction. LY....T1 requires KIN1..T1 + KIN3..T1 + KIN5..T1 ≤ 0.9. The first variable is fixed at 1 and the other two are nonnegative, so the minimum activity is 1. Cover the same contradiction on a small LP with different names.
- [x] Guard against false infeasibility. At RHS 1 and 1.1, verify the archived STANDMPS optima against the original constraints, bounds and objective within absolute tolerance 1e−7. Include a feasible control where rounding could overstate the minimum row activity. Preserve numerical failure when no conclusion can be verified.
- [x] Compare the five pinned Netlib models and seven RHS changes with their archived outcomes. Require both cold-start algorithms and basis reuse to agree on the infeasible STANDMPS variant. Record the corrected primal outcome and preserve all other verified results.
- [x] Rerun the Rust, MPS and RHS basis warm-start regressions. Check both algorithms against the independent rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs from #135. Report any mismatch or numerical failure separately.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#standmps-infeasibility-after-ticket-136). The original primal cold start reported no reliable leaving pivot. At RHS 0.9 both cold starts now prove infeasibility from bounds with zero pivots. Basis reuse agrees. At RHS 1 and 1.1 the verified optimum remains 1406.0175.

All five original Netlib LPs and seven RHS changes matched the verified archive results. The only classification change was the failed primal cold start above. Both algorithms matched the exact reference on all 500 original, 877 signed-RHS and 500 translated LPs, with no mismatches or numerical failures.
