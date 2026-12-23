# 126: Record a solver performance baseline on five Netlib LPs

**What to build:** Give maintainers a reproducible baseline for the current two-phase MPS solver with full basis refactorization. Use the same five archived LPs and independent solution checks when comparing eta updates in ticket 127.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Run AFIRO, SC50B, ADLITTLE, STANDATA and STANDMPS through the release build on macOS Apple Silicon. Record the source revision, input hashes, machine, toolchain, build settings and repeatable benchmark procedure.
- [x] For each model, record the outcome, pivot count and actual number of full LU factorizations. Distinguish initial factorization, basis refactorizations and any auxiliary factorization work.
- [x] Measure solve time separately from input loading and parsing. Report end-to-end time, warm-up and repetition counts, median and variation across runs. Keep independent validation outside the timed solve.
- [x] Independently check all named values, original rows and variable bounds. Recompute the objective and compare it with both the reported value and the archived optimum. Require all five models to pass with the existing absolute tolerance of 1e-7.
- [x] Retain per-model measurements and rerun instructions for ticket 127. Preserve the existing pivot policy, numerical tolerances and MPS command output.
