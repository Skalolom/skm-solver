# Selected policy basis lifecycle — selected-lifecycle-retained-v1

Ticket 43 completes the **negative-predecessor branch**. Retain the explicit
opt-in `BoundedPolicy::adopted()`, `combined-comparison-rounded-v1`, with **zero
operational additions and zero losses** against tickets 39 and 42. Tickets
40–42 justify no new signed/energy readiness session to integrate. The retained
changing-basis lifecycle passes fresh independent validation. General sparse
LP-engine planning remains blocked; ticket 45 owns that later decision.

## Selection and remaining blocker

[Ticket 39](connected-signed-planning-gate.md) retained comparison readiness
after connected interval non-adoption. [Ticket 40](dependency-controlled-certification.md)
evaluated `sparse-energy-gershgorin-v1`, with research union
`combined-comparison-rounded-energy-v1`. All 48 retained natural width-3 n128
requests across three rounds passed that research checker. Its 370 retained
additions per round did not justify general fresh-request adoption: ordinary
permuted and nonnormal/graded systems remained excluded.

[Ticket 41](bounded-ordering-equilibration.md) evaluated
`ordered-equilibrated-energy-v1` and union
`combined-comparison-rounded-energy-ordered-v1`. Two bounded ordering and exact
power-of-two equilibration proposals added no support beyond ticket 40. The
symmetric-part sufficient bound remains sensitive to independent permutations,
grading and original-coordinate output scaling. Graded width-1 n256/n512,
permuted width-3 n128, dimension-37 cycles, rotations and selected
saddle/orthogonal cases retain ordinary proof exclusions. These are not
demonstrated faer kernel defects. Research differences versus ticket 39's
interval union (66 additions and 760 losses per round) remain distinct from
the unchanged operational baseline.

[Ticket 42](reusable-basis-readiness.md) therefore retained the baseline, with
no new energy certificate cache, session or box guarantee. Lifecycle work cannot
turn accurate diagnostic candidates after refused initialization into usable
bases. Conditional adopted-candidate demonstrations, including connected signed
eta sessions beyond dimension 64, are inapplicable. The retained lifecycle
corpus includes dimension 1024; its finite successes do not repair the ordinary
signed-family exclusions. The next decision requires a bounded signed
inverse-action proof with useful original-coordinate componentwise bounds, or
explicit architectural reconsideration of the certification interface.

Historical signed-Schulz, block-32, connected-interval, energy and ordered-energy
experiments, actual counterexamples and evidence stay unchanged. `Default` and
`revised()` remain separate historical policies. Preserve the parent
specification, ADRs 0003/0008, provisional faer 0.24.4 and experimental eta cap 8.
No narrower general LP domain is assumed.

## Exact retained lifecycle contract

Initialization owns the supplied original sparse basis, numerical scaling,
policy, numerical LU and both sufficient comparison proofs. It proves
nonsingularity before any RHS, with zero raw solves and at most one LU attempt;
failure exposes no usable session. Readiness does not guarantee that every RHS
is transformable, representable or answerable within its limits.

Replacement constructs the **actual candidate basis** from the supplied sparse
column, strictly transforms its coefficients and rebuilds both directional
proofs for that candidate/configuration before attempting an eta update or
fresh numerical factorization. Original columns, numerical/eta state and
proof/mapping state commit together only after success. A rejected proposal
preserves the preceding usable basis, proof and eta chain. Failed requests
also preserve usable state and permit continuation. Successful recovery may
reset the eta chain on the same actual basis.

For proof ordering `C=P B`, normal RHSs map through `P` and solution coordinates
stay fixed; transpose solution/error coordinates map back through `P^T`.
Numerical scaling `N=R B D` instead maps normal RHS/answer through `R`/`D`,
and transpose RHS/answer through `D`/`R`. Positive proof weights have a separate
role. Every ordering and bound is checked against actual supplied coefficients.
Private owned proofs cannot be imported into a different basis or mutated
configuration; replacements rebuild them and numerical recovery reuses them.

Every returned answer separately needs original supplied-system relative
forward error `||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise
backward error `<= 1e-12`, respecting tighter caller limits. Backward zero is
valid; forward zero is invalid configuration, not silently relaxed. Coefficient,
witness and correction transforms remain strictly finite and reversible.
Only the opt-in primary-RHS path permits guarded finite underflow rounding,
accounted for in the original-equation enclosure. Small residuals, generating
vectors and offline references never authorize an operational answer.

Arithmetic assumptions remain IEEE binary64 nearest rounding, gradual
underflow, correct FMA and adjacent-float operations, without fast-math
reassociation. Singular/near-singular, unsafe-transform, inaccurate-small-residual,
stagnation, zero/tight-budget, tiny/subnormal and out-of-range controls retain
their explicit outcomes. Unresolved approximate representability stays
unresolved; an out-of-range exact point alone does not prove impossibility.

## Conditional source input confidence

Nominal supplied-bit accuracy, generating-vector discrepancy, RHS-generation
rounding and source uncertainty remain separate quantities. Unknown is
Unavailable; Fixed is the caller's assertion that real inputs equal supplied
bits. Missing assumptions alone do not discard a justified nominal answer.

Boxes declare finite nonnegative coefficient radii at original matrix positions,
including structural zeros, and RHS radii in the requested system's coordinates.
Transpose uses transposed coefficient radii and the corresponding proof mapping.
The comparison inverse bound must prove contraction below one throughout the
box, then enclose solution variation and combined nominal/source error.
Invalid declarations stay Invalid, valid unproved boxes Unsupported, and valid
declarations without a nominal answer Unavailable. The evaluator checks the
whole-box theorem; finite corner checks are supplementary. Signed/energy
research success supplies no new box guarantee after replacement.

## Complete-operation work and storage

For dimension `n` and supplied nonzeros `m`, initialization and each replacement
allow at most two proof orderings, 132 comparison checks and 128 weight passes.
Each check/pass costs `O(n+m)`; ordering/copy construction is bounded by
`O(n+m log n)`. The candidate proof is built once, including discarded proposals;
fallback cannot restart proof or numerical budgets. Replacement uses at most
one raw solve and one fresh numerical factorization attempt over the complete
operation, including failed eta checks and fallback.

Each request permits at most three shared corrections, one numerical fresh
attempt and `R+4 <= 7` raw attempts for `R <= 3`, including failed transformations,
witnesses and recovery. Requests perform no readiness search. Seven guarded
mapping checks, 22 residual/defect evaluations and 39 original-coefficient
sweeps bound nominal checking, 40 with optional input comparison. Input
confidence adds at most two inverse-bound applications, two visits per radius
entry and fixed vector passes, with no numerical solves. Vector transforms and
checks cost `O(n)` per bounded attempt. Neither reuse nor retry resets a budget.

Only initialization refusal with zero initial LU/raw work permits the separate
diagnostic path of at most `R+2 <= 5` raw solves, one initial LU and one fresh
attempt. It exposes no session and is never added to the operational seven.
The lifecycle's six inaccurate-small-residual controls use a separate at-most-two
raw diagnostic path. Exact references and exhaustive unit-RHS probing stay offline.

Owned original/scaled sparse matrices, proof matrix, weights and ordering have
`O(n+m)` payload; candidate copies/temporaries have the same order. Eta payload
contains at most `cap-1` n-component columns. These are finite derived bounds,
not a newly imposed byte cap. Backend LU may have quadratic fill and cubic
work; isolated backend fill/allocation and allocator overhead are unavailable.
Proof payload is distinct from reported original/scaled/eta payload; no isolated
proof-capacity measurement exists. New signed/energy reuse costs are inapplicable.
Research construction/ordering reservations from tickets 40/41 remain charged
research work in their frozen evidence, never an operational fallback allowance.

## Fresh deterministic evidence

The unchanged `adopted-lifecycle-v1` locked-release protocol executes sequentially
with faer `Par::Seq`, one warm-up and two measured rounds, reversing historical
mode order in the middle round. The 38-case corpus exercises both directions,
long eta sequences, scheduled refactorization, pivot/eta-overflow recovery,
ordering/strong-scaling changes, rejected singular/lossy columns and subsequent
continuation. Tiny requests occur after initialization and every replacement.

The [fresh full trace](benchmarks/selected-lifecycle-v1-2026-11-13.txt.xz) preserves
all actual columns/RHSs, revisions, certificates, intermediate candidates,
enclosures, decisions, failures and source/executable/dependency/platform
provenance. The immutable [fixture](benchmarks/adopted-lifecycle-fixtures-v1.json)
pins every non-timing record; it is replayed without regeneration. The
[independent evaluator](../scripts/evaluate_adopted_lifecycle.py) reconstructs
each accepted actual basis, checks both readiness proofs (including bases with
no returned answer), mappings, rollback/continuation, shared work and storage.
Exact small-system points and independently checked large-system enclosures
validate answers from supplied bits, independently of numerical factors.

All **31,488 operations in 996 sessions**, **19,353 returned answers**,
**13,620 intermediate enclosures**, **1,536 identical updated/fresh pairs** and
**8,046 supplementary input-box corners** pass. The pairs include 1,269 jointly
accepted and 267 jointly failed requests, with identical actual basis/RHS bits,
direction, configuration and declarations. No inaccurate supported answer or
invalid bound is found. These totals include both historical modes and all rounds.

| Per round operations | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Combined initialization | 160 | 6 | 0 |
| Combined replacement | 376 | 10 | 0 |
| Combined request | 3,454 | 1,170 | 72 |
| Selected initialization | 160 | 6 | 0 |
| Selected replacement | 376 | 10 | 0 |
| Selected request | 2,997 | 1,627 | 72 |

Combined is the retained operational policy; Selected is the older strict-primary
comparison policy. Their historical 457-answer per-round difference is already
in the baseline, **not a ticket-43 addition**. Full confidence, refusal,
representability, reference and failure partitions are in the
[independent audit](benchmarks/selected-lifecycle-reference-v1-2026-11-13.txt.gz).
Maximum supplied-system point error is `3.552714e-15`, independent large-system
forward bound `1.132449e-14`, and backward error `8.302537e-16`. Generating-vector
discrepancy `4.357352e-6` and RHS-generation point error `5.457091e-8` remain separate.

Existing evidence regressions reject false bounds, wrong-basis/direction or
mapping state, altered rollback/work/storage and missing/duplicate/truncated
records. Direct mathematical corruption checks also run without relying on
transcript hashes. No new behavioral seam or numerical change is introduced.
Operational numerical/proof/transform/check/input phases, including failed work,
are published separately from recorder and offline-reference work in the
[inventory](benchmarks/selected-lifecycle-inventory-v1.json) and
[validation record](benchmarks/selected-lifecycle-validation-v1-2026-11-13.txt).
Nested timings overlap; the fresh replay is validation evidence, not a new
full/eta cost comparison or whole-solver performance claim.

## Exact handoff to tickets 44 and 45

Relative to ticket 44's policy frozen at ticket 42, differences in **acceptance,
arithmetic, representation, mapping/ordering, transformations and work limits
are all empty**. There are no numerical corrections requiring a new policy
identity. `selected-lifecycle-retained-v1` names this validation result, not a
new operational policy. The exact integration-affected actual-input inventory
is `[]`, as recorded in the machine-readable inventory. Historical actual inputs,
outcomes, unsuccessful experiments and the ticket-42 handoff stay immutable.

Ticket 44 still independently challenges the frozen policy. Ticket 45 must
reconcile that result with this retained lifecycle result and the ticket-42
inventory. Any subsequent change in the six difference categories must receive
an appropriate distinct identity, enumerate every affected original input and
replay the independent and lifecycle cases in both directions with identical
basis/RHS bits, configurations and declarations. Validate readiness, returned
and intermediate bounds, rollback/continuation, confidence and complete failed
work; do not infer equivalence from a shared policy name.

Retain experimental cap 8. Ticket 45 owns the equivalent complete-operation
full/eta-1/4/8/16 cost and planning decision; this negative-predecessor validation
does not justify a speculative integrated benchmark. LP implementation,
bindings, integer search and whole-solver competitiveness remain outside scope.

Reproduce with assertions enabled, without `--freeze`:

```sh
cargo check --locked
cargo test --locked test_adopted_basis_
cargo test --locked test_bounded_basis_
cargo test --locked test_input_uncertainty_
python3 -B scripts/run_foundation_benchmark.py /tmp/ticket43-lifecycle.txt --adopted-lifecycle
python3 -B scripts/evaluate_adopted_lifecycle.py /tmp/ticket43-lifecycle.txt
ADOPTED_EVIDENCE=/tmp/ticket43-lifecycle.txt python3 -B -m unittest discover -s scripts -v
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

## Standards

No documented-standard breaches or applicable baseline smells. The independent
reviewer verified tracker conventions, domain/ADR vocabulary, measurement
boundaries, local links and source/history/fixture/predecessor/capture hashes.
The final validation additions retain 0 hard violations and 0 heuristic smells.

## Spec

No missing/partial requirements, scope creep or incorrect implementation.
The independent reviewer reran the lifecycle evaluator on the archived trace;
every stable audit field matches the published inventory, including actual-basis
reconstruction, directional proofs, mappings, rollback/continuation, bounds and
combined-work checks. Source/history/archive/fixture/predecessor identities and
release executable equality with ticket 42 also pass.

Review fixed point: `6e57149728a5e696380696f1f88baf32cd80b515`, scoped staged
precommit review by two separate fresh-context agents. Standards 0 findings;
Spec 0 findings. Final validation: 113 Rust and 59 Python tests pass, with 73
unrelated historical-capture-dependent skips; all seven lifecycle regressions
execute. Typechecking, rustfmt, Clippy, artifact integrity and local links pass.
