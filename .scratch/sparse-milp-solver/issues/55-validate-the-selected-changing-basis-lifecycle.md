# 55: Validate the selected changing-basis lifecycle

**What to build:** Demonstrate that ticket 54's frozen selected policy remains reliable as actual basis columns change, including eta updates, full refactorization, numerical recovery, rejected operations, rollback and continuation. If the baseline remains selected, validate its retained source-matching lifecycle instead of integrating an unjustified successor.

**Blocked by:** 54 — Establish readiness for the selected policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-14, retained-baseline branch. See the
[lifecycle report](../../../docs/retained-policy-changing-basis.md),
[complete replay](../../../docs/benchmarks/retained-changing-basis-replay-v1.json)
and [validation record](../../../docs/benchmarks/retained-changing-basis-validation-v1-2026-11-14.txt).

- [x] Use ticket 54's exact owned-basis/configuration contract. Exercise actual sparse column replacements, build both directional readiness proofs for each candidate basis, and commit owned columns, proof/mapping, numerical factors and eta state together. A rejected replacement preserves the preceding usable basis and chain.
- [x] Independently check all returned normal/transpose answers, original-coordinate and intermediate bounds, actual basis revisions and confidence claims. Preserve 1e-10 forward, 1e-12 backward and tighter valid limits. Any inaccurate supported answer, invalid bound or stale usable state fails this validation.
- [x] Exercise accepted/rejected replacements, eta-chain limits, scheduled refactorization, unreliable-update recovery, failed requests and later continuation. Compare updated and fresh paths on identical actual basis/RHS/direction/configuration/declaration inputs, without requiring identical pivots or internal update choices.
- [x] Verify finite complete-operation numerical, proof, transformation, checking, fill and storage limits, including discarded eta work and fallback. Preserve the selected shared correction/fresh/raw limits over each whole operation; no replacement fallback, proof retry or reuse resets a numerical allowance.
- [x] Retain complete accepted, failed, rejected and unavailable operations, supplied inputs, decisions, failure strings, state transitions, confidence partitions and resource outcomes. Publish independent original-system checks, corruption/budget regressions and reproduction instructions; validation observations are not an equivalent full/eta performance comparison.
- [x] Enumerate every change relative to ticket 54's frozen target across acceptance/confidence, arithmetic, representations, transformations, mappings and budgets. Corrections require a distinct identity and an exact affected-case inventory. Preserve ticket 56's original challenge and replay all affected independent actual cases in both directions before ticket 57 can assess a changed final lifecycle.
- [x] On the retained-baseline branch, verify remaining readiness exclusions and sufficient source-matching actual lifecycle evidence without speculative research integration or a new timing study. Preserve provisional faer and experimental cap 8 unless independently justified evidence changes them; this ticket grants no LP-engine planning permission.

## Comments

### Implementation completed — 2026-11-14

Validate ticket 54's exact retained `combined-comparison-rounded-v1` source,
build, owned-basis and configuration authority. No successor integration or
operational change: acceptance/confidence, arithmetic, representations,
transformations, mappings and budgets remain frozen; numerical corrections
and affected original cases are empty. Preserve ticket 56's original challenge
and require both-direction replay of all affected independent actual cases
before ticket 57 assesses any later changed lifecycle.

Fresh offline replay of the source-matching archived actual lifecycle passes
all 20 stable mathematical audit fields: 996 sessions, 31,488 operations,
19,353 answers, 13,620 intermediate enclosures and 1,536 identical-input
updated/fresh pairs, including complete failed, rejected and unavailable work.
An additional hash-independent transaction audit reconstructs actual column
commits and verifies both directional proofs, atomic rollback, revisions,
eta-chain limits, shared budgets/storage and both-direction continuation.
Five new corruption regressions cover that established evidence seam. The
seven existing evidence tests retain direct original-system answer, mapping,
intermediate/whole-box bound and shared checking-budget corruptions.

Remaining readiness exclusions and all 206 original accurate declines stay
pinned by ticket 54. No new timing study or equivalent full/eta comparison.
Faer remains provisional, eta cap 8 experimental and LP-engine planning blocked;
parent specification/ADRs and historical captures/guards unchanged.

Validation: 113 Rust tests and 95 executed Python tests pass (73 explicit
historical-capture skips), including all seven adopted lifecycle evidence tests
and five new transaction regressions. Exact replay verification, typechecking,
rustfmt, Clippy, Python syntax, publication links and diff checks pass. Separate
fresh-context Standards/Spec reviews each report zero findings.
