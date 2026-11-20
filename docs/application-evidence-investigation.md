# Application LP inputs and candidate evidence — ticket 74

**Negative cohort result: ticket 75 is inapplicable for this attempt.**
We obtained complete, independently audited binary64 imports and pinned HiGHS
and SCIP outputs for AFIRO, ADLITTLE and SC50B. Four of six raw primal/dual
packets are useful approximate Optimal candidates under the frozen numerical
criteria. None is an exactly valid Optimal witness. We did **not** establish
the originating operational uses or representativeness of these inputs for
the intended general application workload. This closes this bounded attempt;
it does not prove such evidence is unobtainable elsewhere.

This is a distinct investigation from [ticket 73](application-backed-construction-investigation.md).
Its negative design result is preserved. The
[plan](benchmarks/application-evidence-v1-plan.md) was written before new
source discovery, setup, transport, import or solves. The
[machine-readable inventory](benchmarks/application-evidence-v1.json) binds
the plan, scripts, original-model imports, candidates, settings, executables,
checks, logs and costs. New research stopped at 09:03:16 UTC on 2026-11-20,
535 seconds after the recorded declaration clock, within 3,600 seconds.
Documentation, existing regression tests and review cannot reopen it.

## Selection, originating use and coverage

The frozen screening list reused the three complete inputs from ticket 73.
They are inexpensive sparse inequality/equality problems with different row
types, and ADLITTLE exceeds the previous small constructors' 64-column scale.
They are a deliberately small convenience screen, biased toward historical
Netlib minimization problems with nonnegative variables and known finite
optima. Their acquisition did not depend on solver success in this attempt;
none was discarded after seeing its answer. No synthetic probe, manufactured
optimum, analytic obstruction or newly generated application model enters the
cohort. No other model was admitted.

| Model | Rows / columns / matrix nonzeros | Original row sides | Documented provenance | Intended screening use / originating use |
| --- | --- | --- | --- | --- |
| AFIRO | 27 / 32 / 83 | 8 equalities, 19 upper | Saunders → Stanford SOL → Netlib → COIN-OR Data-Netlib saved MPS | Small signed sparse Optimal candidate; operational use Unavailable |
| ADLITTLE | 56 / 97 / 383 | 15 equalities, 40 upper, 1 lower | Same contributor/archive chain | Beyond-64-column mixed-row Optimal candidate; operational use Unavailable |
| SC50B | 50 / 48 / 118 | 20 equalities, 30 upper | Gould → Harwell collection → Netlib → COIN-OR Data-Netlib saved MPS | Repeated sparse row structure Optimal candidate; operational use Unavailable |

The [Netlib readme](https://netlib.org/lp/data/readme), archived as
`netlib-readme.txt`, identifies contributors and distribution conventions. The
[RAL AFIRO](https://raw.githubusercontent.com/ralna/netlib-lp/master/AFIRO.SIF),
[ADLITTLE](https://raw.githubusercontent.com/ralna/netlib-lp/master/ADLITTLE.SIF)
and [SC50B](https://raw.githubusercontent.com/ralna/netlib-lp/master/SC50B.SIF)
headers confirm contributor/Netlib lineage, without establishing operational
semantics. Netlib mentions NPL as the source of SC problems; the adjacent
oil-refinery description belongs to **BLEND**, not these three. We do not
infer industry, intended users or workload relevance from names or benchmark
membership. Six bounded discovery calls and unsuccessful/irrelevant queries
are preserved in [source-discovery.json](benchmarks/application-evidence-v1/source-discovery.json).
They establish a search limitation, not absence of descriptions everywhere.

All three have default bounds `0 <= x < +infinity`, minimization and zero
offset. They do not exercise genuinely ranged rows, finite upper/fixed/free
variable bounds, maximization/nonzero offsets, infeasible/unbounded requests,
vertex-free lineality, independently ordered/orthogonal/saddle families,
severe grading, near-singularity, large dimensions or measured factor fill.
Signed coefficients and >64 columns are observed structures; no condition
number, fill behavior or application-wide distribution is inferred from them.
Maintainer workload relevance and source-uncertainty declarations remain
Unavailable. Therefore even the useful packets cannot establish the required
representative application cohort or justify narrowing ADR 0004's domain.

## Complete original inputs and independent import

The original compressed MPS inputs and their acquisition history remain in
`docs/benchmarks/application-construction-v1/`. This attempt copies complete
decoded inputs into `application-evidence-v1/{name}.mps`; no coefficients,
rows, bounds or objective adjustments are added. Each `{name}-model.json`
contains the exact supplied binary64 hex values, original names and ordering,
RHS identity, objective-row identity, defaults, source hashes and importer
identity. Columns follow first appearance; rows follow ROWS order excluding
the sole objective N row. Sparse entries follow ascending column index.

Decimal tokens are correctly rounded to binary64, nearest with ties to even,
without scaling. Absent RHS entries are zero; E rows set both sides, L rows
only upper and G rows only lower. Absent BOUNDS means zero lower and infinite
upper bounds. The distributed sense is min per Netlib; `MAXIM`, SC50B's
objective-row **name**, does not change that sense. There is no objective RHS
entry, hence offset zero. This narrow importer rejects RANGES/BOUNDS sections,
integer markers, duplicates and other unsupported syntax rather than silently
expanding its scope. It is an evidence utility, not an operational MPS API.

The independent fixed-field auditor imports no producer and checks every
source coefficient, side, objective, default and name order. It compares exact
decimal rationals to neighboring binary64 rounding-cell midpoints, including
the even-bit tie rule: 150 / 551 / 236 scalar cells checked. All three pass.
Both reference readers additionally match all model coefficients, bounds,
objective sense/offset and names before solving. These are mathematical
source-to-import checks, beyond hashes. They prove equivalence to the saved
MPS inputs, not operational truth or uncertain-source accuracy. Mutable mirror
branches are locators; saved bytes/digests are the identities. Source confidence
remains Unavailable; nominal bits do not imply a whole uncertainty-box result.

## Pinned references, candidates and independent checks

HiGHS 1.12.0 uses its highspy 1.12.0 wheel. PySCIPOpt 6.0.0 bundles SCIP
10.0.0 with SoPlex 8.0.0; its runtime prints `GitHash: NoGitInfo`. The archive
contains the exact wheels, PyPI metadata, hashes, native-library hashes and
Python executable identity. This pins executed release binaries; an exact
SCIP source commit/build recipe is Unavailable. No local source build occurred.
The isolated environment uses Apple Python 3.9.6 and NumPy 2.0.2 on macOS
26.6.2 ARM64. The default Python 3.14.6 had no matching HiGHS wheel; its discarded
NumPy 2.3.5 metadata/selection is retained and charged. Installation was offline
from the three verified wheels, with complete setup output preserved.

Each reference reads the complete original MPS once per model and solves once:
six invocations total. Settings are archived **in full** per invocation.
Presolve is off, threads one, seed zero, solver time ten seconds, LP iteration
limits 10,000; HiGHS uses simplex. SCIP heuristics, separation and propagation
rounds are disabled. A supervisor enforces thirty enclosing seconds per worker
with process-group termination on timeout; none timed out. No second solve,
fallback, tuning, imported known optimum or auxiliary start/ray solve occurred.

Every candidate binds the frozen model/source, complete settings, runner and
generating executable identity. Complete x, row dual and reduced-cost vectors
are binary64 hex strings. HiGHS also supplies original row activities and a
complete valid basis status packet plus `.bas`/`.sol`; these basis data are
untrusted and were **not** independently rank/conditioning certified. SCIP's
post-solve basis capture is Unavailable. Each returned primal vector is a
possible approximate feasible start, not an exactly verified feasible start.
No ray was requested or constructed for these Optimal requests.

The checker imports no solver or producer. It treats all supplied bits and
candidate coordinates as exact dyadic rationals and traverses every original
row and variable bound. For minimization, raw duals use
`c - A^T*pi - reduced_cost = 0`: upper-row multipliers must be nonpositive,
lower-row multipliers nonnegative, equality multipliers unrestricted. Reduced
costs have the corresponding variable-bound signs. Formal dual objectives use
the indicated original side and bound. A wrong sign means that expression is
**not a valid lower bound**. The checker reports feasibility, signs,
stationarity, complementarity, signed objective gap and reported-objective
error; status strings alone grant no authority.

| Model / reference | Primal objective | Max primal violation | Max sign violation | Max stationarity residual | Signed primal − formal dual gap | Approximate Optimal packet |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| AFIRO / HiGHS | -464.7531428571428 | 1.14e-13 | 0 | 1.67e-16 | 6.23e-14 | Usable |
| AFIRO / SCIP | -464.7531428571429 | 7.37e-14 | 0.874 | 5.55e-17 | -464.753 | Rejected dual capture |
| ADLITTLE / HiGHS | 225494.9631623805 | 3.50e-13 | 7.39e-13 | 1.94e-11 | 1.96e-10 | Usable |
| ADLITTLE / SCIP | 225494.9631623803 | 4.05e-13 | 857.262 | 6.54e-13 | -8900.199 | Rejected dual capture |
| SC50B / HiGHS | -69.9999999999999 | 8.53e-14 | 0 | 2.02e-16 | 7.53e-14 | Usable |
| SC50B / SCIP | -70 | 7.82e-14 | 0 | 3.85e-17 | -1.14e-14 | Usable |

Numerical gates were frozen before seeing answers: primal/stationarity absolute
tolerance 1e-7, sign tolerance 1e-9, objective discrepancy/gap tolerance
`1e-6 * max(1, |primal|, |formal dual|)`. Numerical signed gaps may be slightly
negative; that is never an exact bound or Optimal proof. All six fail exact
primal feasibility/stationarity/zero-gap obligations. ADLITTLE/HiGHS also has
tiny wrong-sign reduced costs. No clipping, rational repair or reconstruction
is performed. Complete exact residuals are in
[candidate-checks.json](benchmarks/application-evidence-v1/candidate-checks.json).

SCIP's returned `dual_valid` flag here records availability of raw API vectors,
**not original-model validity**. The AFIRO and ADLITTLE captures cannot be used
as original dual packets. Their logs show 25 LP rows for 27 original AFIRO
constraints and 53 for 56 ADLITTLE constraints, despite zero presolve rounds.
We have not established the dual mapping responsible for these discrepancies.
This is a limitation of this capture, not evidence that SCIP solved the primal
model incorrectly. Preserve all failed checks and complete outputs; the
single-shot solve/check allowances are spent, so no corrective run occurs.

These are offline, untrusted numerical candidates. A later investigation may
explicitly admit one with its provenance and separately cost its consumption.
That would not establish owned operational candidate generation, exact
construction availability or supported normal/transpose basis answers.

## Costs, storage, enforcement and missing evidence

The inventory and JSONL logs include successful, failed, escalated, discarded
and setup work. The nine direct URL requests include one sandbox DNS failure,
its escalated continuation, package metadata (including the discarded choice),
three wheel transfers and the Netlib readme. Permission-escalated transfers
consume the same allowance. Historical ticket-73 transport is neither erased
nor charged as a new download: its six attempts and 2.808 seconds remain in
its original logs. There are no unrecorded retries or delegated acquisitions.

| Scope | Observed cost | Declared ceiling / qualification |
| --- | --- | --- |
| Source discovery | 6 tool calls | 12; service CPU/RSS/transport bytes/per-call time Unavailable |
| Direct transport | 9 attempts; 24,454,264 received bytes; 12.782 seconds | 16 attempts, 128 MiB; failed DNS retained |
| Environment inspection | 4 subprocesses | 4; separate timing/RSS Unavailable |
| Reference setup | 1 environment creation + 1 offline installation; 0.763 seconds | 4 install/build attempts, 600 shared seconds; no build needed |
| Reference invocations | 6 successful; 2.536 enclosing seconds | 6 single-shot workers; includes import/audit/loading/output in workers |
| Frozen import / independent audit | 3 + 3; 0.00313 + 0.00980 seconds | 3 models, one import/audit each |
| Original-model candidate checking | 6 packets, 2 numerical rejections; 0.0166 seconds; 12,982 charged rational operations | 6 passes, 5M declared arithmetic operations; wrapper charges are not CPU/gcd/bit-operation counts |
| Failures | 1 transport + 2 candidate checks = 3 | 12 shared failures; no refunds |
| Logical binary model/vector payload estimate | 16,240 bytes across models | Coefficient/index/bound/vector layout estimate excludes names and Python object overhead |
| Largest logical checker reservation | 1,237,248 bytes; observed peak operand 194 bits | Fixed 512-bit scalar-slot estimate, checked after pass; not hard preallocation enforcement |
| Encoded evidence including scripts | Approximately 25.55 MB; exact manifest inventory | 256 MiB; wheels dominate, JSON/text sizes are actual file bytes |
| Largest observed reference worker peak RSS | 50,790,400 bytes | `getrusage` process peak on macOS; process-tree peak and hard memory cap Unavailable |

Worker timing and memory are scoped observations, not whole-solver performance
claims. Per-model encoded output sizes, import/audit/check time, reference
settings, solve-only time, enclosing time, iterations and process RSS are
preserved. Measured numerical solving totals are nested in enclosing workers;
they must not be summed as independent costs. Setup time excludes interactive
authoring, approval latency and source-discovery service work; enclosing
investigation time includes those intervals.

Declared administrative limits were observed; a universal hard budget mechanism
is not claimed. Specific enforcement exists for transport byte admission,
setup subprocess timeouts and reference worker timeouts. Import/audit/check
wall times are observed function spans, not OS-enforced shared timeouts; full
subprocess startup/serialization spans are Unavailable separately. Exact
arithmetic checks a 65,536-bit operand ceiling; parsing, Python/Fraction
internals, comparisons outside wrappers and bit-operation costs are not fully
metered. The 512-bit logical workspace estimate was verified only after the
pass. It is not a hard memory bound. The exact executed checker source is
archived as `check-application-candidates-executed.py`; the maintained script
removes one immediately overwritten assignment without changing arithmetic.
No new candidate checking pass was run for that cleanup. These
limitations are retained explicitly rather than upgrading partial measurements
to enforced guarantees. Aggregate process-tree peak RSS, factor fill, OS runtime
dependency hashes, and complete authoring/review CPU/RSS costs are Unavailable.
No process memory ceiling was demonstrated. No missing measurement is zero.

## Disposition and reproduction

No application cohort meeting ticket 74's success gate was established. The
decisive missing evidence is originating operational use and relevance for the
general domain; two secondary-reference original dual packets also remain
unusable. Having installed and run both references is substantive new evidence,
but does not repair those gaps or reopen ticket 73's design. Ticket 75 is
inapplicable **for this attempt**. Original-chain successors, now numbered
76–78, remain inapplicable for their original chain. A new scope requires a
separate investigation; no existing allowance resets here.

The parent specification, all ADRs, historical evidence and ticket 73 remain
unchanged. The preservation receipt checks all 62 direct authorities listed
by ticket 73. Retain `combined-comparison-rounded-v1`, provisional faer 0.24.4
and experimental eta cap 8. LP-engine planning stays blocked. Operational
changes, new supported basis answers, resolved original declines and owned
constructor calls are all zero. No adoption, production integration, bindings,
integer search or whole-solver competitiveness claim is authorized.

Reproduction must use a fresh disposable checkout/output directory: import and
reference supervisors intentionally refuse to overwrite their first attempt.
Use the frozen wheels with system Python 3.9 in an isolated environment; verify
artifact digests first. Run `scripts/import_application_models.py`,
`scripts/audit_application_imports.py`, `scripts/setup_application_references.py`
and `scripts/run_application_references.py`, followed by
`scripts/check_application_candidates.py`. The auditor/checker/supervisor use
Python 3.14; workers use Python 3.9. Exact vector bits/timings can vary by
platform or solver build; compare original-model residual obligations, not just
scalar objectives. Any replay is a **new**, separately charged attempt; it may
not overwrite or replenish this closed evidence. The
[validation record](benchmarks/application-evidence-v1-validation.md) records
read-only artifact verification, existing tests and independent review.
