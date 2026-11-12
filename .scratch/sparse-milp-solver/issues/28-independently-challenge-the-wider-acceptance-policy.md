# 28: Independently challenge the wider acceptance policy

**What to build:** Independently evaluate the fresh-request accuracy contract selected in ticket 24 on structurally independent matrix/RHS families. Establish where supported answers are justified, where conservative rejection limits availability, and whether counterexamples expose unresolved reliability risks.

**Blocked by:** 24 — Evaluate bounded accuracy proofs beyond absolute comparison.

**Status:** ready-for-agent

- [x] Freeze the ticket-24 candidate policy and its stated assumptions before evaluation. If that investigation recommends non-adoption, challenge the retained policy and preserve the negative outcome rather than inventing a replacement contract.
- [x] Define deterministic families structurally independent of the candidate's development fixtures. Exercise signed cancellation, orderings, sparsity, scaling and near-singularity with both solve directions, diverse RHSs and accepted/rejected controls; permutations of development fixtures alone do not establish independence.
- [x] Preserve the original conditioning counterexample, independent estimator miss, inaccurate historical exhaustive diagnostics, benign proof/search misses and singular/nonfinite/out-of-range controls. Distinguish historical condition estimates, reference conditioning and the candidate's per-request accuracy claim.
- [x] Independently validate every returned answer against the original supplied equations using exact point references or sufficient rigorous bounds. State reference assumptions, retain unavailable and indeterminate categories, and do not accept agreement between f64 solves as a certificate.
- [x] Report false acceptances, invalid bounds, accurate but rejected candidates, inaccurate candidates, unsupported domains and unavailable answers separately. Any inaccurate supported answer or invalid bound fails the candidate gate and remains visible; finite-family agreement is not a universal estimator or availability guarantee.
- [x] Verify the frozen policy's total operational work bounds and separation from offline references, including failed transforms, solves, certificate attempts and checking. No operational known-answer or exhaustive unit-RHS oracle is permitted; report accuracy, availability, checking and reference costs separately.
- [x] Provide focused counterexample regressions and a deterministic versioned evaluation retaining all actual inputs, returned values, certificates, bounds and failed work. Reject missing/truncated/duplicate entries, altered intermediate or final evidence, invalid certificates and exceeded budgets.
- [x] Publish an independent supported-domain assessment and concrete remaining risks. Preserve the evaluated identity and original findings; any later numerical correction must be separately identified and re-evaluated on the same corpus before claiming that it passed.

## Context and scope

This challenge covers the frozen fresh acceptance outcome from ticket 24 and
can proceed alongside primary-transform work and lifecycle integration. It
does not depend on tickets 25, 26 or 27. Build independent references sufficient
for this challenge; retain unavailable categories where they cannot be obtained.

Ticket 29 must reconcile this frozen policy with the final selected lifecycle,
including tiny-RHS or other integration changes, and replay any affected
challenges. Preserve historical evidence, the parent specification and
experimental eta cap 8. This ticket neither repairs a historical estimator by
changing its interpretation nor approves LP-engine planning.


## Implementation — 2026-11-12

Completed. See [the independent retained-policy assessment](../../../docs/independent-wider-acceptance-challenge.md), `scripts/run_wider_acceptance.py`, `scripts/evaluate_wider_acceptance.py`, and the versioned `wider-acceptance-*` artifacts.

Ticket 24 recommended non-adoption of signed-schulz-v1. This study therefore freezes and challenges the retained comparison-proof policy at commit 875de41, independently of later tiny-RHS/lifecycle arithmetic. Twenty-eight new matrices from Hadamard, weighted skew-path and weighted grid families supplement all 47 historical controls. All 4,800 trials pass the finite accuracy gate: 2,004 supported answers, zero false acceptances and zero invalid bounds. Per round, 353 accurate declined candidates, 106 inaccurate candidates, 96 indeterminate candidates and 144 unavailable candidates remain separately visible.

Original historical outcomes and the signed experiment's negative finding are preserved. This does not repair conditioning-estimator reliability or approve LP-engine planning. Ticket 29 must reconcile later lifecycle choices and replay affected challenges. No numerical correction or wider policy is introduced.

Validation: 101 Rust tests, all eight ticket-28 evidence tests and 34 executed Python tests pass (51 optional-capture tests skipped). Cargo check, rustfmt and Clippy pass with the documented existing warning. Full exact replay preserves all 4,800 requests and historical outcomes.

Independent two-axis review against 950eda5: Standards found no documented-standard breaches and one nonblocking tuple-key readability note; Spec found no material omissions, scope creep, mathematical discrepancies or incorrect behavior. No numerical correction was requested.
