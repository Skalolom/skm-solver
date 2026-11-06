# Experimental sparse basis solves

This is ticket 01's numerical experiment, not a production LP solver. Run it from
the repository root:

```sh
cargo run --locked --release -- --basis-probe
```

Run the basis regressions with `cargo test --locked test_basis_`. Plain
`cargo run --locked` still runs the original tableau demonstration.

## Reproduction and workloads

`faer` is pinned to **0.24.4**, with default features disabled and only `std` and
`sparse-linalg` enabled. Rayon is disabled, and the command explicitly selects
sequential execution. Computation uses `f64`. Retain the committed Cargo lockfile;
use `rustc -Vv` and `cargo -V` to record the build toolchain.

The command prints its target, whether debug assertions are enabled, numerical
acceptance criteria, and the currently installed `rustc -Vv` metadata. If running
a previously built executable under another toolchain, record its actual build
toolchain separately; querying `rustc` at runtime cannot identify the compiler
that produced an existing binary.

The five deterministic workloads have no RNG or external data dependency:

- `identity-2`: a two-by-two identity with solution `[1, -2]`.
- `permuted-3`: rows `[0, 2, 0]`, `[0, 0, 3]`, `[4, 5, 6]`, with solution
  `[1, -2, 3]`. Literal right-hand sides are `[-4, 9, 12]` for normal and
  `[12, 17, 12]` for transpose solves. Its zero diagonal requires a nontrivial
  permutation for LU, and its nonsymmetry distinguishes solve directions.
- `cyclic-16`, `cyclic-64`, `cyclic-128`: for zero-based row `i`, the diagonal is
  `4 + (i mod 5)/10`, column `(i+1) mod n` contains `-1`, and column
  `(i+3) mod n` contains `0.5`. All other entries are zero. Strict row diagonal
  dominance ensures nonsingularity. The known solution is `(i mod 7) - 3`.
  Normal and transpose right-hand sides are computed from the original matrix,
  independently of `faer` and its factors.

## Accuracy and failure criteria

For each solve let `M` be the original basis `B`, or `B^T` for a transpose solve,
and let `r = M*x - b`. The probe uses the original owned `ndarray` matrix to
compute the residual, independently of the sparse LU representation.

- `residual_inf = max_i |r_i|`.
- `backward_error = residual_inf / (||M||inf * ||x||inf + ||b||inf)`.
  The matrix infinity norm is the maximum absolute row sum, including for
  transpose solves. When the denominator is zero, use the absolute residual;
  the zero-right-hand-side regressions check this case.
- `known_solution_error = ||x - x_known||inf / max(1, ||x_known||inf)`.

Acceptance requires finite solutions and diagnostics, backward error at most
`1e-12`, and known-solution error at most `1e-10`. These fixed experimental
criteria are distinct from the proposed production LP feasibility tolerance of
`1e-7`. The probe does not loosen tolerances or infer LP feasibility from a
successful basis solve. Small backward error alone does not establish small
forward error for an ill-conditioned matrix.

The basis-solve boundary rejects empty, nonsquare, or nonfinite matrices and
wrong-sized or nonfinite right-hand sides. Backend factorization errors,
nonfinite solutions or residuals, overflow in diagnostic scaling, and excessive
backward error are explicit errors. Tests also cover singular systems and
overflowing solutions. These are basis-operation failures, not LP classifications.

Every workload is retained in the output. A factorization failure is reported
for both directions; a solve failure does not prevent the other direction or
remaining workloads from running. Any failed workload gives the command a
nonzero exit code. There is no dense-solver fallback.

## Timing boundaries

`factor_ns` measures symbolic plus numeric sparse LU factorization. It excludes
construction of the reference matrix, conversion to sparse storage, and
validation. `solve_ns` measures the backend solve, including its returned-matrix
allocation, but excludes right-hand-side conversion, copying to `ndarray`, and
independent validation. Both are elapsed wall-clock nanoseconds.

Failed attempts instead report `factor_attempt_ns` or `solve_attempt_ns` with an
error message; these measure the whole failed operation, including its validation
or conversion work. Successful factorization time is repeated on both direction
rows for context and must not be summed twice.

These are initial single-shot observations without warm-up, repetition, or a
performance gate. Ticket 04 supplies a repeatable measurement study and backend
verdict after eta updates and recovery exist.

## Initial observation — 2026-11-06

Environment: Apple M4, macOS 26.6.2 (25G83), `aarch64-apple-darwin`, Rust
`1.99.1 (58cf8f9c3 2026-10-13)`, LLVM 23.1.1, Cargo
`1.99.1 (5f94df478 2026-08-27)`. Default Cargo release profile, no additional
build flags, sequential backend, `faer` 0.24.4 and the committed lockfile.

All five workloads passed both directions (ten solves). Maximum observed
absolute residual was approximately `3.55e-15`, backward error `1.07e-16`, and
known-solution error `2.97e-16` (upper bounds rounded up).

| Case | Nonzeros | Factorization ns | Normal solve ns | Transpose solve ns |
| --- | ---: | ---: | ---: | ---: |
| identity-2 | 2 | 71,208 | 29,208 | 708 |
| permuted-3 | 5 | 4,625 | 375 | 292 |
| cyclic-16 | 48 | 22,167 | 958 | 875 |
| cyclic-64 | 192 | 41,208 | 1,584 | 1,417 |
| cyclic-128 | 384 | 56,833 | 2,042 | 2,292 |

The first case includes cold-start costs. These small synthetic matrices do not
establish performance on representative LPs, numerical robustness on difficult
bases, or suitability of `faer` for the eventual production engine. No missing
normal/transpose capability was observed in this experiment; adoption remains
conditional on the later milestones.

## Experimental boundary and next steps

`simplex::basis_probe::Basis::factor` owns an `Array2<f64>` reference matrix and
creates sparse LU storage; `solve` accepts an `Array1<f64>` and a solve direction
and returns values, residuals, and solve time or an explicit error. This is an
internal experimental interface, not a supported public Rust/Python/C++ API.

The dense reference is intentionally limited to small validation workloads;
production sparse model storage is deferred. A new basis can currently be
created by factoring a replacement matrix. Ticket 02 will add column replacement
and eta updates at this same boundary, and ticket 03 will add refactorization
triggers and numerical recovery. This ticket does not implement those features.

Backend API references: the pinned crate's source and
[faer sparse solvers](https://docs.rs/faer/0.24.4/faer/sparse/linalg/solvers/index.html),
and its [solve interface](https://docs.rs/faer/0.24.4/faer/linalg/solvers/trait.Solve.html).
