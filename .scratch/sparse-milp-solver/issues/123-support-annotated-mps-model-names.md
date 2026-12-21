# 123: Support annotated MPS model names

**What to build:** Let `--solve-mps` read a model name followed by a parenthesized annotation as used by STANDMPS. Report the original model name independently of the annotation.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Solve a hand-checked LP with the header NAME STANDMPS (STANDATA). Require the output name STANDMPS and the same named values and objective as the unannotated model within absolute tolerance 1e−7.
- [ ] Verify the same behavior on a different model name. Reject missing names, unmatched parentheses and unrelated trailing tokens with explicit diagnostics and no solution.
- [ ] Rerun the MPS regressions with plain model names.
