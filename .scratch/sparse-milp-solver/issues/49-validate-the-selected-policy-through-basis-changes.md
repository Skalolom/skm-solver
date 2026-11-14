# 49: Validate the selected policy through basis changes

**What to build:** Demonstrate that the selected reusable policy stays reliable as actual basis columns change, including eta updates, full refactorization, recovery, rollback and continuation. Give the maintainer complete changing-basis evidence rather than isolated successful solves.

**Blocked by:** 48 — Establish reusable readiness for the selected policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-14, retained-baseline branch. See the
[changing-basis validation](../../../docs/selected-policy-changing-basis.md),
[frozen inventory](../../../docs/benchmarks/selected-changing-basis-inventory-v1.json)
and [validation record](../../../docs/benchmarks/selected-changing-basis-validation-v1-2026-11-14.txt).
Ticket 48 retains `combined-comparison-rounded-v1` after ticket 47's rejection;
this ticket validates that exact source-matching target without research integration.

- [x] Validate actual sparse column replacements under the frozen selected contract. Build both directional proofs for each candidate basis and commit the owned basis, proof/mapping, factors and eta state together; rejected replacements preserve the preceding usable state.
- [x] Independently check all returned normal/transpose answers, original-coordinate and intermediate bounds, actual basis identities and input-confidence claims. Preserve forward 1e-10, backward 1e-12 and tighter valid limits; any inaccurate answer, invalid bound or stale state fails validation.
- [x] Exercise accepted and rejected replacements, eta-chain limits, full refactorization, unreliable-update recovery, failed requests and later continuation. Compare updated and fresh paths on identical actual basis/RHS/configuration/declaration inputs without requiring identical pivot or internal update choices.
- [x] Check complete-operation proof, numerical, transformation, checking, fill and storage budgets, including discarded eta and fallback work. Preserve shared correction, fresh-attempt and raw-solve limits across the whole operation.
- [x] Retain complete accepted, failed and unavailable operation counts, actual input/decision/failure records, provenance and reproduction instructions. Separate validation observations from equivalent full/eta performance comparisons.
- [x] Enumerate every contract or numerical change relative to ticket 48's frozen target. Give corrections a distinct identity and retain the affected actual-case inventory for replay against ticket 50's independent challenge before ticket 51 can decide permission.
- [x] If the selected policy remains the baseline, verify its retained lifecycle and explicit exclusions using sufficient source-matching evidence. A verified negative branch does not require speculative candidate integration or a new timing study.

## Comments

### Implementation completed — 2026-11-14

Published `selected-changing-basis-retained-v1` for tickets 50/51. The selected
explicit opt-in policy, arithmetic, representations, mappings, transformations,
confidence and budgets are unchanged from ticket 48. Operational additions,
losses and numerical corrections are zero; integration-affected cases are `[]`.
No Rust/Python, dependency, fixture, historical evidence, parent-spec or ADR
changes. Provisional faer and experimental eta cap 8 remain; LP planning stays
blocked pending ticket 51.

A fresh sequential locked-release lifecycle capture preserves every fixed
non-timing record and stable ticket-48 audit field. Independent supplied-bit
checks validate 31,488 operations in 996 sessions, 19,353 answers, 13,620
intermediate enclosures, 1,536 identical updated/fresh pairs and 8,046
supplementary corners alongside the whole-box theorem. Both directional proofs,
actual supplied replacements, rollback/continuation, failed/discarded work,
transformations, confidence and storage checks pass. Complete failure and
unavailable partitions remain visible. There is no inaccurate supported answer,
invalid bound or stale state.

All ticket-48 source/history/publication pins and compressed/decoded captures
match. Ticket 47's frozen research identity and transitive ticket-45 artifact
pins also match. Its 206 accurate full-union declines and ordinary signed/
original-coordinate exclusions persist. Validation phase times are separate
from full/eta performance comparisons; no new timing study is justified.

Validation passes 113 Rust tests and 71 enabled Python tests, with 73 explicit
historical-capture-dependent skips. All seven adopted-lifecycle evidence tests
execute. Typechecking, rustfmt and Clippy pass with the existing unused
`Infeasible` warning.

Independent two-axis review: Standards 0 hard/0 judgment findings; Spec 0 findings.
Spec reviewer reran the full archived mathematical lifecycle audit and verified
all 20 stable predecessor audit fields, source/history/capture identities and
release executable. Final compressed/decoded integrity, links and diff checks pass.
