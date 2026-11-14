# 56: Independently challenge the frozen selected policy

**What to build:** Give the maintainer an independent mathematical audit of ticket 54's frozen selected policy, using retained actual counterexamples and bounded independent inputs to verify readiness, answers, original-coordinate bounds, mappings, confidence and complete budgets. This work can run alongside ticket 55.

**Blocked by:** 54 — Establish readiness for the selected policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-14, retained-policy challenge. See the
[independent report](../../../docs/retained-policy-independent-challenge.md),
[complete inventory](../../../docs/benchmarks/retained-policy-challenge-inventory-v1.json),
[exact references](../../../docs/benchmarks/retained-policy-challenge-references-v1.jsonl.xz)
and [validation record](../../../docs/benchmarks/retained-policy-challenge-validation-v1-2026-11-14.txt).

- [x] Pin the actual frozen identity, source/executable/dependencies/platform, arithmetic, representations, acceptance/confidence rules, transformations, mappings and numerical/proof/checking/fill/storage limits. Verify implementation equality rather than relying on a shared policy name.
- [x] Reconstruct matrices and RHSs from their actual supplied binary64 inputs. Independently verify both proofs for every accepted initialization, including sessions with no later answer, and every returned normal/transpose answer and original-coordinate/intermediate bound. Do not trust operational factors, proof assertions, generating vectors or a small residual as reference authority.
- [x] Replay retained decisive signed cancellation, natural/permuted n129, nonnormal, indefinite/orthogonal/rotation, grading, ordering, fill and original-coordinate blockers, including relevant independent cases from tickets 47 and 50 and dimensions beyond 64. Add bounded independent challenges appropriate to new claims; preserve every unsuccessful operation and explain remaining breadth restrictions.
- [x] Preserve 1e-10 forward, 1e-12 backward and tighter valid limits; test valid zero backward, invalid zero forward, singular/near-singular inputs, tiny/subnormal mappings and out-of-range answers. Audit whole-box confidence where claimed, correct transpose radii/mappings and all Invalid/Unsupported/Unavailable distinctions.
- [x] Independently check complete-operation numerical, proof, transformation, checking, fill and storage budgets, charging failed proposals and fallback. Verify no hidden operational exact reference, exhaustive probing or resettable numerical retry allowance. Any inaccurate supported answer, invalid bound or stale state fails the audit regardless of availability.
- [x] Publish complete actual-input outcomes and independent references, including declined-candidate accuracy, operational availability, singular/indeterminate references and impossible/unresolved approximate representability. Include meaningful corruption/budget regressions, provenance and reproduction instructions; hashes supplement rather than replace mathematics.
- [x] State an explicit accuracy/readiness verdict and all breadth exclusions for the frozen target. On a no-successor branch, independently confirm retained accuracy and decisive negative findings without inferring general readiness. Preserve this challenge if ticket 55 changes relevant behavior; enumerate and replay every affected original case before the changed lifecycle reaches ticket 57. This ticket alone cannot approve a different policy or LP-engine planning.

## Comments

### Independent implementation audit — 2026-11-14

Verdict: Pass conditional accuracy; reject general readiness. Pin ticket 54's
actual frozen source, executable, dependencies/platform and complete contract;
verify implementation equality and ticket 55's unchanged lifecycle handoff.
No different policy or LP-engine planning permission. Operational changes,
numerical corrections and affected original cases are empty. Preserve the
original challenge and both-direction replay obligations for any later
correction before ticket 57 assesses a changed final lifecycle.

Repeat the full source-matching retained actual-input mathematical audit,
including all 4,744 research records/610 completed bounds, ticket-47/50
independent cases and decisive cancellation, natural/permuted n129, nonnormal,
indefinite/orthogonal/rotation, grading, fill and coordinate blockers. All 206
original accurate declines and singular/indeterminate/impossible/unresolved
reference distinctions remain. Both proofs are checked for every accepted
initialization, including no-answer sessions, and every answer, intermediate
bound, mapping, whole-box confidence claim and complete budget remains checked.

Add seven bounded independent supplied matrix families, including asymmetric
n73 arrow graphs, separate row/column permutations and a signed n71 path,
with independent RHS bits, both directions, budgets 0/3, tighter/zero limits,
near-singular/singular, tiny/subnormal and range controls. Exact offline
elimination/substitution references all 56 initializations/336 requests:
24 initializations accepted (eight with no answer), 32 refused; 64 accurate
answers, 80 numerical failures and 192 unavailable requests. Declined
diagnostic accuracy is distinct from operational availability. Full actual
inputs, failures, intermediate candidates/work and exact point/null-vector
references are published. Seven new corruption/budget/provenance regressions
exercise the established mathematical/emitted-evidence boundaries.

No selected numerical source, fixture, historical guard or outcome changes.
Faer provisional, cap 8 experimental, readiness exclusions retained, parent
specification/ADRs and planning gate unchanged. This is no equivalent full/eta
performance comparison.

Validation:113 Rust tests and102 executed Python tests pass, with73 explicit
historical-capture skips. All seven new published-capture tests and all retained
lifecycle evidence tests execute. Typechecking, rustfmt, Clippy, Python syntax,
publication links and challenger-source pins pass. Independent fresh-context
Standards/Spec reviews each report zero findings; the Spec reviewer separately
passes all seven new tests.

Final exact `--verify` passes with exit0, repeating complete retained mathematics
and comparing every published new exact-reference record and inventory field.
