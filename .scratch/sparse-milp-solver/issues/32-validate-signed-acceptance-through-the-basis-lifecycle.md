# 32: Validate signed acceptance through the basis lifecycle

**What to build:** Demonstrate justified signed-policy behavior across complete basis sessions, including eta updates, refactorization, recovery, rejected replacements, rollback and continuation. Preserve explicit non-adoption if the fresh-policy or readiness investigation is negative.

**Blocked by:** 31 — Establish basis readiness for the selected signed policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12, negative-predecessor branch. See
[signed basis lifecycle](../../../docs/signed-basis-lifecycle.md) and its
[validation record](../../../docs/benchmarks/signed-lifecycle-validation-v1-2026-11-12.txt).
Tickets 30 and 31 select non-adoption; retain `combined-comparison-rounded-v1`.
Signed readiness, lifecycle integration and input-confidence adoption remain
blocked. Conditional signed-integration requirements below are inapplicable;
completion records the explicit blocker and independently verified retained
baseline, not newly supported signed sessions. Operational support delta versus
tickets 29/31: zero additions, zero losses. No numerical or representation
changes, speculative integration or fixture regeneration.

- [x] State the selected policy identity, readiness/answer/input-confidence contracts and justified adoption scope from tickets 30 and 31. If either result prevents adoption, publish the concrete lifecycle blocker and retained-baseline result without inventing signed support or performing speculative integration.
- [x] For a justified policy, demonstrate initialization, repeated accepted eta updates, scheduled refactorization, bounded recovery, rejected candidate replacements, failed requests and successful continuation in both directions. Include representative signed-cancellation families, ordering/strong-scaling changes, larger sparse dimensions, long update chains, tiny/subnormal requests and historical failure controls.
- [x] Assemble every accepted reference basis independently from actual supplied columns. Ensure numerical representations, scaling, permutations and signed/comparison certificates describe that same basis and commit transactionally. Rejected replacements preserve the preceding usable state; failed requests do not corrupt later requests.
- [x] Compare updated and freshly refactored representations only on identical actual basis/RHS/direction/configuration sequences. Independently validate every returned answer and bound in original coordinates, including intermediate proof mappings and recovery. Recovery must solve the original request rather than substitute equations or select an answer using an offline reference.
- [x] Preserve supplied-system forward `1e-10`, backward `1e-12`, tighter configured limits, at most three shared corrections and one numerical fresh-factorization attempt. Derive and verify finite combined numerical, proof-construction, certificate-reuse, transformation, checking and storage bounds across all paths, counting failures and fallback work rather than allocating each feature a fresh budget.
- [x] Preserve conditional input semantics through state changes. Check any supported original-coordinate uncertainty enclosures and explicitly retain unsupported/unavailable confidence where signed proofs do not justify it. Keep nominal accuracy, generating-vector error, RHS-generation error and input confidence separate.
- [x] Retain zero/tight budgets, singularity, unsafe transformations, stagnation, inaccurate-small-residual candidates, unavailable answers and indeterminate references. Keep numerical failures visible; no operational exact reference, known-answer oracle or exhaustive unit-RHS probing may enter adoption.
- [x] Provide focused lifecycle regressions and a versioned deterministic study with actual systems/state, complete certificates, bounds, failed work and source/build/platform provenance. Independently reject wrong-basis or stale certificates, invalid bounds, exceeded budgets and missing/corrupted evidence. Report operational phase costs and owned sparse/proof/eta storage separately from reference/recording work.
- [x] Publish supported-domain changes and adoption/non-adoption decisions against tickets 29 and 31. Record every numerical or representation change from the frozen fresh policy so ticket 34 can replay affected independent challenges. Preserve historical evidence and experimental eta cap 8; lifecycle completion alone does not pass the planning gate.

## Context and scope

Fresh readiness is not proof that a certificate remains valid through basis
changes or that a failed replacement rolls back all numerical and proof state.
This ticket validates those behaviors at the existing lifecycle boundary and
reuses the retained actual-input and independent-audit infrastructure where
practical. Broad recorder cleanup is not a prerequisite.

Ticket 33 is not a blocker: it independently challenges ticket 31's frozen
policy while this ticket establishes lifecycle behavior. Ticket 34 reconciles
both results and must replay affected challenges if integration changes the
challenged behavior. Retain faer provisionally, the parent specification and
ADRs; LP-engine implementation, bindings and integer search remain out of scope.


## Comments

### Implementation completed — 2026-11-12

The signed fresh-request experiment does not justify operational session
adoption. Its component cap excludes representative benign connected signed
bases, and ticket 31 adopts neither signed readiness nor retained certificate
reuse/input-box guarantees. Diagnostic success after baseline initialization
failure does not create a session that can be updated or recovered.

Replayed unchanged `adopted-lifecycle-v1` with a locked release build and the
frozen actual-input/outcome/proof fixture. Independent checks validate 31,488
operations in 996 sessions, all 19,353 returned answers, 13,620 intermediate
enclosures, 1,536 equivalent updated/fresh comparisons and 8,046 input-box
corners. The historical combined-policy gains remain historical; ticket 32
adds no operational support. Shared budgets, failed work, state rollback,
original-coordinate mappings, confidence separation and owned-storage bounds
remain in force. Historical evidence and experimental eta cap 8 are preserved.

No fresh-policy numerical or representation change requires a challenge replay
from this ticket. Ticket 33 remains independent; ticket 34 owns reconciliation
and the planning verdict. Retain faer provisionally and the blocked planning
gate; no LP-engine implementation, bindings or integer search is introduced.

Validation: 104 Rust tests and 39 Python tests passed, including all seven
adopted-lifecycle evidence/budget/corruption checks; 57 Python tests require
other historical captures and remain skipped. Typechecking, rustfmt, Clippy
and diff checks passed; only the existing unused Infeasible warning remains.
Independent Standards and Spec reviews have zero findings.
