# 140: Verify cancelling fixed-variable products in MPS rows and objectives

**What to build:** Solve MPS linear programs reliably when large contributions from fixed variables cancel in a row that also contains an unfixed variable. Handle cancellation in objectives and fixed-only rows even when each product exceeds the binary64 range. Return the same verified results from primal and dual cold starts and after an RHS change with a basis warm start.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce the mixed row failure with eta updates. Fix A = B = M, let X be nonnegative and minimize X subject to MA − MB + X ≥ b. At b = 1, both algorithms currently report numerical failure for M = 1e8 and M = 1e154. Require X = 1 and objective 1 at both scales.
- [x] Set M to the binary64 value of 1e155 and fix A = B = M. For nonnegative X ≥ b, minimize X + MA − MB. In a separate LP minimize X with the extra equality MA − MB = 0. Both models currently fail at b = 1. Require X = 1 and objective 1 for each.
- [x] Independently check the products using rational arithmetic on the binary64 inputs. Verify that each product at M = 1e155 exceeds the largest finite binary64 value and their difference is zero. For all three LPs, permute A, B and X and check the named values, original constraints and objective within absolute tolerance 1e−7 with both algorithms.
- [x] For each case and initial algorithm, keep column order unchanged within the pair and change b from 1 to 2. Require the retained basis and a fresh solve to agree on X = 2 and objective 2. Check original-model feasibility and the optimality gap within 1e−7.
- [x] Change the fixed equality RHS from 0 to 1. Require verified infeasibility with both cold starts and basis reuse from the feasible model. Remove the negative product from the overflowing objective and require numerical failure. Both outcomes must exit nonzero with empty solution output. Preserve numerical failure whenever the result cannot be verified.
- [x] Rerun the Rust, MPS and RHS basis warm-start regressions, including the objective tolerance boundaries from #139. Compare both algorithms with the independent rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Check the five Netlib models and seven RHS changes against the verified results from #139.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#fixed-products-in-mixed-rows-and-beyond-binary64-range). Before the fix, all 48 cold starts failed across the four cases and six column orders. Both algorithms now agree on X = 1 initially and X = 2 after the RHS change, including basis warm starts. All 144 checks also passed with full LU. A conflicting fixed equality gives infeasible. An unmatched overflowing objective product gives numerical failure, including when its counterpart differs by one binary64 step.

Review found that a large row price could hide a fixed objective contribution of 1 in the dual bound. The dual check now omits the same verified zero activity as the working matrix. In all 48 release checks across column orders, algorithms, basis modes and cold or warm starts, the solver rejected the unverifiable zero objective. The initial solution at RHS 0.75 remained verifiable.

Both algorithms matched the rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. The five Netlib models and seven RHS changes retained the verified outcomes from #139. All 160 Rust tests and 145 MPS tests passed. The full Python run required reruns for a stale diagnostic assertion, a binary replaced during compilation and a process signal blocked by the sandbox. All three passed on rerun. Another 78 tests requiring separate evidence files were skipped.
