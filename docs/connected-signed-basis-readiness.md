# Connected signed basis readiness — connected-signed-readiness-non-adoption-v1

**Do not adopt a connected signed basis-session policy.** Ticket 35 selects
non-adoption of `connected-interval-lu-v1`; ticket 36 therefore completes its
negative-predecessor branch. Retain opt-in `BoundedPolicy::adopted()`, identity
`combined-comparison-rounded-v1`, exactly as selected by
[ticket 34](signed-planning-gate.md). Operational support changes by **zero
additions and zero losses**. `Default` and `revised()` retain their historical
behavior. No signed session, retained signed certificate or signed input-box
guarantee is introduced.

## Selected outcome and readiness blocker

[Ticket 35](connected-signed-accuracy.md) evaluates the research-only union
`combined-comparison-rounded-interval-lu-v1` outside basis initialization and
updates. Per round, it supports 1,992 fresh requests: all 928 baseline successes
and 1,064 additional diagnostic answers. Those additions are not operational
session support. The 928 baseline successes describe this expanded request
corpus; ticket 30's 912 baseline successes describe its older corpus, not a
change in the selected policy.

The successor removes the old component-32 exclusion for narrow connected
paths through dimension 512 and supports the retained 96/128 skew paths,
independently permuted rotations, saddle and block-orthogonal requests.
Nevertheless, each round still has 285 accurate declined candidates: 209
Rejected bounds and 76 Unsupported proofs. Natural width-3 n128 has 16 accurate
Unsupported candidates because interval pivots contain zero; independent
permutation changes which requests pass. Graded width-1 n256/n512 each have
six accurate bound rejections. The fill limit also refuses all 16 requests
on the retained n64 star ordering, although the baseline supports them.

These are ordinary connected-family, ordering and original-coordinate proof
limitations. They do not demonstrate a backend defect or justify narrowing
the general sparse revised-simplex target in ADR 0003. Ticket 24's
`signed-schulz-v1` and ticket 30's `sparse-block32-neumann-v1`, their
non-adoption decisions and counterexamples remain distinct and unchanged.

A completed interval factorization proves nonsingularity of its supplied
directed matrix. Ticket 35 constructs/checks it at the fresh-request boundary;
it does not install an initialization contract, a two-direction retained proof,
configuration binding or input-box variation theorem. Accurate selected RHSs,
a condition estimate, or rebuilding a proof on every request cannot establish
reusable readiness. Its finite fresh-request successes do not justify proceeding
to signed-session integration while the stated breadth blocker remains.

## Retained initialization, reuse and answer contract

The existing [signed readiness contract](signed-basis-readiness.md) remains
selected. Before any RHS is supplied, `BoundedBasis::factor` validates policy,
strictly transforms coefficients, proves readiness for both directions and
accepts a numerical factorization. It owns the actual original sparse basis,
numerical scaling and policy. Failed initialization returns only failure;
no usable session escapes. Initialization performs zero raw RHS solves.

For proof ordering `C=P B`, each directed matrix `A=C` or `C^T` has positive
proof weights `w`, lower-enclosed `D[i]=|A[i,i]|w[i]` and upper-enclosed

```
q = max_i sum_(j!=i) |A[i,j]| w[j] / D[i] < 1
|(A^-1 r)[i]| <= w[i] max_j(|r[j]| / D[j]) / (1-q).
```

Strict weighted diagonal dominance proves nonsingularity independently of any
chosen RHS. Either direction suffices mathematically for nonsingularity, but
both direction-specific bounds are required operationally. Readiness does not
promise every finite RHS is transformable, representable or answerable within
the configured error/work limits.

Retained `FreshProof` owns the ordered original matrix, ordering and accepted
weights. These weights are separate from numerical scaling: they certify the
supplied equations without altering them. The enclosing session privately owns
its basis/scaling/policy; requests cannot import an external proof or replace
that configuration. The direction selects its own weights and comparison bound.
For normal requests `P` permutes the RHS and leaves solution coordinates alone;
for transpose requests the RHS stays fixed and `P^T` maps ordered solution/error
coordinates back. Per-request comparison/enclosure checking uses the retained
matrix and weights without repeating initialization's ordering/weight search.
There is no transferable signed cache whose provenance could be borrowed.
Basis replacement must establish the candidate basis's own proof before commit;
connected signed eta/recovery integration belongs to ticket 37.

Every returned answer additionally proves original supplied-system relative
forward error `||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise
backward error `<= 1e-12`, including configured tighter limits. Zero limits
require zero proved error. Bounds account for solve error, witness defect,
answer mapping and permitted primary-RHS underflow rounding. Small residuals
and known generating vectors never authorize readiness or acceptance.
Arithmetic assumptions remain IEEE binary64 nearest rounding, gradual
underflow, correct FMA/adjacent-float operations and no fast-math reassociation.

## Input confidence and failure semantics

Nominal accuracy remains separate from [source input confidence](input-uncertainty-contract.md).
Unknown confidence is Unavailable. Fixed asserts exact supplied bits on the
caller's authority; it does not establish import accuracy. A coefficient/RHS
box supplies absolute radii in original coordinates; transpose requests use
the transposed coefficient radii. A supported box must prove perturbation
contraction `beta < 1`, hence nonsingularity throughout the box, and outward
variation/combined enclosures. Otherwise valid boxes remain Unsupported;
invalid declarations remain Invalid and absent nominal answers have Unavailable
confidence. Missing/unsupported assumptions alone do not discard a justified
nominal answer. No signed box claim follows from the diagnostic union.

Coefficient and witness/correction transforms stay strict; retained primary-RHS
rounding remains opt-in through `adopted()` and must be enclosed in the original
equations. Singular/nonfinite inputs, unsafe transforms, out-of-range answers,
inaccurate small-residual candidates, tight-limit failures, tiny/subnormal
restrictions and exhausted budgets remain explicit refusals. Failed requests
preserve the accepted basis for later continuation. A diagnostic proof after
failed baseline initialization cannot create a usable session.

## Finite work and storage boundaries

No new operational proof work is added. Retained initialization has at most two
proof orderings, 132 comparison checks and 128 weight passes, with `O(n+nnz(B))`
work per bounded pass. Retained originals, transformed inputs and proof state
use `O(n+nnz(B))` storage apart from backend LU fill. Numerical initialization
has at most one LU attempt. No operational exact reference or exhaustive
unit-RHS probing is used.

Each whole request has at most three shared corrections, one numerical fresh
factorization attempt and `R+4 <= 7` raw solves. Failed work, transformations,
retry and fallback remain charged; proof reuse does not restart a budget.
The retained [combined checking derivation](adopted-basis-lifecycle.md) bounds
seven guarded mapping checks, 22 residual/defect evaluations and 39 original
coefficient sweeps, 40 with optional input comparison. Input confidence adds
at most two inverse-bound applications and two visits per coefficient-radius
entry, with no numerical solves. Vector transforms/checks are `O(n)` per
bounded attempt. Backend factorization retains possible quadratic fill/storage
and cubic elimination work; internal backend fill/memory is not measured here.

Ticket 35's separate proof caps `F=8m+16n`, `T=32nF+32m` and live-payload
envelope `H=24F+96n` remain research-only bounds, including failed proof work.
They are not a new session storage/reuse contract. Signed proof construction,
retained signed storage and signed reuse costs are **not applicable** under
non-adoption. Existing operational phase timings, recorder costs and independent
exact-reference costs keep their original boundaries; validation elapsed time
is not a new performance comparison.

## Versioned evidence and verification

The [ticket-35 raw archive](benchmarks/connected-signed-v1-2026-11-12.txt.xz),
[frozen fixture](benchmarks/connected-signed-fixtures-v1.json) and
[exact evaluation](benchmarks/connected-signed-reference-v1-2026-11-12.txt.gz)
retain complete actual supplied bits, initialization/request decisions, proof
certificates, failures, work/storage and source/executable/dependency/platform
identity. All 8,094 requests plus two inaccurate controls are independently
checked; no inaccurate supported answer or invalid enclosure is found. The
1,064 research additions per round remain diagnostic.

For this ticket the existing retained-operation audit additionally reconstructs
both readiness proofs for **every** successful initialization in that capture,
including sessions returning no answers: 183 accepted and 216 refused per round,
549 accepted and 648 refused in total. It checks zero initialization raw solves,
no usable state after refusal, request/proof budgets and owned storage. The
connected evaluator checks all returned original-coordinate enclosures. These
checks use supplied bits, not the recorder's generating vector.

A fresh execution of unchanged `adopted-lifecycle-v1` verifies retained normal
and transpose reuse, independent requests, ordering/scaling changes, zero/tight
limits, shared budgets, failed-request continuation, original-coordinate
mappings and input boxes against its frozen non-timing inventory. This is
retained-baseline validation, not a signed-session demonstration or new
lifecycle adoption. Existing corruption regressions exercise wrong-basis
certificates, invalid bounds/mappings, missing/duplicate/truncated records,
provenance and exceeded initialization/request/proof budgets.

Reproduction, without fixture regeneration:

```sh
cargo check --locked
cargo test --locked test_bounded_basis_
cargo test --locked test_input_uncertainty_
xz -dc docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz > /tmp/connected-signed.txt
python3 -B scripts/run_foundation_benchmark.py /tmp/retained-lifecycle.txt --adopted-lifecycle
CONNECTED_SIGNED_EVIDENCE=/tmp/connected-signed.txt ADOPTED_EVIDENCE=/tmp/retained-lifecycle.txt python3 -B -m unittest discover -s scripts
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The exact additional readiness-audit invocation, validation outcomes and cost
boundaries are in the [ticket-36 validation record](benchmarks/connected-signed-readiness-validation-v1-2026-11-12.txt).
Historical artifacts remain unchanged. No new behavioral test seam is introduced
on this documentation-only branch.

Retain faer provisionally and experimental eta cap 8, the parent specification
and ADRs 0003/0008. Ticket 37 must respect this readiness non-adoption; ticket 38
may independently challenge the retained selected policy. Ticket 39 owns the
later planning reassessment. Next investigate controlled-dependency sparse
certification with bounded justified ordering/equilibration. Completion of this
negative readiness result does not open LP-engine planning, bindings or integer
search.

## Standards

No findings. Independent review of the three ticket-36 files found no
documented-standard violations or actionable heuristic smells. Issue
conventions, glossary/ADR vocabulary, all local links and the operational,
research and offline cost boundaries were checked.

## Spec

No actionable findings. Independent review confirmed the negative-predecessor
branch, concrete readiness blocker and retained contracts against the source
and predecessor reports. Conditional signed-session demonstrations are
inapplicable without a justified candidate. Evidence-suite completion is
recorded separately in the validation record before commit.

Review fixed point: `650cc368bb2ed634634dc39224ef05bf10628b68`, scoped staged
review before commit. Final review findings: Standards 0; Spec 0.

Final validation: 107 Rust tests pass; the full Python suite executes/passes
47 of 109 tests with 62 unrelated historical-capture skips, including all seven
connected-evidence tests. The separate fresh retained-baseline suite passes all
seven tests. Typechecking, rustfmt, Clippy, local links and diff checks pass;
only the existing unused `Infeasible` warning remains.
