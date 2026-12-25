# 142: Verify extreme-scale basis solves and report initial solve failures

**What to build:** Solve MPS linear programs with finite, verifiable solutions when the scale used to check the LP basis overflows binary64. When the initial solve genuinely fails, let Python callers of RHS reoptimization see the failed stage and the solver's reason even if no metrics were emitted.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce the backward-error scale overflow with primal and dual revised simplex, using eta updates and full LU. Minimize X subject to X ≥ b and X ≥ 0. Change b from 1 to 2¹⁰²³. Require X = b and objective b from fresh solves and a basis warm start for the changed LP.
- [x] Exercise the transpose solve by minimizing 2¹⁰²³X under the same constraints. Change b from 0.5 to 1. Require X = b, objectives 2¹⁰²² and 2¹⁰²³ respectively, and agreement between fresh and warm solves for both algorithms and basis modes.
- [x] Repeat the three-product objective from #141 at M = 2¹⁰²². Fix A = B = C = M and minimize X + MA + MB − 2MC subject to X ≥ b and X ≥ 0. For all 24 column orders, verify X = 1 and objective 1 initially, then X = 2 and objective 2 after changing b from 1 to 2. Keep the order identical within each pair. Check both algorithms and basis modes with fresh solves and basis reuse.
- [x] Independently check normal and transpose basis solves against the original equations, including a nonzero residual and a case exceeding the backward-error limit. Preserve the existing limit and reject unverifiable results. An overflowing denominator must never turn a material error into an accepted zero. Verify original LP bounds, rows, objectives and optimality gaps using rational arithmetic on the binary64 inputs and absolute tolerance 1e−7.
- [x] Exercise a genuine initial failure through the Python reoptimization wrapper. Minimize X subject to 0 ≤ X ≤ b and change b from −1 to 1. The initial LP is infeasible and the changed LP alone is feasible. Preserve the initial infeasibility diagnostic without a JSON decoding exception, a solution or fabricated warm-start metrics.
- [x] Minimize 2¹⁰²³X subject to X ≥ b and X ≥ 0. At b = 2 the objective is unrepresentable. For 2 → 1 report an initial numerical failure and for 1 → 2 report a failure during reoptimization. Require nonzero CLI exits and empty solution output for both. Preserve available metrics and distinguish malformed output from a valid solver diagnostic. Successful pairs must retain their solutions, prices and timings.
- [x] Rerun Rust, MPS and RHS basis warm-start regressions, including #139–141. Compare both algorithms against the rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Check the five Netlib models and seven RHS changes against the verified results from #141.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#extreme-basis-solves-and-initial-failures). Before the change all 104 combinations of model, column order, algorithm and basis mode failed on a fresh solve. The initial and changed LPs now pass independent rational checks, including with basis reuse. The three basis regressions pass in debug and release. In the inaccurate eta example, independently evaluating the final equations with rational arithmetic gives a backward error of about 3.43e−9 in both directions. The solver rejects both at the unchanged 1e−12 limit.

The Python wrapper previously raised JSONDecodeError on both initial failures. It now returns the stage and reason with only the measured call duration. The benchmark requires a warm solve and stops with the initial diagnostic when that stage was never reached. Reversing each change preserves both sets of metrics on failure. All four new Python tests also passed against the release binary.

Both algorithms matched the rational reference on 500 original LPs, 877 signed-RHS variants and 500 translated LPs. The five Netlib models and seven changes matched #141, including both infeasible changes. All 164 Rust tests passed. Of 495 Python tests, 417 passed including a separate rerun of the process interruption test outside the sandbox. The other 78 require separate evidence and were skipped.

Review exposed an earlier overflow in the absolute row sums of a triangular basis. Scaling those sums now verifies X + 2Y = 1.5 and 1.25 in all four modes. The solver also verified changes to and from a zero solution in release. The wrapper rejects blank, unknown and contradictory initial diagnostics following warm metrics. The malformed-output tests supply process results directly so they work without a POSIX shell.

After review all 165 Rust tests passed. Of 497 Python tests, 419 passed including the separate process interruption rerun, and 78 were skipped for missing evidence. The four new Rust tests and six new Python tests also passed in release. Both algorithms again matched all three rational reference cohorts and the Netlib comparisons.
