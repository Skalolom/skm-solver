# 128: Implement dual revised simplex with basis warm starts

**What to build:** Let the MPS solver retain an optimal LP basis and use dual revised simplex to reoptimize after changes to constraint right-hand sides. Use the existing two-phase primal solver for the initial solve and cold-start comparisons. Cold-start initialization of dual revised simplex is outside this ticket.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Solve an LP, retain its optimal basis and reuse it after changing only the right-hand sides. Keep the constraint matrix, objective and variable bounds unchanged.
- [x] Recompute basic values and check primal and dual feasibility before accepting the warm start. Demonstrate a changed right-hand side for which the retained basis remains optimal and the updated solution needs zero pivots.
- [x] When the retained basis is dual feasible but primal infeasible, restore primal feasibility through dual revised simplex pivots while preserving dual feasibility. Demonstrate a hand-checked case that requires a basis exchange.
- [x] Use the eta updates and automatic sparse LU refactorization from ticket 127. Exercise recovery after an update limit or failed numerical check and keep the numerical basis consistent with the basic column indices.
- [x] Cover degeneracy, infeasible right-hand-side changes and unreliable pivots. Verify infeasibility before reporting it. Report numerical failure when recovery cannot establish a reliable result.
- [x] Independently check primal and dual feasibility and the objective against the modified original LP with an absolute tolerance of 1e-7. Compare with a cold solve of the same LP, allowing different optimal solutions.
- [x] Compare warm and cold solves on reproducible right-hand-side changes to AFIRO, SC50B, ADLITTLE, STANDATA and STANDMPS. Report outcomes, solve times, pivot counts and full LU factorizations per model. Separate initial solve costs from reoptimization and retain any slowdowns or numerical failures in the report.

## Comments

[Usage, validation and reproducible Netlib comparisons](../../../docs/benchmarks/mps-reoptimization-v1/README.md)
