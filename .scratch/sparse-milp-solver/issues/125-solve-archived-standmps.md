# 125: Solve archived STANDMPS

**What to build:** Solve the annotated continuous Netlib STANDMPS LP through `--solve-mps` and validate against the archived numerical reference for STANDMPS.

**Blocked by:** 121 — Support variable upper bounds (`UP`), 122 — Support fixed variables (`FX`), 123 — Support annotated MPS model names

**Status:** ready-for-agent

- [ ] Pin the archived MPS bytes by SHA-256 `93bd6bc6251b7fee0f943e1c69a7b7e836b4b34e4c011c1a871be66a1cb7e00d` and require the reported name STANDMPS.
- [ ] Check one finite named value for each of 1,075 original variables, all 467 rows (268 equalities and 199 upper bounds), 104 UP bounds, 16 fixed values and all default bounds.
- [ ] Independently recompute the objective from the original coefficients. Require agreement with the reported value and 1406.0175 within absolute tolerance 1e−7. Use the same tolerance for feasibility.
- [ ] Rerun the MPS regressions without loosening tolerances.
