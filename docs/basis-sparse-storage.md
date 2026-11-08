# Sparse basis column storage — ticket 07

Implemented and evaluated 2026-11-08 at the existing experimental basis-solve
seam. `RecoveringBasis<SparseColumns>` owns actual sparse columns and uses them
for factorization, replacements, normal/transpose residuals, and refactorization.
No operational dense square matrix is required by this path. This completes
storage work; it does not approve a production LP foundation or integrate the
scaled reliability policy from ticket 06.

## Reproduce

```sh
cargo run --locked --release -- --basis-sparse-probe > /tmp/basis-storage.txt
cargo test --locked test_sparse_basis_
```

The probe intentionally **exits 1**. The unchanged strong-scale generating-vector
failures remain visible; matching expected failures is not a solved-system count.
It finishes all sequences, larger cases, and recovery fixtures before returning.

[Retained complete output, gzip](benchmarks/basis-storage-v1-2026-11-08.txt.gz)
contains environment information, source hashes, every sequence comparison,
larger-case storage observations, and recovery outcomes. Inspect it with:

```sh
gzip -dc docs/benchmarks/basis-storage-v1-2026-11-08.txt.gz
```

Study `basis-storage-v1` uses pinned faer 0.24.4, `f64`, explicit sequential
execution, and the default release profile. The retained run used an Apple M4,
10 logical CPUs, 24 GiB RAM, macOS 26.6.2 (25G83), Rust 1.99.1
(`58cf8f9c3`, 2026-10-13), and Cargo 1.99.1. Timings are single observations,
without warm-up, repeated-sample statistics, or platform-specific pass thresholds.

## Input and ownership contract

`SparseColumns::from_csc(n, offsets, rows, values)` accepts a nonempty square
basis of dimension `n`. The slices are copied into owned column vectors.

- `offsets` has length `n + 1`, begins at zero, ends at the entry count, and
  is nondecreasing with every offset in range.
- Row and coefficient slices have equal length. Row indices are in `0..n`
  and strictly increasing within each column; **duplicates and unsorted rows
  are rejected**, including duplicate entries whose coefficients are zero.
- All coefficients are finite. Explicit zeros are discarded after validation.
  Empty columns are valid storage; factorization/validation of an unusable
  basis reports numerical failure.
- Dimension/offset arithmetic is checked before allocation or slicing, including
  an unrepresentable `n + 1`. Mutation or destruction of caller buffers cannot
  change an imported basis or an accepted replacement.

The generic `Basis` and `RecoveringBasis` numerical implementation now has two
storage adapters: `SparseColumns` for the sparse path and `Array2<f64>` for the
retained dense reference. The storage interface supplies validated LU input,
actual-column replacement, and residual/norm computation. Eta algebra and
bounded recovery are shared, avoiding two divergent numerical implementations.
This internal prototype interface is not a general public model API.

## Operations and failure behavior

Sparse factorization traverses column entries directly into faer sparse input;
it does not scan or materialize an `n × n` array. For normal products, each
column contributes `a[i,j] * x[j]` to output row `i`; transpose products sum
`a[i,j] * x[i]` into output entry `j`. Absolute row sums give the infinity norm
of the requested original matrix or its transpose. Products and residuals take
`O(n + nnz)` work and dense `O(n)` scratch storage. Nonfinite residuals and
overflowing backward-error scales retain the existing explicit failure checks.

`replace_sparse_column(position, rows, values)` accepts an actual column with
the same finite, sorted, unique-row contract. Empty input means an actual zero
column, which the numerical checks reject when it cannot form a usable basis.
An `O(n)` dense entering vector is temporary solve work; the accepted original
column remains sparse. The transformed entering vector is stored separately
as an eta vector. It is never substituted for the actual column in storage.

The relative pivot criterion, configured backward limit (default `1e-12`),
update cap, and at-most-one refactorization attempt per operation are unchanged.
Scheduled and candidate recovery factor the actual requested candidate; solve
recovery factors the accepted current columns. Invalid inputs cause no recovery
attempt. Rejected candidates preserve the previously accepted basis and eta
chain; failed solves preserve accepted columns and allow subsequent valid work.
Tests cover continuation after singular rejection, successful numerical recovery,
overflow failure, and deliberately zero backward-error limits.

The recovering wrapper still validates every unit RHS in both directions after
factorization. Raw `Basis<SparseColumns>` retains the raw prototype's weaker
checks; use `RecoveringBasis<SparseColumns>` for this checked experiment.
These empirical checks are not exact nonsingularity certificates. Replacing
exhaustive validation and integrating sparse scaling/reliability are ticket 08.

## Independent equations and outcomes

The probe replays all seven unchanged `basis-v1` sequences, with update cap 4,
through sparse and dense storage. It assembles actual dense equations outside
the seam after every accepted replacement and checks both directions initially
and after each replacement. It compares values, backward diagnostics, update
counts, and replacement triggers. Each answer separately faces original-equation
backward error `<=1e-12` and generating-vector error `<=1e-10`. Agreement of the
two paths is not sufficient. The tests also use literal hand-checked nonidentity
answers and independent dense equations, including a 256-dimensional case.

Of **844 sequence requests**, **778 pass** and **66 fail** the external
generating-vector criterion. All 66 are the 33 strong-scale transpose checkpoints
on both paths, matching the retained failure. Both storage paths agree within
`1e-10` on every sequence answer; all comparison expectations pass. As in the
previous studies, small backward error does not establish forward accuracy.
The operational sparse solve is backward-checked; `ORACLE_ACCURACY_FAILURE`
identifies the additional external check rather than claiming that the
operational path already implements ticket 06's reliability gate.

All eight original recovery fixture expectations pass through sparse storage.
Their three intentionally failed operations remain `NUMERICAL_FAILURE`:
singular replacement, strict zero-tolerance solve, and nonfinite solution.
The same fixture runner and independent equations are used by the dense
compatibility command. Focused regressions additionally cover malformed CSC,
explicit zeros, caller-data independence, empty columns, singular initial bases,
pattern-changing replacements, and invalid/failed operations followed by valid
requests. Both scheduled-refactor and eta-maintained paths are covered.

## Larger sparse cases and storage growth

Dimensions 256, 1,024, and 2,048 each start with columns containing diagonal 4
and coefficient `-0.25` at row `(j+1) mod n`. Twelve replacements at positions
`p = 7*k mod n`, `k=0..11`, use diagonal `5+k/16`, coefficient `0.5` at
`(p+3) mod n`, and, for odd `k`, coefficient `-0.125` at `(p+7) mod n`.
The known vector is `(i mod 7)/4 - 0.5`. Cap 4 causes three scheduled
refactorizations. These cases construct sparse input and independent flat
coordinate equations directly; **no dense square oracle is allocated**.

All **78 larger requests** pass, including normal/transpose answers after every
replacement and refactorization. The external coordinate equations additionally
require absolute residual `<=1e-12`; the known-vector limit remains `1e-10`.

Observed owned column heap capacity in bytes:

| Dimension | Nonzeros, initial → final | Initial column capacity | Final column capacity | Dense square values alone |
| --- | ---: | ---: | ---: | ---: |
| 256 | 512 → 518 | 22,528 | 14,448 | 524,288 |
| 1,024 | 2,048 → 2,054 | 90,112 | 57,456 | 8,388,608 |
| 2,048 | 4,096 → 4,102 | 180,224 | 114,800 | 33,554,432 |

`storage_stats()` counts reserved outer column descriptors and entry-vector
capacity using the platform's `size_of` values. Cloning for candidate
refactorization may trim spare vector capacity, explaining the smaller final
capacity. These figures exclude allocator overhead, stack headers, transient
candidate/import copies, LU factors and fill, dense RHS/solution scratch, and
etas. They are not RSS or peak-memory measurements. A factorization can have
substantial fill; sparse actual-column ownership does not promise sparse LU
memory for arbitrary matrices.

Accepted column storage is `O(n + nnz)`. Eta payload remains `O(n * updates)`;
the observed maximum is `3n` entries with cap 4, and scheduled factorization
clears it. Dense oracles for the smaller sequence comparisons are explicitly
harness costs, not part of sparse ownership. Exhaustive unit validation remains
expensive: initial larger-case import/factor/validation observations were about
1.70, 25.88, and 104.04 ms respectively. They are not isolated LU measurements
or a production performance claim.

## Compatibility and validation

Historical evidence is unchanged. The existing `Array2<f64>` adapter preserves
the original `--basis-probe`, `--basis-recovery-probe`, `--basis-benchmark`,
`--basis-scaling-probe`, and `--basis-reliability-probe` commands and the sample.
The two correctness probes and sample still pass; benchmark/scaling/reliability
retain their documented exit code 1. All 475 non-timing lines of the reliability
probe match its retained output exactly, and its exact-rational evaluator still
verifies 114 requests, 24 accepted requests, and 90 retained failures. Scaling
continues to use its dense original-equation adapter until ticket 08.

`cargo check --locked`, eight focused sparse regressions, formatting, and Clippy
pass with only the existing unused `Infeasible` warning. The full suite passes
all 45 tests. Separate Standards and Spec reviews have no findings. The Spec
reviewer independently reproduced the eight sparse regressions, release probe
outcomes, and retained source hashes. Ticket 07 is complete; sparse numerical
safeguard integration and production readiness remain later work.
