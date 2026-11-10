# 21: Validate the revised policies through the basis lifecycle

**What to build:** Apply the justified outcomes of the broader-acceptance, input-uncertainty and subnormal investigations through complete basis sessions. Demonstrate which requests can now return supported answers and diagnostics across updates and recovery, while preserving explicit rejection wherever adoption is unsupported.

**Blocked by:** 18 — Broaden supported basis acceptance; 19 — Establish an input-uncertainty contract; 20 — Resolve subnormal witness availability.

**Status:** ready-for-agent

- [x] State the combined selected contract, assumptions, supported domain and numerical work bounds. Adopt only outcomes justified by tickets 18–20; where an investigation recommends non-adoption, retain and demonstrate that rejection or unavailable diagnostic explicitly.
- [x] Exercise initialization, normal and transpose requests, repeated accepted eta updates, scheduled refactorization, bounded numerical recovery, candidate rollback and subsequent continuation. Cover the new benign/order-sensitive cases, strong scaling and retained cyclic witness failures alongside prior controls.
- [x] Assemble each actual reference basis independently from supplied columns. Verify that rejected replacements preserve the accepted basis, failed requests preserve usable state, and successful retries solve the identical actual basis/RHS/direction. Validate all ordering and coordinate mappings introduced by adopted policies.
- [x] Independently check every returned answer in original coordinates. Keep supplied-system, generating-vector and RHS-generation errors separate, and validate declared uncertainty enclosures under their stated models. Missing input assumptions must remain distinguishable from numerical solve failure.
- [x] Preserve f64 operational arithmetic, backward limit 1e-12, supplied-system forward limit 1e-10, at most three shared corrections and one numerical fresh-factorization attempt per operation. Verify explicit finite work bounds for the combined policy, including failed work; no operational known-answer or exhaustive unit-probe oracle is permitted.
- [x] Compare updated and freshly refactored representations on identical actual systems. Include singularity, unsupported readiness, inaccurate small-residual candidates, stagnation, unsafe transformations, unrepresentable answers and zero/tight budgets.
- [x] Provide focused lifecycle regressions and a deterministic versioned demonstration with complete state, decision, diagnostic, work and cost evidence. Independently reject corrupted answers/enclosures, missing lifecycle events and exceeded work limits.
- [x] Publish the combined operational policy, adoption/non-adoption decisions, accuracy, availability and checking costs. Preserve historical studies and explain changed contracts or measurement boundaries. Retain experimental eta cap 8 pending integrated evidence.

## Context and scope

Completion of an investigation does not imply a positive numerical result.
This ticket integrates supported findings and verifies their consequences;
it must remain executable when any of tickets 18–20 produces a negative result.

This is basis-operation work. It does not establish LP feasibility,
unboundedness or optimality, implement the LP engine, or approve its planning.
Ticket 23 assesses readiness using this lifecycle evidence and the independent
challenge results from ticket 22. Leave the parent specification unchanged.


## Comments

### Implementation completed — 2026-11-10

Selected BoundedPolicy::revised() combines bounded ordering/weight discovery,
whole-box caller-declared uncertainty, and zero-witness fallback through the
existing numerical basis lifecycle. Proofs are cached per accepted actual basis
and committed transactionally with updates. Numerical LU/eta operations retain
original supplied coordinates and fixed numerical scaling. Input assumptions
remain separate from nominal solve outcomes, including invalid or absent models.

The deterministic replay retains 27 chain configurations, 522 sessions and
10,842 operations, with independent actual-column assembly, fresh comparisons,
rollback, both-direction recovery, strong scaling, retained cyclic requests and
all deliberate refusal controls. All 6,288 returned answers pass exact supplied-
system audits, with 2,182 additional small-system perturbation corners and six
explicitly non-operational inaccurate small-residual diagnostic candidates.
Measured accepted requests improve from 1,742 to 2,450; failures/unavailable
requests remain explicit. Three historical baseline updated/fresh availability
mismatches disappear under the selected policy.

Raw request work remains at most seven attempted solves, three shared
corrections and one numerical fresh attempt; bounded proof search and input
checking costs are separate. Default historical policies, prior evidence,
parent specification and experimental eta cap 8 remain unchanged. Tickets 22
and 23 retain the independent challenge and LP-planning decision.

See [the combined policy and adoption report](../../../docs/revised-basis-lifecycle.md)
and its linked full source-hashed capture, exact audit, fixtures and validation.

Validation: 94 Rust tests, four new focused lifecycle regressions, the extended
cyclic regression, formatting, typechecking, Clippy and six independent capture
checks pass. Separate Standards and Spec reviews have no remaining findings.
The optional recorder-model enum improvement preserves all 68,396 non-timing
records; final source-hashed capture and independent audits are refreshed.
