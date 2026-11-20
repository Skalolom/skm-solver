# 77: Establish the complete refinery application example

**What to build:** Give the maintainer one complete, reproducible refinery application example connecting STANDMPS's documented formulation lineage to its original LP inputs and independently checked numerical primal/dual candidates from pinned HiGHS and SCIP. Resolve the specific gaps left by ticket 75 in a fresh bounded investigation, or publish a precise negative result and stop that attempt.

**Blocked by:** 76 — Enforce investigation limits before launching work, with the controlled CLI workflow demonstrated.

**Status:** ready-for-agent

**Implementation:** Closed — 2026-11-20, precise negative result with a disclosed
stop-control deviation; that acceptance requirement remains unmet. See the
[report](../../../docs/refinery-application-investigation.md) and
[validation](../../../docs/benchmarks/refinery-application-v1-validation.md).

- [x] Start a distinct investigation with justified finite shared discovery, acquisition, setup/build, import, solve, checking, encoding, storage, wall-time and failure allowances before evidence work. Use ticket 76's demonstrated admission and dependency controls. Choose allowances for the complete intended path; ticket 75's numerical ceilings are historical choices, not automatically inherited requirements.
- [x] Explicitly identify every reused ticket-75 input, import, source document, executable and capture, verifying identities and recording the cost of reuse while preserving historical charges. Keep its closed attempt immutable. Its unchecked post-limit HiGHS output cannot satisfy this investigation's checked-evidence gate by relabeling it.
- [x] Resolve what the contributor's documented refinery formulation and the distributed STANDATA/STANDGUB/STANDMPS variants establish about originating operational use, GUB constraints, intended request and workload relevance. Publish assessable source evidence, version/alias distinctions, source uncertainty, unavailable corporate data and selection bias. Names, dimensions, scalar optima and benchmark membership alone are insufficient.
- [x] Independently audit the relevant formulation relationships using justified row/variable mappings or algebraic transformations where appropriate. Distinguish a sufficient equivalence test from a necessary one: ticket 75's failed identical-common-rows assertion is not proof of mathematical inequivalence. Preserve any unresolved relationship explicitly instead of manufacturing missing source data or substituting the GUB-incomplete STANDATA screen as the complete application.
- [x] Preserve the complete selected original LP, including coefficients, both row and variable sides, objective sense/offset and identities. Freeze decimal interpretation, nominal binary64 bits, defaults, ordering and coordinate maps; independently audit mathematical source-to-import equivalence. Reuse adequate audited imports with explicit identity checks or charge new imports/corrections. Refuse unsupported syntax without dropping structure.
- [x] Obtain fresh pinned HiGHS and SCIP runs for the same admitted original formulation and intended request. Preserve full settings, executable/dependency/platform identities, inputs, outputs and usable original-coordinate primal/dual vectors. Record available basis, feasible-start or ray information and limitations. Use the documented row-preserving SCIP capture policy or separately justify and cost a changed mapping; do not overwrite historical failed captures.
- [x] Freeze numerical acceptance criteria before the new candidates. Independently check every original row and variable bound, multiplier signs, stationarity, objective sense/offset, primal/dual objectives and applicable status obligations without clipping. Keep approximate numerical candidates, exactly valid witnesses and missing evidence distinct. Status strings and external numerical agreement cannot replace original-model mathematics.
- [ ] Publish the complete example or precise negative result, reproduction instructions and all successful/failed/setup/corrected/escalated/discarded costs. Distinguish logical payload, encoded storage, observed process memory and actually enforced limits; missing measurements remain Unavailable. Stop before the next launch when an allowance is exhausted, with no automatic retry. **Partial:** publication and costs complete; stricter administrative timeout stopping was not met. Preserve the closed negative result without reopening or retrospectively repairing it.
- [x] Conclude whether one documented application with usable checked evidence from both references has been established. A positive complete-example result permits ticket 78's separate cohort investigation only. A negative or inconclusive result makes ticket 78 inapplicable for that attempt; it does not prove that every future application investigation must fail.
- [x] Preserve tickets 73–75's negative results, the parent specification, ADRs, historical obstructions and evidence, retained policy, provisional faer and experimental eta cap 8. Candidates remain untrusted offline evidence; any later constructor use must be explicit and separately costed. Keep LP-engine planning blocked and the older tickets now numbered 79–83 inapplicable. Authorize no owned constructor, adoption, production integration, bindings, integer search or whole-solver performance claim.

## Comments

### Published after ticket 75's negative result — 2026-11-20

Approved in conversation as proposal 82; published as 77 at the maintainer's
request. This authorizes a new focused investigation after ticket 76, not a
continuation, budget reset or retrospective repair of ticket 75's attempt.

### Implementation result — 2026-11-20

A distinct controlled investigation retained 13 admitted attempts, 38 units and
one failed DNS transfer, then closed without another evidence retry. Reused
inputs/imports/documents/wheels/runners and executable/native identities were
verified; both original imports independently re-audited. Ticket 75 remains
closed, including its unchecked post-limit HiGHS packet and historical charges.

Fresh STANDMPS HiGHS and row-preserving SCIP captures passed the frozen
original-coordinate approximate numerical checks; neither is an exact Optimal
witness. The formulation audit proves 358 common row identities and enumerates
108 added disjoint GUB equalities. It localizes one exact-decimal sign change
at BP15..T3 / ZP15T306, without claiming inequivalence from that failed identity
test. Raw STANDGUB is retained but no full marker conversion audit was established.
Corporate inputs and the paper-era coefficient file remain Unavailable.

The complete documented-formulation relationship is unresolved, so the complete
example gate is negative and ticket 78 is inapplicable for this attempt. Also
retain the administrative timeout/prose mismatch and approval-wait timing
discrepancy: no strict per-action compliance claim. Successful numerical packets
do not erase these limitations. Future investigations are not ruled out.

LP-engine planning remains blocked; 79–83 stay inapplicable. Retained policy,
provisional faer, eta cap 8, historical evidence, specification and ADRs remain
unchanged. No constructor/adoption/production/bindings/integer-search authority.
