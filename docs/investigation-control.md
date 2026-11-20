# Investigation admission workflow — ticket 76

This is a demonstrated prerequisite for a future evidence investigation. It
does not reopen ticket 75, supply application evidence or alter any solver
gate. Use `scripts/investigation_control.py` to admit a **predeclared finite
sequence of evidence work**, with a shared ledger and validated dependencies.
The implementation uses Python's standard library and POSIX process groups.

For new stores, see the [ticket-79 timing contract](administrative-action-deadlines.md).
It adds reservation-to-completion deadlines and a latched stop after overdue
administrative work. The ticket-76 captures below retain their original contract.

## Reproduce the controlled workflow

From the repository root, choose new output directories:

```sh
python3 scripts/demonstrate_investigation_control.py /private/tmp/investigation-demo
INVESTIGATION_FIXTURE_OUTPUT=/private/tmp/investigation-fixtures \
  python3 -m unittest discover -s scripts -p test_investigation_control.py -v
cat /private/tmp/investigation-demo/final-ledger.json
```

The demonstration generates its entire declaration before admission, then
calls the public CLI. It covers discovery, acquisition, setup, import,
independent audit, reference work, independent checking and publication using
**synthetic controls only**. Its first acquisition has empty output; its first
import fails; its first checker exits zero but reports an unusable candidate.
Dependent audit/publication requests are refused. Corrected and repeated work
is charged. The final ledger retains 12 admitted attempts, including three
failures, and refuses a thirteenth attempt before closing. It records retained,
discarded, corrected and escalated dispositions without changing charges.
Neither the synthetic audit nor the synthetic candidate has numerical authority.

The CLI tests additionally cover the ticket-75 failure-then-launch pattern
within one sequence, failed extraction followed by a missing-output search,
simultaneous reservations and unique ordinals, pending and failed prerequisites,
action/unit ceilings, timeouts, interruption, stale outputs, capture collisions,
and refusal to reuse a closed directory. Set `INVESTIGATION_FIXTURE_OUTPUT`
to preserve each fixture's plan, CLI receipts, database, captures and final
ledger; without it, tests use temporary directories. The fixture output must
be new. No reference-solver internals, application inputs or network calls are
used by these controls.

## Declaration and identity

`init STORE PLAN.json` exclusively creates a new store. The database records a
UUID, a canonical declaration and its SHA-256 identity. The declaration contains
exactly `name`, `limits` and `actions`. `limits` must contain positive finite
`max_actions`, `max_failures`, `max_units` and `wall_seconds`; the first three
are integers. Unsupported ceilings are rejected rather than silently ignored.
The original plan file is not reread by subsequent commands. There is no edit,
reset, replenish or reopen command. The database is local trusted bookkeeping,
not a tamper-proof store or a sandbox against a malicious command.

Each action declares:

- Unique `id`, `stage` (`discovery`, `acquisition`, `setup`, `import`,
  `reference`, `checking` or `publication`) and earlier `depends_on` action IDs.
- Positive integer `units`, the predeclared accounting weight of one attempt,
  and a positive finite `timeout_seconds`.
- An argv `command`, without an implicit shell, and nonempty output `checks`.
  Optional `mode` defaults to `subprocess`.

Checks name `stdout` or a relative file in `STORE/work`. `kind=nonempty` requires
a nonempty file; `kind=json` additionally requires a nonempty `equals` mapping
of exact top-level fields. JSON boolean `true` is distinct from integer `1`.
For a checker, declare the actual acceptance field, for example
`{"source":"stdout","kind":"json","equals":{"usable_approximate_optimal_candidate":true}}`.
Exit zero alone is insufficient for this contract. A deliberately exit-only
setup action must explicitly declare `{"source":"stdout","kind":"exit"}`.
These contracts validate the declared workflow outcome; they do not replace
the mathematical authority or correctness of the admitted independent checker.

Checked work files have exclusive declared ownership: the plan rejects output
paths shared across actions, including case/Unicode aliases and overlapping
ancestor paths. Checked work files must be absent before launch. Corrected actions must declare
fresh outputs and commands in the original plan. The runner never deletes or
overwrites old outputs to make a retry succeed. A retry of an action with only
stdout validation can reuse its ID; every admitted retry receives a new global
attempt ordinal and separate captures. Unexpected scope requires an explicit
new declaration and investigation, with the old costs retained; this tool does
not authorize another investigation or permit calling it the old investigation.

## Public CLI and accounting

```sh
python3 scripts/investigation_control.py init STORE PLAN.json
python3 scripts/investigation_control.py run STORE ACTION
python3 scripts/investigation_control.py sequence STORE FIRST SECOND THIRD
python3 scripts/investigation_control.py status STORE
python3 scripts/investigation_control.py disposition STORE 1 \
  --value discarded --note 'capture retained, result unused'
python3 scripts/investigation_control.py close STORE --disposition 'negative bounded attempt'
```

`run` and each item in `sequence` acquire a SQLite write transaction, check all
shared ceilings and dependencies, and commit the full reservation **before**
launch. The runner rechecks stop conditions and pins the exact prerequisite
attempts at launch. The latest attempt of every prerequisite must have completed
with a validated success; pending, failed, timed-out or interrupted prerequisites
block launch. A sequence submits each action only after its preceding call
finishes. Independent concurrent CLI calls share the same transactional ledger.
Duplicate in-flight action IDs are refused; independent actions can overlap.

Every admitted attempt permanently consumes one action and its full declared
units, regardless of success, failure, correction, discard, escalation or
interruption. A pending attempt also reserves one possible failure slot.
Success releases that provisional failure slot, **not its spent action or unit
charges**. Every terminal outcome other than success consumes a failure slot.
This conservative reservation prevents concurrent pending actions from
oversubscribing a failure allowance. Refused requests launch nothing, reserve
nothing and receive their own ordered refusal event. They are distinct from
admitted-but-failed launch attempts, which remain charged.

Attempt ordinals and ordered events are allocated transactionally, never from
the length or maximum ordinal of an independently appended log. Each attempt
records reservation, start, PID, completion, exit status, output validation and
disposition. Captures use exclusive-create ordinal paths. Completion is
single-use. Disposition changes append events and cannot turn a failure into
success, remove an attempt or change an allowance. Final snapshots are available
as JSON through `status`; the SQLite ledger is the live authoritative store.

## Administrative admission

Unmediated tools such as interactive web search and permission escalation
cannot be controlled by this subprocess wrapper. Declare those actions with
`mode=administrative`, `command=null` and `checks=[]`. Before using the tool:

```sh
python3 scripts/investigation_control.py admit STORE DISCOVERY \
  --note 'external source query reserved before starting'
# The operator performs the declared external action and retains its receipts.
python3 scripts/investigation_control.py complete STORE 1 \
  --outcome failed --note 'HTTP response was empty; original receipt retained'
```

`admit` applies the same ceilings, identity and dependency checks and holds the
reservation pending. `complete` accepts only pending administrative attempts,
requires a note and records a single operator-attested `succeeded`, `failed` or
`interrupted` outcome. Actual external start, duration, output semantics, memory,
and stopping are administrative obligations, not automatically observed or
enforced. Keep raw external receipts with the investigation. Expired or closed
administrative work cannot be completed as successful. An escalated continuation
or corrected external retry requires a new admission; disposition labels do not
provide permission or additional allowance. A process action cannot be completed
manually through this interface.

## Cancellation and demonstrated limits

Subprocesses start in a new process group with stdout/stderr written directly
to captures. Their duration is bounded by the smaller of the action timeout and
the remaining investigation deadline, using a monotonic timer and a short
polling loop. Admission uses both persisted wall and monotonic deadlines; a
clock/boot epoch shift larger than one second fails closed. Treat stores as
local, same-machine, same-boot sessions. No claim of distributed coordination,
clock-tampering resistance or real-time OS scheduling is made.

On timeout, SIGINT, SIGTERM or observed investigation closure, the runner sends
SIGKILL to the original process group, waits for its direct child, keeps partial
captures and records timeout/interruption. Group cleanup also occurs when a
leader exits with ordinary descendants still running. The tests demonstrate
ordinary descendant cancellation on this POSIX host. They do not demonstrate
containment of processes that detach into another session, remote jobs,
uninterruptible kernel operations, or a universal platform implementation.
Closing a store refuses all new admissions; running wrappers observe closure
and cancel their groups. A new wrapper checks closure again before launch.

SIGKILL of the wrapper, a crash or machine loss can prevent a completion event
and leave children running. The SIGKILL fixture performs explicit operator
cleanup of its still-known original child group. Its pending reservation stays
fully charged even after that cleanup and closure. There is no automatic stale
PID killing or recovery/refund command. Record an interrupted disposition and
operator receipts; `status` continues to show the unresolved pending state.

Action and declared-unit limits are enforced **admission accounting**, not CPU,
memory, output-byte or mathematical-operation limits. Output storage and
validator memory are not hard bounded here. Large/hostile outputs and detached
children require separately declared operating-system controls; this narrow
workflow supplies no universal hard process-memory control. Actual external
storage/encoding/build/solver work must be represented by declared actions and
weights, with its observed costs recorded separately. No measurement may be
inferred from a weight.

## Validation costs and retained scope

[The validation capture](benchmarks/investigation-control-v1/validation.json)
records command-level elapsed time, CPU accounting, OS child RSS observations,
full stdout/stderr and scoped encoded storage. The demonstration has its own
[cost receipt](benchmarks/investigation-control-v1/demo/cost.json) and
[final ledger](benchmarks/investigation-control-v1/demo/final-ledger.json).
Logical admitted actions/units, encoded regular-file bytes and observed RSS are
reported separately. Simultaneous process-tree peak memory, hard memory limits,
and complete authoring/review costs remain **Unavailable**. Nested CLI timings
are included within the demonstration's enclosing time, not added to it.
Earlier test-first failures and measurement exclusions are listed in validation
notes; successful final checks do not erase those iterations.

Ticket 75's negative result, post-limit worker, duplicate historical ordinals,
failed attempts, inputs, captures and costs remain unchanged and unevaluated.
Tickets 73–74, the parent specification, ADRs, retained policy, provisional
`faer` and experimental eta cap 8 are preserved. LP-engine planning stays
blocked. This tooling grants no owned-constructor, adoption, production,
binding, integer-search or whole-solver performance authority.
