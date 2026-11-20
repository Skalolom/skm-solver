# Ticket 81 — saved-record tracker disposition

Completed 2026-11-20 on branch `integrate/ticket-06-reliability`, starting
from HEAD `5651816841c387b824242d75eef9eb618555555b` and the maintainer's
already-published, untracked 81–89 tickets and numbering map. The before
state below is that working-tree publication, not a claim that those files
were present in HEAD. Only tickets 81 and 84, the current numbering map and
this summary are changed by this housekeeping; other pending work is retained.

## Saved basis for the disposition

- [Ticket 80](issues/80-resolve-the-refinery-formulation-gap-in-a-fresh-bounded-investigation.md),
  its [negative report](../../docs/benchmarks/refinery-gap-v1/report.md),
  [declaration](../../docs/benchmarks/refinery-gap-v1/declaration.md) and
  [final closed ledger](../../docs/benchmarks/refinery-gap-v1/final-ledger.json)
  record an unresolved complete documented-formulation relationship and no
  automatic retry/successor. The historical successor 81 is now **84**.
- The saved [sign assessment](../../docs/benchmarks/refinery-gap-v1/sign-assessment.md)
  retains `BP15..T3` / `ZP15T306`: `-1` in STANDGUB/STANDATA, `+1` in
  unchanged STANDMPS. A failed identity test is not proof of inequivalence;
  approximate candidate agreement does not establish formulation identity.
- [Ticket 84](issues/84-establish-application-coverage-beyond-the-resolved-refinery-example.md)
  requires a **positive complete-example result from 80**. That prerequisite
  is unmet. `wontfix` means inapplicable for this closed attempt, not cohort
  completion or rejection of every possible future cohort.

## Before and after

| Record | Before housekeeping | After housekeeping |
| --- | --- | --- |
| 81 | `ready-for-agent`; five unchecked criteria; housekeeping pending | Same canonical status; `Implementation: Complete`; all five criteria checked; removed from frontier |
| 84 | `ready-for-agent`, despite unmet positive-result prerequisite | `wontfix` for ticket 80's attempt; original prerequisite and all nine unchecked criteria retained |
| Current frontier | 81 and 82 | **82**; naming it starts no evidence work |
| 82 dependency | Only 79, already demonstrated; 81 explicitly excluded | Unchanged; no housekeeping dependency added |
| 83 dependency | Positive complete-example result from 82 | Unchanged; negative/inconclusive completion cannot unlock it |
| 85–89 | `wontfix` with original historical blocking conditions | Unchanged and inapplicable for their existing attempts |
| Frozen evidence and earlier comments/maps | Original numbering, inputs, signs, charges, failures and negatives | Unchanged; historical former 81–86 map to current 84–89 |

Completion uses an `Implementation` field and checked criteria, following
completed tickets 79–80. No sixth triage label is introduced, and 81 is not
mislabelled `wontfix`.

The [current numbering map](ticket-numbering.md) distinguishes current gates
from historical numbering. Tickets 82 and 83 already express the correct
prerequisites and were verified without edits. No parent issue, specification,
ADR, prior negative result or evidence record was edited.

## Verification receipts

SHA-256 over complete UTF-8 file bytes, including final newline:

| Tracker file | Before | After |
| --- | --- | --- |
| `81-record-the-refinery-cohort-successors-inapplicable-disposition.md` | `306585c75ca36660011d15b6f60a743d9f0eab51850aa51e0d2886f29ad0e3b3` | `f12fbfbbdbf7b09a3e63003b2447b5e6d1e8389ea55d64d9271c97aaced21f49` |
| `84-establish-application-coverage-beyond-the-resolved-refinery-example.md` | `d05d5c1fa090b7f47ee4bb230ef2f690af85647725cdd34e0eb42f5351ba4de4` | `f3147892e4a8e42b5059921af4a9ff4346276d986834d836b2227abfa77397eb` |
| `ticket-numbering.md` | `7c20d6aa2f10582b3a62cb789683a250cb6a0ec6eb51bcfea27fa5947b5807c8` | `aea4ceb23eff6534ce16c75c2f8171957e436bdc6c649485183e96ac5fb68470` |

The saved pre-edit inventory covered **1,386 other files** under `docs/`,
`src/`, `scripts/` and `.scratch/`, plus Cargo manifests/lockfile, glossary
and agent instructions (excluding Python caches and `.DS_Store`). Every
inventoried file matched its pre-edit SHA-256 after housekeeping. This includes
all frozen refinery inputs, ticket-80 declaration/ledger/costs, earlier
investigations, tickets 82–83 and 85–89, parent specification and ADRs.
Preservation checks also compare ticket 84's original body after normalizing
only its intentional status change, all original ticket comments, and the
numbering map from its first historical-reference section onward.

The first preservation-check assertion omitted normalization of the intentional
84 status change; that check failed, was corrected, then passed. No tracker
content or evidence was changed to satisfy it. Validation is limited to saved
bytes, tracker prerequisites/statuses, local links and whitespace. No tests
were added for this documentation-only disposition. No build, runtime suite,
discovery, acquisition, decoder, import, reference solve or mathematical
candidate check was run. Runtime suite/typecheck instructions do not authorize
those forbidden operations in this ticket.

## Independent review

Both fresh-context reviews examined the four staged tracker files against
baseline `5651816841c387b824242d75eef9eb618555555b` and the saved original
publication-to-housekeeping diffs. The original ticket-81 criteria supplied
the Spec axis; repository tracker/domain/triage instructions supplied the
Standards axis. Existing untracked publication content was distinguished
from this housekeeping.

### Standards

Zero findings. Canonical triage statuses, completion fields, comment history,
tracker layout and domain vocabulary conform to repository instructions.
No applicable baseline-smell judgment calls arose.

### Spec

Zero actionable findings. All five original criteria are satisfied; the review
independently verified the six before/after hashes and all 1,386 protected
files. No missing requirements, partial implementation or scope creep found.

Totals: Standards 0; Spec 0. Both reviews used saved records only and launched
no tests, builds, imports, discovery, acquisition, reference solves or candidate
checks. Final local-link, whitespace, tracker consistency, hash-receipt and
unrelated working-tree preservation checks passed.

## Retained boundaries

LP-engine planning remains blocked. Retain `combined-comparison-rounded-v1`,
provisional faer and eta cap 8. No investigation was started, reopened,
replenished or recharged. Ticket 80 and all prior negative results, original
inputs, historical charges and unsuccessful work remain frozen. Naming 82
as the frontier supplies no evidence execution admission: its separate finite
declaration and admission controls must precede any discovery or evidence work.
Ticket 83 remains conditional; a positive result permits drafting a fresh
construction-design investigation only. No constructor, adoption, production
integration, bindings, integer search or whole-solver competitiveness claim
is authorized. Older 85–89 are not reactivated by future successes.
