# Operational numerical readiness — numerical-readiness-v1

**Verdict: retain faer provisionally; LP-engine planning remains blocked.**
The supported lifecycle policy returns independently verified answers on its
restricted matrix class, including the retained strongly scaled update chains.
It does not yet support the breadth of bases needed for general sparse revised
simplex. The independent estimator miss remains in the historical policy, and
additional witness solves expose retained subnormal availability failures.
Completion of tickets 14–16 is evidence to assess, not a readiness certificate.

## Policy and provenance

This assessment is based on commit `10736fa` and retains pinned faer 0.24.4,
ndarray 0.16 and Cargo.lock. The numerical algorithms and limits are unchanged.
Only read-only scaling-factor and bounded-storage observations were added to the
numerical modules. Harness adapters reuse the original workload constructors;
no replacement LP engine, bindings, integer search or full-LP benchmark is added.
ADRs 0003, 0005 and 0008 and the parent specification remain appropriate and
unchanged.

Three contracts are explicitly separated:

- **Supported:** ticket 15's `BoundedBasis`, with sufficient weighted strict
  diagonal dominance in both directions at initialization/replacement and an
  original-coordinate witness error enclosure on every returned answer.
- **Exhaustive:** the pre-existing `SafeguardedBasis` with its joint
  condition-times-epsilon gate and dimension-dependent offline unit-RHS checks.
  It is a comparison policy, not the supported policy with a stronger oracle.
- **Legacy:** the bounded multi-start `SafeguardedBasis` policy, replayed on all
  ticket-16 families so its missed gate remains visible beside both policies.

Limits remain backward 1e-12, supplied-system forward 1e-10, three shared
corrections, at most one numerical fresh attempt per operation and experimental
eta cap 8 by default. Explicit tighter and zero-budget fixtures remain.
Supported sessions configure their request limits at initialization. Historical
per-request policy overrides have no equivalent method on that interface; those
specific requests are retained as explicit unsupported failures, rather than
silently using different limits. The lifecycle and online fixtures separately
exercise the configured tight-limit and zero-budget paths.

The changed acceptance contract prevents treating supported-versus-exhaustive
solved counts as interchangeable or inferring accuracy from mode agreement.
Timing comparisons use the same policy and identical actual sequences; changing
the gate or adding witness/sensitivity work changes the measurement boundary.

## Reproduction and evidence

From the repository root, with Python assertions enabled:

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/numerical-readiness-v1.txt --readiness
python3 -B scripts/evaluate_readiness.py /tmp/numerical-readiness-v1.txt > /tmp/numerical-readiness-v1-analysis.txt
READINESS_EVIDENCE=/tmp/numerical-readiness-v1.txt python3 -B -m unittest discover -s scripts -p test_readiness.py
```

The capture intentionally exits **1**, after retaining every operation. Execute
the evaluator after that exit. Its exit 0 means that the evidence is complete
and its checks pass; the final verdict remains provisional and planning stays
blocked. A debug executable declines the study. No third-party Python package
is needed. The expanded raw text is large. Its lossless gzip stream is retained in ordered
32-MiB byte fragments with a SHA-256 manifest; the linked raw-evidence index
provides assembly instructions. The evaluator streams the reconstructed gzip. Exact offline work is never part of operational acceptance. The evaluator caches
911 distinct actual matrices and 10,646 distinct answer-audit signatures across
repeats and caps; offline time is reported for that actual cached evaluation,
not charged to whichever numerical cap happens to run first.

- [Complete warm-up and measured raw observations](benchmarks/numerical-readiness-v1-2026-11-08/README.md).
- [Independent evaluation, per-case phase variation, reference classifications and cap comparisons](benchmarks/numerical-readiness-reference-v1-2026-11-08.txt.gz).
- [Validation and review record](benchmarks/numerical-readiness-validation-v1-2026-11-08.txt).
- [Ticket-16 unresolved fixtures, preserved unchanged](benchmarks/independent-conditioning-fixtures-v1.json).

Metadata records 34 source/fixture hashes, executable SHA-256, Git base, exact
build command, toolchain, OS, environment overrides and process resources.
Analysis checks the complete source manifest and each current source digest;
replay requires the matching checkout. The reference platform is Apple M4,
10 logical CPUs, 24 GiB RAM, macOS 26.6.2 arm64, Rust/Cargo 1.99.1 and
Python 3.14.6. The locked default release build records unset Rust/target/profile
overrides. Numerical execution explicitly sets `faer::Par::Seq`; Rayon is not an
enabled backend feature. Unavailable sandboxed hardware queries remain in the
raw metadata; separately read hardware values are recorded in validation.

## Corpus, schedule and actual-input matching

There are **28 integrated trials**: two warm-up rounds and five measured rounds,
each with caps 1,4,8,16. Round r starts at cap index `r mod 4` and rotates through
the list. Even rounds visit Supported before Exhaustive; odd rounds reverse
that order. Conditioning-family comparisons use Supported/Legacy/Exhaustive
and reverse the list on odd rounds. Each round additionally retains one full
strong-scale/online diagnostic replay and 336 supported fresh request sessions.
Those fresh sessions use cap 8 and are excluded from cap selection.

Each integrated trial has 988 sessions and 9,755 attempted operations. Each
round's online component adds 336 sessions and 672 operations. Namespaces retain:

- All seven original controls, strongly/moderately scaled fresh snapshots,
  the four earlier large sparse cases, and the 256-row/128-update,
  512-row/wider-band/64-update and 2,048-row cases from foundation-v3.
- Every earlier conditioning level/permutation, original counterexample,
  conditioning replacement/rollback, subnormal answer/correction/coefficient
  case, recovery, stagnation, invalid-input and continuation fixture.
- Ticket 15's complete 32-update lifecycle sequences under max-norm and binary
  factors, all nine small lifecycle controls and RHS-box requests.
- All 167 independent ticket-16 matrices, each with eight normal/transpose
  alternating, cancellation, direct and zero requests in all three policies.
- All ticket-12/14 systems, checkpoints, scaling modes, budgets, diagnostic
  iterates/attempts, and Unknown/Fixed/RhsBox models. Diagnostic candidates remain
  unaccepted candidates. Their historical gate controls are not promoted into
  the selected supported policy's answer count.

The actual original matrix is emitted at initialization and every accepted
replacement. Every candidate column, RHS, known vector, returned value, witness,
error enclosure, sensitivity box, diagnostic step and failed retry is retained.
Only accepted columns advance the independently owned harness model. Failed
supported requests preserve columns **and eta state**. The historical comparator
can commit a fresh representation before a request ultimately fails; that
narrower historical eta-state contract is audited separately.

The recorder accumulates lifecycle RHSs in its owned sparse-entry order; the
older lifecycle demonstration used a dense dot product. Across the four caps in
one round, all **868 actual matrix snapshots** and all 1,912 known-vector records match
that earlier capture, while 892 rounded RHS vectors and 96 declared boxes differ
in their bits. The earlier literal inputs and raw artifacts remain intact.
This is another reason to avoid direct historical solved-count/timing comparisons.
The new study validates its emitted supplied bits and compares caps only when
those actual new matrix/RHS/model bits match.

The evaluator uses a fixed independent inventory, checks contiguous operations,
all matrices and all diagnostics, and validates every state transition. Complete
cap sequences must match actual matrix/RHS/perturbation/policy bits. Partially
failed sequences keep their own timings and are ineligible for cap comparisons.
No unavailable operation is treated as an executed replacement or solve.

## Independent accuracy, references and sensitivity

Small systems use independent exact rational inverses and original equations
from emitted f64 bits. The ticket-16 larger tridiagonal M-matrices retain their
independent exact recurrences and inverse-norm references. Other large returned
answers face exact rational original-equation residuals and independently
recomputed weighted-dominance error enclosures. These latter references provide
**supplied-error upper bounds**, not exact point errors; the report labels them
`OriginalEquationBound` and uses `supplied_error_upper` explicitly.

For supported answers, the exact audit checks the arbitrary-witness remainder,
comparison weights/contraction, componentwise absolute bounds, relative and
backward bounds, and any declared whole-RHS-box variation. It does not assume
the witness solve or backend inverse is accurate. Small-system exact answers
also must lie inside the online enclosure. Accepted comparison answers without
point references need an independently valid original-equation error bound.
Every returned answer has independent accuracy evidence; none relies solely on
another floating-point LU or exhaustive-mode agreement.

Known-vector error and supplied-system error remain different observations.
Rounded RHS-generation residuals and exact generation error, or an explicitly
labeled generation-error upper bound for larger cases, remain separate. The
strong family's maximum returned known-vector error is **4.357352e-6**, despite
accepted supplied-system errors below 1e-10. Some rejected clustered Vandermonde
inputs have much larger generation error (about 78.84); that reference behavior
is not an inaccurate returned solver answer.

Sensitivity has ticket 14's fixed-coefficient meaning. Unknown means no declared
input model; Fixed supplies a zero RHS box; RhsBox supplies
`next_up(EPSILON*abs(rhs_i))`. The audit checks the complete nonnegative box and
solution-variation enclosure. This particular box is not asserted to cover all
RHS-generation rounding, uncertain coefficients or imported-data errors. An
accurate supplied-bit answer does not imply confidence in the original real
inputs. Sensitivity work is included in online original checking; no isolated
sensitivity timer exists, so a separate sensitivity-only cost is unavailable.

References retain Singular, NonfiniteInput, NonfiniteRhs, OutsideF64 and
UnavailableGeneralSparse categories. The last marks declined large requests for
which this audit supplies neither a point solution nor a sufficient comparison
bound; it is not a claim of singularity. Missing evidence or an unreliable exact
reference aborts validation, rather than becoming a solved request. The report
counts references per attempted request and distinguishes warm-up from measured
observations; repeated requests are not unique-reference counts.

## Accuracy and availability findings

Across all recorded R_ operations there are **277,844 attempts**: **157,836
accepted**, **20,384 numerical failures**, and **99,624 unavailable operations**.
Accepted operations include **114,128 independently verified returned answers**.
These counts include the supported fresh sessions; historical diagnostic
candidates and their gate controls remain in their separate component.

| Measured operation outcomes | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Supported initialization | 3,540 | 6,500 | 0 |
| Supported replacement | 14,240 | 120 | 140 |
| Supported request | 42,940 | 580 | 24,780 |
| Exhaustive initialization | 3,420 | 4,640 | 0 |
| Exhaustive replacement | 9,040 | 120 | 1,280 |
| Exhaustive request | 30,740 | 240 | 26,080 |
| Legacy initialization (ticket-16 families) | 980 | 2,360 | 0 |
| Legacy request (ticket-16 families) | 7,840 | 0 | 18,880 |

Warm-ups separately retain 45,096 accepted, 5,824 failed and 28,464 unavailable
operations, including 32,608 returned answers. The measured answer count is
81,520. Maximum supported point-reference error is **4.354850e-11**, maximum
large-system supplied-error upper bound **3.546838e-11**, and maximum independently
computed backward error **5.414254e-16**. The online enclosures remain within
configured limits. Point errors, upper bounds and generating errors are never
merged into one accuracy number.

The supported policy accepts 70 of the 167 challenge bases, versus 49 for Legacy
and 48 for Exhaustive. It declines 28 bases below the historical conditioning
gate, 67 above it and the two singular/nonfinite controls. It accepts 49 bases
above that historical gate using its different supplied-system proof contract.
These are restricted-policy availability results, not a universal condition
bound or a relaxation of the 1e-10 requested-answer limit.

The new `signed-dense-n12-p350-s0` counterexample remains a Legacy missed gate in
all 28 trials: exact normal condition **452816.3234123008**, legacy estimate
**421160.520338**. Exhaustive rejects it. Supported accepts and independently
bounds all eight answers under its replacement contract. This provides concrete
supported confidence for those requests; it neither repairs the heuristic nor
proves general readiness. The original counterexample and four inaccurate
Vandermonde exhaustive diagnostics are also preserved.

The retained 1,024-row cyclic subnormal case is **not a complete supported
sequence**. Normal witness requests at specific accepted bases fail strict RHS
transformation on subnormal residual components, including op 7 after two
accepted replacements. One fresh retry remains bounded and the failure does not
corrupt the accepted basis. The historical exhaustive comparator completes its
sequence. Additional witness work can therefore reduce availability, even when
the primary answer was previously accurate. These failed observations remain
excluded from cap recommendations.

The online diagnostic component separately retains 1,260 Supported, 120 Rejected,
180 Unsupported and 120 Unavailable candidate assessments in measured rounds;
warm-up counts are 504/48/72/48. They are explicitly `operational=false`.
Its 36 inaccurate candidates per round remain visible; an offline accurate
candidate, or a supported standalone diagnostic assessment, does not count as a
selected lifecycle-policy answer without that policy's actual accepted request.

Operational work remains bounded: Supported initialization uses zero solves,
replacement at most one entering-column solve, and requests at most `R+4 <= 7`
raw solves with the shared `R <= 3` correction budget and one fresh attempt.
Observed supported maxima are **0 / 1 / 6** for factor/replacement/request.
Legacy maxima are 50 for factors and 2 for requests; its operational exhaustive
counter is always zero. Exhaustive maxima are 4,100 / 4,101 / 13, within the
recorded dimension-dependent bounds. Both operational policies report zero
exhaustive unit probes. The raw counters, search/step records and the separate
exhaustive branch are audited; none of these bounds is a wall-time guarantee.

## Timing, storage and memory

Complete supported sequences; milliseconds, median [min,max]. Operation walls
exclude logging and offline references.

| Sequence | Cap 1 | Cap 4 | Cap 8 | Cap 16 |
| --- | ---: | ---: | ---: | ---: |
| Strong 64-row / max-norm | 2.186 [2.168, 2.209] | 1.983 [1.978, 2.039] | 1.969 [1.955, 1.978] | 1.995 [1.975, 2.010] |
| 256-row / 128 updates | 14.785 [14.698, 14.861] | 12.814 [12.711, 12.926] | 12.652 [12.469, 12.786] | 12.963 [12.816, 13.205] |
| Strong 64-row lifecycle / binary | 2.376 [2.365, 2.397] | 2.173 [2.171, 2.196] | 2.164 [2.143, 2.181] | 2.185 [2.150, 2.203] |

Complete strong/binary/cap-8 sequence phases; microseconds, median [min,max].
These overlap and must not be summed.

| Phase | Cumulative time per sequence, us |
| --- | ---: |
| CSC input conversion | 3.084 [2.875, 3.125] |
| Numerical operation wall | 2164.003 [2143.173, 2180.831] |
| Numerical internal total | 2150.338 [2129.085, 2166.288] |
| LU input conversion | 9.709 [9.124, 9.832] |
| LU factorization | 53.166 [52.959, 54.085] |
| LU solves | 138.994 [137.884, 139.714] |
| Eta application | 35.996 [35.003, 36.247] |
| Eta construction | 3.459 [3.293, 3.625] |
| Transformations (includes unscaling) | 142.158 [138.954, 144.553] |
| Unscaling subset | 54.369 [53.336, 54.915] |
| Online original checks / sensitivity | 1497.293 [1481.126, 1506.288] |
| Readiness / candidate checks | 110.251 [108.125, 110.959] |
| Conditioning | 0.000 [0.000, 0.000] |
| Exhaustive checking | 0.000 [0.000, 0.000] |
| Correction addition | 0.920 [0.499, 0.998] |
| Refactorization / recovery | 60.292 [59.791, 61.166] |
| Answer-mapping checks | 0.000 [0.000, 0.000] |


Shared initial CSC import plus scaling-factor selection, microseconds over the
20 measured cap visits; shared setup is separate from numerical operation walls.
Manual factors require no selection algorithm; snapshots inherit initial factors.

| Setup | Median [min,max], us |
| --- | ---: |
| base/cyclic-64-width3-steps32-scale-power2 | 3.917 [3.750, 4.125] |
| base/sparse-256-width2-steps128-Blocks8 | 12.646 [11.958, 15.583] |
| lifecycle/cyclic-64-width3-steps32-scale-power2/Binary | 10.021 [9.875, 10.417] |

The 2,048-row block/cap-8 case reports maximum owned original/scaled storage
of **180,224 / 114,976 bytes**, plus
**114,688 bytes** of eta coefficient payload.

Exact-child wall is **211.309324 s**, user/system CPU
**206.957883 / 3.404186 s**, and peak
RSS **12,697,600 bytes (12.109375 MiB)**.
It records 981 minor and 0 major faults.
The separate complete cached Python audit takes **64.228703 s**,
with **47.545775 s** timed reference construction/answer work
and **1,004,208,128 bytes (957.688 MiB)**
whole-evaluator peak RSS, including parsing, exact arithmetic and caches.


Every case/policy/cap reports median [min,max] over five measured full-sequence
observations; the two warm-ups have their own spreads and outcome totals.
The reference artifact contains every numerical per-phase spread, complete and
partial failure group, whole-trial elapsed time and diagnostic wall. The raw
artifact retains all shared import/scaling-selection setup observations.
The 313 complete case/policy groups with equivalent actual sequences are the
only groups admitted to cap comparisons. Many are initialization-only controls;
only update chains inform eta-cost discussion. No new cap is selected: cap 8
remains experimental, and finite measurements establish no universal optimum.

Operation wall includes numerical work, strict transformations, copies, checks,
refinement and diagnostics; factor wall additionally includes its recorded CSC
input conversion. Shared setup records separate initial import/scaling-factor
selection. Scaling/unscaling, sparse LU import, LU, solves, eta apply/build,
readiness/condition checks, online acceptance/sensitivity, correction addition,
recovery and answer-mapping times are retained separately. Scaling contains
unscaling. Readiness/candidate timing can enclose eta work; recovery encloses LU
and retry work. Partial failures may omit kernel subcomponents although their
wall and attempt counts remain. These are overlapping observations, not an
additive partition. Numerical walls exclude output, RHS/model construction and
offline validation; trial/child walls include harness generation, formatting,
logging and diagnostics. Whole-child wall includes the deliberately expensive
exhaustive comparisons and is not an operational solver speed measure.

Owned original/scaled storage reports reserved sparse-column capacity. Eta
payload is the dense eta coefficient count times eight bytes; vector/allocator
headers are outside that payload measure. Backend fill, backend work vectors,
transient candidates/copies, harness data and allocator overhead have no
separate instrumentation and are explicitly unavailable as per-cap breakdowns.
Peak child RSS includes all of them plus runtime and logging, across all caps;
it is not the maximum owned basis size or an incremental per-request cost.
Host vm_stat observations retain their command exit status, page-size units and
availability. Python references/parsing/caches have a separate process peak and
cost boundary and never inflate the child RSS into an alleged solver footprint.

Two warm-ups and rotating orders reduce some cold/order effects but do not imply
machine isolation. No affinity, thermal control or quiescence guarantee is
claimed. Measurements remain observational and report variation. No whole-solver
competitiveness, general backend ranking or performance threshold is inferred.

## Gate decision and next work

Retain faer provisionally: returned answers satisfy independent original-system
checks, and no observed accepted answer here requires a backend replacement.
LP-engine planning remains blocked by:

1. The sufficient two-direction readiness class excludes even benign retained
   bases (including bases that require a different ordering or proof).
2. The general historical estimator still misses the independent signed-dense
   conditioning gate; exhaustive f64 diagnostics are themselves inaccurate on
   some ill-conditioned matrices. The supported policy's different contract
   does not repair either limitation for general matrices.
3. Strong-scale supplied confidence is now supported on retained sequences, but
   imported-input confidence is unresolved without a justified uncertainty model.
4. Strict subnormal transformations can make witness requests unavailable on a
   retained larger sparse case, despite successful primary solves and recovery.

Broaden and justify the readiness/error-bound domain, assess an explicit input
uncertainty contract, and resolve or deliberately constrain subnormal availability
before allowing a later LP-engine breakdown. Continue backend evaluation only
if those investigations identify a factorization limitation; this evidence alone
does not justify replacing faer. No architectural decision is changed, the
parent specification stays intact, and no LP-engine tickets are created here.

## Validation and review

The evaluator checks source/corpus/reference/diagnostic completeness, exact
answer bounds, rollback/eta state, storage units, repeated input equality,
correction/retry limits and operational absence of exhaustive probing. Negative
checks cover missing matrices, sessions, operations, requests, columns, steps,
searches, details, rounding examples, setup and end records, duplicate outcomes,
missing/reordered trials, excess work, a corrupted answer and a corrupted
sensitivity enclosure. Rust and Python validation and separate Standards/Spec
review results are retained in the linked validation record and ticket notes.


## Standards

No Standards findings. The changes comply with the applicable repository
guidelines and ADRs 0003, 0005 and 0008. Numerical additions expose read-only
observations, existing workloads remain reused, and the report preserves
explicit failure classifications and provisional readiness limits. No actionable
heuristic smells were identified; small policy dispatch/recorder adapters serve
the assessment boundary.

## Spec

No Spec findings. Independent review verified all 34 source/fixture hashes, the
executable hash, raw warm-up/measured totals and all three added setup-variation
tables. A complete strict evaluator replay exited 0 and its VERIFIED summary
matches the retained reference: 28 trials, seven diagnostic rounds, 911 matrices,
10,646 distinct answer audits and 313 eligible cap-comparison groups. The verdict
remains RetainFaerProvisionally, with LP-engine planning disabled.

A final review addendum confirms that the quantified sparse-versus-dense RHS
rounding boundary is adequately disclosed: historical literal evidence remains
preserved, historical timing/count comparison is limited, and new cap comparisons
still require identical actual inputs. No actionable requirement gap remains.

Review totals: Standards 0 findings; Spec 0 findings.
