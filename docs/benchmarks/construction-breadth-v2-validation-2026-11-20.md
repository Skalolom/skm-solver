# Ticket 70 validation — 2026-11-20

Review starts at `391d2121376c1c6ae4810e9e5aceadd6ac3e7fbb`, the fixed point
recorded in the frozen manifest, on `integrate/ticket-06-reliability`.
Implementation commits before final evidence publication are `cd49cf2`,
`ff7a71e` and `c928eb5`. The final checking continuation completes their
bounded experiment without changing frozen construction or checking sources.
See the [protocol](../construction-breadth-evaluation.md),
[results and limitations](../construction-breadth-results.md),
[freeze](construction-breadth-v2-frozen.json),
[capture](construction-breadth-v2.json),
[journal](construction-breadth-v2-journal.jsonl) and
[setup costs](construction-breadth-v2-setup-cost.json).

Freeze SHA-256:
`473eaeb098e882b9e47d010b6999cd0801d5f20c74368df3c43fc101c0786541`.
The immutable v1 freeze, complete source snapshot, failed capture journal and
setup log remain preserved. V2 reuses all 61 LP results byte-for-byte and
performs zero new construction attempts. All 69 original attempts and the
failed correction call remain charged. The four correction replay inputs
alone are projected to model/packet, avoiding the duplicate-result harness
exception; all 61 completed results undergo independent rechecking. No
operational readiness/lifecycle/whole-box case is affected in either direction.

## Validation commands

| Check | Result | Enclosing time |
| --- | --- | ---: |
| `python3 scripts/run_construction_evaluation.py preflight` | Pass; archive/reference/platform/process limits checked | 0.880433625 s |
| `python3 scripts/run_construction_evaluation.py freeze` | Pass; separate v2 identity | 1.391419792 s |
| `python3 scripts/run_construction_evaluation.py run` | Pass; 61 rechecks, four corrected cases, 29 rejected corruptions | 4.886606791 s |
| `python3 scripts/run_construction_evaluation.py verify` | Pass; identity/mathematics/associations/cost conservation | 1.092648958 s |
| `python3 -m unittest discover -s scripts -p test_construction_evaluation.py` | Five focused boundary tests pass | Separately unrecorded enclosing interval |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | 251 tests, 78 configured skips, no failures/errors | 144.338511334 s |
| `cargo test --locked` | 113 tests pass | 14.536499542 s |
| `cargo check --locked` | Pass | 0.108029125 s |
| `cargo fmt --check` | Pass | 0.305610167 s |
| `cargo clippy --locked --all-targets` | Pass | 0.182379792 s |

Full outputs and separate command intervals are in the
[validation cost record](construction-breadth-v2-validation-cost.json).
Commands were scheduled with at most two validation processes concurrently;
elapsed values are per-command intervals, not an additive wall-clock total.
The existing unused `SimplexResult::Infeasible` warning remains. The 78
configured Python skips remain visible and are not passes or zero-cost
evidence replays. Focused tests use the established model/result construction
and independent-verifier seams, including public CLI round trips. They check
shared-budget classification, non-replenishing fallback, zero/tiny allowances,
rebound integer fields and budget/result splicing. No elimination-internal
test seam was added during evidence completion.

The setup-log `verify` call is **additional checking work outside the frozen
operational run**: 94 independent mathematical checks, <=94M reserved steps,
zero construction. The Spec reviewer independently ran the same command once
more: 94 additional checks, <=94M reserved steps, approximately 1.5 s tool
wall time; exact inner timing is Unavailable. These post-capture calls must
not be conflated with the frozen run's 155M independent reservation. The
Standards reviewer also ran the five focused tests; its aggregate review
time/work and other manual review/development costs are Unavailable, not zero.
That focused invocation reported 0.079 s internally; its enclosing interval
is Unavailable. The Standards review additionally performed one direct Python
encoding-limit reproduction and one public CLI reproduction, each with one
producer call (2M allowance, 327,680 encoding steps charged) and one rejecting
verifier call (1M allowance). These four calls precede and are additional to
the preserved reproduction below: 4M producer reservations, 655,360 charged
encoding steps and 2M checker allowances. They made no constructor attempt
or witness. Their exact elapsed intervals are Unavailable; the later
preserved reproduction's timings are not substituted for them.

The public UTF-8 encoding-limit reproduction is separate new diagnostic work:
one producer CLI call (2M steps reserved, 327,680 encoding steps charged,
0.032618709 s), one rejecting independent CLI call (1M steps reserved,
0.036942959 s). It constructs no witness. The full input, outputs, exception,
raw/normalized sizes and exact intervals are preserved in the
[diagnostic record](construction-breadth-v2-oversize-diagnostic.json).
Manual/test-generated arithmetic work is not retrospectively recovered from
elapsed time. Scoped operational costs, offline references, setup, post-capture
checking, test/review intervals and incomplete historical/development
aggregates retain their distinct boundaries.

## Standards

Independent fresh-context review found **zero hard documented-standard
breaches and zero consequential heuristic smells**. Sources included
AGENTS.md, repository domain/issue instructions, GLOSSARY.md and ADRs 0003,
0004, 0005 and 0008, plus the code-review smell baseline. No separate
CODING_STANDARDS.md or CONTRIBUTING.md exists. Tool-enforced style was left to
formatting/lint checks. The review covered the fixed-point diff and final
v2 evidence/results.

One low-priority boundary-consistency finding remains explicitly disclosed:
`evaluate_construction.py` can accept a raw UTF-8 file below 1MiB, then refuse
its >1MiB normalized encoding without a hash after charging the reservation;
`verify_construction_evaluation.py` recognizes only zero-step unbound
refusals. This is not a documented-standard breach, incorrect certificate or
mathematical-authority risk. The admitted domain's two byte limits and this
unsupported diagnostic path are clarified in the results, with reproducible
negative evidence for ticket 71. Frozen sources/cohort are preserved; any
code correction needs its own freeze/replay, rather than erasing the failure.
All frozen cohort inputs are within both byte limits and unaffected.
Final documentation review confirmed that clarifying both byte limits and
preserving this failure satisfies the proposed documentation remedy, with
no remaining misleading claim identified. No tests or capture replay were
repeated for that final prose review.

## Spec

Independent fresh-context review found **zero Spec findings**: no missing or
partial ticket-70 requirements within the declared bounded experiment, scope
creep, or materially incorrect status/bound implementation identified.
The review checked supplied-bit references, original-model status checking,
shared budgets, preserved identities, correction replay and scoped costs.
It confirmed the report distinguishes fixed-zero Farkas controls, limited
ordering pairs, unsupported dimensions, exhausted searches and meaningful
inequality construction. Its independent capture verification passed.

The Spec review considered oversized-input diagnostics nonblocking because
they grant no mathematical authority and do not affect the cohort. The
Standards reviewer supplied the stronger public compact-UTF-8 reproduction;
the final report explicitly records that public consistency failure and both
encoding limits, rather than restricting the disclosure to direct Python
calls. Neither review authorizes architectural adoption or LP-engine planning.

Standards: 0 hard breaches, 0 consequential smells, 1 disclosed low-priority
diagnostic limitation. Spec: 0 findings. Retained general sparse availability,
basis accuracy, whole-box/source confidence, external differential and
equivalent lifecycle-cost obligations remain open for later decisions.
