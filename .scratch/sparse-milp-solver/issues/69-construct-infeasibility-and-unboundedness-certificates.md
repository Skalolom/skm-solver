# 69: Construct infeasibility and unboundedness certificates

**What to build:** Demonstrate or refute bounded construction of original-model infeasibility and unboundedness witnesses for genuine two-sided-row and variable-bound LP candidates. Independently verify Farkas certificates and feasible-start/recession-ray certificates, preserving refusals and complete construction costs.

**Blocked by:** 67 — Correct the uncertified-gap reporting boundary.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-19, bounded small-LP status construction.
See the [proposal](../../../docs/status-certificate-construction.md),
[results](../../../docs/status-certificate-construction-results.md),
[v1 freeze](../../../docs/benchmarks/status-certificate-construction-v1-frozen.json),
[capture](../../../docs/benchmarks/status-certificate-construction-v1.json) and
[validation](../../../docs/benchmarks/status-certificate-construction-v1-validation-2026-11-19.md).

- [x] Start from ticket 67's corrected boundary and ticket 66's retained baseline. Define a separately frozen construction proposal, actual candidate inputs, mathematical argument, finite algorithm, supported domain and falsifiable pass/rejection criteria. This slice can proceed independently of ticket 68 and must not rely on its unfinished constructor.
- [x] Construct witnesses from declared candidate information under bounded work, rather than supplying offline exact alternatives/rays as operational answers. Charge candidate generation, search, feasible-start construction and exact reconstruction, including unsuccessful work. Separate a rational existence theorem from bounded operational availability.
- [x] Demonstrate a nontrivial Farkas certificate for original two-sided rows and variable bounds: correct inequality signs, free equality multipliers, exact zero combined coefficients and a strictly contradictory RHS. Include free/fixed/one-sided variables, crossed bounds and inconsistent equalities; obvious contradictory bounds alone do not establish general construction breadth.
- [x] Demonstrate unboundedness with both an original-model feasible start and an exact recession ray of negative objective slope, covering one-sided and free variables and the restrictions imposed by fixed/two-sided finite bounds. Reject a descent direction without a feasible start. Singular construction and failure to find a witness establish neither infeasibility nor unboundedness; an LP ray alone proves no MILP status.
- [x] Independently verify every claimed original-model status from actual supplied bits, with nonzero and nondyadic/subnormal examples and adversarial sign, tiny-residual, missing-start, bound, objective, mapping and stale-revision controls through public boundaries. Incorrect status claims fail the gate regardless of availability.
- [x] Bind full model/objective/bounds/revision/declaration identity and verify every transformation back to original coordinates. Specify objective-sense handling and refuse unsupported adapters. Preserve supported basis accuracy, tighter/zero limits, original-coordinate/intermediate bounds and Unknown/Fixed/Box distinctions; publish no new whole-box theorem from nominal checks.
- [x] Declare finite shared numerical/search, reconstruction, checking, bit-length, representation, fill and storage limits before demonstrations. Charge all failed/discarded/fallback work without retry replenishment, distinguishing operational and offline work, logical payload, backend fill and process memory with explicit unavailable measurements.
- [x] Publish a reproducible frozen demonstration or decisive rejection, independent original-model references, public-boundary corruption regressions and a bounded ticket-70 protocol. Identify compatibility with ticket 67 and enumerate any later reconciliation with ticket 68; combining the slices must not silently reset budgets or acceptance rules.
- [x] Preserve ticket 66, original 110+30 request and 206 decline identities, controls, historical failures, parent specification, ADRs, provisional faer and experimental eta cap 8. Surface the deferred-exact-certification conflict without adopting a revision. Keep planning blocked and successor lifecycle/cost work inapplicable; publish no production engine, bindings, integer search or whole-LP benchmark.


## Comments

### Implementation completed — 2026-11-19

Publish separate `bounded-status-construction-v1`, independent of ticket 68's
constructor. Exact auxiliary conic feasibility search constructs original-model
Farkas multipliers or both a feasible start and recession ray; no offline
answers, final packets, supplied starts or rays are construction inputs.
Support small original binary64 LPs under explicit work/bit/storage/search caps;
finite availability for general sparse LPs remains unresolved. Singular search,
missing starts and exhausted prefixes authorize no status or MILP conclusion.

Freeze and capture 33 cases: 12 Infeasible, nine Unbounded, five Inconclusive,
four Invalid and three ResourceLimit. Independently verify actual original
sides, nontrivial signed/free-equality Farkas combinations, free/fixed/one-sided/
two-sided variables, crossed bounds, inconsistent equalities, subnormal and
nondyadic inputs and both objective senses. Reject 21 public corruptions,
including rebound tiny residuals, signs, missing/infeasible starts, illegal rays,
bounds/objectives, mapping and stale identity/confidence. An explicitly
unbounded fifth-coordinate case remains a visible 1,024-prefix refusal.

Charge 11,098,248 constructor steps, 2,112 fixed control reservations, 4,004
basic-column attempts (3,728 singular) and 21 final checks. Reserve 54M steps
for 54 independent operational calls; preserve all 87 CLI inputs/outputs,
prelaunch allowances and failed work. Separate freeze/replay, development,
review and test costs, logical payload/dense workspace/RSS and unavailable
measurements. Pre-freeze review corrected encoding reservations and failed-
launch journaling; no failed frozen capture or target correction occurred.

All 11 focused tests pass. Full Python suite: 246 tests, 78 configured skips,
no failures/errors. All 113 Rust tests, check, formatting and Clippy pass.
Independent Standards and Spec reviews have zero unresolved findings.

Retain ticket 67's corrected gap boundary, ticket 66, all 110+30 original
requests/partners/configuration/declaration associations, 206 declines and
controls/historical failures. No operational source/policy changes or affected
readiness/lifecycle/whole-box replay. Preserve both directional accuracy,
tighter/zero-limit and original/intermediate bounds; Unknown/Fixed/Box remain
distinct, no whole-box theorem. Ticket 70 must reconcile 68/69 and share cohort
budgets without reset, including separate control reservations.

Operational exact construction would reopen ADR 0003's deferral only by a
separate maintainer decision. Parent spec/ADRs, provisional faer, experimental
eta cap 8 and blocked planning remain unchanged. Successor lifecycle/cost work
is inapplicable; no production engine, bindings, integer search or whole-LP
benchmark is published.
