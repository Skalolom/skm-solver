# 138: Reject duplicate MPS RHS values and verify repeated row coefficients

**What to build:** Make MPS import independent of record order for repeated constraint data. Reject a second RHS assignment to the same row in one RHS vector. Combine repeated coefficients of the same variable in the same constraint using their verified sum, including when large terms cancel. Apply these rules to cold starts and to both models supplied for basis reuse.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] Reproduce the silent RHS overwrite with both primal and dual revised simplex. Minimize X over X ≥ 0 with row X ≤ b. Assigning b first −1 then 1 currently gives an optimum of zero. Reversing the entries gives infeasible. Reject both orders as invalid input, identify the affected row and return a nonzero exit with empty solution output.
- [x] Reject duplicate RHS assignments on one line or separate lines, including equal values and an explicit zero. Preserve the zero default for omitted rows and accept distinct rows in one RHS vector. A single assignment of 1 or −1 in the example must still give the corresponding optimal or infeasible result.
- [x] Minimize X over X ≥ 0 with row aX ≤ −1. Supply a as three entries 1e16, −1 and −1e16. Independently verify their exact sum of −1. Four of the six permutations currently produce numerical failure. Require all six to match a single −1 entry for both cold starts with eta updates, with X = 1 and objective 1 within absolute tolerance 1e−7.
- [x] Verify that separate rows and variables retain their own coefficients. Preserve the safeguards from #136 against false infeasibility and the objective checks from #137. If the combined row coefficient cannot be verified or represented, including the sum of two 1e308 entries, require numerical failure with a nonzero exit and empty solution output.
- [x] Reuse a basis when the original and changed models express the same row using different orders of the three entries. Changing the RHS from −1 to −2 must match a fresh solve at X = 2 with objective 2. Reject a duplicate RHS in either model without returning a solution.
- [x] Rerun the Rust, MPS and RHS basis warm-start regressions. Check both algorithms against the independent rational reference on the 500 original LPs, 877 signed-RHS variants and 500 translated LPs. Compare the five Netlib models and seven RHS changes with the verified outcomes from #137.

## Comments

[Reproduction commands and results](../../../docs/benchmarks/mps-reoptimization-v1/README.md#repeated-mps-entries). Both cold starts now reject a duplicate RHS with the affected row name. All six coefficient orders match the single −1 entry. Reordering the entries and changing the RHS to −2 gives X = 2 and objective 2 with the original basis and with fresh solves. The importer also handles cancellation of two positive and two negative 1e308 entries while rejecting unrepresentable sums.

Both algorithms matched the rational reference on 500 original LPs, 877 signed-RHS variants and 500 translated LPs. The five Netlib models and seven RHS changes retained the outcomes verified in #137, including infeasibility for STANDMPS at 0.9. All 158 Rust tests and 400 Python tests passed. Another 78 Python tests require separate evidence files and were skipped.

After review, an additional CLI regression verified X = 1, Y = 2 and objective 4 for interleaved entries on two rows with both algorithms. The repeated objective and row tests also passed with terms that overflow in input order and cancel to −1.
