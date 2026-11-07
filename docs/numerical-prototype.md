# Experimental sparse basis solves

This is tickets 01–04's numerical experiment, not a production LP solver. It
checks initial sparse LU solves and accumulated eta updates against independently
assembled current bases and fresh sparse LU factorizations. Run it from the
repository root.

The completed [basis-v1 measurement study](numerical-foundation-report.md)
records repeated timings, update-limit comparisons, retained failures, and the
provisional backend verdict. Run it with
`cargo run --locked --release -- --basis-benchmark`. Its retained strong-scaling
failure intentionally gives exit code 1; the report explains the unresolved
accuracy gate. The commands below are the earlier correctness demonstrations:

```sh
cargo run --locked --release -- --basis-probe
```

Run the basis regressions with `cargo test --locked test_basis_`. Plain
`cargo run --locked` still runs the original tableau demonstration.

Demonstrate refactorization and numerical recovery, including expected failures:

```sh
cargo run --locked --release -- --basis-recovery-probe
```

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
allocation, all eta applications (when present), and copying to `ndarray`. It
excludes initial right-hand-side conversion and independent validation. Both
are elapsed wall-clock nanoseconds. Ticket 01's historical observation below
predates inclusion of the `ndarray` copy in this timer.

Failed attempts instead report `factor_attempt_ns` or `solve_attempt_ns` with an
error message; these measure the whole failed operation, including its validation
or conversion work. Successful factorization time is repeated on both direction
rows for context and must not be summed twice.

These are initial single-shot observations without warm-up, repetition, or a
performance gate. Ticket 04's [retained measurement study](numerical-foundation-report.md)
now supplies repeated observations and a conditional backend verdict.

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
production sparse model storage is deferred. `replace_column(position, column)`
retains the starting sparse LU, computes the transformed entering column using
the current normal solve, and accumulates an eta update. It also copies the
actual supplied column into the owned reference matrix. `update_count()` reports
accepted replacements. `RecoveringBasis` adds policy-controlled refactorization
and numerical recovery around this boundary; see ticket 03's experiment below.

## Eta update experiment — ticket 02

Writing `B_k = B_0 E_1 ... E_k`, each `E` is identity with one column replaced
by `d = B_previous^-1 * entering_column`. Normal solves first use the starting
LU, then apply inverse etas in chronological order. Transpose solves apply
inverse-transpose etas in reverse chronological order to the right-hand side,
then use the starting transpose LU solve. Both the order and placement relative
to LU matter for a nonidentity starting basis.

The same command now runs nine workloads: the five original cases plus four
replacement sequences. Every intermediate basis is checked in both directions.
The harness maintains its own current matrix by assigning actual input columns;
it does not reconstruct this matrix from etas or access the boundary's matrix.
It forms right-hand sides from that matrix with known solution `(i mod 7) - 3`,
recomputes residuals and backward errors independently for **both** the eta path
and fresh-LU path, and checks each against the original `1e-12` backward-error
and `1e-10` known-solution-error criteria. Normalized disagreement between paths
must also be at most `1e-10`, using the known solution's norm as the scale.
Agreement between two factorizations alone cannot pass this experiment.

- `eta-permuted-3` starts with `permuted-3` above. Zero-based replacement
  positions and actual columns are `(0, [1, 1, 4])`, `(2, [1, -2, 3])`,
  `(0, [2, 0, 1])`, `(1, [-1, 3, 2])`. Intermediate determinants are
  `-3, -7, 16, 25`. The first two updates do not commute. Regressions also
  use multiple known solutions and a zero right-hand side at every step.
- `eta-cyclic-16`, `eta-cyclic-64`, and `eta-cyclic-128` start with the
  corresponding cyclic basis above. Positions are `0, n-1, 0, n/2, n-1, 1`.
  For zero-based step `s` and position `p`, the actual replacement column has
  `4.5 + s/10` at row `p`, `0.25` at row `(p+2) mod n`, and `-0.5` at row
  `(p+5) mod n`, with zeros elsewhere. Every intermediate matrix remains
  strictly row diagonally dominant: the diagonal is at least 4, while the sum
  of off-diagonal magnitudes in any row is at most 2.25.

Each replacement prints its position, nonzero `(row, value)` pairs, accepted
update count, dimensions, current nonzero count, `initial_factor_ns`, and
`replacement_ns`. The latter includes the transformed-column solve and its
validation, pivot checks, allocation, and actual-column copy. Direction rows
separate `path=eta` and `path=fresh-lu`, with their respective `factor_ns` and
`solve_ns`; a comparison row reports normalized disagreement. Factorization
times repeated on direction rows are context and must not be summed repeatedly.
Successful timing fields exclude comparison validation except where specified
for `replacement_ns`. Failed operations print attempt times and errors. A failed
replacement aborts that sequence explicitly; other workloads still run. A
failed fresh factorization does not suppress the eta solve. Any failure or
missing comparison makes the command exit unsuccessfully.

An unusable replacement pivot is reported explicitly before mutation. Reject
`d = 0`, `|d[p]| / ||d||inf <= 1e-12`, or a pivot whose reciprocal is nonfinite.
This experimental cutoff is distinct from the backward-error threshold and
from LP feasibility tolerances. It can reject a mathematically nonsingular
replacement; it is not a singularity proof. Nonfinite transformed columns,
invalid inputs, and inaccurate transformed-column solves are also errors.
Rejected replacements leave the prior basis and update count intact. Nonfinite
solutions, eta transpose intermediates, and failed residual checks never count
as successful solves. Ticket 03's provisional recovery policy is described below.

### Initial eta observation — 2026-11-07

Reference environment: Apple M4/macOS, `aarch64-apple-darwin`, Rust
`1.99.1 (58cf8f9c3 2026-10-13)`, LLVM 23.1.1, default release profile,
`faer` 0.24.4, sequential execution, locked dependencies. No extra build flags.

All nine workloads passed, including 22 accepted replacements, 44 paired
normal/transpose comparisons (88 solves), and the original ten solves. No
disagreements or numerical failures occurred. Across the eta comparisons,
maximum observed residual was `1.78e-14`, backward error `5.32e-16`,
known-solution error `1.19e-15`, and normalized disagreement `1.19e-15`
(upper bounds rounded up).

Single-shot observations at the **last replacement** of each sequence, in ns:

| Sequence | Updates | Initial LU | Replacement | Eta normal | Eta transpose | Fresh LU | Fresh normal | Fresh transpose |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| eta-permuted-3 | 4 | 3,541 | 542 | 250 | 291 | 2,334 | 208 | 417 |
| eta-cyclic-16 | 6 | 12,167 | 917 | 583 | 542 | 11,541 | 500 | 458 |
| eta-cyclic-64 | 6 | 28,375 | 4,250 | 1,750 | 1,667 | 23,167 | 1,500 | 1,125 |
| eta-cyclic-128 | 6 | 62,750 | 13,709 | 3,167 | 3,125 | 38,417 | 2,000 | 2,208 |

These synthetic sequences demonstrate accurate updates over short chains. They
do not establish production robustness, a refactorization threshold, a speedup,
or backend adoption. Timings include cold-start and measurement noise; repeated
measurements and the numerical-foundation assessment are retained in
[ticket 04's report](numerical-foundation-report.md).

Validation for ticket 02: `cargo check --locked`, focused basis regressions,
`cargo test --locked` (13 tests), `cargo fmt --check`,
`cargo clippy --locked --all-targets`, the release probe, and the original
tableau sample passed. The existing unused `Infeasible` variant warning remains.
Deliberately reversing the normal or transpose eta order made the multiple-
replacement regression fail, with backward errors about `0.157` and `0.217`
respectively; the correct implementation was restored before final checks.
Separate Standards and Spec reviews have no outstanding findings. The one
Standards suggestion, sharing the cyclic starting-matrix initializer, was fixed.

## Refactorization and numerical recovery — ticket 03

The separate `--basis-recovery-probe` command runs eight deterministic scenarios
with the same pinned backend, locked dependencies, `f64`, and sequential
execution as the earlier probe. It demonstrates normal updates, both trigger
types, successful recovery, continued updates, and explicit unrecoverable
outcomes. The original `--basis-probe` keeps its raw eta-versus-fresh comparison.

`RecoveringBasis::factor(matrix, policy)` validates its starting factorization.
`replace_column` and mutable `solve` return explicit errors when reliability
cannot be established. The configurable Rust-boundary `RecoveryPolicy` has:

| Setting | Prototype default | Allowed values | Meaning |
| --- | ---: | --- | --- |
| `max_updates` | 8 | positive integer | Factor the requested candidate when the next replacement would reach this count. A value of 1 factors every replacement. |
| `backward_error_limit` | `1e-12` | finite `[0, 1)` | Maximum accepted normal or transpose backward error. Zero is useful only for the deliberate strict-check experiment. |
| `pivot_ratio_limit` | `1e-12` | finite `(0, 1)` | Reject an eta pivot when `abs(d[p]) / norm_inf(d)` is at or below this value; try fresh candidate factorization instead. |

For example, the update-limit demonstration constructs
`RecoveryPolicy { max_updates: 2, ..RecoveryPolicy::default() }`. The configuration
is passed at the Rust experimental boundary; the command uses the fixed policies
printed for each workload rather than accepting command-line overrides. These
are provisional prototype settings, not measured production recommendations.
No operation automatically changes a tolerance.

Three triggers are reported distinctly:

- `UpdateLimit`: factor the **actual requested candidate columns**, before
  committing that replacement, when the next replacement reaches the limit.
- `ReplacementCheck`: if the current transformed-column solve or pivot check
  fails, factor the **actual requested candidate columns**. An unusable eta
  pivot need not mean that the candidate matrix is unreliable.
- `SolveCheck`: if a normal or transpose solve fails any existing numerical
  check, factor the **actual accepted current columns** and retry the exact
  same right-hand side and direction once.

The checks include finite answers and residuals, finite diagnostic scaling,
the configured backward-error criterion, and the pivot criterion and reciprocal
check from ticket 02. Each initial or fresh factorization must solve **every
unit right-hand side in both directions**, checking residuals against its
actual columns. This prevents a singular candidate from passing only because
a selected known-solution right-hand side lies in its range. It is deliberately
expensive prototype validation, not a production validation algorithm or an
exact nonsingularity/conditioning certificate. Small backward error does not
guarantee small forward error on an ill-conditioned basis.

Each public operation allows at most **one** fresh-factorization attempt.
Fresh validation and the requested retry call the raw checked solve, so failures
cannot recursively trigger more recovery. A fresh candidate replaces the old
state only after its validation succeeds; solve recovery also requires the
requested right-hand side to pass. Success clears the eta chain and subsequent
replacements can again accumulate updates. A failed replacement returns an
error and preserves the previous accepted basis, rather than claiming success
for a different basis. A failed solve retains its requested current basis and
returns an error. Each later operation is independently checked and has its own
bounded attempt budget. Invalid inputs fail without attempting recovery.

`diagnostics()` reports cumulative `attempts` (all triggered fresh-factorization
attempts, including update limits) and `refactorizations` (backend factorizations
that completed, even if later validation failed). `last_trigger`,
`last_check_error`, and `last_refactor_time` describe only the latest operation
and reset on the next operation. The time includes sparse conversion,
factorization, and unit-right-hand-side validation, but excludes copying the
candidate before the attempt and the final requested solve retry. Solve timings
retain the earlier `solve_ns` boundary; these are single-shot observations.

The harness independently assembles the accepted matrix from actual columns.
After **every** replacement, including rejection, it checks normal and transpose
equations with known solution `[1, -2]` (or `[1]` for one dimension). Requested
stress solves use the literal right-hand sides and known answers below. It
recomputes finite residuals, backward errors, and known-solution errors outside
the boundary under test. It uses the case's printed backward-error threshold
and the unchanged `1e-10` known-solution-error threshold. Following a rejected
replacement, those solves are explicitly checks of the previous accepted basis,
not successful solves of the rejected candidate.

### Deterministic scenarios and initial observation — 2026-11-07

Reference environment: Apple M4/macOS, `aarch64-apple-darwin`, Rust
`1.99.1 (58cf8f9c3 2026-10-13)`, LLVM 23.1.1, default release profile,
`faer` 0.24.4, locked dependencies, one numerical thread, no extra build flags.

| Scenario | Construction and requested operation | Trigger | Attempts / completed refactorizations | Observed outcome |
| --- | --- | --- | --- | --- |
| `recovery-normal` | Start `[[2,1],[0,3]]`; replace columns `(0,[4,2])`, `(1,[1,4])`. | None | 0 / 0 | Accurate solves through two updates. |
| `recovery-update-limit` | Same start and first two replacements, limit 2; then `(0,[3,-1])`. | UpdateLimit | 1 / 1 | Candidate refactorization succeeds; a later eta update and both solve directions pass. |
| `recovery-singular` | Start `[[2,1],[0,3]]`; request `(0,[1,3])`, duplicating column 1. | ReplacementCheck | 1 / 1 | **NUMERICAL_FAILURE**: fresh LU completed, but a unit solve returned nonfinite values. Rejected candidate remains unsolved; old-basis checks pass. |
| `recovery-pivot` | Start `diag(1e14,1)`; request `(0,[1,1])`, then `(1,[1,2])`. | ReplacementCheck | 1 / 1 | Relative pivot `1e-14` is unusable for the configured eta check. Actual well-conditioned candidate `[[1,0],[1,1]]` factors successfully; later updates pass. |
| `recovery-normal-overflow` | Start `diag(1e-150,1e-150)`; replace `(0,[1e150,0])`; normal RHS `[1e200,1e-150]`, known answer `[1e50,1]`; then replace `(1,[0,2e-150])`. | SolveCheck | 1 / 1 | Starting-LU intermediate overflows. Fresh current-basis solve passes, backward error about `8.50e-17`; continued updates pass. |
| `recovery-transpose-overflow` | Start `diag(1e150,1e150)`; replace `(0,[1e-150,0])` and `(1,[0,1e-150])`; transpose RHS `[1e150,1e-150]`, known answer `[1e300,1]`; then `(1,[0,2e-150])`. | SolveCheck | 1 / 1 | Transpose eta intermediate overflows. Fresh current-basis solve passes, zero observed residual and known-solution error about `1.49e-16`; continued updates pass. |
| `recovery-accuracy-failure` | Start `[1]`, replace with `[49]`; require backward error **zero**, then normal RHS `[1]`. | SolveCheck | 1 / 1 | **NUMERICAL_FAILURE**: raw and fresh unit solves have backward error `5.55e-17`. The deliberately strict configured threshold remains unchanged. |
| `recovery-nonfinite-failure` | Start `[1e-100]`; normal RHS `[1e300]` requests an unrepresentable answer. | SolveCheck | 1 / 1 | **NUMERICAL_FAILURE**: fresh unit validation passes but the requested retry still returns nonfinite values. |

All **8/8 scenario expectations** passed: four scenarios successfully refactor,
three requested operations remain explicit numerical failures, and the normal
scenario needs no recovery. This is not a claim that all eight requested
problems were solved. Expected failures remain in the output with
`outcome=NUMERICAL_FAILURE verification=PASS`; unexpected success, missing
recovery, failed independent accuracy, or any other mismatch makes the command
exit unsuccessfully. Recovery attempt counts are printed even on failure.

The normally scaled equations and stress answers are checked at the same
acceptance tolerances throughout. The absolute stress residual can be enormous
(`1.70e184` in the normal overflow case) because the RHS is `1e200`; its
normalized backward error and known-solution error still pass. The strict-zero
case is intentionally artificial: it proves that failed accuracy checks remain
failures after a fresh factorization and that recovery never loosens tolerance.
No universal conditioning threshold, production recovery policy, or backend
adoption verdict follows from these small synthetic examples. Ticket 04's
[report](numerical-foundation-report.md) retains the repeated measurements and
numerical-foundation assessment, including the unresolved scaling failure.

Validation for ticket 03: `cargo check --locked`, focused basis regressions,
`cargo test --locked` (20 tests), `cargo fmt --check`,
`cargo clippy --locked --all-targets`, both release probe commands, and the
original sample all passed. The existing unused `Infeasible` warning remains.
Separate Standards and Spec reviews have no outstanding findings; duplicated
test assertions were consolidated into the independent test accuracy helper.

Backend API references: the pinned crate's source and
[faer sparse solvers](https://docs.rs/faer/0.24.4/faer/sparse/linalg/solvers/index.html),
and its [solve interface](https://docs.rs/faer/0.24.4/faer/linalg/solvers/trait.Solve.html).
