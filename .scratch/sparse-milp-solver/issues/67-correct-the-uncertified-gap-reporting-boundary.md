# 67: Correct the uncertified-gap reporting boundary

**What to build:** Give callers a separately frozen research result boundary that distinguishes an uncertified candidate objective difference from a certified optimality gap. Correct the producer and independent verifier together, preserve the original negative capture and demonstrate the corrected behavior through public verification boundaries before subsequent construction experiments rely on it.

**Blocked by:** None (can start immediately; ticket 66 is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-19.
See the [corrected research boundary](../../../docs/certified-gap-correction.md),
[distinct final freeze](../../../docs/benchmarks/certified-gap-correction-v3-frozen.json),
[replay](../../../docs/benchmarks/certified-gap-correction-v3.json.xz) and
[validation](../../../docs/benchmarks/certified-gap-correction-v3-validation-2026-11-19.md).

- [x] Start from ticket 66's retained-architecture disposition. Preserve the frozen `rounded-third` Inconclusive result and its negative field as historical evidence, alongside the original one-third/subnormal counterexamples and all unsuccessful captures.
- [x] Define the corrected result contract: a certified gap requires a feasible original-model primal upper bound and a valid original-model dual lower bound. Omit or explicitly label candidate objective differences when either obligation is missing. Inconclusive diagnostics cannot authorize irreversible LP/node decisions or be promoted into certified bounds.
- [x] Implement and independently verify the corrected producer/verifier boundary. Exercise infeasible rounded candidates, missing upper/lower bounds, positive/zero valid gaps, misleading residuals and stale model/revision/mapping/confidence bindings through public interfaces. Use independently justified expectations rather than copying the producer's computation.
- [x] Freeze a distinct corrected target before relying on its evidence. Enumerate changes across acceptance/status, confidence, arithmetic, representations, transformations, mappings, configuration/declarations, source/build, intended/supported domain and complete budgets. Bind source, executable, dependencies and platform; do not overwrite prior freezes or repair historical results in place.
- [x] Publish the exact affected-case inventory and replay after correction: affected successful/failed packets, original request/partner/basis/RHS/direction/configuration/declaration identities, decision controls and public corruption probes. Preserve all 110 original requests, 30 additional requests and 206 declines; replay affected retained readiness/lifecycle/whole-box cases in both directions if operational semantics change, otherwise demonstrate and record their non-impact.
- [x] Preserve supported basis forward 1e-10/backward 1e-12, tighter valid caller limits, valid zero backward/invalid zero forward and original-coordinate/intermediate bounds. Preserve Unknown nominal, Fixed-conditional and unproved Box semantics; nominal success or sampled corners supplies no whole-box theorem.
- [x] Charge correction verification, failed/discarded work and any new checking separately, with finite shared limits and explicit unavailable measurements. Publish reproducible comparisons and replay evidence; a reporting correction does not establish general certificate construction or repair earlier unavailable costs.
- [x] Leave ticket 66, the parent specification, ADRs and historical policies/evidence unchanged. Preserve provisional faer, experimental eta cap 8 and blocked LP-engine planning. This corrects a research interface; it adopts no architecture and starts no successor lifecycle/cost cycle, production engine, bindings, integer search or whole-LP benchmark.


## Comments

### Implementation completed — 2026-11-19

Add distinct v2 rational research producer and independent verifier CLIs.
Certified gap publication requires exact feasible original-model primal and
valid dual bounds; omit candidate differences from both public outputs.
Bind complete result/model/packet/confidence identities. Inconclusive status
and diagnostics authorize no irreversible LP/node decisions.

Freeze the corrected target separately with source/executable/dependency/native
library/platform pins. Preserve unexecuted v1 freeze and discarded v2 replay
with source snapshots, partial progress, raw outputs and costs; final v3 replay
completes 219 inventoried records and 420 CLI calls. Preserve all 110 original
requests, 30 additional requests, 206 declines, 21 controls, two singular
refusals and 52 original public probes. Four added worked controls and 14
corrected-result corruptions exercise public boundaries.

Exactly four records lose uncertified gaps: small-primal-residual control and
its public replay, rounded-third and wrong-denominator. All remain Inconclusive
with valid lower bounds. All other statuses/results retain their mathematical
meaning. Six packetless storage refusals and two singular refusals are preserved
without construction retry. Keep original negative one-third/subnormal evidence
and all failed/unavailable captures unchanged.

Successful/failed correction replays total 730 calls, 6,521,677 producer steps,
722,000,384 independently reserved steps and 47.987588668 enclosing seconds,
within finite shared limits. Charge later verification/tests/reviews separately;
retain explicit unavailable development/historical measurements. No complete
historical cost or general certificate-construction claim is established.

Public evidence verification, seven focused CLI tests, full Python suite
(224 tests, 78 configured skips), all 113 Rust tests, cargo check, formatting
and Clippy pass. Independent Standards and Spec reviews have zero unresolved
findings after corrections, recorded in validation.

No operational source/policy changes or affected readiness/lifecycle/whole-box
cases: retain both directional accuracy/confidence/original/intermediate bounds.
Ticket 66, parent spec, ADRs and historical evidence remain unchanged. Retain
provisional faer, experimental eta cap 8 and blocked LP-engine planning. No
architecture adopted and no successor operational cycle/production engine/
bindings/integer search/whole-LP benchmark started.
