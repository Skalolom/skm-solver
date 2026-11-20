# Use sparse revised simplex

General-purpose sparse MILP requires an LP foundation that can reuse bases during integer search. Use sparse revised simplex as the production direction instead of extending the current dense tableau, accepting the greater complexity of sparse basis factorization, updates, and numerical recovery. Start with dual revised simplex, including initialization for arbitrary valid models and basis warm starts; other LP algorithms are later extensions.

Reuse a Rust numerical library for sparse LU while owning the simplex logic and basis updates. Evaluate `faer` first, with adoption conditional on numerical checks and measurements on macOS Apple Silicon. Its documented solves do not imply support for simplex-specific basis updates; start with eta updates and refactorization as recorded in [ADR 0008](0008-start-with-eta-basis-updates.md).

Use `f64` arithmetic with explicit feasibility, integrality, and optimality tolerances; exact arithmetic and exact certification are future extensions. Validate inputs and check returned solutions, reporting numerical failure when a reliable conclusion cannot be established. Initial solving is single-threaded and reproducible for a fixed model, configuration, build, and platform; cross-platform or future parallel reproducibility is not promised.

Initial configurable primal and dual feasibility tolerances are `1e-7`; the future integer solver starts with an integrality tolerance of `1e-6`. Validate final solutions against the original model and report violations without silently loosening tolerances. Include numerical scaling and basic reversible preprocessing for inconsistent bounds, empty rows, and fixed variables, retaining mappings back to the original model; aggressive presolve is deferred.

The first usable LP release requires hand-checked regression cases, differential comparisons with HiGHS, and independent primal and dual validation against the original model. Cover infeasible, unbounded, degenerate, badly scaled, invalid-input, interrupted, and basis-warm-start cases. Incorrect classifications fail the gate; numerical failures count as unsolved problems and remain visible in benchmark reports.
