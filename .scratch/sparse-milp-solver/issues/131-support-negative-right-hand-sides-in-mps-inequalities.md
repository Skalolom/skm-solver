# 131: Support negative right-hand sides in MPS inequalities

**What to build:** Let the MPS solver accept finite negative right-hand sides (RHS) on upper-bounded (L) and lower-bounded (G) rows. Preserve the original inequalities and row prices through primal and dual cold starts and reuse the LP basis when an RHS change crosses zero.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] With each cold-start algorithm, minimize X subject to −X ≤ −3 and −X ≥ −5 with X ≥ 0. Verify X = 3 and objective 3. Minimize −X on the same interval and verify X = 5 and objective −5. Check the equivalent sign-reversed inequalities and a mixed model containing an equality and a zero RHS.
- [x] Independently check the named primal values, original rows, variable bounds and objective. Verify dual price signs in the original row senses, reduced costs and the primal-dual gap for dual solves. Use absolute tolerance 1e−7 and allow different optimal points.
- [x] Minimize X subject to −X ≤ b and X ≥ 0. Reuse the retained basis when b changes from 1 to −3 and in the reverse direction. Verify the optimum changes between 0 and 3. Compare each warm result with a cold solve of the changed LP. Also cover a G row crossing zero into infeasibility.
- [x] With each algorithm, verify infeasibility for −X ≤ −3 and −X ≥ −2. Verify unboundedness when minimizing −X subject only to −X ≤ −3 and X ≥ 0, using a feasible point and a strictly improving ray. Require nonzero exit and empty solution output for both outcomes. Preserve numerical failure when verification is inconclusive.
- [x] Keep ticket 130’s original 500 LPs unchanged and add a reproducible signed-RHS cohort covering both L and G rows. Include equivalent variants obtained by negating both sides of inequalities and reversing their senses. Check each outcome independently using the exact rational reference, identify the algorithm used and retain failing inputs. Rerun the existing MPS and RHS warm-start regressions.

## Comments

[Reproduce the 877 signed variants and review both algorithms’ results](../../../docs/benchmarks/mps-dual-regression-v1/README.md#signed-inequalities). The original 500 LPs passed unchanged. All five Netlib models and seven RHS changes matched the archived outcomes, including the [cold primal numerical failure on the infeasible STANDMPS control](../../../docs/benchmarks/mps-reoptimization-v1/README.md#results-on-apple-m4).
