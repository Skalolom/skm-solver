# 18: Broaden supported basis acceptance

**What to build:** Evaluate a bounded basis-request policy that can justify accurate normal and transpose answers for benign retained bases excluded by the current two-direction weighted-dominance rule. Deliver an executable experiment and an evidence-backed recommendation identifying the broader supported domain or the concrete limitation preventing adoption.

**Blocked by:** None (can start immediately; 17 — Reassess operational numerical readiness is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-09. See [the fresh basis acceptance assessment](../../../docs/fresh-basis-acceptance.md). Restricted extension recommended for lifecycle evaluation and independent challenge; LP-engine planning remains gated by ticket 23.

- [x] Establish a deterministic baseline containing retained benign rejected bases, ordering-sensitive examples, accepted healthy and strongly scaled controls, and singular and ill-conditioned failures. Record why each basis is accepted or rejected by the existing policy.
- [x] Develop and evaluate an operationally computable alternative at fresh basis checkpoints in both solve directions. State its mathematical assumptions, rounding treatment, work bounds and supported domain. A small residual, heuristic inverse-norm estimate or accurate offline candidate alone must not justify acceptance.
- [x] Demonstrate any broadened support on identical supplied coefficient/RHS bits, including ordering or representation mappings where used. Independently check every returned answer against original-coordinate equations and point references or sufficient error bounds.
- [x] Preserve f64 operational arithmetic, backward limit 1e-12 and supplied-system forward limit 1e-10. Keep reference arithmetic, known vectors and exhaustive unit-RHS probing outside operational acceptance. Preserve the shared maximum of three corrections and one numerical fresh-factorization attempt per operation; state and verify a finite raw-solve/checking budget for the proposed policy.
- [x] Retain inaccurate small-residual, stagnation, singular, unrepresentable and unsupported controls. Distinguish basis readiness from per-request accuracy and keep supplied-system error separate from generating-vector and RHS-generation error.
- [x] Provide focused regression cases and a deterministic versioned demonstration recording actual inputs, decisions, bounds, all failed work, availability and separate operational/reference costs. Reject missing evidence and invalid reported bounds during independent evaluation.
- [x] Publish a supported-domain and adoption recommendation. If no justified broader rule is found, retain the existing policy and document the tested alternatives and remaining blocker; a negative result is a valid completed investigation.

## Context and scope

The completed operational reassessment retains faer provisionally but finds the
sufficient readiness class too narrow even for some benign bases. General
historical conditioning estimates also retain known misses. This experiment
must explain whether its proposed contract replaces or supplements that gate;
accepting a request under a different justified contract does not repair the
historical estimator.

Use the existing basis-solve boundary and preserve historical evidence. This
slice evaluates fresh checkpoints; ticket 21 handles lifecycle adoption and
ticket 22 independently challenges the resulting policy. Keep the parent
specification and experimental eta cap 8 unchanged. LP-engine planning remains
subject to ticket 23's evidence-backed verdict.


## Comments

### Implementation completed — 2026-11-09

Added an isolated fresh-checkpoint policy using at most two row orderings and
32 positive-weight proposals per direction, with the existing outward-rounded
comparison theorem checking every accepted proposal. Numerical candidate
solves retain the supplied system and fixed scaling. Both-direction readiness,
original-coordinate witness enclosures and unchanged accuracy limits remain
mandatory; the historical estimator and lifecycle policy are unchanged.

The versioned release experiment retains 29 bases and 928 trials, including
all seven original initial bases, healthy/strong checkpoints, benign rejected
and ordering-sensitive cases and numerical failure controls. Readiness expands
from 15 to 25 bases. Outcomes are 752 supported, 16 accuracy-rejected,
96 proof-unsupported and 64 unavailable candidates. Every supported answer
passes an independent exact-rational original-equation point/bound audit.
The ten newly ready bases support all their requests; strong zero-budget
rejections, unsupported matrices and singular/out-of-f64 cases stay visible.

Three focused Rust seam regressions include observed red/green ordering and
weight-search cases. Four emitted-capture/evaluator tests include observed
red/green missing-evidence and corruption checks. All 82 Rust tests pass;
typecheck, formatting and Clippy pass with only the existing unused Infeasible
warning. All 36 source/fixture hashes and the executable hash match retained
raw observations. The report links raw data, independent analysis, work/cost
bounds and reproduction commands. Ticket 21 controls lifecycle adoption,
ticket 22 independently challenges the policy, and ticket 23 retains the
planning verdict. Parent specification, historical evidence, ADRs and eta cap 8
remain unchanged.

Separate Standards and Spec reviews report 0 findings each. Spec independently
checked permutation mappings, sufficient bounds, work caps, failure controls
and the restricted recommendation. The final report clarifies that proof-search
counters exclude baseline and fixed per-candidate checking work. This doc-only
clarification changes no source, fixture or capture; final hashes still match.
