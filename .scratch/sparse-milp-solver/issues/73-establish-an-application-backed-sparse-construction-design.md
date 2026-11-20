# 73: Establish an application-backed sparse construction design

**What to build:** Give the maintainer an application-backed, mathematically defensible design for bounded general sparse candidate generation and certificate construction, addressing the decisive gap in ticket 72. Deliver a bounded design investigation with explicit success and failure criteria, or a precise negative result that stops this chain.

**Blocked by:** None (can start immediately; ticket 72 is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-20, negative selection result.
See the [investigation](../../../docs/application-backed-construction-investigation.md),
[evidence inventory](../../../docs/benchmarks/application-construction-investigation-v1.json)
and [validation](../../../docs/benchmarks/application-construction-investigation-v1-validation.md).

- [x] Reconcile the retained architecture and ticket 72's permitted next investigation. Identify the materially new argument relative to the rejected constructors; diagnostic repairs, larger caps and additional unchanged static families do not qualify.
- [x] Identify a bounded, reproducible cohort of representative original bounded-row/variable-bound application LPs, with provenance, intended use, original coefficients/bounds/objective and usable candidate information. Justify representativeness and record unavailable inputs; do not relabel synthetic equality probes or manufactured easy witnesses as application evidence.
- [x] Define the intended domain, candidate inputs and outputs, requested original-model bounds/status, certificate representation, confidence and failure semantics, and the distinction between witness existence, candidate accuracy, bounded construction availability and supported basis-answer availability.
- [x] Explain mathematically how the proposed design addresses vertex-free lineality, graded and near-singular reconstruction, coupled feasible-start/ray prefix exhaustion, and larger dimensions. Address signed, nonnormal/indefinite/saddle/orthogonal/rotation, independently ordered and fill-producing structures. State unresolved cases and any domain narrowing; narrowing requires separate application evidence and an explicit architectural decision.
- [x] Predeclare finite shared search, numerical solve, reconstruction, checking, encoding, storage and failure budgets, including failed/discarded/fallback work and rules preventing retries or delegated work from replenishing allowances. Distinguish logical payload, backend fill, process memory and hard bounds.
- [x] Specify a bounded demonstrator and falsifiable evaluation criteria, including retained negative cases, application models, independent original-model checks and pinned HiGHS/SCIP comparisons. Declare how missing reference evidence and resource refusals will be reported without granting unsupported mathematical authority.
- [x] Conclude either that a materially new design and argument justify ticket 74, or publish the decisive negative result and state that tickets 74–76 are inapplicable for this chain. If representative application evidence or a defensible argument cannot be obtained within the investigation's declared bounds, stop rather than inventing support.
- [x] Preserve the parent specification, ADRs, historical evidence and ticket 72's retained architecture, provisional faer and experimental eta cap 8. This investigation authorizes no adoption, integration, production LP-engine breakdown, bindings, integer search or whole-solver performance claim.


## Comments

### Implementation completed — 2026-11-20

Negative branch: no complete design selected and no representative application
cohort with usable candidate information established. Checked boxes record
addressed investigation/disposition obligations, not achieved application or
construction success. Preserve ticket 72 and the blocked planning gate.

Investigate homogeneous primal/dual embedding with exact reconstruction,
materially different from active-set/conic-prefix enumeration. Prove the
shifted skew-symmetric projection is nonsingular, then distinguish that lemma
from original-coordinate accuracy and bounded exact availability. Give an
explicit 17-variable, 33-entry bounded-row counterexample to the proposed
16,384-bit reduced-rational reconstruction bridge; it needs 17,185 denominator
bits at the unique optimum. This analytic obstruction is not application
evidence or an impossibility theorem for other algorithms.

Acquire all three declared Netlib MPS inputs with complete original data and
compressed/decoded identities, record provenance and structural counts, and
explain why their application representativeness and candidate information
remain unestablished. Retain three sandbox DNS failures and three required
escalated continuations as a procedural deviation, with costs. HiGHS/SCIP
builds, candidate packets, differential runs and hard process-memory evidence
are Unavailable. No constructor or reference solve is run.

Publish intended outputs, original-model certificate/checking obligations,
confidence/refusal semantics, all structural gaps, shared finite prospective
budgets and falsification gates. The envelope is rejected, not a selected
demonstrator freeze. End research within the predeclared limit; validation
and review cannot reopen it. Mark tickets 74–76 inapplicable for this chain.
Preserve parent specification, ADRs, historical evidence, provisional faer
and experimental eta cap 8; operational changes/new basis answers/resolved
original declines are zero. No adoption, integration, production breakdown,
bindings, integer search or whole-solver claim.
