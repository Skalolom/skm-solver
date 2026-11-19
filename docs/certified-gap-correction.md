# Certified-gap research boundary — ticket 67

The corrected research protocol is `rational-original-model-witness-v2`.
It publishes an optimality gap only when exact original-model checking proves
both a feasible primal upper bound and a valid dual lower bound. Both the
producer and the independent verifier omit uncertified objective differences.
The retained numerical architecture and blocked LP-engine planning gate are
unchanged. This is a reporting correction, not general certificate construction
or architectural adoption.

## Contract and public boundaries

For minimization, expand each original upper/lower row or variable side into
`g*x <= h`, retaining equalities with free multipliers. Nonnegative inequality
multipliers and `c + G^T*y = 0` prove `L = offset - h^T*y` is a lower bound.
An exactly feasible point proves `U = offset + c^T*x` is an upper bound.
Weak duality then gives `0 <= U - L`. A certified gap requires both proofs;
a candidate objective difference, even zero, establishes neither proof.

The producer is `scripts/certified_gap.py check FILE [--steps N]`.
The separate independent verifier is
`scripts/verify_certified_gap.py check FILE [--steps N]`.
The latter receives the original model, packet and the producer's `result`.
It decodes IEEE sign/exponent/significand bits independently, traverses original
row/variable sides directly and checks Lagrangian identities. It imports no
producer canonicalizer, arithmetic, acceptance logic or saved references.
Python integer/Fraction remains a shared trusted dependency, not an independent
arithmetic library.

Completed results bind the model and the **entire packet**, including revision,
mapping, confidence and any box declaration, through SHA-256; their version is
explicit. Only a v1 protocol identifier is migrated by the replay harness.
Wrong-protocol, stale-model, stale-revision and unsupported-mapping probes stay
invalid. Supplied binary64 values, witness values, original order, objective,
RHS, direction and declaration are unchanged by that migration.

| Result field | Publication requirement |
| --- | --- |
| `upper` | Exact original-model primal feasibility, except an Infeasible claim |
| `lower` | Optimal/Gap request and exact dual stationarity plus multiplier signs |
| `gap` | Optimal/Gap request and both requirements above |
| `status` | The requested exact certificate predicate succeeds; otherwise Inconclusive |
| `source_confidence` | Unknown stays Unavailable; valid Fixed is FixedConditional; valid Box is Unsupported |

Invalid/resource-limited checks publish no bounds or gap. Completed missing
bounds are explicit nulls. The independent verifier requires the complete
publication contract; it rejects invented gaps, omitted required fields,
changed diagnostics and stale result bindings. Its own output uses the same
bound/gap publication conditions.

A feasible primal and valid dual can prove a gap larger than the requested
limit. In that case the proven interval remains visible, but status is
Inconclusive because the requested tolerance was not established. Inconclusive
status, residuals, candidate differences and source-confidence diagnostics
provide no authority for irreversible LP/node decisions or bound promotion.
No production decision interface is added. Nominal proofs do not establish
whole-box confidence, even for zero radii or sampled corners.

## Frozen target and historical preservation

The final target is frozen separately in
[`certified-gap-correction-v3-frozen.json`](benchmarks/certified-gap-correction-v3-frozen.json).
It pins producer/verifier/runner/test source, all Rust sources and Cargo files,
the executable, pure standard-library sources, all standard-library native
extensions and their available linked-library closure. macOS kernel/build and
native link identities bind system libraries supplied only through the shared
cache. The freeze enumerates acceptance/status, confidence, arithmetic,
representations, transformations, mappings, configuration/declarations,
source/build, intended/supported domain and complete budgets.

The initial unexecuted v1 freeze and its runner snapshot remain intact. Review
expanded dependency binding; v2's partial replay and exact runner/verifier
snapshots remain intact too. That replay stopped when its harness incorrectly
assumed only `rounded-third` would change. The producer/verifier correctly
removed another infeasible candidate's zero gap. v3 corrects the affected-case
inventory, completes native dependency binding and suppresses raw candidate
bounds in the independent audit output as well. Neither earlier freeze nor
capture was repaired in place.

All pre-ticket-67 sources, freezes, policies, captures, failed launches,
unsuccessful constructions, one-third/subnormal counterexamples, ticket 66,
parent specification and ADRs are unchanged. Their hashes remain bound by the
new target. Historical `rational_witness.py`, `evaluate_replacement.py` and
`challenge_replacement.py` keep their original behavior for reproduction; new
construction investigations must explicitly choose the corrected v2 boundary.
The historical square-equality constructor has not been retrofitted.

## Affected-case inventory and replay

The captured inventory retains all 110 original requests, 30 additional
requests and 206 original declines, with all request/partner identities and the
original configuration/declaration/archive authorities. Each request retains
its matrix, RHS, numerical candidate, direction, caller limits, operation,
source-record digest and original result. Full session/configuration/declaration
identity remains in the pinned original archive authority, rather than being
reconstructed from a compact projection.

The replay includes 140 request records, 21 original decision controls, two
packetless singular refusals and 52 original public checker invocations.
Six packetless storage refusals and both singular attempts retain their failed
construction records without another construction attempt. Four additional
worked controls cover a zero Gap, missing both bounds, an unused extreme ray,
and malformed vector dimensions. Corrected-result corruptions exercise the
independent public verifier, including small-budget malformed vectors.

The exact affected reporting cases are:

| Original capture identity | Historical `gap` | Corrected `upper` / `gap` |
| --- | --- | --- |
| `control-small-primal-residual` | `0` | null / null |
| `probe-replay-small-primal-residual` | `0` | null / null |
| `probe-rounded-third` | `-1/54043195528445952` | null / null |
| `probe-wrong-denominator` | `-1/12` | null / null |

All four remain Inconclusive and retain their valid dual lower bounds. For
`min x; 3*x=1`, the rounded candidate's exact residual is `-2^-54` and its
objective difference is `-1/(3*2^54)`, not an optimality gap. For `x=1/4`, the
candidate difference is `-1/12`. These expectations follow from the original
scalar equations, independently of the producer's computation.

No operational case is affected. All Rust/numerical policy identities are
unchanged, and the new Python research boundary has no call path from retained
readiness, changing-basis lifecycle or whole-box handling. Both request
directions are included in the research replay; a new operational lifecycle
cycle is inapplicable. Forward `(0,1e-10]`, backward `[0,1e-12]`, tighter valid
limits, zero-backward/invalid-zero-forward rules and original-coordinate and
intermediate enclosures remain unchanged. Provisional faer 0.24.4,
experimental eta cap 8 and Unknown/Fixed/Box semantics remain unchanged.

## Resource and validation boundaries

Each new producer invocation has at most two million logical steps, 16,384-bit
stored rationals and 256 MiB logical payload. It charges new binding work too.
Independent verification reserves finite work before traversal and checks
vector dimensions first; rational arithmetic checks intermediate sizes.
Each public input is capped at 20 MiB. Public calls have 30-second deadlines.
One worker has a 600-second limit and sampled 1 GiB worker RSS stop, within a
1,800-second combined enclosing limit. Logical payload and sampled worker RSS
are not hard process-tree memory bounds.

v3 and the discarded v2 share at most 1,024 invocations and separately at most
2,048,000,000 producer logical steps and independent reserved steps. Rejected
independent invocations are conservatively charged their full allowance, not
zero. Successful/failed raw stdout/stderr, elapsed time and partial checkpoints
are retained before assertions. Exclusive run markers prevent overwrite and
retry through either supervisor or direct worker entry.

The failed v2 replay consumed 310 CLI calls and 3,257,810 producer logical
steps. Its enclosing time, sampled worker RSS, independent reservations and
unassigned time are separately retained. Its failed worker self-RSS is
unavailable. Earlier development/TDD checks, the unexecuted v1 setup and lost
historical measurements have unavailable aggregate costs; they are not zero,
and the correction does not repair them. Historical numerical construction,
proof, reference and failed-gate costs remain separate pinned ledgers.
No new construction, numerical solve, factorization or eta update is performed.

Reproduce the completed evidence without overwriting freezes:

```sh
python3 scripts/replay_certified_gap.py verify
python3 -m unittest discover -s scripts -p 'test_certified_gap.py'
cargo check --locked
```

The freeze/run commands refuse existing captures. Re-execution requires a
distinct reviewed freeze, with inherited attempts and costs retained.
The final validation record reports replay outcomes, costs, full-suite checks
and independent Standards/Spec reviews. No successor lifecycle/cost cycle,
production LP engine, bindings, integer search or whole-LP benchmark is started.
