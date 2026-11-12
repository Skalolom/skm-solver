# 27: Validate adopted changes through the basis lifecycle

**What to build:** Apply the justified acceptance and tiny-RHS outcomes through complete basis sessions, demonstrating supported requests across updates, refactorization, recovery, rollback and continuation. Preserve explicit refusal wherever an investigation recommends non-adoption or cannot justify support.

**Blocked by:** 24 — Evaluate bounded accuracy proofs beyond absolute comparison; 25 — Resolve avoidable tiny-RHS transformation failures.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12. See [the combined lifecycle adoption report](../../../docs/adopted-basis-lifecycle.md).

- [x] State the selected combined contract, policy identities, assumptions and work bounds. Adopt only justified outcomes from tickets 24 and 25; demonstrate retained behavior and document non-adoption when either investigation is negative.
- [x] Exercise initialization, both solve directions, repeated accepted eta updates, scheduled refactorization, bounded numerical recovery, rejected candidate replacements and subsequent continuation. Include cancellation-rich, ordering-sensitive, tiny-RHS, strong-scale and retained cyclic cases alongside prior failure controls.
- [x] Assemble every accepted reference basis independently from supplied columns. Check that certificates, permutations and numerical representations correspond to the same actual basis and commit transactionally with updates; rejected replacements and failed requests preserve usable accepted state.
- [x] Compare updated and freshly refactored representations only on identical actual basis/RHS/direction sequences. Successful recovery must solve the original request, with no replacement of the supplied equations or hidden selection using an offline reference.
- [x] Independently validate every returned answer in original coordinates. Verify all representation and certificate mappings, retaining supplied-system, generating-vector and RHS-generation errors and explicit singular, out-of-range or unavailable references.
- [x] Preserve conditional input semantics. Verify uncertainty enclosures wherever the selected proof justifies them; otherwise report Unsupported or Unavailable confidence without inventing an enclosure or rejecting an independently supported nominal answer solely for lack of input assumptions.
- [x] Preserve the fixed accuracy limits, tighter configured controls, shared maximum of three corrections and one numerical fresh-factorization attempt. Combine and verify total numerical, certificate, transformation and checking budgets across all adopted paths, counting failed work rather than allocating a fresh budget to each feature.
- [x] Retain singularity, unsupported readiness, inaccurate small-residual candidates, stagnation, unsafe transformations, unrepresentable answers and zero/tight budgets. Keep operational answers separate from diagnostic candidates and offline reference work.
- [x] Provide focused lifecycle regressions and a deterministic versioned demonstration with complete actual systems, state, decisions, certificates, bounds, failed work and costs. Independently reject missing events, corrupted evidence, invalid bounds, wrong-basis certificates and exceeded work.
- [x] Publish adoption/non-adoption decisions, supported-domain restrictions and accuracy/availability changes relative to the ticket-23 baseline. Preserve historical evidence and experimental eta cap 8; lifecycle validation alone does not permit LP-engine planning.

## Context and scope

The lifecycle and emitted-evidence boundaries already exist and should be reused
where appropriate. This slice integrates operational behavior, not a broad
recorder refactor. A completed fresh-request investigation does not establish
that its proof remains valid after eta updates or that its inverse bounds also
justify input-confidence diagnostics.

Ticket 26 is not a blocker: accepted answers must already have independently
justified accuracy, while retained reference-gap classification can proceed in
parallel. Ticket 28 challenges the frozen fresh acceptance outcome separately.
Ticket 29 reconciles that challenged policy with this combined lifecycle and
replays affected challenges before issuing the next planning verdict.


## Implementation — 2026-11-12

Adopted opt-in `BoundedPolicy::adopted()` / `combined-comparison-rounded-v1`:
retain ticket-23 comparison readiness and ticket-20 witness policy, adopt
ticket-25 finite primary underflow rounding, and preserve ticket-24 signed
experiment non-adoption. Default and revised policies retain their behavior.

The deterministic `adopted-lifecycle-v1` study reuses the lifecycle recorder
and original-bit independent auditor. Its 38-case corpus covers 31,488
operations in 996 sessions, both directions, ordering changes, repeated eta
updates, scheduled refactorization, numerical recovery, failed replacements,
failed requests and continuation. Tiny-RHS requests run after every update;
explicit tiny and generating-vector checkpoints use identical actual bases,
RHSs and directions in updated/fresh representations.

All 19,353 returned answers pass independent original-equation checks. The
combined policy adds 914 supported measured requests with no baseline losses,
retains conditional Unknown/Fixed/Box semantics, and exercises three shared
corrections, seven attempted raw solves and one fresh attempt. All failed work,
proof/mapping evidence, storage, operational and offline costs remain visible.
Corruption regressions independently reject wrong-basis certificates and false
original-coordinate bounds in addition to checking frozen transcripts.

See `docs/adopted-basis-lifecycle.md`, `--basis-adopted-lifecycle-probe`,
`scripts/evaluate_adopted_lifecycle.py`, and the versioned `adopted-lifecycle-*`
fixture/capture/reference/validation artifacts. Historical evidence, parent
specification, faer, experimental eta cap 8 and the blocked LP-engine planning
gate remain unchanged. Tickets 28 and 29 retain their separate responsibilities.

Validation: 101 Rust tests and all seven focused evidence/budget regressions
pass. The full Python suite has 31 passes and 46 historical-capture skips;
typechecking, rustfmt, Clippy and diff checks pass (only the existing unused
Infeasible warning). Final Standards and Spec reviews have no remaining
findings. Spec's residual-work accounting finding was corrected and verified
with shared 22-residual / 39-checking-pass / 40-with-input-comparison bounds;
the complete source-hashed capture and independent audit were refreshed.
