# Solver design decisions

Shared understanding confirmed on 2026-11-06.

The target is a general-purpose sparse MILP and pure IP solver with an owned Rust optimization core, invoked primarily from Python and C++. Development is staged for a single maintainer without a fixed release deadline. These records describe the target design; the existing dense tableau executable does not implement it yet.

| Record | Decision |
| --- | --- |
| [0001](0001-own-the-optimization-core-in-rust.md) | Own the LP and integer-search algorithms in Rust. |
| [0002](0002-embed-a-library-core-in-python-and-cpp.md) | Embed the library in Python and C++; define results and packaging. |
| [0003](0003-use-sparse-revised-simplex.md) | Start with sparse dual revised simplex and explicit numerical checks. |
| [0004](0004-use-two-sided-row-and-variable-bounds.md) | Support general two-sided row and variable bounds. |
| [0005](0005-benchmark-on-macos-apple-silicon.md) | Benchmark on Apple Silicon and check correctness on all supported platforms. |
| [0006](0006-own-imported-model-data.md) | Own imported sparse data and define reusable-instance concurrency and limits. |
| [0007](0007-keep-future-proprietary-releases-possible.md) | Start permissively licensed and preserve the option of proprietary future versions. |
| [0008](0008-start-with-eta-basis-updates.md) | Start with eta updates and evaluate the numerical backend in a prototype. |
| [0009](0009-stage-integer-search-with-bounded-domains.md) | Introduce basic branch-and-bound for bounded integer domains first. |

## Milestones

| Stage | Deliverable |
| --- | --- |
| Numerical prototype | Evaluate `faer`, sparse basis solves, eta updates, refactorization, recovery, accuracy, and timings on Apple Silicon. |
| First usable LP library | General bounded-row LPs, sparse dual revised simplex, basis warm starts, numerical validation, independent result snapshots, per-solve limits and cancellation, Python/C++ integrations, and cross-platform correctness checks. |
| First integer solver | Basic branch-and-bound with finite bounds on integer variables and explicit handling of unsupported or unresolved cases. |
| Competitive general MILP | Extend integer domains and add cuts, stronger branching, primal heuristics, and presolve improvements based on benchmark evidence. |

Use pinned Netlib LP problems first and MIPLIB later, comparing against pinned HiGHS and SCIP versions. Record solution validity, solved counts, solution quality and gaps where applicable, runtime, and memory use, with parsing/import/solve timings separated. Hard performance thresholds follow baseline measurements; no numerical claim of competitive performance has been made.

Exact arithmetic and certification, other LP algorithms, aggressive presolve, structural model edits, user callbacks, zero-copy input, native MPS parsing, parallel solving, and free-threaded Python remain outside the initial scope. Backend adoption, low-level representations, update thresholds, detailed API signatures, and later MILP techniques are deliberately left to the relevant implementation and measurement stages.
