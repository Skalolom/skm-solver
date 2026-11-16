# 63: Demonstrate a replacement witness contract

**What to build:** Give the maintainer a distinct, falsifiable certification-interface proposal that addresses ticket 62's nondyadic witness obstruction, with an independently checkable nonzero demonstration and explicit replacement guarantees. Establish why the proposed representation or status semantics could support reliable original-model LP conclusions, or reject it with a concrete mathematical reason before another retained-obstruction experiment.

**Blocked by:** None (can start immediately; ticket 62 is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-16, distinct rational witness proposal;
no architectural adoption. See the [contract](../../../docs/rational-witness-contract.md),
[demonstration and authority manifest](../../../docs/benchmarks/rational-witness-demonstration-v1.json),
[cost boundary](../../../docs/benchmarks/rational-witness-demonstration-v1.cost.json)
and [validation](../../../docs/benchmarks/rational-witness-validation-v1-2026-11-16.txt).

- [x] Start from ticket 62's retained-architecture disposition and the rejected point-binary64 contract. Preserve the exact one-third and minimum-subnormal counterexamples. Explain precisely how the new representation or explicitly weaker status guarantee addresses the obstruction; larger caps, a renamed refusal or the unchanged rejected representation are insufficient.
- [x] Define a distinct proposal identity and separate private numerical candidates, supported normal/transpose basis answers and original-model LP conclusions. Specify representations, arithmetic assumptions, model/objective/bounds/revision binding, transformations, mappings and failure outcomes at each boundary. State every changed correctness obligation and its benefits, losses and unresolved assumptions without adopting it.
- [x] Derive sufficient original-model primal/dual bounds, feasibility, optimality/gap, infeasibility and unboundedness conditions for free, fixed and unbounded variables. Distinguish exact existence/status claims from tolerance-qualified diagnostics. Do not infer stationarity or a valid lower bound from small residuals where unbounded variables make that inference invalid.
- [x] Publish an independently checkable nonzero worked example and adversarial residual controls, including the nondyadic and subnormal cases. Demonstrate the proposed candidate-to-conclusion boundary with explicit checking work, or publish a decisive rejection. Separate a mathematical existence argument, an offline reference and a feasible bounded operational checking procedure; none silently substitutes for another.
- [x] Preserve retained supported-answer forward 1e-10, backward 1e-12, tighter valid caller limits, valid zero backward, invalid zero forward and original-coordinate/intermediate bounds unless a distinct change is explicitly proposed. Define nominal, Unknown, Fixed-conditional and Box semantics; sampled corners and nominal success supply no whole-box theorem.
- [x] Preserve general sparse dual revised simplex as the intended domain. Address signed, nonnormal/indefinite/saddle/orthogonal/rotation, graded, independently ordered, fill-producing and beyond-64 structures. Any proposed domain narrowing needs separate application evidence and a separate architectural decision; do not assume finite variable boxes or dyadic optima without declaring the restriction.
- [x] Specify finite complete numerical/search, representation/construction, proof/checking, transformation, fill and storage limits, charging failed/discarded/fallback work. Keep inherited shared numerical allowances intact and expose all new work, including any exact reconstruction. Define feasible decoding/reference/process limits for the actual retained corpus, with honest hard-memory and backend-fill boundaries. Offline rational references are separate from operational guarantees.
- [x] Explain implications for speculative pricing/ratio choices, degeneracy, irreversible LP/node decisions, transactional candidate/certified state, updates, recovery and basis warm starts. Identify the relationship to the sparse revised simplex and eta-update decisions, including reconsideration of deferred exact certification if applicable. Define a bounded ticket-64 protocol, actual input identities and pass/rejection criteria; a negative result is valid and must not trigger invented successor integration.
- [x] Preserve all 110 original planned requests, 30 additional independent requests, 206 original decline identities and original decision controls through reproducible authority references. Leave ticket 62, prior evidence, parent specification and existing ADRs unchanged. Retain the operational baseline, provisional faer, experimental eta cap 8 and blocked LP-engine planning; publish no production engine breakdown, bindings, integer search or whole-LP benchmark.

## Comments

### Implementation completed — 2026-11-16

Propose `rational-original-model-witness-v1` for a separately frozen bounded
ticket-64 experiment. Exact rational primal/dual witnesses demonstrate nonzero
Optimal for both `3*x=1` and the minimum-subnormal counterpart, including the
out-of-binary64 multiplier. Preserve the unchanged original point failures.
A public bounded checker and independent offline substitution reference cover
18 tiny static packets; original-model feasibility, primal/dual/gap, Farkas
and feasible-start/ray conditions handle free, fixed and unbounded variables.

Document unchanged basis accuracy/confidence/mapping limits, proposed complete
exact-construction/checking/fill/storage budgets, actual four-archive decode
preflight, inherited numerical allowances, transactional/warm-start obligations
and pass/rejection protocol for 64. All 110 planned, 30 additional and 206
decline identities plus twelve original controls retain pinned authorities.
Zero retained requests replayed or declines resolved in this demonstration.

Generic rational construction, hard memory, backend fill, differential evidence
and changing-basis integration remain unresolved. Keep retained policy,
provisional faer, experimental cap 8 and blocked LP-engine planning. Existing
ADRs, ticket 62, prior evidence and parent specification remain unchanged.
