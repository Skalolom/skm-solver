# Connected signed basis lifecycle — connected-signed-lifecycle-non-adoption-v1

**Do not adopt a connected signed lifecycle policy.** Ticket 37 completes its
negative-predecessor branch: [ticket 35](connected-signed-accuracy.md) selects
non-adoption of `connected-interval-lu-v1`, and
[ticket 36](connected-signed-basis-readiness.md) adopts no connected signed
readiness session. Retain the explicit opt-in `BoundedPolicy::adopted()`, identity
`combined-comparison-rounded-v1`, selected by [ticket 34](signed-planning-gate.md).
Operational support delta versus tickets 34/36 is **zero additions and zero
losses**. Default and revised policies retain their historical behavior.

## Concrete lifecycle blocker

Ticket 35's research-only union, `combined-comparison-rounded-interval-lu-v1`,
supports 1,992 fresh requests per round, including all 928 baseline successes
and 1,064 diagnostic additions. It removes the previous component-32 exclusion
for useful connected paths through dimension 512. That result does not supply
an adopted initialization, retained two-direction proof, configuration-bound
reuse or uncertainty-box contract.

Ordinary connected families still expose the breadth blocker: each round has
285 accurate declined candidates (209 bound rejections and 76 unsupported
proofs). Natural width-3 n128 has 16 accurate unsupported candidates because
interval pivots contain zero; independent permutation changes acceptance.
Graded width-1 n256/n512 each have six accurate bound rejections. The fill cap
refuses all 16 requests in the retained n64 star ordering, although the baseline
supports them. These are bandwidth, ordering and original-coordinate proof
limitations, not demonstrated failures of faer. Ticket 36 therefore explicitly
retains the baseline rather than defining a narrower signed readiness policy.

Lifecycle validation cannot turn a diagnostic answer after failed initialization
into a usable session to update or recover. No signed eta integration, cache,
recovery fallback or signed box guarantee is introduced. The conditional signed
integration/dimension-beyond-64 demonstrations in ticket 37 are inapplicable
without justified readiness adoption. The existing retained lifecycle is verified
below; no speculative signed session or broad new benchmark is needed.

## Retained actual-basis and answer contracts

Successful initialization owns the original sparse basis, strict numerical
scaling, numerical factorization, policy and sufficient comparison certificates
for both directions. It proves nonsingularity before any RHS, with zero raw
RHS solves. Failure exposes no usable session. Readiness does not promise that
every finite RHS is transformable, representable or answerable within limits.

For each replacement, assemble the actual candidate basis from the supplied
column, strictly transform its coefficients and establish its own directional
comparison proofs. Commit original columns, numerical/eta state and proof state
together after acceptance. Rejected proposals retain the preceding usable basis
and certificates. Failed requests permit continuation. Scheduled refactorization
and bounded recovery retain the same actual basis/RHS/direction/configuration;
successful recovery may reset the eta chain. Updated/fresh comparisons require
identical actual systems, RHS bits, directions, scaling, policy and declarations.

For proof ordering `C=P B`, normal requests permute the RHS, leaving solution
coordinates fixed; transpose requests leave the RHS fixed and map ordered
solution/error coordinates through `P^T`. Positive proof weights certify the
original equations and are separate from numerical scaling. Private proof state
cannot outlive its owned basis/configuration. Replacement rebuilds the candidate
proof before commit; requests and numerical recovery reuse the accepted proof.
No proof ordering, mapping, arithmetic or representation changes are made here.

Every returned answer additionally proves supplied-system relative forward error
`||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise backward error
`<= 1e-12`, respecting tighter and zero limits. Coefficient and witness/correction
transforms remain strict; permitted primary-RHS underflow rounding and guarded
answer mapping require original-equation enclosures. Small residuals, generating
vectors and offline references never authorize acceptance. IEEE binary64 nearest
rounding, gradual underflow, correct FMA/adjacent-float operations and no fast-math
reassociation remain the arithmetic assumptions.

Nominal accuracy, generating-vector discrepancy, RHS-generation error and source
input confidence remain separate. Unknown confidence stays Unavailable. Fixed
is a caller assertion of exact supplied bits. Valid coefficient/RHS boxes use
original coordinates and transpose-aware coefficient radii, with proved
perturbation nonsingularity and variation enclosures; otherwise they remain
Unsupported. Invalid declarations remain Invalid; absent nominal answers give
Unavailable confidence. Missing assumptions alone do not discard a justified
nominal answer. No signed box guarantee follows from nominal fresh successes.

## Complete-operation work and storage limits

The [retained combined derivation](adopted-basis-lifecycle.md) remains in force.
Initialization and candidate replacement proof search each permit at most two
orderings, 132 comparison checks and 128 weight passes, each bounded sparse
pass costing `O(n+nnz(B))`. Replacement computes its candidate proof once;
discarded proposals and failed work count. Initialization uses zero raw solves;
replacement uses at most one raw solve and one fresh numerical factorization
attempt, including eta-check failure and fallback. No proof retry resets work.

Each whole request has at most three shared corrections, one fresh numerical
factorization attempt and `R+4 <= 7` raw attempts for `R <= 3`. This includes
failed transformations, witnesses and recovery. Requests perform no readiness
search. Seven guarded mapping checks, 22 residual/defect evaluations and 39
original-coefficient sweeps bound nominal checking; optional input comparison
raises the latter to 40. Input confidence adds at most two inverse-bound
applications and two visits per radius entry, with no numerical solves.
Vector transformation/checking work is `O(n)` per bounded attempt. Reuse and
fallback cannot allocate a fresh correction or numerical budget.

Owned original/scaled sparse and comparison-proof storage is `O(n+nnz(B))`;
the eta payload has at most `cap-1` n-component columns. Candidate sparse/proof
storage has the same order and is discarded after refusal. Backend LU fill can
be quadratic with cubic elimination work; backend-only allocations/fill are
unavailable measurements. Experimental traces, recorder work and offline exact
references are separate from owned operational state. Connected signed proof
construction/reuse/storage costs are inapplicable under non-adoption. Ticket
35's research caps remain research caps, not an operational fallback budget.

## Retained-baseline validation and provenance

A fresh locked-release execution of unchanged **`adopted-lifecycle-v1`** is
checked against its immutable [fixture](benchmarks/adopted-lifecycle-fixtures-v1.json)
by the [independent evaluator](../scripts/evaluate_adopted_lifecycle.py).
The [historical raw archive](benchmarks/adopted-lifecycle-v1-2026-11-12.txt.gz)
retains complete actual columns/RHSs, revisions, decisions, certificates,
intermediate enclosures, failures and source/build/platform provenance. The
fresh non-timing inventory must equal every frozen record; neither fixture
regeneration nor a duplicate raw corpus is required. Fresh provenance, complete
operation classifications and checks are recorded in the
[ticket-37 validation record](benchmarks/connected-signed-lifecycle-validation-v1-2026-11-12.txt).

The 38-case retained corpus exercises both directions, long eta chains,
scheduled refactorization, pivot/eta-overflow recovery, ordering/strong-scaling
changes, rejected singular/lossy replacements and later continuation. It retains
near-singularity, inaccurate-small-residual candidates, stagnation, zero/tight
budgets, tiny/subnormal, out-of-range and unresolved representability controls.
It is a baseline lifecycle demonstration, not connected signed adoption.

All **31,488 operations in 996 sessions**, **19,353 returned answers**,
**13,620 intermediate enclosures**, **1,536 equivalent updated/fresh pairs** and
**8,046 input-box corners** pass independent checks. Both historical modes and
all three rounds are included in those totals. Complete operation counts and
representability/refusal classifications remain in the validation record.

| Retained Combined operations | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Warm-up initialization | 160 | 6 | 0 |
| Warm-up replacement | 376 | 10 | 0 |
| Warm-up request | 3,454 | 1,170 | 72 |
| Measured initialization | 320 | 12 | 0 |
| Measured replacement | 752 | 20 | 0 |
| Measured request | 6,908 | 2,340 | 144 |

Maximum supplied-system point error is `3.552714e-15`, independent large-system
forward bound `1.132449e-14`, and backward error `8.302537e-16`. The larger
generating-vector discrepancy `4.357352e-6` and RHS-generation point error
`5.457091e-8` remain separate. No inaccurate supported answer or invalid bound
is found. Six inaccurate-small-residual diagnostic controls remain outside
operational acceptance. These are operation counts, not distinct-system totals.

The audit reconstructs each accepted basis from supplied columns and checks
both readiness proofs, transactional state and original-coordinate mappings.
It independently validates all returned answers, intermediate enclosures and
supported input boxes from supplied bits. Exact small-system points and
independent large-system enclosures remain offline. Existing regressions reject
wrong-basis certificates, false bounds/mappings, corrupt rollback/work/storage
and missing, duplicate or truncated evidence. Directional proofs and requests
are checked against the actual directed equations, not a generating vector.
No operational exact oracle or exhaustive unit-RHS probing is introduced.

Operational numerical, proof/checking and input phases, including failures, stay
separate from recorder/reference work in the retained evidence. Nested phase
costs overlap; fresh replay/audit times are validation observations, not a new
performance comparison. Signed reuse and backend-only measurements remain
unavailable. Historical rounded-primary gains against the older Selected mode
are already in the retained Combined baseline and are not ticket-37 additions.

Reproduce with assertions enabled, without `--freeze`:

```sh
cargo check --locked
cargo test --locked test_adopted_basis_
cargo test --locked test_bounded_basis_
cargo test --locked test_input_uncertainty_
python3 -B scripts/run_foundation_benchmark.py /tmp/ticket37-lifecycle.txt --adopted-lifecycle
python3 -B scripts/evaluate_adopted_lifecycle.py /tmp/ticket37-lifecycle.txt
ADOPTED_EVIDENCE=/tmp/ticket37-lifecycle.txt python3 -B -m unittest discover -s scripts
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

## Exact handoff to tickets 38 and 39

Ticket 37 makes **no acceptance, arithmetic, representation, ordering/mapping or
work-limit difference** from the readiness policy frozen by ticket 38 at ticket
36. Affected actual-input inventory from lifecycle integration: **empty**.
No ticket-38 challenge replay is triggered by this ticket. Ticket 38 still owns
its independent challenge; ticket 39 must reconcile its result with this negative
lifecycle result rather than infer readiness from research union successes.

Retain all ticket-35 actual connected inputs and counterexamples, including
width-3 n128, graded n256/n512 and star ordering, and the retained lifecycle
fixture. Any later acceptance, arithmetic, representation, mapping or limit
change must enumerate and replay every affected actual independent/lifecycle
system in both directions, with identical configuration and declarations,
checking readiness, nominal bounds, state/rollback and failed-work budgets.
This is a future replay requirement, not a new support claim or current change.

Preserve experimental cap 8. Ticket 39 owns the equivalent complete-operation
full/eta-1/4/8/16 cost decision; no new integrated cost decision follows from
this validation. Retain faer provisionally, historical policies/evidence, the
parent specification and ADRs 0003/0008. LP-engine planning remains blocked;
LP implementation, bindings, integer search and whole-solver performance claims
remain outside this result. A materially narrower supported domain would need
explicit architectural reconsideration.


## Standards

No hard violations or actionable heuristic findings. Independent review checked
tracker/triage conventions, glossary vocabulary, ADRs 0003/0008, macOS measurement
boundaries, local links and retained work/storage derivations. Evidence wording
separates historical gains, current zero-delta validation, diagnostic candidates,
offline references, overlapping phase timings and unavailable backend metrics.

## Spec

No findings. Independent review confirmed the applicable negative-predecessor
branch, concrete bandwidth/grading/ordering blocker, unchanged selected policy
and justified retained lifecycle verification. Evaluator results, source and
Rust/Python logs substantiate counts, original-coordinate bounds, transactions,
budgets, storage and corruption checks. No missing applicable requirement,
scope creep or incorrect implementation was found; conditional signed
integration demonstrations are inapplicable under non-adoption.

Review fixed point: `2edbcf9a48a9c1e0cbc208c37be38c27607c0f1d`, scoped staged
review of the three ticket-37 files before commit. Findings: Standards 0; Spec 0.
Validation: 107 Rust and 45 enabled Python tests pass, including all seven
retained-lifecycle tests; 64 unrelated historical-capture tests are skipped.
Typechecking, rustfmt, Clippy, local links and diff checks pass. Only the
existing unused `Infeasible` warning remains.
