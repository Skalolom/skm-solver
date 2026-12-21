# 116: Recover a feasible starting point for unbounded LPs

**What to build:** Make `--solve-mps` recognize unboundedness when the initial point rounds but another feasible point can be verified. Minimizing −Y subject to 3X − Y = 1 and X, Y ≥ 0 currently returns numerical failure at the rounded point (1/3, 0).

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Require an explicit unbounded result, nonzero exit status and empty standard output for this LP. Independently check that (1, 2) + t(1, 3) is feasible with objective −2 − 3t for every t ≥ 0.
- [ ] Verify a feasible starting point and a strictly improving ray against all original rows and variable bounds. Keep numerical failure available when verification is inconclusive.
- [ ] Add X ≤ 1 and check X = 1, Y = 2 and objective −2 within absolute tolerance 1e−7. Keep the missing feasible point and almost parallel blocking row regressions.
- [ ] Rerun the MPS regressions including AFIRO, doubled AFIRO and SC50B.
