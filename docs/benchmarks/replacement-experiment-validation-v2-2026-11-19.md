# Ticket 64 validation and review

Review base: `c74195cb5a7f137a7c8a41d1715e33a3927211d5`.
Implementation commit: `0fe0f7d` on `integrate/ticket-06-reliability`.
Proposal: `rational-original-model-witness-v1`; successful capture v2.
Freeze SHA-256: `6fb8b9d298e017a6dcb2f54929e2055d25340838f4b4aea335c8f2c412b69eb1`.
Evidence SHA-256: `3f8718b7667118cf3b65f8a865a8841c41df335e44ec1613ff08b0cc6a13e636`.

## Validation

- User confirmed the public experiment evidence-validator seam before tests
  were written. Red/green slices established mathematical packet validation,
  shared construction/checking budgets, retained inventory completeness and
  the integer/string JSON key association regression. Further corruption cases
  cover original bounds, model/mapping/revision identity, confidence, zero
  budgets, singular-construction status and erased elimination work.
- `python3 -m unittest discover -s scripts -p test_replacement_experiment.py`:
  eight tests pass.
- `python3 -m py_compile scripts/replacement_witness.py scripts/evaluate_replacement.py scripts/run_replacement_experiment.py`:
  pass. `cargo check --locked` also passed during implementation.
- `python3 scripts/evaluate_replacement.py evidence docs/benchmarks/replacement-experiment-v2.json.xz`:
  pass. Independently reconstructs all 140 actual request/partner associations,
  preserves all 206 original decline records, rechecks exact supplied-input
  references and all claimed LP statuses/bounds, reconstructs every constructor
  attempt and both inherited producer chains, and verifies cost conservation.
  Result: 134 exact Optimal constructed LP packets / six ResourceLimit;
  zero new supported basis answers; historical policy and planning unchanged.
- `cargo test --locked`: 113 passed, zero failed, in 14.36 seconds.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 212 discovered,
  134 executed and passed, 78 skipped by existing fixture/environment guards;
  zero failures, 135.322 seconds. These skips are not counted as successful
  historical corpus replays. The ticket-64 full evidence validator ran
  separately against its published artifact.
- `cargo fmt --check`: pass.
- `cargo clippy --all-targets --locked`: pass, with the pre-existing unused
  `SimplexResult::Infeasible` warning. No Rust solver code changed.
- `git diff --check`: pass for the implementation.

The initial v1 preflight failure, original runner, frozen identity, stderr,
sampled memory and enclosing cost remain published. Its worker stopped before
the first trial, with no witness trial budget spent. The corrected v2 freeze
pins those authorities and charges the failed setup time to the combined
enclosing allowance. Neither prior ticket-60 failures nor trial limits were
repaired or replenished. See the [report](../replacement-witness-experiment.md)
and [complete cost ledger](replacement-experiment-v2-cost.json).

The standalone verification above is an additional offline run, including
constructor/checker trace re-executions. Its elapsed time and RSS were not
measured and are Unavailable; it is not part of the reported experiment
performance sample. The published run separately records operational exact
steps, offline reference updates and offline checking-trace work. No new
numerical engine work is hidden in either validation path.

## Standards

No documented standards violations found in `c74195c...HEAD`. The changes
preserve glossary terminology and existing ADR decisions; Python exact
arithmetic remains an experimental witness/reference path, without adopting
it into the Rust optimization core.

One nonblocking judgement-call smell:

- **Duplicated policy values / Shotgun Surgery** — the runner embeds
  `construction_live_entries=262144, construction_scalar_bytes=4112`, duplicating
  `LIVE_ENTRIES` and `SCALAR_BYTES` in the constructor; verification repeats the
  entry cap. A future resource-policy change could update construction while
  leaving its declared identity stale. For a successor experiment, import the
  constructor's named constants into its identity metadata. Preserve this
  experiment's frozen sources and artifacts. This is a maintenance heuristic,
  not a documented-standard violation.

No other actionable standards findings. Tooling-enforced formatting and lint
matters were excluded.

## Spec

No substantive spec findings. The implementation preserves the frozen target,
all 140 request identities and 206 declines, independently checks actual
supplied-bit mathematics, charges both directional histories and failed setup
work, and clearly retains unavailable measurements and blocked adoption
obligations.

Standards: zero violations, one nonblocking duplication heuristic. Spec: zero
findings. Frozen sources remain unchanged after review; no review-driven
retuning or repeat experiment occurred.
