# Ticket 66 validation and independent review

Review base: task-start HEAD `53eda63` on `integrate/ticket-06-reliability`.
Scope: ticket 66, the replacement architectural disposition, authority/replay
inventory and this validation record. Pre-existing staged/untracked files are
excluded. No frozen source, operational policy, parent specification, ADR or
historical evidence changes.

Both reviews used fresh-context sub-agents and the staged precommit adaptation
`git diff --cached 53eda63 -- <the four scoped paths>`; the base resolves to
`53eda63c4bedcaa0a4e5945aaa88cd8c0a664140` and the scoped diff is nonempty.
The commit list since the base is empty at review time. The proposed task-start
base was presented for user preference and used after no alternative was
supplied. Both reviewers also checked the final reproduction/validation
supplement. The originating spec is the local ticket-66 file.

## Validation

- `cargo check --locked --all-targets`: pass.
- `python3 -B -m unittest discover -s scripts -p test_replacement_experiment.py`:
  eight passed, 0.852 seconds.
- `python3 -B -m unittest discover -s scripts -p test_replacement_challenge.py`:
  five passed, 5.338 seconds.
- `python3 -B scripts/challenge_replacement.py audit /private/tmp/ticket66-verification-20261119.json`:
  pass under the original independent freeze. All fields match the published
  independent capture except measured `elapsed_before_output_ns` and individual
  public-probe `enclosing_ns`. This includes all original request/partner and
  decline associations, 134 valid Optimal conclusions, six reservation refusals,
  114 Accurate / 26 Inaccurate original candidates, 21 controls, two singular
  refusals, 52 public invocations and inherited/new cost accounting.
- Current-workspace ticket-64 producer evidence validator stops at its exact
  frozen-source-set check: ticket 65 added `challenge_replacement.py` and
  `test_replacement_challenge.py`, which were absent from ticket 64's all-Python
  source inventory. All originally pinned files still match. This is the
  already disclosed source-set distinction, not a changed producer target.
- Exact frozen-source-set replay: pass. Copy each hash-verified ticket-64 source
  into a temporary snapshot, link unchanged `docs`, `.scratch` and `target`
  authorities, and run its public evidence validator there. No files are removed
  from the current workspace and no freeze is modified. Output retained locally
  at `/private/tmp/ticket66-frozen64-validator.txt`; the disposition publishes
  the snapshot procedure. The replay checks original-model mathematics,
  construction/checking traces, actual input associations and cost conservation.
- `cargo test --locked`: 113 passed, zero failed, 13.91 seconds.
- `python3 -B -m unittest discover -s scripts -p 'test_*.py'`: 217 discovered,
  139 passed, 78 existing fixture/environment skips, zero failures, 141.892
  seconds. Skips do not count as successful historical replays; actual-input
  producer and independent audits ran separately as described above.
- `cargo fmt --check`: pass.
- `cargo clippy --locked --all-targets`: pass with the pre-existing unused
  `SimplexResult::Infeasible` warning.
- Authority inventory: all 208 pins match; 140 request/partner links match their
  exact experiment and independent record offsets; all 110 planned / 30
  additional / 206 decline inventories match both captures; 21 controls and
  52 public invocations remain explicit. Final/challenged and retained-target
  changes and affected operational lists are empty.
- Publication links and scoped staged `git diff --check`: pass.

The independent audit is a new offline verification without supervisor RSS
sampling. Its aggregate time/memory and development/review cost are Unavailable;
it is not a frozen performance sample or a new readiness/lifecycle/cost cycle.
It does not repair earlier failed or unavailable measurements. Existing public
regression seams suffice; no executable behavior or new seam is introduced,
so TDD has no new behavior to exercise.

## Standards

No findings.

The issue follows the local layout/triage vocabulary and records completion
under Comments. The report uses glossary terms, surfaces the ADR 0003 exact-
certification conflict and preserves ADRs 0004/0005/0008. Repeated request
fields serve an evidence inventory rather than duplicate executable logic.
The snapshot procedure preserves the frozen target, verifies source hashes
and separates offline verification from performance evidence. No documented
standards violations or actionable baseline smell heuristics were identified.

## Spec

No findings.

No missing/partial requirements, scope creep or incorrect implementation found.
The disposition retains the architecture and blocked gate, distinguishes
constructed equality LPs from historical supplied-bit requests, preserves the
negative-gap capture/correction obligations and defines the conditional
successor gates. The reviewer independently verified all authority hashes,
both frozen source inventories, all 140 request/partner associations and
record offsets, 110/30/206 inventories, 21 controls and 52 public-probe
identities. The final snapshot reproduction procedure and validation additions
were included. No executable changes or new tests were introduced.

Standards: zero findings. Spec: zero findings. No review-driven target changes.
