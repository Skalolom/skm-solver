# 59: Define an alternative certification contract

**What to build:** Give the maintainer a precise, testable alternative to mandatory uniform componentwise basis-inverse certification, starting from ticket 58's blocked verdict. Explain how numerical candidates and checked basis answers can support reliable original-model LP conclusions, or establish why the proposed alternative cannot supply a sufficient correctness argument. This ticket proposes a contract; it adopts no architectural revision.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-14, proposal/rejection only. See the
[contract](../../../docs/alternative-certification-contract.md),
[experiment inventory](../../../docs/benchmarks/alternative-certification-contract-v1.json)
and [validation record](../../../docs/benchmarks/alternative-certification-contract-validation-v1-2026-11-14.txt).

- [x] Reconcile the proposed contract with ticket 58's retained explicit opt-in combined-comparison-rounded-v1 baseline and its actual cancellation, original-coordinate, ordering and fill obstructions. State the material difference from the rejected comparison, energy, ordering, LU-defect and sparse-polynomial approaches; larger caps or renamed refusals alone are insufficient.
- [x] Distinguish unverified numerical candidates, supported normal/transpose basis answers and independently validated original-model LP conclusions. Define the evidence and failure outcome at each boundary; small residuals, generating vectors and successful numerical factorization alone cannot authorize a reliable conclusion.
- [x] Supply the mathematical assumptions and obligations connecting basis computations to pricing, ratio tests, primal/dual feasibility, optimality, infeasibility and unboundedness decisions, including degeneracy, basis updates, numerical recovery and basis warm starts. Identify any missing argument explicitly rather than assuming final solution checks validate every preceding decision.
- [x] Preserve general sparse dual revised simplex as the intended domain. Describe ordinary signed paths/bands, nonnormal/indefinite and saddle/orthogonal structures, rotations, independent orderings, grading, fill and dimensions beyond 64. Enumerate any proposed narrowing or weakened guarantee and its consequences without adopting it.
- [x] Preserve the existing supported-answer forward 1e-10, backward 1e-12 and tighter valid caller limits, valid zero backward and invalid zero forward, original-coordinate bounds and nominal/source-confidence distinctions. State explicitly whether any proposed internal interface changes these obligations; proposed changes remain separate from the retained operational contract.
- [x] Define finite complete-operation numerical, proof, transformation, checking, fill and storage limits, including failed/fallback work, and the transactional state and mapping invariants. Preserve existing shared numerical allowances for retained operations; expose any proposed new work rather than hiding exact references, exhaustive probing or replenished retries inside validation.
- [x] Specify a bounded end-to-end experiment for ticket 60 with concrete decision claims, actual retained input identities, independent reference methods, adversarial controls and pass/rejection criteria. Include a worked mathematical example or counterexample sufficient to make the proposed contract falsifiable; an evidence-backed rejection is a valid result.
- [x] Publish a distinct proposal identity, reproducible rationale and explicit unresolved obligations. Preserve the original 206 decline identities, historical policies/evidence, provisional faer, experimental eta cap 8, parent specification and ADRs. Keep LP-engine planning blocked and publish no production LP-engine breakdown, bindings, integer search or whole-LP benchmark.

## Comments

### Implementation completed — 2026-11-14

Publish `candidate-original-model-gate-v1`: distinguish private unverified
numerical candidates, unchanged supported basis answers and independently
validated original-model LP conclusions. Derive sufficient primal/dual, gap,
Farkas and feasible-point/recession-ray conditions and explain speculative
pricing/ratio decisions, degeneracy, state transactions, recovery and warm starts.

Reject this point-binary64 witness gate as a sufficient general replacement.
The feasible LP `min x; 3x=1` has no binary64 exactly feasible point or exact
stationarity witness, even though supported approximate basis accuracy is
possible. Rounded products and tolerance-qualified residuals cannot substitute
for the proposed exact claims. This negative result does not rule out other
representations or weaker status guarantees; those require distinct proposals.

Pin 110 actual retained/independent obstruction requests, original bits' hashes
and limit/direction associations; preserve all 206 original decline records
verbatim and link their original configuration/declaration identity authority.
Specify a bounded negative-verification experiment for ticket 60, with both
directional original-model probe constructions, positive/adversarial controls,
independent offline references, complete inherited/new work and resource limits.
The inventory is a plan; no new operational answer or experimental LP result
is claimed. Reproduce its input associations and worked rational examples.

Retain `combined-comparison-rounded-v1`, supported 1e-10/1e-12 accuracy and
tighter/zero-limit semantics, confidence meanings, original-coordinate mapping,
provisional faer and experimental cap 8. No source, parent spec, ADR or historical
evidence changes. LP-engine planning remains blocked.

Validation: 113 Rust tests and 106 executed Python tests pass; 78 Python skips
remain explicitly unexecuted. Typechecking, formatting, Clippy, both published
reproducers, original-input/hash checks, local links and whitespace pass.
Fresh-context Standards and Spec reviews each report zero findings; the Spec
review independently reproduces both mathematical examples and all 110 input
associations/206 retained records. No implementation tests added for this
proposal-only ticket. Existing unused `Infeasible` warning only.
