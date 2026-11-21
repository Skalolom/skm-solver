# Validation isolation — ticket 90

`capture_qualified_work.py` now requires `--investigation STORE`. It queries that
store's normal admission/deadline controller and puts the worker's
`QUALIFIED_EVAL_JOURNAL` inside that store. There is no historical-store default.
The wrapper still requires exactly one live administrative reservation, refuses
closed/stopped stores, bounds work by both reservation deadlines, preserves
partial captures and kills its original worker process group on interruption.
Its receipt now identifies the investigation as well as the admission ordinal.
Completion remains the admitting operator's responsibility; the wrapper does not
refund a reservation or turn interruption into success.

Example for an already admitted, fresh synthetic store:

```sh
python3 scripts/capture_qualified_work.py /private/tmp/my-fixture/worker \
  --investigation /private/tmp/my-fixture/investigation --seconds 20 \
  -- python3 -u -c 'import time; print("checkpoint", flush=True); time.sleep(15)'
```

The public regression creates and admits its own synthetic investigation. It
waits for actual checkpoint output before sending SIGTERM, checks the receipt,
direct-child disappearance, local invocation journal, investigation UUID and
unchanged action/unit/failure charges after interrupted completion. Four other
cases refuse before worker/capture launch: omitted explicit store, absent ledger,
absent reservation and a closed synthetic admission. No historical controller
is called by these tests.

## Reproduce

From the repository root:

```sh
QUALIFIED_PAUSE_FIXTURE_OUTPUT=/private/tmp/pause-fixtures \
  python3 -m unittest discover -s scripts -p test_qualified_pause.py -v
INVESTIGATION_FIXTURE_OUTPUT=/private/tmp/full-investigation \
WORKFLOW_FIXTURE_OUTPUT=/private/tmp/full-workflow \
QUALIFIED_PAUSE_FIXTURE_OUTPUT=/private/tmp/full-pause \
PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest discover -s scripts -p 'test_*.py' -v
uvx --offline ty check scripts/capture_qualified_work.py scripts/test_qualified_pause.py
```

Declare/admit the enclosing validation work before these commands when using
the investigation workflow. Actual cancellation requires permission to signal
the owned process group. The first two fixture-output parents must be new for
the existing controller suites. The pause fixtures allocate a unique directory
per test even when their parent is shared by repeated or concurrent runs. With
no pause-output variable, only the test-owned temporary directory is removed.
With it, plans, CLI receipts, captures, journals and final ledgers are retained;
the owned wrapper is terminated/reaped and its synthetic store closed during
cleanup. Failed assertions still retain their diagnostics. No historical bytes
are restored as part of isolation.

The retained session's `reproduce.py` builds an independently created synthetic
closed store with a pending one-second administrative admission. It relocates
only hash-pinned original wrapper's store/controller paths, waits for expiry and calls
the original admission logic. The saved nonzero refusal and before/after hashes
show that a status query can mutate even a closed ledger through lazy deadline
observation. It never calls the original historical investigation. The separate
test-first failure shows the old wrapper rejecting the new explicit-store CLI.
From the repository root, after extracting the session archive into its recorded
`.scratch/sparse-milp-solver/ticket90/` location, replay into a fresh directory:

```sh
python3 .scratch/sparse-milp-solver/ticket90/reproduce.py /private/tmp/closed-replay-new
```

The retained original source hash is asserted before relocation. Existing replay
output directories are refused; prior failed/diagnostic artifacts stay intact.

## Protection and scope

The validation snapshot hashes original regular files under `docs/benchmarks/`
and pre-existing `.scratch/sparse-milp-solver/ticket*/` directories, excluding
this new ticket's session. Size/SHA-256 comparisons read bytes directly, without
controller calls. They cover the historical SQLite files and ticket 88's failed
suite, diagnostic mutation and restored-byte evidence. The evidence archive
contains the exact manifest and command captures.

This demonstrates unchanged original bytes for the recorded local validation
intervals. It is not filesystem write prevention, a guarantee for arbitrary
future tests, an adversarial sandbox, inode/metadata preservation or a universal
process-tree memory/containment bound. Original-group cleanup is demonstrated
for the ordinary synthetic direct child; detached/remote work and wrapper
SIGKILL retain the existing controller's limitations.

No application/benchmark solve is admitted. Ticket 88's original failed suite
and inconclusive disposition, earlier closed evidence/charges, parent spec,
ADRs, operational policy, provisional `faer` and eta cap 8 remain unchanged.
LP-engine planning stays blocked; historical tickets 93–100 remain inapplicable.
No constructor, adoption, integration, bindings, integer search or competitiveness
claim follows. See [the validation record](benchmarks/validation-isolation-v1/validation.md)
for all failed/corrected checks, independent review, costs and closure limits.
