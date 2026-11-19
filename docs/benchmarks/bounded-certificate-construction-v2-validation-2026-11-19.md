# Ticket 68 validation — 2026-11-19

Implementation starts at `8af6c5c` (ticket 67's corrected research boundary).
Code commits: `ded1550`, `4481701`, `b005f07`, `61462b7`. The final operational
research target is the [v2 freeze](bounded-certificate-construction-v2-frozen.json),
SHA-256 `ddcc3aeee0fc8f9e0407ef7765356273b3b4fe93ce1b98d2ce95b602176f4097`.
The [proposal](../bounded-certificate-construction.md) and
[results](../bounded-certificate-construction-results.md) give scope and limits.

## Validation commands

| Check | Result | Enclosing time |
| --- | --- | ---: |
| Python full suite | 235 tests, no failures/errors, 78 configured skips; includes 11 new public-boundary tests | 141.885946292 s |
| `cargo test --locked` | 113 passed | 14.162237541 s |
| `cargo fmt --check` | Passed | 0.161545667 s |
| `cargo clippy --all-targets --locked` | Passed; existing unused Infeasible variant warning | 0.115522292 s |
| `cargo check --locked` | Passed earlier, existing warning; separate aggregate timing unavailable | Unavailable |
| Python compilation of new modules | Passed | Aggregate unavailable |
| Final frozen capture verification | Passed; 29 cases, 10 corruptions rejected | 0.998078083 s |

The [full command outputs and timings](bounded-certificate-construction-v2-validation.json)
record each return code with a 300-second per-command timeout. The Rust source
and dependencies are unchanged. Tests were run once as a complete suite after
source review/corrections and the frozen capture. Earlier focused checks are
separate development work, not repeatedly counted as full-suite evidence.

The final producer uses one request allowance across numerical search,
reconstruction, discarded candidates and corrected ticket-67 checking. Eleven
focused tests exercise mixed bounds, signed zero, positive-gap/max restoration,
infeasible primal hints, exact/one-short budgets, stale bindings, rebound free
stationarity, subnormal/degenerate/near-singular controls, public CLI round trip,
unsupported adapters, discarded reconstruction and isolated Box payload guards.
Red tests reproduced signed-zero miscount, refusal-verifier handling, and Box
reservation omission before their respective corrections.

## Standards

Final independent report: **0 unresolved documented-standard findings; 0
material maintainability smells.** All eight source, 52 operational and 252
historical file hashes match the v2 freeze. All 68 journal associations and the
terminal capture binding match. Outcome, step, time, RSS and storage reporting
matches the capture. No Rust/Cargo/specification/ADR change appears.

The original review found Box coefficient storage omitted from the composed
reservation. The fix includes coefficients and the full active-index/x/y
candidate storage before allocation; the final eight-variable regression
admits empty coefficient declarations and refuses 192 coefficient radii.
The reviewer independently reproduced that paired outcome. Aggregate Standards
review time/logical work is Unavailable and is not included in capture costs.

## Spec

Final independent report: **0 unresolved Spec findings.** Accepted math derives
exact original-side primal/dual bounds, restores max objectives and preserves
confidence authority correctly. No imported exact candidate answers, false
certificate authority or retained-architecture discrepancy was found.

Three initial source findings were corrected before v1 freeze: bounded verifier
reading, complete composed storage, and exclusive single-attempt journal
acquisition. The n=12-to-n=8 regression refinement produced the distinct v2
freeze; v1 was unexecuted, with its source snapshot retained. Final evidence
review caught a prose multiplier sign error: f equality uses +1/3, as the
frozen packet already did. The result prose was corrected; no source or packet
changed and no new operational replay was needed for this textual correction.
The reviewer confirmed the correction and final count zero.

Independent review ran a fresh frozen verifier: 1.391474084 seconds, 39
independent checks with 78M reserved steps, zero construction calls. This is
separate new review work, not free run work or included in the 39M capture
reservation. Other review/development aggregate work remains Unavailable.

## Cost conservation and limitations

Frozen operational work: 29 construction calls, 251,159 logical steps,
358 active-set combinations, 397 numerical solve attempts, 19 exact
reconstructions, and 39 independent calls reserving 39M steps. Includes the
failed/discarded candidates, all operational refusals and all ten corruptions.
Complete raw input/stdout/stderr/timing records are retained. No automatic retry
or allowance replenishment occurred. The exclusive journal prevents concurrent
starts from acquiring another cohort allowance.

The v2 freeze setup (0.990163625 s), post-capture verification (0.998078083 s,
39 calls reserving 78M steps), final suite and independent review are separately
recorded. An earlier bounded development preflight of 27 cases measured
0.042424417 s/208,245 construction steps before the storage corrections;
additional development passes were not globally timed/metered. Aggregate
first-freeze/development/review and inherited unavailable costs remain
Unavailable, not zero. V1 consumed zero operational trial/candidate allowance;
its identity setup did consume unmeasured work. Historical failed/unavailable
captures remain pinned. No complete historical/development-cost total is claimed.

Backend fill is unavailable/no backend invoked. Dense workspace and logical
payload are reservations, distinct from artifact size and measured process
high-water RSS. Hard instantaneous or process-tree memory and internal
per-phase wall times are unavailable. Scoped operational CLI and enclosing
costs are complete within their declared start/end boundaries.

There are 12 nonzero Optimal and two positive Gap cases, but no general sparse
construction coverage, pinned external differential evidence, supported basis
answers, original decline resolutions, whole-box confidence, transactional
integration or equivalent eta/full-refactorization lifecycle cost study.
These remain explicit obligations for tickets 69–72 and any later architectural
decision. Preserve ticket 66, provisional faer, experimental eta cap 8 and blocked
LP-engine planning; this work creates no production integration or adoption.
