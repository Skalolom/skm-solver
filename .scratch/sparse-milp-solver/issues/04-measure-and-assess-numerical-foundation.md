# 04: Measure the prototype and recommend the numerical foundation

**What to build:** Run the completed numerical prototype as a repeatable accuracy and timing experiment on macOS Apple Silicon. Publish evidence that lets the maintainer decide whether to keep `faer` and eta updates for the LP engine, which refactorization policies are supported by measurements, and what remains unresolved.

**Blocked by:** 03 — Validate refactorization and numerical recovery.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-07. See evidence and retained limitations below.

- [x] Provide a documented release-mode command that runs a deterministic, versioned workload set covering sparse LU factorization, normal and transpose solves, eta-update construction and application, refactorization, and numerical recovery.
- [x] Include hand-checked correctness cases and deterministic sparse workloads of different sizes, sparsities, scaling, and update-sequence lengths. Clearly distinguish synthetic basis workloads from representative LP benchmark results; Netlib parsing and full LP comparisons are not prerequisites for this prototype.
- [x] Measure on macOS Apple Silicon with single-threaded numerical execution. Record machine and operating-system details, Rust toolchain, build settings, backend version, workload definitions or seeds, and relevant numerical settings.
- [x] Document warm-up and repeated-measurement procedures. Report timing summaries and variation, separating initial factorization, normal solves, transpose solves, update construction/application, refactorization, recovery, and total experiment time where applicable. Keep independent validation overhead identifiable.
- [x] Compare eta-updated operation with full refactorization on equivalent basis sequences and right-hand sides. Report accuracy alongside timing and retain failed or unreliable workloads in the results rather than dropping them from summaries.
- [x] Evaluate more than one update-limit setting on the selected workloads and record the observed tradeoffs. Do not claim a universal threshold, guaranteed speedup, or competitive whole-solver performance from this experiment.
- [x] Publish a retained report with reproduction instructions, workload and environment information, measured accuracy and timing results, failed cases, and limitations of the evidence.
- [x] State a justified verdict: retain `faer` for the next stage or recommend replacement/further evaluation. Record evidence for the basis-update approach, provisional refactorization guidance, and any blockers that must be resolved before implementing the LP engine.
- [x] If the evidence changes an existing architectural decision, identify the affected ADR and record the rationale. Keep the parent spec unchanged and link the results from the ticket's completion notes.

## Context and scope

Parent: [Build an owned Rust sparse LP and MILP solver](../spec.md).

This ticket completes only the numerical prototype milestone, following the recorded Apple Silicon reference-platform and eta-update decisions. It consumes the working experiment from tickets 01–03; it is not a documentation-only substitute for running the measurements.

Backend replacement implementation, hard release performance thresholds, full LP/HiGHS/SCIP comparisons, MPS import, Python/C++ integrations, cross-platform release packaging, and integer search are deferred. Results should inform the later LP-engine ticket breakdown.

## Comments

### Implementation completed — 2026-11-07

Implemented and ran the versioned `basis-v1` release study, with two warm-ups
and seven measured repetitions, four equivalent update policies (full, 4, 16,
unlimited), seven deterministic basis sequences, and all eight recovery
scenarios. Timings distinguish LU, eta application, update construction,
refactorization, recovery, validation, and total elapsed time. All measured
trials and failures remain in the retained output.

Results and reproduction instructions:
[numerical-foundation assessment](../../../docs/numerical-foundation-report.md),
[complete raw observations](../../../docs/benchmarks/basis-v1-2026-11-07.txt).
Run `cargo run --locked --release -- --basis-benchmark`.

The study intentionally exits 1: the strongly row-scaled case fails the
known-solution criterion even under full refactorization in all seven repeats
for each policy. Its small backward error is not treated as sufficient evidence
of accuracy. The other six sequence cases pass for all policies, and all eight
recovery scenario expectations pass, including three explicit failed requests.
No acceptance tolerance was increased and no unreliable case was discarded.

Verdict: retain `faer` provisionally for the next numerical-scaling stage;
require further validation before approving the LP foundation. The report
records update-limit tradeoffs, validation overhead, limits of the evidence,
and concrete blockers for the next LP-engine breakdown. No architectural
decision or parent-spec change is required.

Validation: `cargo check --locked`, focused basis regressions, all 20 tests with
`cargo test --locked`, `cargo fmt --check`, `cargo clippy --locked --all-targets`,
the two prior release probes, and the original sample passed. The versioned
benchmark completed and returned its documented exit code 1 for retained
numerical failures. Separate Standards and Spec reviews have no outstanding
findings and checked the measured counts and tables against the raw data.
The existing unused `Infeasible` variant warning remains.
