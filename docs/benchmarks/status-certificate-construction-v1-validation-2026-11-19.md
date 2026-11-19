# Ticket 69 validation — 2026-11-19

Implementation starts at `f598dda14ea47864f18c23bf69d50c7318120f5d`, on
`integrate/ticket-06-reliability`. Research source commits are `82f0d88`,
`6851777` and `1bc28da`. The [proposal](../status-certificate-construction.md),
[results](../status-certificate-construction-results.md),
[freeze](status-certificate-construction-v1-frozen.json),
[capture](status-certificate-construction-v1.json) and
[journal](status-certificate-construction-v1-journal.jsonl) identify the exact
target. Freeze SHA-256:
`77bdac1fa4069e85ac4a3f0d23b216a35fe947162880011a7cc93fae576bb701`.

The user confirmed constructor and independent verifier boundaries for TDD.
Eleven focused tests use those boundaries, including public CLI round trips:
mixed original-side Farkas; constructed feasible start/ray; no-start refusal;
free equality signs/crossed bounds; nondyadic/subnormal/max; exact/one-short/
zero allowances; rebound witness corruption; tiny exact residual and inequality
sign rejection; confidence/adapters; singular-prefix/no-MILP authority; and
stale complete bindings. No tests reach into elimination internals.

## Validation commands

| Check | Result | Enclosing time |
| --- | --- | ---: |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | 246 tests; no failures/errors; 78 configured skips | 142.397238167 s |
| `cargo test --locked` | 113 passed | 14.041239583 s |
| `cargo fmt --check` | Passed | 0.162036708 s |
| `cargo clippy --all-targets --locked` | Passed; existing unused Infeasible variant warning | 0.115802167 s |
| `cargo check --locked` | Passed; same existing warning | 0.065328375 s |
| Compilation of three new executable Python modules | Passed | Aggregate Unavailable |
| Frozen public capture replay | Passed: 33 cases and 21 rejected corruptions | 1.002274750 s |

The [complete command outputs and timings](status-certificate-construction-v1-validation.json)
include all return codes. The full Python and Rust suites each ran once at the
end, after source corrections and the frozen capture. Earlier focused tests,
compilation and repeated typechecks are separate development work. There is
no Rust/Cargo/dependency/specification/ADR change.

Red tests first failed because the constructor/verifier did not exist. The
mixed-ray test subsequently failed under a 256-attempt search prefix; bounded
development probes found the witness at attempt 1,007, leading to the separately
declared pre-freeze 1,024-attempt cap. A later red regression reproduced the
independent verifier's inability to report a zero-budget unbound refusal; its
correction reports a resource diagnostic with no mathematical authority.
These are pre-freeze development changes, not repairs to frozen evidence.

## Standards

Final independent report: **No documented-standard breaches or actionable
baseline smells found.**

Reviewed source through `1bc28da`, result prose, freeze, capture, setup costs
and journal. Independent replay passed and confirmed all pinned source,
operational, authority and historical identities. Reported outcomes, work
reservations, timing, RSS, payload and rational-bit peaks agree with captured
evidence. The result preserves the research boundary and unresolved
availability/adoption gates.

The original source review flagged encoding before potentially failing budget
charges as a concern for the Spec axis. Correction `6851777` reserves encoding,
hashing and formatting before conversions, including failed inherited-checker
reservations. A finite separate control reservation covers refusal emission.
The reviewer confirmed the correction and found no new maintainability issue.
Independent normalization/validation paths remain deliberately separate.

The final Standards replay took 1.143908667 s, performed zero constructor calls
and 54 independent checks reserving 108M additional steps. This is separate
review work, not included in operational or setup replay costs. Aggregate
Standards review time is Unavailable.

## Spec

Final independent report: **0 unresolved findings.** No missing/partial
requirements, scope creep or incorrectly implemented requirements identified
in the completed source and frozen evidence.

Public replay reproduced source/executable/dependency/platform identities,
259 preserved historical files, journal associations and cost conservation.
It confirmed 12 Infeasible, 9 Unbounded, 5 Inconclusive, 4 Invalid and 3
ResourceLimit outcomes, plus all 21 corruption rejections. Original-side
references support signed/free-equality Farkas combinations, nonzero feasible
starts, exact improving rays and subnormal/nondyadic witnesses. Refusals
preserve rational existence versus bounded availability. Costs distinguish
construction, control, operational checking, setup/replay and unavailable
historical/development aggregates. Ticket 70 retains bounded reconciliation
without replenishment; retained architecture/confidence/planning boundaries
remain preserved.

The initial Spec finding reproduced an unrecorded child-launch `OSError`:
the journal reported zero calls while claiming a held allowance. Correction
`6851777` durably records input/script/allowance before launch and a LaunchError
terminal outcome. The reviewer reproduced start→launch→LaunchError→failed,
one attempted invocation and its full 2M reserved allowance, using temporary
artifacts. A serialization spy confirmed zero/one-short reservations do not
encode input. No historical capture was edited.

Separate Spec source work included two focused 11-test runs (0.358 s and
0.360 s), an initial offline 33-case/21-corruption check (941,083 constructor
steps, 0.145577583 s), and a corrected-source cohort check (11,098,248
constructor steps plus 2,112 control reservations, 0.142852083 s).
Its final frozen replay adds zero constructor calls and 54 independent checks,
reserving 108M additional steps. Overall Spec review wall time is Unavailable.

Review summary: Standards 0 unresolved findings (no worst issue); Spec 0
unresolved findings (no worst issue).

## Complete accounting boundaries

Operational capture: 33 constructor calls, 11,098,248 charged mathematical/
encoding steps plus 2,112 fixed control reservations; 4,004 basic-column
attempts, including 3,728 singular attempts; 21 final exact checks; and 54
independent calls reserving 54M steps. Every failed/discarded candidate, refusal
and corruption invocation remains associated with its input and allowance.
Start/ray phases share one work/search budget. No operational retry occurred.
Durable exclusive journals prevent failed/concurrent attempts acquiring a new
allowance under the same capture identity.

The [setup log](status-certificate-construction-v1-setup-cost.json) records
freeze 0.987514375 s, enclosing run command 4.107116083 s and setup replay
1.002274750 s. The run command includes identity setup; the inner demonstration
boundary is 3.114141916 s. Setup replay adds 54 checks reserving 108M steps.
The two final independent review replays add another 216M reserved steps.
Those fixed-evidence/offline checks never replenish operational construction
or search budgets and cannot turn a refusal into an available certificate.

Before the freeze, the parent's first 32-case preflight consumed 941,083
constructor steps and 0.140597291 s; a second 33-case/21-corruption preflight
consumed 941,083 constructor steps and 0.143471292 s (54 independent calls,
108M reserved checking steps). A four-cap development probe consumed 662,466
constructor steps; its aggregate time is Unavailable. Focused-test aggregate
logical work, other development time/failed work and complete inherited costs
remain Unavailable, not zero. No complete historical/development total is
claimed. Known failed tests and the initial launch-accounting reproduction are
retained here; original historical failures remain pinned in the manifest.

Logical payload (peak reservation 7,117,872 bytes), dense workspace slots,
bit length (peak 1,076), serialized artifacts and measured child high-water
RSS (25,100,288 bytes, macOS units) are distinct. Child process-lifetime RSS
includes identity/setup children. Hard instantaneous/process-tree memory,
backend fill and internal phase wall times are Unavailable. Operational CLI
and enclosing times include control overhead and rejected checking work.

The experiment resolves zero original declines and returns zero supported
basis answers. General sparse construction breadth, pinned external
differential evidence, whole-box confidence, transactional integration and
equivalent full-refactorization/eta costs remain unresolved. No architecture
adoption or successor lifecycle/cost cycle is authorized; planning remains
blocked, faer provisional and eta cap 8 experimental.
