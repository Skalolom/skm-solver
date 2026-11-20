# 79: Demonstrate stopping after administrative action deadlines

**What to build:** Give the maintainer a controlled investigation CLI demonstration that prevents further launches after administrative action deadlines or shared stop conditions are reached, addressing ticket 77's disclosed timing discrepancies without reopening its closed attempt.

**Blocked by:** None (can start immediately; builds on ticket 76's demonstrated workflow).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-20. Tooling-only timing contract and
controlled public CLI demonstrations; see the
[contract](../../../docs/administrative-action-deadlines.md) and
[validation/cost record](../../../docs/benchmarks/administrative-deadlines-v1/validation.md).

- [x] Declare finite allowances for this tooling-only validation, including development, fixture execution, checking, storage, wall-time and failures. Keep synthetic workflow fixtures separate from application evidence and reference-solver work.
- [x] Define one unambiguous timing contract for administrative reservations, actual external work, approval/coordination waits, per-action deadlines and the shared investigation deadline. Align machine-readable fields and prose before launch. Explain persisted-clock behavior and which timing/stopping obligations remain administrative rather than automatically enforced.
- [x] Demonstrate through the public CLI that an overdue administrative action cannot be accepted as timely success or used to unlock dependent work. Preserve its original reservation, receipts, outcome and full charges; corrections, escalated continuations and retries require distinct admissions within remaining allowances. Never reset an exhausted attempt.
- [x] Refuse dependent and subsequent launches when the declared stop condition is reached, including after a late completion, a pending overdue action or an approval wait crossing the applicable deadline. Define how overdue state becomes visible to admission and publication without silently refunding reservations or rewriting historical declarations.
- [x] Exercise the ticket-77 timing patterns with controlled fixtures: conflicting declaration fields, administrative work finishing after its action deadline, approval wait exhausting allowance, and an attempted next launch. Verify no forbidden child starts, no overdue result grants dependency success, and the final ledger retains every attempt. Also demonstrate a timely successful administrative path.
- [x] Publish reproduction instructions, validated outcomes and scoped complete costs, distinguishing logical/encoded storage, observed memory and demonstrated enforcement. Missing measurements remain Unavailable. Do not claim universal stopping or memory containment of unmediated external tools.
- [x] Preserve tickets 73–75's negative results, ticket 76's original demonstration, tickets 77–78's closed dispositions, historical evidence and charges, the parent specification and ADRs. Retain the operational policy, provisional faer and eta cap 8. Keep LP-engine planning blocked and older tickets 82–86 inapplicable. Authorize no application evidence investigation, constructor implementation, adoption, production integration, bindings, integer search or whole-solver competitiveness claim in this tooling ticket.

## Comments

### Approved publication — 2026-11-20

Approved as conversation proposal 84 and published as 79 at the maintainer's
request to place the new stages before older inapplicable tickets. This is a
prospective correction and demonstration; it cannot repair ticket 77's history.

### Implementation and validation — 2026-11-20

New stores persist reservation-to-completion deadlines, including approval and
coordination waits. Observing overdue administrative work records timeout and
a permanent investigation stop. Late receipts remain retained, fully charged
and unable to provide dependency success or publication admission. Historical
stores retain their original declarations and timing semantics without a v2
compliance claim. No exhausted investigation is reset.

Public CLI fixtures demonstrate conflicting declarations, overdue external
completion, pending overdue approval, shared-deadline expiry, refused dependent
and independent launches, and timely success. A review-discovered completion
clock boundary has its own red/green regression. Final Python validation: 289
tests, 211 passed and 78 existing evidence-dependent skips, no failures. Rust:
113 tests passed; check, formatting and Clippy passed with the existing unused
`Infeasible` warning. Offline Python type checking passed. Independent Standards
and Spec follow-up reviews found no remaining actionable issues.

Finite validation allowances, successful and failed command captures, original
fixture ledgers, compatibility checks and scoped complete costs are retained in
the linked record. Missing authoring/review and simultaneous-memory measurements
remain Unavailable; unmediated external stopping remains administrative.

Tickets 73–75, ticket 76's original demonstration, tickets 77–78, historical
evidence/charges, specification and ADRs are unchanged. Retain the operational
policy, provisional faer and eta cap 8; LP-engine planning remains blocked and
older tickets 82–86 remain inapplicable. This completion authorizes no application
evidence investigation, constructor, adoption, production, bindings, integer
search or whole-solver competitiveness claim.
