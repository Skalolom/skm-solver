# 122: Support fixed variables (`FX`)

**What to build:** Let `--solve-mps` fix variables to finite values from MPS `FX` records. Keep their named values and contributions to the original rows and objective.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Minimize 3X + Y with X + Y = 5 and X fixed at 2. Verify X = 2, Y = 3 and objective 9. Repeat with X fixed at zero and verify objective 5.
- [ ] Verify a negative fixed value and an all-fixed feasible model. Check the original bounds, rows and recomputed objective within absolute tolerance 1e−7.
- [ ] Report verified infeasibility when a fixed value contradicts a row. Check that fixing one variable leaves a valid improving ray in another variable detectable. Both outcomes must exit nonzero without a solution.
- [ ] Reject ambiguous or duplicate fixed bounds explicitly and rerun the MPS regressions.
