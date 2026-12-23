# 129: Implement cold starts for dual revised simplex

**What to build:** Let the MPS solver solve an LP with dual revised simplex from scratch, without a supplied basis or a preliminary primal solve to optimality. Use Dual Phase I to establish dual feasibility when needed, then reuse the Dual Phase II solver from ticket 128.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Construct and factorize an initial LP basis from the input model. Demonstrate a cold start that is already dual feasible and skips Dual Phase I.
- [x] Implement Dual Phase I. Demonstrate a hand-checked LP whose initial basis violates dual feasibility and verify that Phase I produces a dual-feasible basis for the original objective.
- [x] Pass the resulting basis to the existing Dual Phase II solver. Demonstrate a case that requires further pivots to restore primal feasibility and reaches the expected optimum. Preserve basis warm starts after right-hand-side changes.
- [x] Cover infeasible, unbounded and degenerate LPs with hand-checked regressions. Verify infeasibility or unboundedness before reporting it. A failure to find a dual-feasible basis alone does not establish primal unboundedness. Report numerical failure when a reliable conclusion cannot be established.
- [x] Use eta updates and automatic sparse LU refactorization across both phases. Exercise refactorization and recovery, checking that the numerical basis agrees with the basic column indices at the phase transition.
- [x] Independently verify primal and dual feasibility and the objective against the original LP with an absolute tolerance of 1e-7. Allow different optimal solutions.
- [x] Compare dual and primal cold starts on AFIRO, SC50B, ADLITTLE, STANDATA and STANDMPS under reproducible conditions. Report outcomes, solve times including initialization, pivot counts and full LU factorizations per model. Retain any slowdowns and numerical failures in the report.
- [x] Keep the existing two-phase primal simplex solver independently selectable as the control. Make the algorithm used for each run explicit so that a primal solve cannot be counted as a successful dual cold start.

## Comments

[Dual cold start usage, validation and reproducible comparisons](../../../docs/benchmarks/mps-dual-cold-v1/README.md)
