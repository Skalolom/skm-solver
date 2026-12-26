# 143: Handle overflow in normal and transpose basis solves

**What to build:** Solve and reoptimize two MPS linear programs whose solutions are finite even though intermediate products overflow binary64. Verify the original equations for normal and transpose LP basis solves without weakening the accuracy checks from #142.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

**Resolution:** Closed on 2026-12-26

- [x] For both models use M = 2¹⁰²³, nonnegative X and Y, and an RHS change from b = 1 to b = 2. Test both column orders, keeping the order identical within each pair. Run primal and dual revised simplex with eta updates and full LU. Require fresh solves at both RHS values and agreement with a basis warm start at b = 2.
- [x] Minimize X subject to MX − MY = 0 and Y = b. Require X = Y = b and objective b. At b = 2 the two products in the first equation overflow individually but cancel exactly. Before the fix, the primal start succeeded at b = 1 and failed on both paths to b = 2 with nonfinite solve values. The dual start reported an unreliable pivot even at b = 1.
- [x] Minimize 2Y subject to MX = b and −MX + Y = b. Change both RHS entries together. Require X = b/M, Y = 2b and objective 4b, giving objectives 4 and 8. Before the fix, both algorithms failed with a nonfinite residual. Verify the transpose equations for row prices (2, 2), including cancellation of 2M − 2M.
- [x] Independently check named values, original rows, bounds, objectives and optimality gaps using rational arithmetic on the binary64 inputs and absolute tolerance 1e−7. In particular, verify MX = b in original units so rounding the subnormal X at b = 1 to zero cannot pass.
- [x] Exercise normal and transpose basis solves with a nonzero residual and a case exceeding the existing backward-error limit of 1e−12. Reject unverifiable results. Preserve numerical failure with a nonzero exit and empty solution output for the unrepresentable objective from #142.
- [x] Rerun Rust, MPS and RHS basis warm-start regressions, including #139–142. Compare both algorithms against the rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Check the five Netlib models and seven RHS changes against the verified results from #142.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#overflow-in-normal-and-transpose-basis-solves). Fresh solves and basis warm starts agreed in both column orders with primal and dual revised simplex, eta updates and full LU. The first model returned objectives 1 and 2. The second returned 4 and 8 with row prices (2, 2) in both row orders. The rational checks verified the original equations, including the subnormal value of X.

Both basis solve directions preserved a residual of 1 after cancellation. The solver rejected the rounded LP solution that violated the original row by 1, the inaccurate eta solves at the unchanged 1e−12 limit and the unrepresentable objective from #142.

All 167 Rust tests and 157 MPS tests passed. Both algorithms matched the rational reference on 500 original LPs, 877 signed-RHS variants and 500 translated LPs. All five Netlib optima matched the references. Cold and warm solves agreed on all seven RHS changes, including the two infeasible cases.
