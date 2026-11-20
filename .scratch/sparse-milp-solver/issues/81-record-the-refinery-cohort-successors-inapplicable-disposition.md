# 81: Record the refinery cohort successor's inapplicable disposition

**What to build:** Give the maintainer an unambiguous tracker disposition after ticket 80's negative result: the conditional refinery cohort, now ticket 84, is inapplicable for that attempt, and the current frontier points to the newly approved work without implying that evidence investigations have reopened.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**Implementation:** Complete — saved-record tracker housekeeping, 2026-11-20.
See the [before/after tracker summary](../ticket-81-disposition.md).

- [x] Verify ticket 80's saved negative disposition and the unmet positive-result prerequisite of the former ticket 81, now 84, using saved records only. Perform no new discovery, acquisition, decoder/build, import, reference solve or mathematical candidate check.
- [x] Mark ticket 84 `wontfix` with an explicit inapplicable-for-ticket-80-attempt explanation. Preserve its original positive-result prerequisite and acceptance criteria; do not describe cohort work as completed or reject every possible future cohort.
- [x] Reconcile the current frontier and numbering references so 81 is administrative housekeeping, 82 depends only on ticket 79's already demonstrated controls, and 83 requires a positive complete-example result from 82. Housekeeping in 81 is not a blocker for 82. Preserve historical numbering in earlier comments and frozen evidence.
- [x] Publish a verifiable before/after tracker summary. Preserve the closed ticket 80 investigation, its sign discrepancy, original inputs, historical charges and all prior negative results; do not alter the parent issue, specification or ADRs.
- [x] Keep older tickets 85–89 inapplicable, LP-engine planning blocked, the operational policy unchanged, provisional faer and eta cap 8 retained. Authorize no new evidence execution, constructor, adoption, production integration, bindings, integer search or whole-solver competitiveness claim.

## Comments

### Approved publication — 2026-11-20

Approved as conversation proposal 87 and published as 81 at the maintainer's
request, before the inapplicable tickets. The former 81–86 are now 84–89.
Publication and renumbering do not execute this housekeeping ticket.

### Implementation and disposition — 2026-11-20

Saved ticket-80 report, sign assessment, declaration and final ledger confirm
the closed negative complete-example result. Its historical successor 81 is
current ticket 84; that cohort's positive-result prerequisite was not met.
Ticket 84 is now `wontfix` for that attempt, with its original prerequisite
and acceptance criteria preserved. No cohort work was completed.

The current frontier is 82, whose only blocking ticket is the already
demonstrated 79; 81 was never its prerequisite. Ticket 83 still requires a
positive complete-example result from 82. No investigation was started or
reopened, and older tickets 85–89 remain inapplicable. Frozen evidence,
historical numbering/comments, charges, prior negatives, parent issue,
specification and ADRs remain unchanged. Retain the operational policy,
provisional faer and eta cap 8; LP-engine planning remains blocked. No new
evidence execution, constructor, adoption, production integration, bindings,
integer search or whole-solver competitiveness claim is authorized.

Validation used tracker consistency, link, whitespace and byte-preservation
checks only. No runtime code changed; builds and runtime test suites were not
run because this ticket forbids decoder/build, import, reference-solve and
candidate-check execution. The summary records the preserved-file checks and
separate Standards and Spec review outcomes.
