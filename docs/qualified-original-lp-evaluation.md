# Qualified original LP evaluation — ticket 84

**Positive bounded predicate demonstration; LP-engine planning remains
blocked.** All 199 frozen outputs pass independent original-model checks.
This validates the candidate's declared weak predicates on this finite corpus,
not a usable general LP solver or an adopted replacement for the retained
basis contract. No production source, parent specification or ADR changed.

The [assessment and complete case partitions](benchmarks/qualified-original-lp-eval-v1/assessment.json),
[frozen target](benchmarks/qualified-original-lp-eval-v1/frozen-v1.json),
[immutable inputs](benchmarks/qualified-original-lp-eval-v1/inputs.json),
[results](benchmarks/qualified-original-lp-eval-v1/results.jsonl),
[independent checks](benchmarks/qualified-original-lp-eval-v1/checks.jsonl)
and [supplied-system reference audits](benchmarks/qualified-original-lp-eval-v1/references.jsonl)
retain every identity, output and failure. This is evaluation
`qualified-original-lp-eval-v1` of approved `qualified-original-lp-v1`, with
the [maintainer pause condition](first-lp-release-evaluation-approval.md).
The frozen target's SHA-256 is
`dd9158c60f56ce8ded899ef4974c818c6ad2aa01a41f154a4125f1584c3d0ebd`.

## Results and their exact meaning

| Frozen cohort | Qualified KKT | Validated infeasible/unbounded | Numerical failure | Resource limit | Other |
| --- | ---: | ---: | ---: | ---: | --- |
| 140 retained requests | 96 | 0 | 38 | 6 | 0 |
| 32 ticket-06 requests | 28 | 0 | 2 | 0 | 2 missing candidates |
| 12 hand-control records (H1–H11 plus zero-primal H1) | 6 | 2 / 2 | 2 | 0 | 0 |
| 13 boundary controls | 3 | 0 | 2 | 1 | 6 Invalid; 1 TimeLimit/NoConclusion |
| 2 supported-basis request controls | 0 | 0 | 0 | 0 | 1 Invalid zero-forward; 1 UnsupportedRequest valid zero-backward |
| **199 total** | **133** | **2 / 2** | **44** | **7** | **7 Invalid, 2 missing, 1 TimeLimit, 1 UnsupportedRequest** |

`OptimalWithinTolerances` means conservative original-coordinate primal and
stationarity bounds and summed complementarity are each <=1e-7, unless a
tighter frozen LP limit is supplied. It asserts neither exact feasibility,
exact optimality, distance/objective accuracy nor a certified gap. Multiplier
signs are checked without clipping. Reliable infeasible/unbounded results
instead meet sufficient zero-stationarity/Farkas or feasible-start/recession-
ray conditions. An LP ray supplies no MILP status authority.

The independent supplied-system audit preserves the original basis limits,
including tighter limits and zero backward: **134 Accurate, 36 Inaccurate and
2 NoCandidate**. Cross-partitions matter:

| Candidate accuracy | Retained 140 | Ticket-06 32 |
| --- | --- | --- |
| Accurate | 80 qualified; 28 numerical failures; 6 resource limits | 18 qualified; 2 numerical failures |
| Inaccurate | 16 qualified; 10 numerical failures | 10 qualified |
| Missing | 0 | 2 Unavailable |

Thus **26 inaccurate basis candidates receive qualified LP predicates**.
They gain no forward guarantee and are not relabelled supported basis answers.
The retained accurate-but-declined, inaccurate and absent categories survive.
Six orthogonal n128 cases remain resource refusals; the new binary64 check
exhausts its step allowance, whereas the historical exact constructor's storage
refusals remain separately retained. Neither refusal proves singularity or
approximate impossibility.

All **206 original accurate decline identities** are copied unchanged by
association, not all re-evaluated numerically. Eight are among the selected
140: graded n256/n512 budget-3 operations 1/3/5/7. Four normal/transpose
operation-1/5 records now meet the weaker LP predicate; four remain numerical
failures. **Zero original supported-basis declines are resolved**, because
the new output carries a different guarantee. Those four finite successes
establish the approved experiment's useful-but-limited availability observation.

## Decisive mathematical controls

H1 (`min x; 3*x=1`) is qualified for rounded thirds, with no exact upper bound
or certified gap; a zero primal tolerance declines it. H2's subnormal equation
cannot use a finite binary64 stationarity multiplier and remains a numerical
failure. Neither is silently converted to a rational operational witness.

H3 checks max sense, offset and both variable sides: the restored objective
and independently proven endpoints are 7, with gap zero. H4 and H10 prove
infeasibility; H5 and H11 prove unboundedness, including a feasible original
start. An infeasible ray start and a nearly cancelling Farkas vector are
declined. H8's free z direction supplies real lineality, and H9 is degenerate;
their static candidates pass, without proving an algorithm can find them.

The preselected adversarial controls expose the weak semantics directly:

- H6 (`min 2^-30*x`, x free) is exactly unbounded yet satisfies qualified KKT
  at x=0. It receives no exact optimum or finite lower bound/gap claim.
- H7 (`x=0` and `x=2^-30`, objective zero) is exactly infeasible yet satisfies
  the primal tolerance at x=0. It receives no feasible upper bound/gap claim.

These are expected observations, not concealed incorrect exact classifications.
They remain material migration risks for any first-release API using the
word “Optimal”. No qualified status may authorize an exact original-LP/node
elimination or a certified MILP bound.

Unknown confidence remains Unavailable. Fixed is caller-conditional only;
valid zero-radius Box is Unsupported and malformed Box is Invalid independently
of nominal diagnostics. No Box theorem is inferred from nominal mathematics.
Wrong dimensions, nonfinite input, stale revision, unsupported mapping,
negative multipliers, exhausted steps and forced time limits have no unauthorized
mathematical conclusion. The separate verifier rejects fabricated endpoints/gaps
at the original-model/result test seam.

## Independence, construction and coverage

The candidate checker uses binary64 only, reusing the historical point gate's
TwoSum/FMA/adjacent-rounding primitives, not its acceptance logic. Its original
row/variable-side expansion, multiplier signs and residuals are explicit.
The separate verifier traverses the original model directly with exact offline
Fraction arithmetic; it imports no candidate canonicalizer, interval code,
factorization, generator or retained mathematical verifier. It checks every
new claimed predicate, residual/stationarity enclosure, objective interval,
endpoint and gap. Invalid/resource/time/missing results are checked for absence
of unauthorized claims, rather than counted as solved mathematics.

Reference checking separately proves nonsingularity modulo an odd prime and
substitutes the saved exact point for each of the 140 supplied systems.
Ticket-06's 32 references use new bounded **offline** rational elimination and
substitution; no external reference solver or operational exact fallback runs.
Python integer/Fraction, JSON/binary64 decoding and OS/native arithmetic remain
shared trusted infrastructure; kernel/arithmetic-library independence is not
claimed. Frozen source/native-extension/executable identities and installed
toolchain/linkage records identify the environment; inaccessible shared-cache
library bytes remain Unavailable.

The 140 LPs are explicitly constructed equality probes whose objective comes
from the saved directional partner RHS. The 32 earlier cases use zero-objective
equality probes and saved legacy/reliable candidates. These are neither recovered
historical application LPs nor new owned solver construction. All 27 controls
are preselected mathematical/boundary examples. Reference solutions never
become operational candidates. No new numerical LU, eta update or raw solve
is performed. Original updated/fresh checkpoint histories and failed recovery
charges remain saved inputs, not a new transactional lifecycle experiment.

Coverage includes the selected signed/nonnormal/indefinite/saddle/rotation,
graded, independently ordered, fill and beyond-64 cases through dimension512.
It does not establish general availability, real simplex pricing/ratio/progress,
anti-cycling, warm starts, cancellation of a production solver, whole-model
uncertainty, application representativeness or cross-platform correctness.
Pinned HiGHS/SCIP differential and equivalent full/eta-cap1/4/8/16 costs remain
Unavailable. No new source search or external reference solve was launched.

## Admission, pause and complete known costs

The [declaration](benchmarks/qualified-original-lp-eval-v1/declaration.md) and
[plan](benchmarks/qualified-original-lp-eval-v1/plan.json) use tickets76/79:
26 actions,100 units,four failures,7,200 seconds; phase maxima, deadlines and
dependencies remain binding. Ledger UUID is
`e195250f-a218-4677-aa57-4f1cec6a8a27`. No retry replenishes allowance.
The live ledger and final snapshot preserve reservations/completions, including
the correction of one bookkeeping note's source/dependency counts: the actual
freeze has **65 source/artifact pins and94 dependency pins**.
The [closed ledger](benchmarks/qualified-original-lp-eval-v1/final-ledger.json)
records12 successful administrative admissions/83 units in2,289.961140 seconds
to the final snapshot. The [packaging inventory](benchmarks/qualified-original-lp-eval-v1/final-packaging.json)
retains100 regular files/26,640,566 bytes before that manifest. No numerical
work or further admission was launched after closure. Failed development
commands remain disclosed separately from terminal administrative outcomes.

A synthetic interruption test retained the worker's partial checkpoint and
verified its termination after SIGTERM. Actual commands run in controlled process
groups; wrappers observe the live administrative admission/deadlines and retain
stdout/stderr plus receipts. The maintainer did not request a real pause.
This demonstrates local ordinary-worker interruption, not instantaneous,
detached/remote or uninterruptible-kernel containment. Pauses stop new launches;
explicit resume and remaining live allowances are required. Clocks keep running.

Known numerical/research work and measurements have separate scopes:

| Boundary | Recorded work or enclosing observation |
| --- | --- |
| Main candidate checks | 28,000,490 declared logical steps, including resource failures |
| Main independent LP checks | 1,352,530 offline operations; peak1,129-bit rationals |
| Supplied-system reference audit | 3,849,049 updates; peak6,940-bit rationals;172 records |
| Candidate/checker invocation reservations including development | 451/512, including four conservative pre-journal reservations;902M/1,024M reserved logical steps |
| Retained inherited request terms | 3,958,848,162 historical terms; original producers/failed-gate ledgers retained separately; not new runtime |
| Prepare / freeze command wall | 0.589678291 / 0.374252625 seconds |
| Reference / candidate / independent command wall | 3.319941333 / 0.591303041 / 1.178326042 seconds |

The offline reference allowance is separate from public LP candidate/checker
invocations: <=8M updates/request and1,120M combined, dimension<=512 and
16,384-bit rationals. The 451 invocation reservations count every new public
candidate/checker call, including development and refusal controls; four
conservative reservations cover two known initial calls and two possible calls
before an early sandbox interruption. Main-result steps are a subtotal, not
complete development arithmetic. Reservations, updates and CPU instructions
are different units.

Raw [command receipts and costs](benchmarks/qualified-original-lp-eval-v1/assessment.json)
retain successful, failed and interrupted synthetic work. Preserve the initial
wrapper argument failure, two sandbox process-inspection failures, three
syntax-refused validation launches and their failed-source snapshot, initial
expected red test and typechecking failure. Missing initial-failure elapsed/RSS
and full authoring/development CPU/RSS stay Unavailable. Administrative phase
intervals include editing, permission waits and completion; overlapping command
and synthetic-parent/child timings must not be summed into a total runtime.

Main direct-child sampled RSS peaks are154,784 /152,608 /151,152 KiB for
reference/candidate/independent checks. On this macOS host completed-children
`ru_maxrss` is separately recorded in bytes; wrapper child CPU includes process
inspection/control helpers. Samples can miss short-lived peaks. No measurement
is a simultaneous process-tree high-water mark or hard memory bound. The
1GiB sampled stop,256MiB logical reservation,128MiB new encoded ceiling,
binary proof payload, backend fill and process memory are distinct claims.
Two historical archives only were decoded within the approved caps; orientation
duplicate reads are preserved. Backend LU fill and complete historical/development
aggregates remain Unavailable. No cap/backend/whole-solver performance inference.

## Reproduction and disposition

Inspect the frozen inputs, per-case results/checks/references and raw receipts.
For read-only identity verification from the repository root:

```sh
python3 -B - <<'PY'
import sys
sys.path.insert(0, 'scripts')
from run_qualified_evaluation import frozen
print(frozen()['identity'])
PY
```

This checks identity, not mathematics. A mathematical re-audit would invoke
the frozen `verify_qualified_lp.verify(record,result)` over saved original
records and use `qualified_reference.audit` for the separately budgeted basis
accuracy claims. It requires a fresh explicitly authorized finite audit scope;
it must not reset this attempt, rerun its completed exclusive-create commands
or replay closed historical investigations. Source snapshots retain exact
checker/adapter versions for such a review. No automatic successor is authorized.

All approved bounded observations are met, including accurate retained
proof-refused candidates satisfying qualified LP predicates, honest H1/H2/H6/H7
semantics and independently checked controls. The result is positive for that
finite question. The new guarantee is deliberately weaker than supported basis
accuracy or exact LP optimality. **Planning permission and architectural adoption
remain blocked pending ticket85's independent recommendation and separate
explicit maintainer decision.** Preserve `combined-comparison-rounded-v1`,
provisional faer0.24.4, eta cap8, closed attempts and inapplicable tickets86–92.
