# One documented operational LP — ticket 75

**Negative result. Ticket 76 is inapplicable for this attempt.** The finite
investigation did not establish one complete, documented operational LP with
independently checked candidates from both pinned references. It reached its
12-failure stop after 706 seconds. No automatic retry is authorized.

Useful partial evidence survives: STANDATA has independently audited inputs
and two usable approximate Optimal packets; new SCIP captures of historical
AFIRO/ADLITTLE also pass the numerical criteria. However, the application paper
contains GUB constraints absent from the supplied STANDATA input. STANDMPS is
the relevant explicit-row lead, but its application relationship remains
unresolved, it has no SCIP run, and its HiGHS packet is **unchecked post-limit
work**. None of these facts supplies the missing complete example.

The [frozen plan](benchmarks/documented-application-v1-plan.md),
[closure and failure ledger](benchmarks/documented-application-v1/closure.json),
[source record](benchmarks/documented-application-v1/source-discovery.json) and
[inventory](benchmarks/documented-application-v1.json) preserve this distinct
attempt. [Ticket 74](application-evidence-investigation.md) and
[ticket 73](application-backed-construction-investigation.md) stay closed with
their negative results. Their remaining allowances were never reused here.

## Application selection and the source distinction

Selection began with operational documentation of refinery, utility and
forestry planning. BLEND's textbook-variant description did not establish an
operational instance; GREENBEA/B exceeded the frozen size ceiling. General
FORPLAN literature did not identify the particular Netlib input. These leads
were not converted into admitted application models merely because names or
published optima existed.

Bixby and Fourer's contributor account links STANDATA to production/blending
work used by an oil refining company. Their Appendix A describes modifications,
including GUB conversion, and Table 1-1 describes a 468-row/1,075-column model
with 3,686 coefficients including the objective. The archived technical report
is retained for assessment; a company identity, operating dates, units, detailed
business semantics, modification history and original corporate data remain
Unavailable. This supports an application-origin lead, not a claim that the
saved bits were deployed by the operator. [Bixby and Fourer, Rice report 86-18](https://repository.rice.edu/server/api/core/bitstreams/a769d6c0-a73a-4816-bbd8-ff5cf7899e80/content).

Netlib distinguishes STANDATA, STANDGUB and STANDMPS: deleting GUB markers
from STANDGUB gives STANDATA, while STANDMPS expresses the GUB constraints as
explicit rows. Its archive also attributes these inputs to Fourer's consulting
work and specifies minimization. These distribution changes must remain
visible. [Netlib archive notes](https://netlib.org/lp/data/readme).

We initially selected STANDATA from the application description, before
solving it. Its missing GUB rows became clear when inspecting the paper's
table. We then selected the second and final permitted input, STANDMPS, before
running that model. The source NAME card explicitly retains `(STANDATA)`.
Dimensions match the paper, but an exploratory comparison requiring every
common named row to be identical failed. The earlier comparisons of column
order, objective and variable bounds passed. No corrected mathematical
relationship audit was completed before the failure ceiling; a name, alias,
dimension or hash cannot fill this gap. The failed assertion is an unresolved
relationship check, not proof of incorrect MPS import or proof the archive is
wrong.

Both saved inputs are application-derived archive candidates, not newly
generated examples or synthetic substitutes. STANDATA cannot be promoted to
the complete application gate after its distinction from the documented
GUB-complete formulation became apparent. No general representativeness is
inferred from these two related historical files.

## Original inputs, interpretation and audit

Complete COIN-OR Data-Netlib gzip inputs and their unchanged decoded MPS bytes
are retained in `benchmarks/documented-application-v1/`. Mutable download URLs
are locators; saved bytes and digests identify the actual inputs. No application
coefficient, row, bound, objective or default was changed to obtain candidates.

| Input | Constraint rows | Columns | Matrix entries | Equality / upper rows | Fixed / other finite-upper variables | Role |
| --- | ---: | ---: | ---: | --- | --- | --- |
| STANDATA | 359 | 1,075 | 3,031 | 160 / 199 | 16 / 104 | Checked screen; lacks documented GUB rows |
| STANDMPS | 467 | 1,075 | 3,679 | See frozen model | 16 / 104 | Explicit-GUB application lead; incomplete evidence |

The importer freezes nearest-even decimal-to-binary64 values as canonical hex
strings, with original row/column names and ordering. Rows follow ROWS order
excluding the sole N objective; variables follow first COLUMNS occurrence;
matrix entries use ascending variable indices. Both are minimization, zero
offset; absent RHS is zero; default variable bounds are zero to positive
infinity. Explicit UP and FX values are preserved, including nonzero fixed
variables. A nonzero objective RHS/offset, RANGES, integrality markers, other
bound types, duplicate cells, multiple vectors/objectives and unsupported
headers are explicitly refused. This is a narrow evidence utility, not an
operational MPS parser or implementation of the whole target domain.

The initial STANDMPS import refused its parenthesized NAME annotation. That
failure and the unnecessarily attempted dependent audit are retained and
charged. A CLI regression first reproduced the refusal. The correction permits
and preserves precisely `STANDMPS (STANDATA)` metadata; other metadata stays
unsupported. The corrected second import/audit consumed the remaining permitted
attempts. Initial importer/auditor sources are archived beside the results;
final sources identify the corrected execution.

The separate fixed-field auditor imports neither producer nor solver. It
checks every source coefficient, original side, objective/default, finite bound,
name/order and alias. Exact decimal rationals must lie in the supplied binary64
rounding cell, including the even-bit midpoint rule. Both imports pass; this
establishes source-to-import mathematics, not uncertain-source truth or the
unresolved relationship between the two application formulations. Both reference
readers also compare all original mathematical fields before their runs.

The source data have no confidence/uncertainty declaration. No whole uncertainty
box is claimed. General ranged rows, free variables, maximization, nonzero
offsets, infeasible/unbounded requests, lineality, independent application
families, grading, condition numbers and factor fill remain uncovered or
unmeasured. Two files from one lineage cannot establish cohort coverage.

## Pinned references and original-coordinate checks

Reuse ticket 74's saved highspy 1.12.0, PySCIPOpt 6.0.0 and NumPy 2.0.2 wheels
and isolated Apple Python 3.9.6 environment. Before reuse, check the wheel,
Python executable and all recorded native-library digests and inspect runtime
versions. Each worker checks executable/native identities again. The runtime
reports HiGHS 1.12.0, SCIP 10.0.0 and SoPlex 8.0.0 on macOS 26.6.2 ARM64.
SCIP's source Git commit/build recipe and full OS dependency identities remain
Unavailable; its release wheels and executed libraries are pinned. Historical
installation/transport costs remain in ticket 74. No new installation/build
or environment creation occurred.

Five workers are charged, including the post-limit one. Complete settings,
inputs, stdout/stderr, x, row-dual/reduced-cost vectors, objective and identities
are retained for each. HiGHS supplies `.sol`, `.bas` and basis statuses. The
bases are untrusted and not independently rank/conditioning certified. SCIP's
basis is Unavailable. Returned x vectors are approximate feasible-start
candidates, not exactly valid starts. No auxiliary ray or contradiction solve
was requested for these finite Optimal requests.

SCIP captures mark all original linear constraints modifiable and disable
linear propagation, bound tightening and dual reductions, preserving rows for
direct original-coordinate dual capture. These settings alter reference
processing, not LP coefficients or constraints. New AFIRO/ADLITTLE captures
retain all 27/56 original rows, versus historical captures' 25/53 LP rows, and
pass the original-model numerical checks. In AFIRO, singleton rows X05/X27
correspond to the two missing duals and inappropriate original reduced costs.
This supports the row-to-bound capture diagnosis; it is not an isolated causal
experiment separating every changed setting. Historical failed packets and
checks are neither overwritten nor reclassified.

For minimization, the mapping is `c - Aᵀ*pi - rc = 0`. Positive signed pi/rc
uses an original lower side; negative uses an original upper side. Equalities
and fixed variables permit either sign. A sign selecting an absent side is
reported as a violation, never clipped. The formal dual objective sums the
original offset and each multiplier times its selected original row/variable
side. It is a mathematically valid lower bound only when all exact obligations
hold. No scaling/permutation or objective normalization map is hidden.

The checker reuses ticket 74's solver-free exact-dyadic arithmetic, checking
every original row/bound, sign, stationarity equation and objective. Its CLI
wrapper shares serialization/identity helpers with the importer, but no import
or reference-solver mathematics. Numerical criteria were frozen before any
candidate: primal/stationarity 1e-7 absolute, signs 1e-9, objective/report/gap
1e-6 times `max(1, |primal|, |formal dual|)`. Complementarity and exact residuals
are reported. Status strings alone provide no mathematical authority.

| Checked packet | Primal objective | Approximate numerical gate | Exact Optimal witness |
| --- | ---: | --- | --- |
| STANDATA / HiGHS | 1,257.6995 | Pass | No |
| STANDATA / SCIP, new capture | 1,257.6995 | Pass | No |
| AFIRO / SCIP, new capture | See packet | Pass | No |
| ADLITTLE / SCIP, new capture | See packet | Pass | No |
| STANDMPS / HiGHS, post-limit | Unchecked | Not evaluated | Not established |
| STANDMPS / SCIP | Unavailable | No invocation | Not established |

For STANDATA, both checked packets have maximum primal violation about
4.26e-14, zero sign violation, stationarity residual about 8.88e-15 and signed
primal-minus-formal-dual gap about -1.42e-14. These are approximate numerical
packets, not exact witnesses or exact lower bounds. New ADLITTLE/SCIP still has
a tiny nonzero sign violation below the frozen numerical tolerance; it is
reported without clipping. All four fail exact primal/stationarity/gap
obligations. Complete exact fractions and scoped costs remain in the check
packets. No owned constructor consumed these external answers.

## Costs, stop deviation and enforcement limits

Seven web invocations, six direct transfers, three import attempts, three audit
attempts, five reference workers and four candidate checks are charged. Direct
transfers include sandbox DNS failure, its permission-escalated empty HTTP 202
continuation, a 404, successful PDF and both gzip inputs. Failed/excluded sources,
PDF-tool absence, the dependent missing-file search, rejected header, dependent
audit and failed relationship comparison all consume the same allowance.

The twelfth failure was the relationship comparison. A HiGHS worker later in
the **same tool batch** still ran. That breached the administrative stop rule;
retain and charge it, but do not check or use its result to satisfy the gate.
No further source discovery/acquisition/import/solve/candidate checking occurred.
The closure receipt records the full deviation. This is a bounded negative
disposition with a disclosed execution error, not a claim of strict budget
compliance. Tests, read-only artifact verification, publication and review are
separate and cannot reopen evidence work.

Two earlier overlapping direct requests independently wrote `attempt=3` in
the reused transport logger. Both records remain. The count is **six records**,
not the maximum ordinal; URLs/timestamps distinguish them. Nothing is omitted
or refunded. The remaining measurements are in the inventory, with enclosing
subprocess spans separate from nested import/audit/solve/check spans.

Logical model payload is a scalar/index-layout estimate; it excludes names,
JSON, Python objects and solver memory. File bytes measure encoded storage.
The checker reports a logical scalar-slot workspace reservation, verified
after arithmetic, and observed operand widths. Its stricter 5M wrapper-operation
ceiling is within the declared 10M ceiling; wrapper charges exclude gcd/parsing
internals and some comparisons. None of these values is a process memory
bound. Process `ru_maxrss` is scoped to each observed worker/checker; aggregate
process-tree memory, hard process-memory bounds, full authoring/review CPU/RSS,
discovery-service costs and unwrapped diagnostic timing remain **Unavailable**.

Transport enforces response-byte admission and checks elapsed time while
reading; a blocking read can consume its socket timeout before the next elapsed
check, so a strict absolute 60-second transport deadline is not demonstrated.
Process-group timeouts are enforced at 45 seconds for reference workers and
60 for wrapped import/audit/check invocations. Shared investigation/failure,
storage, inspection and packaging allowances are administrative observations,
not an OS-wide supervisor. No universal hard bound is claimed.

## Reproduction and disposition

Read-only reproduction starts by verifying inventory hashes and source bindings;
it must not rerun a closed evidence packet in place. To reproduce numerical
work, use a **fresh directory and a newly declared budget**. Copy the desired
original `.mps`, verify its archived digest, then run:

```text
python3 scripts/documented_application.py import NEW/model.mps NEW/model-model.json
python3 scripts/audit_documented_application.py NEW/model.mps NEW/model-model.json NEW/model-audit.json
```

Use the selected model's real filename (for example `standmps`), not the literal
placeholder `model`, for the following reference/checker commands. Reuse the
recorded environment only after wheel/executable/library/runtime identity
checks. If absent, create an isolated Python 3.9 environment and install the
three archived ticket-74 wheels offline with `uv pip install --no-index
--no-deps --python ENV/bin/python WHEELS...`. Preserve setup output, installed
package inventory and all native/executable digests. A different runtime needs
a new identity receipt. Copy `reference-identity.json` into NEW only when it
accurately describes that environment; adapt its executable path/digest if
rebuilding. No credential, network service or commercial solver is required.

```text
python3 scripts/record_documented_work.py --timeout 45 NEW solve standmps-highs -- ENV/bin/python scripts/run_documented_references.py NEW standmps highs
python3 scripts/record_documented_work.py --timeout 45 NEW solve standmps-scip -- ENV/bin/python scripts/run_documented_references.py NEW standmps scip
python3 scripts/check_documented_application.py NEW standmps highs NEW/standmps-highs-check.json
python3 scripts/check_documented_application.py NEW standmps scip NEW/standmps-scip-check.json
```

The scripts refuse existing model/candidate/check outputs. Check both process
exit and mathematical result: a checker can complete successfully and return
an unusable candidate. Exact vector bits/timings can differ by platform/build;
assess original-coordinate obligations. The import/check utilities have finite
local guards but are not a shared investigation supervisor. The maintainer must
charge every failed/setup/corrected invocation and stop before launching the
next action when an allowance is exhausted. Initial source snapshots and failed
receipts allow replay of the observed refusals separately; reproducing the
unresolved relationship requires fresh authorization/budget, not a hidden retry.

No documented complete example is established. The decisive gap is not absence
of installed references: both are pinned and demonstrably ran. It is incomplete
full-formulation/application evidence within the declared attempt, aggravated
by failed discovery/tooling and dependency scheduling. This does not prove
such evidence is unobtainable in a properly authorized future investigation.

Keep LP-engine planning blocked, `combined-comparison-rounded-v1`, provisional
faer 0.24.4 and experimental eta cap 8. Preserve the specification, ADRs,
tickets 73–74, historical obstructions and policies. This work makes no
operational changes, owned constructor calls, new supported basis answers,
adoption, integration, bindings, integer-search or whole-solver performance
claim. Ticket 76 is inapplicable for this attempt; tickets 77–80 remain stopped.
