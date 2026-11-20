# 78: Establish application-cohort coverage beyond the refinery example

**What to build:** Give the maintainer a bounded application cohort extending ticket 77's complete refinery example into documented applications that address explicit workload and structural gaps. Deliver audited original inputs, independently checked pinned reference candidates and complete costs, then decide whether a fresh construction-design investigation is justified or stop with a precise negative result.

**Blocked by:** 77 — Establish the complete refinery application example, with a positive complete-example result. A negative or inconclusive result makes this ticket inapplicable for that attempt.

**Status:** wontfix

**Disposition:** Inapplicable for ticket 77's 2026-11-20 attempt, which closed
with a negative complete-example result. This records an unmet prerequisite,
not completed cohort work or rejection of every possible future investigation.
See [ticket 77](77-establish-the-complete-refinery-application-example.md), its
[frozen report](../../../docs/refinery-application-investigation.md) and
[validation record](../../../docs/benchmarks/refinery-application-v1-validation.md).

- [ ] Declare a distinct finite shared investigation budget before discovery or evidence work, covering acquisition, setup/build, import, reference solving, independent checking, encoding, storage, wall-time and failures. Use the demonstrated admission/dependency controls from ticket 76. Identify and cost reuse of ticket 77's frozen example without erasing historical charges or treating saved external answers as free owned construction.
- [ ] Select a bounded expansion from documented operational applications before using solve outcomes to assess success. Explain how each selected application addresses a particular gap beyond the refinery example, its originating use, intended request, workload relevance and source confidence. Publish unavailable inputs, exclusions and selection bias; related archive variants or repeated benchmark names do not establish independent coverage.
- [ ] Assess coverage against the general two-sided-row and variable-bound domain: equalities, genuinely ranged and one-sided rows; lower, upper, fixed and free variables; minimization/maximization and offsets; request/status diversity; signed structure, dimensions, ordering, grading, conditioning and fill where measured. State uncovered and unmeasured structures without manufacturing instances, relabeling synthetic controls or silently narrowing the target domain.
- [ ] For each admitted application, retain complete original coefficients, sides, objectives and source identities with an independently audited nominal binary64 import and explicit ordering/mappings. Reuse or extend the evidence path only as required by actual selected structures. Charge corrections and refuse unsupported syntax rather than dropping application constraints.
- [ ] Obtain pinned HiGHS and SCIP outputs and usable original-coordinate candidate information for each admitted intended request. Independently check feasibility, multiplier signs, stationarity, objectives and status obligations, including contradiction or feasible-start/ray obligations when applicable. Preserve discrepancies, unavailable references and refusals; basis information and numerical agreement do not establish exact certificates or supported basis answers.
- [ ] Publish a per-model coverage and candidate-availability matrix, complete reproducible artifacts, useful successes and unresolved gaps. Account for unsuccessful, corrected, discarded and escalated work, setup and checking; distinguish logical/encoded storage, observed memory and demonstrated hard limits. Missing measurements remain Unavailable, and allowances cannot be replenished after failure.
- [ ] Decide whether the documented cohort and useful candidate information justify drafting a fresh bounded construction-design investigation. A positive recommendation must identify the supported workload scope and remaining general-domain gaps; material domain narrowing requires a separate explicit architectural decision. A negative or inconclusive result stops this attempt without an automatic successor cycle.
- [ ] Keep candidate accuracy, exact witness existence, bounded owned construction availability and supported normal/transpose basis answers distinct. Saved external candidates remain untrusted offline evidence; any future constructor admission requires explicit declaration and separate costing.
- [ ] Preserve tickets 73–75's negative results, ticket 77's frozen disposition, the parent specification, ADRs, retained obstructions and historical evidence. Retain the operational policy, provisional faer and eta cap 8. Keep LP-engine planning blocked and older tickets 79–83 inapplicable for their existing attempts. Authorize no construction implementation, adoption, production integration, bindings, integer search or whole-solver competitiveness claim; a positive result permits a fresh design-selection breakdown only.

## Comments

### Published after ticket 75's negative result — 2026-11-20

Approved in conversation as proposal 83; published as 78 at the maintainer's
request. The older cohort ticket, previously 76 and now 79, retains its stopped
ticket-75 attempt. This ticket defines a separate conditional investigation;
it does not reactivate or duplicate execution of that historical attempt.

### Prerequisite disposition — 2026-11-20

Ticket 77 explicitly concluded that the complete documented-formulation
relationship remains unresolved. Its checked approximate STANDMPS candidates
from HiGHS and SCIP do not establish that relationship or satisfy the positive
complete-example prerequisite. Its closed negative result and disclosed
administrative stop-control deviation remain unchanged.

Ticket 78 therefore cannot start for that attempt. No cohort investigation
identity or allowance was opened, no applications were selected or admitted,
and no discovery, acquisition, setup, import, reference solving, candidate
checking or encoding was launched under this ticket. There is no cohort matrix
or new candidate evidence; the acceptance checkboxes remain unchecked. This
disposition records administrative review and publication only, with no claim
of zero authoring/review cost; CPU, memory and wall-time for that work are
Unavailable. Historical evidence and charges are neither reused as new evidence
nor erased.

No fresh construction-design investigation is justified by this unstarted
cohort. A future attempt requires separate explicit authorization and satisfied
prerequisites; this closure creates no automatic successor cycle. Candidate
accuracy, exact witness existence, bounded owned construction and supported
normal/transpose basis answers remain separate claims. Saved external candidates
remain untrusted offline evidence, with any future constructor admission explicit
and separately costed.

Tickets 73–75's negative results, ticket 77's frozen disposition, the parent
specification, ADRs, retained obstructions and historical evidence remain
unchanged. Retain the operational policy, provisional faer and eta cap 8.
LP-engine planning stays blocked, and older tickets 79–83 remain inapplicable
for their existing attempts. No construction implementation, adoption,
production integration, bindings, integer search or whole-solver competitiveness
claim is authorized.

### Disposition validation and review — 2026-11-20

This is a tracker-only change; no new test seam or regression test was needed.
Existing regression validation is separate from application investigation work.
`cargo check --locked` passed with the existing unused `Infeasible` warning;
`cargo test --locked` passed all 113 tests. All three disposition links resolve.
`python3 -m unittest discover -s scripts -p 'test_*.py'` completed 284 tests
in 153.462 seconds: 206 passed, 78 skipped, no failures. Existing skips remain
skips. The scoped staged whitespace check also passed.

Independent Standards and Spec reviews examined the scoped staged change against
`e6411321d2c99bbe949113f84f32c8d5a1c9b529` before commit. Standards: no
documented-standard violations or actionable smells. Spec: no findings; the
negative prerequisite requires this inapplicable disposition. Neither reviewer
performed application evidence work. Unrelated staged files and pending user
ticket changes are excluded from this commit.
