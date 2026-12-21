# 124: Solve archived STANDATA

**What to build:** Solve the continuous Netlib STANDATA LP through `--solve-mps` with its upper bounds and fixed variables. Check against the archived numerical reference.

**Blocked by:** 121 — Support variable upper bounds (`UP`), 122 — Support fixed variables (`FX`)

**Status:** ready-for-agent

- [ ] Pin the archived MPS bytes by SHA-256 `a513e8587cb8d72ac1f6fb07b33642a212f55646fb2c04521cdfd04b959c6fb1` and use the same command as ADLITTLE.
- [ ] Check one finite named value for each of 1,075 original variables, all 359 rows (160 equalities and 199 upper bounds), 104 UP bounds, 16 fixed values and all default bounds.
- [ ] Independently recompute the objective from the original coefficients. Require agreement with the reported value and 1257.6995 within absolute tolerance 1e−7. Use the same tolerance for feasibility.
- [ ] Rerun the MPS regressions without loosening tolerances.
