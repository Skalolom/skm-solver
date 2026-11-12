# Signed basis lifecycle — signed-lifecycle-non-adoption-v1

**Do not adopt a signed lifecycle policy.** Tickets [30](sparse-signed-accuracy.md)
and [31](signed-basis-readiness.md) both select non-adoption. Ticket 32 takes
its explicit negative-predecessor branch: retain opt-in
`BoundedPolicy::adopted()`, identity `combined-comparison-rounded-v1`, and
verify its existing lifecycle. No signed initialization, retained certificate,
eta integration, recovery fallback or input-confidence guarantee is installed.
Default and revised policies retain their historical behavior.

## Concrete lifecycle blocker and adoption scope

The research-only fresh-request union
`combined-comparison-rounded-block32-v1` is not an operational basis policy.
Its signed component `sparse-block32-neumann-v1` supplies sufficient nominal
proofs for individual requests, but rejects connected components above 32
before inverse-proposal allocation. Benign connected skew paths and permuted
rotations at dimensions 96/128, historical dimension-37 cycles and some
graded/permuted smaller cycles remain outside its justified domain. Accurate
declined candidates do not establish operational support.

Ticket 31 consequently adopts no signed readiness theorem, retained-proof
reuse contract or coefficient/RHS-box guarantee. The baseline can reject
initialization before any usable session exists, even when a later diagnostic
candidate has a signed fresh-request proof. Such a candidate cannot authorize
an eta update or recovery on a nonexistent session. Lifecycle validation cannot
repair that readiness/adoption blocker. No new signed sessions or speculative
integration are justified; the conditional signed-integration requirements of
ticket 32 are inapplicable on this branch.

Relative to tickets 29 and 31, operational support changes by **zero additions
and zero losses**. The 330 additional diagnostic answers per round in ticket
30 remain research results. No numerical or representation change is made
to the frozen fresh policy, so this ticket introduces no affected challenge
replays for ticket 34. Ticket 33 still owns its independent challenge; ticket
34 must reconcile that result and reassess planning separately.

## Retained session and state contracts

The [readiness contract](signed-basis-readiness.md) remains unchanged:
initialization owns the supplied sparse basis, strict coefficient scaling,
numerical factorization and comparison certificates for both directions,
possibly with deterministic row ordering and positive weights. Failure exposes
no usable basis. Initialization performs zero raw RHS solves. Readiness is a
sufficient nonsingularity/answer-bounding proof, not a promise to answer every
finite RHS within its transformation, accuracy or work limits.

Each answer must additionally prove original supplied-system relative forward
error at most `1e-10` and backward error at most `1e-12`, respecting tighter
configured limits. Numerical scaling, proof weights and ordering describe the
same actual basis. Normal requests permute the RHS; transpose requests map
ordered answer/error coordinates back to original coordinates. A small
residual, generating vector or offline reference never grants acceptance.

The [retained lifecycle](adopted-basis-lifecycle.md) assembles accepted actual
bases from supplied replacement columns. Numerical state and corresponding
comparison certificates commit transactionally. Rejected replacements retain
the preceding usable basis; failed requests allow later continuation. Eta
updates, scheduled refactorization and numerical recovery retain the original
request's basis, RHS, direction and configuration. Recovery may reset the eta
chain after successful fresh factorization; it cannot substitute equations or
choose an answer using an offline oracle. Updated/fresh comparisons require
identical actual inputs and configurations.

Input confidence stays conditional and separate from nominal accuracy,
generating-vector discrepancy and RHS-generation error. Unknown yields
Unavailable confidence; Fixed is a caller assertion about supplied bits.
Original-coordinate coefficient/RHS boxes require a proved perturbation
contraction and variation enclosure, otherwise confidence remains Unsupported
or Unavailable. Transpose uses the transposed coefficient radii. No signed box
support is inferred, and missing assumptions alone do not reject an otherwise
justified nominal answer.

## Shared work and storage limits

No signed work is added to any operational path. The retained whole-request
budget has at most three shared corrections, one numerical fresh-factorization
attempt and seven raw solve/check attempts, including failed transforms,
witnesses and fallback work. Certificate reuse does not reset a budget.
Initialization/replacement proof search permits at most two orderings, 132
comparison checks and 128 weight passes; requests perform no new proof search.

The existing combined derivation bounds each request by 22 residual/defect
evaluations and 39 original-coefficient sweeps, or 40 with input comparison,
plus at most two visits per declared coefficient-radius entry. Input checking
adds no numerical solves and at most two inverse-bound applications. Up to
seven n-component RHS/answer transforms and their guarded mappings share the
same numerical budget. These are finite work bounds, not elapsed-time bounds.

Original/scaled sparse storage and comparison proof storage remain
O(nnz(B)+n), with backend LU fill separate. Eta payload contains at most
`cap-1` n-component columns. Experimental traces are separate from owned
operational storage, as are offline references and recording costs. No new
bound on faer's internal allocations is claimed. Experimental eta cap 8,
provisional faer retention and ADRs 0003/0008 remain unchanged.

## Retained-baseline lifecycle verification

This versioned negative decision reuses **`adopted-lifecycle-v1`**, not a new
signed lifecycle experiment or a regenerated fixture. A fresh locked-release
execution is checked against the frozen [fixture](benchmarks/adopted-lifecycle-fixtures-v1.json)
and the independent original-bit evaluator. The retained
[raw archive](benchmarks/adopted-lifecycle-v1-2026-11-12.txt.gz) contains complete
actual systems, state, proof mappings, bounds and failed work; historical
evidence is unchanged. Fresh provenance, audit results and reproduction
commands are in the [ticket-32 validation record](benchmarks/signed-lifecycle-validation-v1-2026-11-12.txt).

The 38-case study covers both directions, ordering/strong-scaling changes,
larger sparse bases, long eta chains, scheduled refactorization, bounded
recovery, rejected replacements, failed requests and continuation. It retains
signed-family refusals, tiny/subnormal requests, singularity, unsafe imports,
stagnation, inaccurate-small-residual controls, zero/tight budgets and explicit
unavailable/out-of-range or unresolved reference categories. These are retained
baseline demonstrations, not newly supported signed families.

The auditor reconstructs every accepted actual basis from supplied columns,
checks both comparison certificates and intermediate mappings, independently
validates returned answers/uncertainty bounds in original coordinates, and
checks equivalent updated/fresh requests. Focused corruption regressions
reject wrong-basis certificates, false bounds, exceeded budgets, missing,
duplicate, truncated and altered evidence. Exact references remain offline;
no exhaustive unit-RHS probing or known-answer selection enters adoption.

Operational phase costs and owned sparse/eta storage are reported by the
existing study separately from reference/recording work. Fresh replay costs
are validation observations, with overlapping nested phases; they establish
no new performance improvement. No new proof storage or signed phase cost
exists in this operational policy.

The fresh replay validates all 19,353 returned answers and 13,620 intermediate
enclosures across 31,488 operations in 996 sessions, with 1,536 equivalent
updated/fresh comparisons and 8,046 input-box corners. These match retained
study results; its historical rounded-primary gains are already in the
ticket-29/31 baseline and are not ticket-32 support additions.

Ticket 32 completes its negative-predecessor requirement. Signed readiness,
lifecycle integration and signed input-confidence adoption remain blocked.
The parent specification and historical evidence are preserved; LP-engine
planning, bindings and integer search remain outside this result.


## Standards

No documented-standard breaches or actionable heuristic smells. Independent
review checked issue/status conventions, glossary vocabulary, ADR boundaries,
retained contracts, evidence/cost separation and local links. Numerical
validation was performed separately, with historical-capture skips visible.

## Spec

No actionable findings. Independent review confirmed ticket 32's explicit
negative-predecessor branch, the concrete ticket-30/31 readiness blocker,
zero support delta and retained lifecycle/input/budget contracts. Counts,
bounds and corruption checks agree with predecessor evidence; no speculative
signed integration or unsupported adoption claim was identified.

Review fixed point: `50cdcb7cf31a65e0379acabdd6ab96f61b2f1f8b`, scoped to the
three ticket-32 files in the staged working tree before commit. Final findings:
Standards 0; Spec 0.
