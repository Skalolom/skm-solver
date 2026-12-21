# 119: Support lower-bounded MPS rows

**What to build:** Let `--solve-mps` solve LPs with lower-bounded (G) rows and nonnegative right-hand sides alongside upper-bounded rows and equalities. Check every conclusion in original coordinates.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Minimize X subject to X ≥ 2 and X ≤ 5. Independently check X = 2, both row bounds and objective 2 within absolute tolerance 1e−7.
- [x] Replace the upper bound with X ≤ 1 and require verified infeasibility. Remove the upper bound and minimize −X to require verified unboundedness. Both outcomes must exit nonzero with empty standard output.
- [x] Check a zero right-hand side and a mixed model containing all three row types. Preserve numerical failure for inconclusive evidence and rerun the MPS regressions including AFIRO, doubled AFIRO and SC50B.
