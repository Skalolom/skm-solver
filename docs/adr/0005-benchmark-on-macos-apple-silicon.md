# Benchmark on macOS Apple Silicon

Use macOS Apple Silicon as the reference benchmark platform because it is the main development platform, rather than maintaining a separate Linux reference environment. The solver must remain cross-platform: this benchmark choice must not become a requirement for running it. The first release supports macOS ARM64, Linux x86-64, and Windows x86-64, with correctness checks on all three and packaging as recorded in [ADR 0002](0002-embed-a-library-core-in-python-and-cpp.md).

Begin with hand-checked regression problems and a pinned Netlib LP subset, introducing pinned MIPLIB benchmarks once integer search exists. Compare against pinned HiGHS and SCIP versions, independently check solution validity, and record performance before imposing release thresholds. HiGHS is the primary comparison and SCIP the secondary reference; the long-term comparison covers feasible solutions, optimality proofs, runtime, and memory use.

The initial benchmark harness uses an existing MPS parser rather than requiring a native parser in the first solver milestone. Measure parsing, model import, and solving separately, and also report total elapsed time.
