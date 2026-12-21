# 118: Support negative right-hand sides in equalities

**What to build:** Let `--solve-mps` accept equality rows with negative right-hand sides. Preserve their meaning in the original model when validating solutions, infeasibility and unboundedness.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Minimize X subject to −X = −2 and X ≥ 0. Independently verify X = 2 and objective 2 within absolute tolerance 1e−7. Check the equivalent sign-reversed equality.
- [x] Require verified infeasibility for X = −1e−10 with X ≥ 0. Require verified unboundedness when minimizing −Y subject to −X + Y = −1 and X, Y ≥ 0. Both outcomes must exit nonzero without a solution on standard output.
- [x] Keep unsupported input diagnostics explicit and rerun the MPS regressions including AFIRO, doubled AFIRO and SC50B.
