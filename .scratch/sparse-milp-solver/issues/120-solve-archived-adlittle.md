# 120: Solve archived ADLITTLE

**What to build:** Solve the archived continuous Netlib ADLITTLE LP through `--solve-mps`. It combines a lower-bounded row with two negative equality right-hand sides. Use the archived HiGHS result as an independent numerical reference.

**Blocked by:** 118 — Support negative right-hand sides in equalities, 119 — Support lower-bounded MPS rows

**Status:** ready-for-agent

- [ ] Pin the archived MPS bytes by SHA-256 `db211f7bf735518a246a2a0e385ec51abc09cd601da7ae50d6c3fe083cb6f94b`. Run the same command used for AFIRO and SC50B.
- [ ] Verify that each of the 97 original variables has one finite named value. Independently check nonnegativity and all 56 original rows (15 equalities, 40 upper bounds and one lower bound) within absolute tolerance 1e−7.
- [ ] Recompute the objective from the original coefficients and emitted values. Require both the reported and recomputed objectives to agree with each other and with 225494.9631623805 within absolute tolerance 1e−7.
- [ ] Rerun the full MPS regressions including AFIRO, doubled AFIRO and SC50B without loosening tolerances.
