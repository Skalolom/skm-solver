# 74: Establish representative application LPs and usable candidates

**What to build:** Give the maintainer a reproducible, application-backed evidence package with complete original LP inputs and usable numerical candidate information, sufficient to decide whether a new sparse construction investigation is justified after ticket 73's negative result. Deliver the evidence or a precise negative result within predeclared finite bounds.

**Blocked by:** None (can start immediately; ticket 73 is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-20, negative cohort result.
See the [investigation](../../../docs/application-evidence-investigation.md),
[frozen plan](../../../docs/benchmarks/application-evidence-v1-plan.md),
[evidence inventory](../../../docs/benchmarks/application-evidence-v1.json) and
[validation](../../../docs/benchmarks/application-evidence-v1-validation.md).

- [x] Start a distinct investigation with finite acquisition, reference setup/build/run, import, candidate checking, storage, wall-time and failure allowances declared before work. Include unsuccessful, discarded and permission-escalated transport work; preserve every attempt and explain deviations. Permit bounded reference installation/build and solving as needed; absence of preinstalled tools alone does not establish that evidence cannot be obtained.
- [x] Select a bounded cohort of genuine application LPs with documented originating use, provenance and intended workload relevance. Justify the selection against the general two-sided-row/variable-bound domain and record uncovered structures, unavailable inputs and selection bias. Previously acquired Netlib files may be reused as screening inputs, but benchmark membership alone does not establish application representativeness. Synthetic equality probes, manufactured optima and analytic counterexamples remain separate controls.
- [x] Preserve complete original coefficients, row and variable bounds, objective sense/offset and input identities. Freeze a reproducible import into nominal binary64 bits, including decimal interpretation, defaults, variable/row ordering and mappings. Independently check the imported model against the source; hashes alone do not establish mathematical equivalence or source confidence.
- [x] Obtain usable primal/dual candidate vectors and available basis, feasible-start or ray information appropriate to each selected model and intended request. Bind candidates to the exact model, settings and generating executable. Check original-coordinate feasibility, multiplier signs, stationarity, objectives and status obligations independently; distinguish approximate numerical candidates from exactly valid witnesses. Published scalar objectives or solver status strings alone are insufficient.
- [x] Obtain pinned HiGHS and SCIP comparison evidence within the declared setup/run allowance: source/release, executable/dependency/platform identities, settings, complete inputs, returned outputs and original-model validity checks. Preserve discrepancies and Unavailable references. Reference outputs are offline evidence and untrusted candidate information, not owned operational construction or a replacement for original-model mathematics; any later use as a constructor input must be explicit and separately costed.
- [x] Publish per-model intended use, structural coverage, useful candidate availability, missing evidence and complete scoped successful/failed/setup/checking costs. Distinguish logical and encoded storage, observed process memory and any actually enforced hard bounds. Missing measurements stay Unavailable; failed work cannot be hidden or used to replenish allowances.
- [x] Conclude explicitly whether a representative cohort with usable candidate information has been established for ticket 75. If it cannot be established within the declared bounds, publish the decisive limitation and make ticket 75 inapplicable for this attempt. Do not invent support, silently narrow the domain or treat external numerical agreement as exact mathematical authority.
- [x] Preserve ticket 73's negative result, the parent specification, ADRs, historical evidence, retained operational policy, provisional faer and experimental eta cap 8. Keep LP-engine planning blocked. Authorize no adoption, production integration, bindings, integer search or whole-solver performance claim; the renumbered original successor tickets 76–78 remain inapplicable for their original chain.


## Comments

### Implementation completed — 2026-11-20

Checked boxes record completed investigation/disposition obligations, including
precise negative and Unavailable results; they do not assert every positive
evidence gate was met. This is a distinct bounded attempt from ticket 73.

Preserve all three complete original MPS inputs; freeze binary64 imports with
names/orders, objective/defaults and mappings. Independently audit every source
coefficient/default and decimal rounding cell. Both reference readers also
match the frozen mathematical models before solving.

Install hash-pinned HiGHS 1.12.0 and SCIP 10.0.0 / SoPlex 8.0.0 via PySCIPOpt
6.0.0; preserve complete wheel/executable/dependency identities, settings,
outputs, vectors, HiGHS bases and costs. Run six single-shot reference solves.
Four raw primal/dual packets pass the predeclared numerical criteria. SCIP's
AFIRO/ADLITTLE dual captures fail original-coordinate signs/gap checks; retain
them without claiming SCIP solved the primal model incorrectly. No packet is
an exactly valid Optimal witness. No reconstruction or corrective solve occurs.

No representative cohort is established: originating operational uses and
maintainer workload relevance remain Unavailable, and general bounded-row/
variable-bound structural coverage is insufficient. Benchmark membership and
scalar objective agreement do not fill these gaps. Ticket 75 is inapplicable
for this attempt. Original-chain successors 76–78 remain inapplicable.

Close research after 535 seconds under the frozen 3,600-second administrative
allowance. Charge all nine direct transfers including failed DNS and its
escalated continuation, discarded metadata selection, installation, six solves
and six checks (two rejected). Separate logical/encoded storage, process RSS,
actually enforced timeouts and Unavailable hard process-memory/full-cost data.

Preserve ticket 73's negative design result, parent specification, ADRs,
historical evidence, retained policy, provisional faer and eta cap 8. Keep
LP-engine planning blocked. Zero operational changes, owned construction calls,
new supported basis answers or resolved original declines; no adoption,
integration, bindings, integer search or whole-solver performance claim.
