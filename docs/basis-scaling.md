# Reversible basis scaling — ticket 05

Implemented and measured 2026-11-07. This extends the numerical prototype at its
existing basis-solve boundary; it does not approve the LP foundation.

## Reproduction

```sh
cargo run --locked --release -- --basis-scaling-probe
```

The command runs every case and **exits 1** because the strongly row-scaled
workload still fails the unchanged generating-vector accuracy check in every
scaling mode. Failed checks remain in the output. Unit tests separately verify
coordinate correctness, invalid transformations, transactional replacements,
refactorization, and recovery:

```sh
cargo test --locked test_scaled_basis
```

[Complete retained output, gzip](benchmarks/basis-scaling-v1-2026-11-07.txt.gz)
contains all 6,855 output lines from the release probe. To inspect it:

```sh
gzip -dc docs/benchmarks/basis-scaling-v1-2026-11-07.txt.gz
```

The study is `basis-scaling-v1`, with `faer` pinned to 0.24.4, `f64`, explicit
`Par::Seq`, and Rayon disabled. The retained run used Rust 1.99.1
(`58cf8f9c3`, 2026-10-13), macOS 26.6.2 (25G83), `aarch64` macOS, and the default
Cargo release profile. These are deterministic correctness workloads with
single-shot timings, without warm-up or repeated-sample performance claims.
The older `basis-v1` report and observations remain unchanged.

## Coordinate mapping and policy

For the actual original basis `B`, let `R` and `C` be positive diagonal matrices
and factor `S = R B C`.

| Operation | Scaled request | Original answer |
| --- | --- | --- |
| Normal: `B x = b` | Solve `S y = R b` | `x = C y` |
| Transpose: `Bᵀ x = b` | Solve `Sᵀ y = C b` | `x = R y` |
| Replace column `p` with actual column `a` | Replace scaled column with `R a C[p,p]` | Retain `a` in the original equations |

`Scaling::new` accepts explicit row and column factors.
`Scaling::equilibrate` offers identity (`None`), rows, columns, and rows then
columns. Row factors are reciprocals of the original row maximum absolute
values. Column factors are reciprocals of the column maxima after the row
pass, or of original column maxima in column-only mode. There is one pass,
without clipping or an attempt to optimize a condition number.

**Factors stay fixed for the lifetime of a scaled basis**, including across
eta updates, scheduled refactorization, and numerical recovery. Fresh reference
factorizations use exactly the same factors. New equilibration requires a new
scaled basis; replacing a column does not quietly change coordinates.

The wrapper owns original equations and delegates scaled operations to the
existing recovering basis. That path retains its exhaustive unit-RHS checks,
relative pivot check, finite checks, and at most one fresh-factorization attempt
per operation. The experimental default cap remains 8; sequence comparisons
explicitly use 4. The original matrix is updated only after a replacement is
accepted. Invalid or rejected replacements preserve the previous accepted
basis, and following solves check that basis.

Before initial acceptance or any replacement, an additional **unscaled
preflight** retains the original prototype's fresh factorization and exhaustive
unit-RHS checks. This prevents independent coefficient rounding from bypassing
an original-basis rejection: for example, the all-ones two-dimensional basis
with row factors `[0.1, 0.3]` and column factors `[0.7, 0.9]` can appear
nonsingular after rounding. Both initial acceptance and a replacement creating
that original matrix are now rejected, with the previous basis preserved.
The guard uses the standard prototype backward-error limit `1e-12`; configured
scaled and requested original-system checks still use their supplied limit,
including the deliberate zero-tolerance recovery fixture. The guard never
loosens that requested limit.

This intentionally conservative preflight adds a fresh unscaled LU and unit
checks per candidate, and can reject a basis that a scaled-only path might
handle. It preserves the original rejection boundary rather than certifying
rank or conditioning. Its cost is reported separately and must be revisited
with the integrated safeguards in ticket 08. Preflight rejection occurs before
scaled recovery starts, so scaled recovery counters and trigger remain clear;
the error explicitly identifies the original-basis preflight.

Factors must match a nonempty square basis and be finite, strictly positive,
with finite reciprocals. Nonfinite matrix/RHS/column inputs, dimension errors,
zero rows/columns, and singular cases fail explicitly. Each transformation
checks intermediate products for overflow, nonzero-to-zero underflow, and
subnormal rounding that fails an exact round-trip division check. This
conservative check permits exact subnormal products and ordinary normal
rounding; it does not promise a bitwise-reversible floating-point transform.
A representable final product can still be rejected if the row-first
intermediate product is unrepresentable. RHS scaling and answer unscaling
apply the same checks. No coefficients are silently discarded.

Successful requests return original-coordinate values, original residuals,
and original normwise backward error, alongside scaled backward error. Both
scaled and original backward checks must meet the configured limit. A failed
original-equation check or unscaling returns an error; it does not start an
additional recovery loop. This stage adds no conditioning estimator, iterative
refinement, or operational forward-accuracy guarantee; those belong to ticket 06.

## Experiment and observations

The probe reuses all seven original `basis-v1` sequence definitions, unchanged,
in all four scaling modes. It runs every replacement even after a failed
accuracy check and verifies both directions initially and after every
replacement. Eta paths are compared with newly factored actual bases at every
step; agreement counts only when both answers independently pass original
equations and known-vector checks. Initial/fresh factorization errors and
unavailable reliable comparisons remain failures in the output.

The fixed criteria remain backward error `<=1e-12`, generating-vector error
`<=1e-10`, and normalized eta/fresh disagreement `<=1e-10`. No acceptance
tolerance was increased. There are 28 workload/mode sequences, 3,376 sequence
solve requests across both paths/directions, and 264 failed generating-vector
checks, all on the strong-scale transpose requests. The other 3,112 sequence
requests pass. All 24 sequences for the other six workloads pass. Each of the
four strong-scale sequences retains a failure at all 33 transpose checkpoints
on both the eta and fresh paths.

Initial strong-scale transpose results, identical between eta/fresh paths at
this checkpoint:

| Mode | Original backward error | Generating-vector error |
| --- | ---: | ---: |
| None | 5.1003e-17 | 8.3938e-6 |
| Rows | 1.0201e-16 | 1.3865e-5 |
| Columns | 1.0201e-16 | 1.2523e-5 |
| RowsAndColumns | 1.0201e-16 | 1.3865e-5 |

Equilibration does not repair this accuracy check. Small backward error remains
insufficient evidence of small forward error. These observations do not prove
that `faer` is incorrect or identify how much of the discrepancy comes from
conditioning, solving, transformation rounding, or RHS construction.

The probe also replays all eight existing recovery fixtures with fixed
nonidentity factors: rows `[0.5, 2]`, columns `[2, 0.25]` for dimension two;
rows `[0.5]`, columns `[2]` for dimension one. All eight scenario expectations
pass, including continued operation after normal/transpose solve recovery and
candidate-pivot recovery. Three requests intentionally remain numerical failures:
the singular candidate, strict zero-backward-error fixture, and nonfinite
solution. They are printed as failed requests, not successfully solved systems.

### Rounded RHS control

A hand-checkable additional case uses rows `[1, 0]` and `[1e16, 1]`, with
generating vector `[1, 1]`. In `f64`, `1e16 + 1` rounds to `1e16`.

- Normal supplied RHS `[1, 1e16]` has exact solution `[1, 0]`.
- Transpose supplied RHS `[1e16, 1]` has exact solution `[0, 1]`.

Combined scaling returns those exact supplied-system solutions in this case,
with zero original residual and zero backward error. Their normalized error
relative to the generating vector is nevertheless 1. Both generating-vector
checks are explicitly printed as failures, and both supplied-system reference
checks pass. The demonstration's expectation passes because it distinguishes
the two questions without weakening either criterion. It does not establish
the exact solution of the much larger strong-scale rounded system.

## Timing boundaries and next gate

The probe separates factor selection, matrix scaling, unscaled preflight, RHS
scaling, numerical solve, answer unscaling, original validation, and
replacement-column scaling. `original_preflight_ns` includes the unscaled
factorization and unit checks, excluding the caller's original-matrix copy or
candidate assembly. `factor_wall_ns` includes those copies, matrix
transformation, unscaled preflight, inner factorization, and exhaustive scaled
validation. Successful `numerical_solve_ns` includes LU and
eta application, excluding transformation, inner validation, recovery, and
original validation. Solve `operation_wall_ns` includes these wrapper and inner
costs, including recovery, but excludes the harness's independent check and
printing. Replacement wall time includes column scaling, candidate assembly,
unscaled preflight, inner checks/recovery, and acceptance. Fields overlap and
are not additive; failed transformations
retain only whole-operation timing where no successful phase report exists.
Zero timings reflect timer resolution. These are observations, not a basis for
choosing production caps or claiming speedups.

The implementation supplies the coordinate mapping required for the next
reliability experiment. Retain `faer` provisionally and investigate conditioning,
rounded-system references, and bounded refinement in ticket 06. Sparse storage
and cheaper operational checks remain tickets 07–08, with a measured verdict
in ticket 09. No ADR or parent-spec change is needed, and LP-engine approval
remains unresolved.

Validation: `cargo check --locked`, all eight focused scaling regressions,
`cargo test --locked` (28 tests), `cargo fmt --check`, and
`cargo clippy --locked --all-targets` pass. Both older correctness probes and
the original sample pass. The old benchmark and new scaling probe return
their documented exit code 1 for retained numerical-accuracy failures. The
pre-existing unused `Infeasible` variant warning remains.
