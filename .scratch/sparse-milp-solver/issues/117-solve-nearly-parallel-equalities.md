# 117: Solve nearly parallel equalities

**What to build:** Make `--solve-mps` recover the unique feasible solution when nearly parallel equalities determine a large value. Minimize X subject to X − Y = 1, X + (−1 + 2⁻³³)Y = 2 and X, Y ≥ 0. This case currently returns numerical failure.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Report X = 8589934593, Y = 8589934592 and objective 8589934593 within absolute tolerance 1e−7. Independently verify the original equations, variable bounds and objective from the named values.
- [x] Reorder the two equations and require the same result. When the second Y coefficient is exactly −1, verify the contradiction and report infeasibility with nonzero exit status and no solution.
- [x] Preserve numerical failure for inconclusive evidence. Rerun the MPS regressions including AFIRO, doubled AFIRO and SC50B.
