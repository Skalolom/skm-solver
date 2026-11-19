# Ticket 67 validation — 2026-11-19

Review base: `ec30bfdef94bbdaef2d0f50fd7d4c344e9c5d408`.
Final freeze SHA-256:
`a3f5e86a0d0926a356ef10e0d4b5495925a43a947af869dfc13b0b8776160115`.
Final compressed evidence SHA-256:
`135c987843e1f7189a9bfbadd0c539cffeeb897746903c2cd0f18c1d4aa71eb6`.

## Behavior and evidence

The seven public producer/verifier CLI tests pass. TDD first reproduced the
negative `-1/54043195528445952` gap for an infeasible rounded third. A later
public assertion reproduced that same defect in the independent audit output;
both boundaries now return null gaps. Tests also cover exact positive/zero
gaps, tighter unmet gap limits, missing either/both bounds, multiplier signs,
misleading residuals, stale model/revision/mapping/confidence/result bindings,
omitted fields, exact/one-short budgets, Fixed/Box semantics, malformed vectors
under a small allowance and extreme unused ray/Gap fields.

The v3 replay completed 219 inventoried records and 420 CLI calls. It preserves
all 110 original requests, 30 additional requests and 206 original declines,
all original controls and refusals, and all 52 historical public invocations.
Four original reporting records lose uncertified gaps; all statuses stay
unchanged. Four new independently worked controls and 14 rejected corrected-
result corruptions are included. Both public outputs obey the corrected gap
boundary. No new supported basis answer, construction or numerical solve is
claimed.

`python3 scripts/replay_certified_gap.py verify` passes. This rechecks source,
executable, dependency, platform and historical hashes, all inventories and
cost associations, public-output mathematics and producer traces, plus
corruption refusal. Its separate measurement is retained in
[`certified-gap-correction-v3-verification.json`](certified-gap-correction-v3-verification.json):
8.184987083 seconds; maximum child RSS 521,682,944 bytes; 600-second timeout,
at most 512 new checks per verification, each with at most two million
producer steps or independent reserved steps. The verification is separate
from replay/failed/development work. Its child maximum is not aggregate tree
memory.

## Costs and unsuccessful work

| Capture | Calls | Producer steps | Independent reserved steps | Enclosing seconds | Sampled worker RSS bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| v2 discarded partial replay | 310 | 3,257,810 | 310,000,000 | 18.406267459 | 317,833,216 |
| v3 completed replay | 420 | 3,263,867 | 412,000,384 | 29.581321209 | 316,293,120 |
| Combined correction replays | 730 | 6,521,677 | 722,000,384 | 47.987588668 | No aggregate process-tree measurement |

Combined replay limits are 1,024 calls, 2,048,000,000 steps separately for
producer work and independent reservations, and 1,800 enclosing seconds.
Rejected independent calls consume their complete reserved allowance.
The v3 worker measured 28.602344000 seconds, including 10.781872332 producer
CLI seconds and 11.110559625 independent CLI seconds. Remaining worker time
covers hashing, inventory/decode, migration, logging, serialization and
compression. Worker peak RSS is 316,293,120 bytes. Units are logical steps,
reserved reference steps, nanoseconds or bytes as labelled, not interchangeable.

v1 is an unexecuted freeze retained with its runner source. It did not bind
Python dependency contents sufficiently. v2 expanded those pins, then failed
an over-specific harness expectation at `control-small-primal-residual` after
310 persisted invocations. Native coverage was also expanded from a subset to
all stdlib extension roots. The exact v2 runner/verifier sources, freeze,
exclusive start marker, raw stdout/stderr, checkpoints and supervisor attempt
are retained. v3 freezes the corrections, preserves all prior captures and
charges discarded work before completing the replay. There is no overwrite or
automatic retry of an existing target.

Development/TDD checks are additional work with unavailable aggregate time/RSS;
this includes the deliberately failing regressions, a decimal-guard fixture
failure and exploratory/pre-freeze checks. They are not zero and are not
included in replay totals. Failed v2 worker self-RSS, v1 setup time, older lost
launch totals, historical backend fill and complete aggregate inherited cost
remain unavailable. New pins/allowances do not repair those measurements.
The sandbox denied a read-only `ps` preflight; the same operation and replay
were authorized outside the sandbox for memory sampling. No frozen replay
failed due to that preflight.

## Validation commands

- Focused public CLI suite: seven tests passed.
- `cargo check --locked`: passed throughout implementation.
- `python3 -m py_compile` on the four new scripts: passed.
- `cargo test --locked`: 113 passed, zero failed.
- `cargo fmt --check`: passed.
- `cargo clippy --all-targets --locked`: passed; existing unused Infeasible
  variant warning only.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 224 tests,
  zero failures/errors, 78 configured skips; 143.164 test seconds.
  The enclosing measurement is 143.695732667 seconds, maximum child RSS
  2,301,575,168 bytes, under a separate 600-second deadline. This is a full
  historical test-suite measurement, not subject to or included in the
  correction replay's worker-RSS boundary. No hard/aggregate memory bound is
  claimed. The log and separate cost JSON are retained beside this record.

The full-suite commands have separate logs and a Python cost record; none of
these runs is credited as free captured replay work. Rust test execution reports
14.43 seconds; aggregate Rust/check/fmt/clippy time/RSS is unavailable, not zero.
The Python suite has a finite 224-method inventory; each public CLI test has
30-second child deadlines. Full-suite work is separate from both bounded
correction replays, the timed verification and read-only review checks.

## Standards

Independent review of the new code/documentation found no documented-standard
violations or actionable smells after fixes. Initial review found work-budget
validation after vector parsing and a worker no-overwrite bypass; both were
corrected before the final freeze. The final reviewer verified current source
hashes, all four corrected outputs, preserved failed invocations and exclusive
worker markers. Frozen historical duplication is intentional to preserve prior
evidence identities. No full-suite rerun was performed by the reviewer.

## Spec

Independent review checked ticket 67 and its retained disposition separately
from Standards. Review identified irrelevant ray/Gap arithmetic, a parent
integer formatting guard, and incomplete native dependency pins. These were
fixed before the final target. The v3 dependency pin covers all loaded native
modules, and all seven tests passed. Final evidence review found no unresolved requirements or scope creep. It
independently checked frozen-history hashes, freeze/evidence bindings, inventory
counts, preserved statuses, all four gap removals, 14 rejected corruptions, raw
invocation counts and ledger conservation. Read-only artifact/hash/conservation
check bodies took 1.214996 seconds, separately charged from replay costs; the
remaining review time is unavailable. No certificate replay or test suite was
rerun by that reviewer. Final findings: Standards zero; Spec zero.

## Preserved disposition

All pre-ticket-67 artifacts, source, ticket 66, parent specification and ADRs
are unchanged. No operational readiness/lifecycle/whole-box source changes;
no affected operational cases. Both directional research requests remain in
the inventory. Accuracy, confidence, original-coordinate/intermediate bounds,
faer provisional status and eta cap 8 experimental status are unchanged.
LP-engine planning remains blocked. No architectural adoption, successor
operational cycle, production engine, bindings, integer search or whole-LP
benchmark is authorized by this correction.
