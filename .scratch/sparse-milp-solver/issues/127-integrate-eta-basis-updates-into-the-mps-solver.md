# 127: Integrate eta basis updates into the MPS solver

**What to build:** Let the two-phase MPS solver reuse a factorized LP basis across pivots, recover automatically when updates become unreliable and retain full refactorization as a selectable control. Show how the change affects accuracy and solve time on the five Netlib LPs from ticket 126.

**Blocked by:** 126 — Record a solver performance baseline on five Netlib LPs

**Status:** ready-for-agent

- [x] First centralize basis changes in full-refactorization mode. Verify that ordinary and deferred pivots, removal of basic artificial variables and the transition between phases preserve the existing MPS results.
- [x] Apply eta updates in both phases. Keep basic column indices and numerical state consistent after each accepted exchange. Exercise normal and transpose solves after multiple updates and compare with fresh LU solves.
- [x] Automatically refactorize when the update limit is reached or numerical checks fail. Test each trigger, successful recovery and failed recovery. A failed replacement must leave no partially updated basis. Report numerical failure if a reliable result cannot be recovered.
- [x] Run the MPS regressions in both modes. Independently validate all five archived solutions against the original models and reference objectives with the same 1e-7 absolute tolerance. Preserve checks for infeasible and unbounded LPs and the existing pivot limit.
- [x] Repeat the ticket 126 benchmark under comparable conditions. Report per-model pivot counts, eta updates, full LU factorizations, recovery triggers, maximum violations, objective errors and timing changes against both the baseline and the control.
- [x] Demonstrate fewer full LU factorizations across the five solves. Report any slowdowns or numerical failures explicitly. Do not assume a speedup or impose an unmeasured runtime target.

## Comments

[Netlib comparison, archived solutions and rerun instructions](../../../docs/benchmarks/mps-eta-v1/README.md)
