# 05: Validate reversible basis scaling

**What to build:** Extend the numerical prototype to solve row/column-scaled bases and return normal and transpose answers in the original coordinates. Demonstrate how scaling affects accuracy through basis replacements and refactorization, including the retained strongly scaled failure.

**Blocked by:** None (can start immediately; ticket 04 is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-07. See evidence and retained limitations below.

- [x] Provide deterministic, reversible row and column scaling at the existing basis-solve boundary. Document how original matrices, right-hand sides, solutions, and replacement columns map to and from scaled coordinates in both solve directions.
- [x] Validate dimensions and finite inputs. Require finite, positive, invertible scaling factors and explicitly handle zero rows/columns, singular bases, and overflow or underflow that prevents a reliable transformation. Do not silently drop nonzero coefficients or accept nonfinite transformed values.
- [x] Cover hand-checked nonidentity bases, row-only scaling, column-only scaling, combined scaling, and an identity/no-scaling control. Independently check returned answers against the original equations in normal and transpose directions.
- [x] Exercise sequences of actual column replacements, eta updates, scheduled refactorization, and numerical recovery. State when scaling factors remain fixed or are recomputed, and verify that either choice preserves the requested current basis and coordinate mappings. Rejected replacements preserve the previous accepted basis.
- [x] Replay the retained strongly row-scaled workload with scaling enabled and disabled, preserving its original definition and failure observations. Compare backward error and known-solution error without weakening the existing experimental limits of `1e-12` and `1e-10`, respectively.
- [x] Distinguish solving the supplied rounded right-hand side from recovering the vector used to generate that right-hand side. Do not require scaling to recover information already lost in RHS construction or claim that a small residual establishes forward accuracy.
- [x] Provide focused regressions and a documented deterministic command that retains successful and failed cases, reports scaling/unscaling costs separately from numerical solves where measured, and makes unresolved accuracy explicit.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).
Evidence: [Numerical foundation assessment](../../../docs/numerical-foundation-report.md).

Ticket 04 retains `faer` provisionally. The strongest row-scaled workload fails its initial transpose known-solution check even with full refactorization; this is an acceptance case to investigate, not evidence that the backend is incorrect. Retain original-system validation and the independent full-refactorization comparison. Existing prototype checks may remain expensive in this ticket.

This ticket establishes coordinate correctness and gathers scaling evidence. General conditioning/refinement policy belongs to ticket 06, sparse operational storage to ticket 07, and integrated safeguards to ticket 08. No LP engine, model preprocessing, foreign-language bindings, or integer search is included. Numerical failures are basis-operation outcomes, not LP classifications.

## Comments

### Implementation completed — 2026-11-07

Implemented fixed reversible row/column mappings around the recovering basis,
including normal/transpose requests, actual column replacements, eta updates,
scheduled refactorization, and numerical recovery. Factors remain fixed across
all operations. Original equations and scaled equations are both checked;
invalid factors, dimensions, nonfinite values, overflow, and lossy underflow
fail explicitly. Rejected replacements preserve the accepted original basis.
An unscaled factorization/unit-RHS preflight also preserves original-basis
rejections when coefficient rounding makes a singular matrix appear
nonsingular after scaling. Initial and replacement regressions cover that case;
the conservative preflight's extra cost and limitations are documented.

Evidence and reproduction:
[basis scaling report](../../../docs/basis-scaling.md),
[complete release output, gzip](../../../docs/benchmarks/basis-scaling-v1-2026-11-07.txt.gz).
Run `cargo run --locked --release -- --basis-scaling-probe`.

All 24 workload/mode sequences for the six previously accepted workloads pass.
All four modes retain the strong-scale transpose generating-vector failure at
every checkpoint, including fresh factorization; the command intentionally
exits 1. Of 3,376 sequence solve requests, 264 fail that external accuracy
criterion and 3,112 pass. All eight recovery scenario expectations pass, with
three failed requests preserved. A separate hand-checked rounded-RHS control
demonstrates exact supplied-system solutions that differ from their generating
vector, without relaxing acceptance tolerances.

Validation: `cargo check --locked`, eight focused scaling regressions,
`cargo test --locked` (28 tests), `cargo fmt --check`, and
`cargo clippy --locked --all-targets` pass. Both prior correctness probes and
the original sample pass. The existing benchmark retains its documented
strong-scale failure and exit code 1. The pre-existing unused `Infeasible`
variant warning remains. No architectural decision or parent spec was changed;
the unresolved reliability gate is carried into ticket 06.

Separate Standards and Spec reviews have no outstanding findings. The Spec
review's concrete singular-original-basis finding was fixed with the unscaled
preflight and a red-before-green regression; both axes re-reviewed the fix.
