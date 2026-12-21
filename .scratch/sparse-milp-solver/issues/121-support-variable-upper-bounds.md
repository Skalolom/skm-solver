# 121: Support variable upper bounds (`UP`)

**What to build:** Let `--solve-mps` apply finite `UP` bounds from a single MPS bound set. Preserve the original named variables, rows and objective when checking solutions, infeasibility and unboundedness.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Minimize −X with X ≥ 2 and UP X = 5. Independently check X = 5, objective −5 and the original row and variable bounds within absolute tolerance 1e−7. Check a zero cap and multiple bounded variables.
- [ ] With UP X = 1, verify infeasibility. Without the cap, verify unboundedness. Require a nonzero exit and empty standard output for both outcomes.
- [ ] Respect the MPS default lower bound, including a negative UP without an explicit lower bound. Reject unknown variables, duplicate bounds, multiple bound sets, nonfinite values and unsupported bound types explicitly.
- [ ] Preserve numerical failure when the evidence is inconclusive. Rerun the MPS regressions including AFIRO, doubled AFIRO, SC50B and ADLITTLE.
