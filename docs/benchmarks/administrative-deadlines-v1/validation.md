# Ticket 79 tooling validation

Scope: synthetic investigation-control CLI fixtures, development, checking and
publication only. No new application investigation, input acquisition, import,
reference-solver run or mathematical evidence evaluation was launched.

The [frozen validation declaration](plan.json) sets finite allowances before
fixture launches. Development/check runs consume the same attempt's remaining
allowances, including the expected failing test and denied type-check launch.
Read-only exploration and authoring are part of the elapsed allowance, but
their individual CPU/RSS are Unavailable. The administrative three-hour elapsed
limit starts at the initial task commentary; its exact UTC timestamp is
Unavailable. The first retained test receipt provides a lower measured bound.
The initial "100 synthetic workflow launches" allowance counts admitted
synthetic attempts, not refusal/status CLI calls; development/check processes
have their separate 60-launch ceiling. Storage's 32 MiB cap applies to new
retained tooling artifacts. These outer allowances are administratively tracked,
not enforcement claims about every process in the workspace.

## Behavioral results

- The first red test accepted late success on the original implementation.
  Its [failure capture](red-late.stderr) is retained. The correction makes that
  same public CLI scenario pass.
- Review identified a second completion-clock race. The boundary regression
  [failed before the fix](red-completion-boundary.stderr) and
  [passed afterward](green-completion-boundary.stderr), using the real CLI with
  only the OS wall-clock boundary controlled. A completion timestamp past its
  deadline cannot remain successful or authorize publication. The stop remains
  latched after the fixture clock returns to normal.
- `test_administrative_deadline_late_success_stops_all_launches` retains the
  original reservation, capped deadlines, late receipt and three charged units.
  Its dependent marker writer, independent next action and escalated retry are
  refused; the ledger retains one `timed_out` attempt despite spare allowances.
- `test_administrative_deadline_pending_approval_blocks_publication_and_retry`
  first observes expiry through publication admission. Declaration/hash stay
  unchanged. Repeated status does not duplicate expiry events, disposition does
  not refund charges, and late failure is retained without granting success.
- `test_administrative_deadline_shared_wait_and_timely_path` crosses the shared
  deadline during approval wait and refuses completion success/publication. A
  separate timely identity admits review, records success and runs publication.
- `test_administrative_deadline_conflicting_declarations_are_rejected` rejects
  competing timeout/wait fields and an unsupported work-only contract before
  creating any store or starting any child.
- The original ticket-76 demonstration script is rerun in a **new** output store;
  its historical demonstration files are unchanged. It retains 12 admitted
  attempts, three failures and all charges.
- [Compatibility checking](check_legacy.py) exercises the legacy CLI's original
  schema in a separate synthetic store. Current commands preserve legacy
  semantics, without silently declaring it v2 compliant. A read-only status of
  ticket 77's historical ledger verifies the SHA-256 stays unchanged; see
  [the compatibility receipt](historical-compatibility.json). No historical
  numerical computation is rerun.

Final command results and measured scoped costs are recorded in
[checks.jsonl](checks.jsonl); stdout/stderr are retained beside that file.
The offline type checker initially could not access its existing uv cache in
the sandbox. That failed launch is charged and retained; the separately
approved offline invocation passed. No dependency download was needed.

Independent precommit Standards and Spec reviews used the task's starting
commit `9f94dc122594508a1129e47d8e373d9c7fda6372` and only the scoped staged
change. Standards reported one optional naming smell: the deadline observer now
writes outcomes and should say so. It was renamed
`observe_deadlines_and_snapshot`; follow-up review found no remaining actionable
standards issues or ADR conflicts. Spec reported the completion-clock race;
the regression and fix resolved it, with no additional findings or scope creep.
Neither reviewer edited files, launched tests or performed evidence work.

Final validation passed: Python ran **289 tests**, with **211 passed and 78
existing evidence-dependent skips**, no failures. Rust passed **113 tests**;
`cargo check`, formatting, Clippy and final offline Python type checking passed.
Rust retains its existing unused `Infeasible` warning. The pre-review Python
suite also passed 288 tests (78 skips); the full rerun was necessary after the
review fix and new regression. Both runs remain charged.

The [cost inventory](cost.json) accounts for **17 measured development/check
launches**, **3 failed checks** (two expected red tests and the sandbox-denied
type check), **79 synthetic admissions** and **97 charged units** across all
retained and earlier temporary development fixtures. Retained stores contain
71 attempts and 83 units. The eight earlier temporary development attempts
and 14 units are reconstructed from the retained commands and test scenarios;
their temporary ledgers are **Unavailable**, not silently zero-cost or restored
as new evidence. All final demonstration attempts and receipts are retained.
Three failed authoring patch-context operations changed no files; their CPU/RSS
are Unavailable and are additional to the three measured failed checks.

Measured enclosing command durations sum to 337.160 seconds (some commands
overlapped), with 317.740 user CPU seconds and 15.216 system CPU seconds. The
largest observed completed-child RSS was 2,410,168,320 bytes during the broad
Python suite. This is neither a simultaneous-tree peak nor an enforced limit.
Capture storage is about 1.7 MB, below the 32 MiB administrative ceiling; exact
regular-file bytes and hashes at publication are in `cost.json`, excluding that
report itself. Complete task elapsed/authoring/review resource costs remain
Unavailable. Validation ended at 12:13:34 UTC, about 688 seconds after the
recorded declaration, within the three-hour administrative allowance. File
inspection/editing, review, Git publication and summary generation are
administrative operations outside the measured command-launch count; they admit
no synthetic work and remain covered by the elapsed/storage ceilings.

## Reproduction

Run the focused fixtures as described in
[the timing contract](../../administrative-action-deadlines.md). For the full
regressions, use a new output directory:

```sh
INVESTIGATION_FIXTURE_OUTPUT=/private/tmp/ticket79-all-fixtures \
  python3 -m unittest discover -s scripts -p 'test_*.py' -v
python3 scripts/demonstrate_investigation_control.py /private/tmp/ticket79-original-demo
uvx --offline ty check scripts/investigation_control.py scripts/test_investigation_control.py
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --locked --all-targets
```

`check_legacy.py` is a retained validation driver with exclusive synthetic output
paths; do not rerun it over this record. To repeat it, copy it to a fresh
equivalently rooted validation directory and extract the old CLI with
`git show 9f94dc122594508a1129e47d8e373d9c7fda6372:scripts/investigation_control.py`
to `/private/tmp/ticket79-legacy.py`. Its embedded historical read uses the
original repository's ticket-77 path.

## Cost interpretation and scope preservation

Command elapsed times enclose their nested CLI/test work; nested receipts are
not added again. Child user/system CPU and OS-reported completed-child maximum
RSS are observations, not enforced memory caps or simultaneous process-tree
memory. Logical admitted attempts and declared units are bookkeeping quantities,
not bytes or CPU. Encoded storage counts regular file contents separately from
logical application payload (Unavailable for synthetic fixtures), filesystem
allocation and SQLite internal logical content.

Complete authoring/review CPU and memory, simultaneous process-tree peak memory,
hard external-tool memory limits, and universal external-tool stopping remain
Unavailable. Approval waits count even when no tool starts. The observed CLI
enforcement covers mediated admission, deadlines, outcome/dependency handling
and original process groups; unmediated external stopping and receipt truth
remain administrative obligations. There is no background watchdog.

Tickets 73–75's negative results, ticket 76's original demonstration, tickets
77–78's closed dispositions, historical evidence/charges, specification and ADRs
are preserved. The operational policy, provisional faer and eta cap 8 remain.
LP-engine planning stays blocked and older tickets 82–86 remain inapplicable.
No constructor, adoption, production integration, bindings, integer search,
application-evidence investigation or whole-solver competitiveness is authorized.
