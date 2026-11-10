# 22: Challenge broader acceptance independently

**What to build:** Independently evaluate the basis-acceptance contract proposed in ticket 18 on matrix families beyond its development cases. Show whether accepted answers have justified original-system accuracy, where conservative rejection limits availability, and whether retained or new counterexamples expose unresolved reliability risks.

**Blocked by:** 18 — Broaden supported basis acceptance.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-10. See [the independent acceptance assessment](../../../docs/independent-acceptance-challenge.md).

- [x] Freeze and identify the ticket-18 candidate policy and its stated assumptions. If that investigation finds no adoptable alternative, challenge the retained policy and document the negative outcome rather than inventing a replacement contract.
- [x] Define deterministic matrix/RHS families structurally independent of the policy's development fixtures. Include different orderings, signs, sparsity, scaling and near-singularity, with both normal and transpose requests and accepted and rejected controls.
- [x] Preserve the original conditioning-estimator counterexample, the independent signed-dense miss, inaccurate historical exhaustive diagnostics and singular/nonfinite controls. Distinguish heuristic condition estimates, reference conditioning and the candidate's per-request accuracy contract.
- [x] Independently evaluate every returned candidate-policy answer against original supplied equations using point references or sufficient error bounds. State reference assumptions and explicitly retain singular, unrepresentable and unavailable reference categories; agreement with another f64 solve is insufficient validation.
- [x] Report false acceptances, accurate but rejected requests, unsupported domains and unavailable answers separately. An inaccurate accepted answer or invalid bound fails the candidate policy's gate and remains visible; finite-family agreement must not become a universal estimator guarantee.
- [x] Verify the frozen policy's operational work bounds and separation from offline references, including failed work and absence of exhaustive unit probing. Record accuracy, availability and checking/reference costs without using whole-solver performance claims.
- [x] Provide focused regressions for discovered counterexamples and a deterministic versioned evaluation retaining all actual inputs and outcomes. Reject missing corpus entries, altered answers, invalid bounds and incomplete evidence.
- [x] Publish an independent supported-domain assessment and concrete remaining risks. Preserve the evaluated policy's identity; any subsequent correction must be separately identified and re-evaluated on the same corpus before claiming that it passed.

## Context and scope

Ticket 17 leaves general historical conditioning limitations open. A supported
answer under a different accuracy contract does not repair an inaccurate
condition estimate, and conservative rejection does not establish availability.

This challenge evaluates fresh basis requests and depends only on ticket 18.
It can proceed alongside the combined lifecycle work and does not require the
new input-uncertainty or subnormal policies. Ticket 23 checks compatibility
between the challenged policy and the integrated one, including any changes
that require replay. Leave historical evidence and the parent specification
unchanged.


## Comments

### Implementation completed — 2026-11-10

Frozen policy `ticket18-fresh-request-at-87b0427` is SHA-pinned without changing
numerical sources. Added 47 finite matrix cases, including 36 structurally new
families/variants and 11 retained controls, plus two nonfinite import controls.
The 3,008 deterministic trials retain all actual input, candidate, witness,
bound and failed-work evidence. Exact rational original-equation audits verify
1,016 supported answers with no false acceptances or invalid bounds.

Availability remains restricted: 840 accurate point-referenced candidates are
proof-unsupported, 312 unsupported candidates are inaccurate, and 256 have
unavailable general sparse references. Eight strong-scale candidates remain
accuracy-bound rejected without ordinary point references. The 576 unavailable
candidates retain singular/outside-f64/representable-reference categories.
Historical estimator misses and inaccurate exhaustive diagnostics remain
pinned and distinct from this per-request contract.

Focused regressions retain greedy saddle matching and one-ULP strict-comparison
availability misses. The evidence verifier rejects missing/duplicate entries,
altered answers/bounds/proofs and exceeded/invalid work. Work maxima remain
six raw solves, three corrections, one retry and zero exhaustive probes.
The report retains reference/operational costs and concrete limitations; ticket
23 retains lifecycle compatibility and the LP-engine planning verdict.

Review follow-up: replaced ambiguous RHS strings with explicit patterns and
closed a reproduced evidence-verifier gap by freezing all intermediate answers
and full failed-attempt messages. The new corruption regression was observed
red, then green; all frozen numerical results and supplied inputs remain
unchanged after the 3,008-trial replay. No numerical policy was corrected.

Final validation: 96 Rust tests, six challenge-verifier tests and four original
compatibility-verifier tests pass. Separate Standards and Spec follow-up
reviews each report zero outstanding findings, including full transcript and
quoted failure-text integrity. All 13,780 transcript signatures remain fixed.
