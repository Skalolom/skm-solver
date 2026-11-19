# 68: Construct bounded-row optimality and gap certificates

**What to build:** Demonstrate or refute a finite candidate-to-certificate procedure that constructs useful nonzero original-model Optimal and Gap witnesses for genuine two-sided-row and variable-bound LPs. Give the maintainer an independently checkable construction result, including honest refusals and complete costs, rather than another equality-only witness demonstration.

**Blocked by:** 67 — Correct the uncertified-gap reporting boundary.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-19, bounded small-vertex-LP research result.
See the [proposal](../../../docs/bounded-certificate-construction.md),
[results](../../../docs/bounded-certificate-construction-results.md),
[v2 freeze](../../../docs/benchmarks/bounded-certificate-construction-v2-frozen.json),
[capture](../../../docs/benchmarks/bounded-certificate-construction-v2.json) and
[validation](../../../docs/benchmarks/bounded-certificate-construction-v2-validation-2026-11-19.md).

- [x] Use ticket 67's corrected boundary and ticket 66's retained baseline. Specify a distinct construction proposal, its intended/supported domain, actual candidate inputs, mathematical argument, finite algorithm and pass/rejection criteria. Separate witness existence, an offline reference and the bounded operational construction procedure.
- [x] Construct primal/dual witnesses from declared LP candidate information through a bounded procedure, not by importing offline exact answers, known generating optima or hand-authored witness packets as construction successes. Charge the numerical/search/reconstruction work needed to obtain candidates and explain dependencies on candidate quality or active-set information.
- [x] Demonstrate nonzero Optimal and valid positive-gap conclusions on actual two-sided rows and variable bounds, with free, fixed, one-sided and unbounded variables, objective offsets and explicit objective-sense handling. Include nontrivial inequality multipliers and active bounds; equality projections or finite-variable-box assumptions alone do not satisfy the intended general LP domain. Declare unsupported adapters honestly.
- [x] Independently check original-model primal feasibility, signed dual feasibility/stationarity, objective bounds and gaps from actual supplied bits. Include nondyadic/subnormal, degenerate, near-singular and misleading-small-residual controls. A free variable with unchecked stationarity residual cannot yield a finite lower bound. Incorrect conclusions fail accuracy regardless of availability.
- [x] Bind witnesses to the complete original model, objective, bounds, revision, declarations and mappings. Account for lower-side negation, permutations, scaling/preprocessing and objective restoration; unsupported transformations must refuse rather than certify a rounded transformed system as original.
- [x] Declare finite combined numerical/search, exact reconstruction, checking, operand-bit, representation, fill and storage limits before demonstrations. Charge failed/discarded/fallback work without replenishing shared allowances. Separate operational work from offline references; distinguish logical payload, backend fill and measured process memory, retaining unavailable measurements.
- [x] Preserve the supported basis-answer interface and its accuracy/intermediate/confidence obligations, or explicitly propose and justify every intended change without adopting it. Rational LP certificates do not resolve the retained inverse-bound obstruction or turn original declines into supported basis answers. Unknown, Fixed and Box authority remain distinct.
- [x] Publish a frozen end-to-end demonstration with independent references, public-boundary adversarial regressions, reproducible evidence and a bounded ticket-70 evaluation protocol. A decisive negative result with a concrete mathematical/architectural reason is valid; it must not trigger invented integration or an unchanged readiness/cost cycle.
- [x] Preserve all historical request/decline/control identities, ticket 66, parent specification, ADRs, provisional faer, experimental eta cap 8 and blocked planning. Explain how operational exact construction would reconsider ADR 0003's deferral while leaving the sparse revised simplex and eta-update decisions unadopted by this experiment. Publish no production engine, bindings, integer search or whole-solver claim.


## Comments

### Implementation completed — 2026-11-19

Publish distinct bounded-active-set-v1 construction: deterministic numerical
active-side search supplies candidates, then original-bit exact primal/dual
reconstruction and ticket-67 corrected checking share one finite allowance.
No offline exact solutions or final witness packets are construction inputs.
Declare small vertex-LP support and genuine availability losses for lineality,
near-singularity, search prefixes, storage and dimensions; general sparse LP
construction remains unresolved. Refusal proves no infeasibility/unboundedness.

Frozen v2 demonstrates 29 cases: 13 Optimal (12 nonzero), two positive Gap,
seven Inconclusive, four Invalid and three ResourceLimit. Independently check
actual two-sided rows, nontrivial signed inequality multipliers, free/fixed/
one-sided variables, active bounds, offsets and both objective senses. Include
subnormal/nondyadic bits, degeneracy, misleading residuals, original permutations,
unsupported adapters and Unknown/Fixed/Box authority. Ten public corruptions
are rejected, including a rebound tiny free-variable stationarity residual.

Charge 251,159 construction steps, 358 active combinations, 397 numerical
solve attempts and 19 reconstructions (including a discard), plus 39M reserved
independent steps across 68 CLI calls. Preserve complete scoped successful/
failed inputs, results, phase ledgers, timing and process high-water memory;
logical payload, dense workspace and backend fill remain distinct. Keep
unavailable aggregate development/historical costs explicit. Preserve the
unexecuted v1 freeze/source snapshot; strengthen the Box fixture under v2,
with all final cases replayed after correction. No failed allowance is reset.

Independent Standards and Spec reviews have zero unresolved findings after
resource corrections and one prose sign correction. Eleven focused tests,
full Python suite (235 tests/78 configured skips), all 113 Rust tests, cargo
check, formatting and Clippy pass. Full command outputs and separate new
verification/review costs are in validation.

Pin all historical request/decline/control captures and unchanged operational
sources, parent specification and ADRs. New LPs do not replace missing original
LPs. Zero new supported basis answers; none of 206 original declines resolved.
Retain both directional accuracy/intermediate/confidence obligations, ticket 66,
provisional faer, experimental eta cap 8 and blocked planning. Operational exact
construction would reconsider ADR 0003 only by a separate explicit decision.
Publish bounded ticket 70 evaluation protocol; no production engine, bindings,
integer search, successor readiness cycle or whole-solver claim.
