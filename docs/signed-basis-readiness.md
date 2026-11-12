# Signed basis readiness — signed-readiness-non-adoption-v1

**Do not adopt a signed basis-session policy.** Ticket 30 recommends against
general adoption of `sparse-block32-neumann-v1`. Ticket 31 therefore takes its
explicit negative-predecessor branch: signed readiness remains blocked, and
the selected opt-in session policy remains `BoundedPolicy::adopted()`, identity
`combined-comparison-rounded-v1`. There is no new numerical policy, certificate
cache or supported basis family in this result. `Default` and `revised()` keep
their historical behavior. Retain faer provisionally, experimental eta cap 8,
the parent specification, ADRs 0003/0008 and the blocked LP-engine planning gate.

## Selection and concrete blocker

Ticket 29 froze the comparison/rounded-primary policy. [Ticket 30's experiment](sparse-signed-accuracy.md)
adds a sufficient signed fresh-request proof, with research-only union identity
`combined-comparison-rounded-block32-v1`. Its per-round 1,242 supported requests
include all 912 baseline successes and 330 additional accurate answers. Those
additional answers are **not operational session support**. The baseline's
initialization refusals remain refusals; the recorder can subsequently generate
diagnostic candidates without exposing a usable `BoundedBasis`.

The signed construction refuses connected components above 32 before inverse
proposal allocation. It supports block saddle and orthogonal requests at
dimensions 96 and 128, but still excludes benign connected weak-diagonal skew
paths and permuted rotations at those dimensions, and historical dimension-37
cycles. Smaller graded/permuted cycles can also fail conservative bounds in
original coordinates. An unsupported proof domain is not a singularity claim;
an accurate declined candidate remains declined. Raising a dimension/component
cap or accepting a few accurate RHSs would not resolve this blocker.

The signed Neumann defect `||I-MA||inf < 1` does prove nonsingularity for the
particular original directed matrix it checks. Ticket 30 nevertheless evaluates
individual fresh requests, constructs the proposal per request, and makes no
session initialization, retained-proof reuse or coefficient/RHS-box claim.
It supplies no adopted direction/configuration-bound cache. A condition estimate
or an accurate chosen RHS cannot replace an initialization theorem. Ticket 24's
`signed-schulz-v1`, its dense dimension-64 limitation and its negative decision
remain distinct and unchanged.

## Retained initialization and request contract

Before any RHS is supplied, successful `BoundedBasis::factor` owns the actual
original sparse basis, its numerical scaling and policy, an accepted numerical
factorization, and sufficient comparison proofs for **both directions**.
Initialization transforms coefficients strictly and checks readiness before LU;
failure returns a failure object, with no usable session. It performs zero raw
RHS solves. Success does not promise that every finite RHS is representable,
transformable or answerable within the requested accuracy/work limits.

For an ordered original matrix `C=P B`, each directed matrix `A=C` or `C^T`
has positive weights `w`, positive lower-enclosed diagonal magnitudes
`D[i]=|A[i,i]|w[i]`, and an upper-enclosed contraction
`q=max_i sum_(j!=i)|A[i,j]|w[j]/D[i] < 1`.
Strict weighted diagonal dominance proves nonsingularity and gives

```
|(A^-1 r)[i]| <= w[i] max_j(|r[j]|/D[j]) / (1-q).
```

Either contraction mathematically proves nonsingularity of B, since permutation
and transposition preserve it. Both are required operationally because normal
and transpose requests use different weights, diagonal scales and inverse
enclosures; one directional bound cannot be substituted for the other.
Readiness is sufficient, not necessary: benign signed bases can still fail it.

Every returned answer additionally proves original supplied-system relative
forward error `||x-x_exact||inf/max(1,||x_exact||inf) <= 1e-10` and normwise
backward error `<= 1e-12`, respecting both configured tighter limits. The
original-equation enclosure accounts for numerical solve error, witness defect,
answer mapping and permitted primary-RHS underflow rounding. Coefficients and
witness/correction transforms remain strict. Zero limits require zero proved
error; a small residual or agreement with a generating vector grants nothing.
The arithmetic assumptions remain IEEE binary64 nearest rounding, gradual
underflow, correct FMA/adjacent-float operations and no fast-math reassociation.

Retained proof state is private to the owned basis/configuration. For normal
requests the row ordering permutes the RHS and leaves answer coordinates alone;
for transpose requests it leaves the RHS alone and maps ordered answer/error
coordinates back through `P^T`. Proof weights differ from numerical scaling and
do not change supplied equations. The existing independent `ProofAudit`
reconstructs the actual matrix/order and both directional contractions from
supplied bits, then checks every returned original-coordinate enclosure.
The frozen evidence binds matrices, scaling, policy, direction and RHS; a proof
for another basis/direction cannot be borrowed to change a refusal. No signed
certificate is installed or reused by this ticket.

## Input confidence remains conditional

Nominal accuracy and source uncertainty retain the [existing contract](input-uncertainty-contract.md):

| Declaration | Retained meaning |
| --- | --- |
| Unknown | Input confidence is Unavailable, even for an accepted nominal answer. |
| Fixed | The caller asserts exact supplied coefficient/RHS bits; input variation is zero for an accepted answer. This does not infer import accuracy. |
| Box | Original-coordinate absolute coefficient radii E and requested-RHS radii d must be supplied. Transpose uses E transpose. |

A supported box requires an outward inverse bound proving a perturbation
contraction `beta < 1`, hence nonsingularity of every matrix in the declared
box, plus variation and combined enclosures. A valid box without that proof is
Unsupported; no accepted nominal answer gives Unavailable confidence. Invalid
declarations remain Invalid independently of the nominal solve. Missing or
unsupported input assumptions alone never discard a justified nominal answer.
The signed experiment supplies no adopted box guarantee.

## Combined bounds and failure behavior

No new proof path consumes resources. The retained session policy permits
at most two proof orderings, 132 comparison checks and 128 weight passes at
initialization; there is no per-request readiness search. A whole request has
at most three **shared** corrections, one numerical fresh-factorization attempt
and `R+4 <= 7` raw solve attempts. Reuse never resets these budgets.
All failed transforms, witnesses, enclosures and retry work remain charged.

The retained [combined checking bounds](adopted-basis-lifecycle.md) are 22
residual/defect evaluations and 39 original-coefficient sweeps per request,
40 with the optional input comparison, plus at most two visits per declared
coefficient-radius entry. Input confidence adds no numerical solves and at most
two inverse-bound applications. Sparse originals, transformed inputs and proof
storage remain O(nnz(B)+n), apart from backend LU fill; the retained contract
does not assert a new bound on faer's internal allocations. Trace/recorder and
offline exact-reference storage have separate boundaries. Ticket 30's extra
block-proposal work belongs only to its diagnostic experiment, never to an
operational fallback budget here.

Singular/nonfinite inputs, unsafe transforms, out-of-range answers, inaccurate
small-residual candidates, tiny/subnormal failures, zero/tight limits and
exhausted budgets remain explicit controls. A failed request preserves the
accepted basis and permits later requests. A signed diagnostic success after
failed baseline initialization does not reverse that initialization result.
Exact references and exhaustive unit-RHS probing remain offline.

## Deterministic retained-baseline verification

This negative result reuses the versioned `sparse-signed-v1` demonstration,
rather than introducing speculative signed sessions or another broad corpus.
A fresh execution of the unchanged recorder is checked against the frozen
ticket-30 transcript, build/source provenance and ticket-29 input/outcome map.
The retained [raw evidence](benchmarks/sparse-signed-v1-2026-11-12.txt.gz)
contains complete original bits, repeated session requests, proof decisions,
candidates, failures and work. Its [fixture](benchmarks/sparse-signed-fixtures-v1.json)
pins every non-timing record; the independent evaluator also recomputes
original-bit references, inverse defects and accepted baseline enclosures.
Missing/corrupt evidence, invalid certificates and exceeded budgets must fail.

For ticket 31 the operational support delta is **zero additions, zero losses**
against ticket 29. The signed experiment's 330 additional answers per round
retain their experimental classification. No general connected sparse support,
signed readiness, signed input-confidence or lifecycle adoption is claimed.
Existing focused regressions cover both readiness directions, repeated normal
and transpose requests, failed-request continuation, subnormal witnesses,
zero/tight budgets, unsafe imports and separate input declarations. No new
solver behavior or test seam is introduced on this documentation-only branch.

Reproduction (no fixture regeneration):

```sh
cargo check --locked
cargo test --locked test_bounded_basis_
cargo test --locked test_input_uncertainty_
python3 -B scripts/run_foundation_benchmark.py /tmp/signed-readiness.txt --sparse-signed
python3 -B scripts/evaluate_sparse_signed.py /tmp/signed-readiness.txt
SPARSE_SIGNED_EVIDENCE=/tmp/signed-readiness.txt python3 -B -m unittest discover -s scripts
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

Operational timings remain those of the unchanged policy/diagnostic experiment;
fresh replay and exact verification costs are reported separately in the
[ticket-31 validation record](benchmarks/signed-readiness-validation-v1-2026-11-12.txt).
No new kernel measurement or solver speed claim follows from a validation run.
Historical evidence is preserved.

Ticket 32 should take its explicit non-adoption branch and report the retained
lifecycle blocker. Ticket 33 can challenge the unchanged selected policy with
these signed-readiness limitations explicit. Ticket 34 owns the later planning
reassessment; completion of this negative readiness investigation does not pass
that gate.

## Standards

No documented-standard breaches or actionable heuristic smells. Independent
review checked the issue conventions, glossary vocabulary, ADRs, evidence/cost
boundaries and local links. Numerical validation was performed separately as
recorded above.

## Spec

No findings. Independent review confirmed the explicit negative-predecessor
branch, concrete readiness blocker and retained contracts against the existing
implementation and predecessor reports. No speculative integration, unsupported
adoption claim or scope creep was identified.

Review fixed point: `e966bd17d66215f48c043555236f890b36112e4d`, scoped to the
three ticket-31 files before commit. Final findings: Standards 0; Spec 0.
