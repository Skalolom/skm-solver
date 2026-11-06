# 01: Validate sparse LU basis solves

**What to build:** A runnable Rust numerical prototype that lets the maintainer evaluate `faer` sparse LU for LP basis solves before committing to a production LP engine. Given a sparse basis and right-hand sides, it performs normal and transpose solves and reports independently checked accuracy, timings, and failures. This is the first numerical milestone of the parent sparse LP and MILP solver spec, not a general LP solver.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-06. The status above records triage readiness; implementation evidence is below.

- [x] Provide one documented command to run the prototype with deterministic inputs; keep it clearly identified as experimental and preserve the existing tableau demonstration's behavior.
- [x] Evaluate `faer` first, pin the chosen version, and record the Rust toolchain, dependency version, and run configuration needed to repeat the experiment. Use `f64` and single-threaded numerical execution.
- [x] Factor sparse, nonsingular basis matrices and solve both normal and transpose systems. Include hand-checked cases and deterministic sparse cases beyond an identity basis, including a case that exercises a nontrivial factorization permutation.
- [x] Independently compute residuals from each original basis matrix and right-hand side rather than relying only on backend success flags. Include known-solution cases that expose incorrect transpose or permutation handling.
- [x] Document residual definitions, scaling, and explicit accuracy criteria before interpreting results. Keep basis-solve accuracy criteria distinct from LP feasibility tolerances; do not silently relax thresholds to make cases pass.
- [x] Expose a small experimental basis-solve boundary suitable for later column replacements and refactorization. Test returned solutions and reported outcomes at this boundary, not backend storage or factorization internals.
- [x] Report case identity, dimensions, sparsity, solve direction, accuracy, and any failed or nonfinite results. Record initial factorization and solve timings without imposing a performance pass threshold.
- [x] Record missing backend capabilities or unreliable results explicitly rather than substituting the existing dense tableau solver or claiming backend adoption is settled.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).

Follow the domain glossary and the ADRs for sparse revised simplex, Apple Silicon benchmarking, and eta basis updates. `faer` adoption is conditional on evidence. Numerical tests belong at the user-confirmed basis-solve seam, using independently computed equations and tolerance-based assertions.

No production LP algorithm, public Python/C++ API, model import contract, integer search, or mandatory numerical-backend replacement is included. Later tickets add eta updates, recovery, and the final benchmark verdict.

## Comments

### Implementation completed — 2026-11-06

Implemented an experimental, owned basis-solve boundary using pinned `faer`
0.24.4 sparse LU, sequential `f64` normal/transpose solves, and independent
original-matrix residual validation. Workload generation and reporting live in
the executable; numerical logic remains in the simplex module. The ordinary
sample still returns minimization objective -12 and variables [4, 0].

Run `cargo run --locked --release -- --basis-probe`. Five deterministic cases
passed both directions on Apple M4/macOS 26.6.2. Initial accuracy, timings,
workload definitions, toolchain, and limitations are retained in the
[numerical prototype notes](../../../docs/numerical-prototype.md).

Validation: `cargo check --locked`, six focused basis regressions, all eight
unit tests with `cargo test --locked`, `cargo fmt --check`,
`cargo clippy --locked --all-targets`, the release experiment, and the original
sample all passed. The existing unused `Infeasible` variant warning remains.

Separate Standards and Spec reviews have zero remaining findings. A Standards
finding about demonstration code placement was fixed before final verification.
Because the repository had no commits, review used a captured pre-edit source
snapshot as its fixed point. No backend adoption verdict is made; eta updates,
refactorization/recovery, and repeated benchmark measurements remain tickets
02–04. Ticket 02's implementation dependency is now satisfied.
