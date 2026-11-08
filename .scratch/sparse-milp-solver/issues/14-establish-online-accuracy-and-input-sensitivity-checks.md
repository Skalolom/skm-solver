# 14: Establish online accuracy and input-sensitivity checks

**What to build:** A bounded experimental basis-request path that evaluates accuracy for the actual supplied strongly scaled system using only information available during solving, while reporting input sensitivity separately. Establish which answers have justified online support and which cases must remain explicit numerical failures before considering operational adoption.

**Blocked by:** None (can start immediately; 13 — Reassess the numerical foundation is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. See [the online accuracy assessment](../../../docs/online-accuracy-policy.md). Operational adoption remains ticket 15.

- [x] State the acceptance contract for the actual supplied coefficient and RHS bits. Keep supplied-system solve error, generating-vector error and RHS-generation error distinct; an accurate supplied-system answer must not imply recovery of information lost before the request.
- [x] Develop and evaluate a new operationally computable accuracy bound or explicitly justified acceptance rule for fresh checkpoint bases. Explain its assumptions, rounding treatment and limitations. A small computed residual, heuristic condition estimate or accurate offline diagnostic candidate alone is insufficient justification.
- [x] Reproduce the retained strong and healthy controls at initialization and replacement checkpoints 1, 4 and 32, in both normal and transpose directions. Compare the proposed rule with the existing joint conditioning gate and bounded refinement behavior on the identical supplied systems.
- [x] Evaluate input sensitivity under an explicitly stated coefficient/RHS perturbation model. Identify what perturbation information is assumed or supplied, and report unavailable conclusions when that information is absent. Do not infer the unknown generating vector from the computed solution.
- [x] Keep experimental operational arithmetic in f64. Preserve the original backward limit of 1e-12 and supplied-system and generating-vector reporting thresholds of 1e-10. Bound all solves and correction work, retain at most one numerical fresh-factorization attempt per operation and a shared finite correction budget, and keep known vectors and high-accuracy references outside the acceptance path.
- [x] Independently evaluate every returned experimental answer against original-coordinate equations and high-accuracy references for the actual supplied systems. Include inaccurate small-residual candidates, computed-zero residuals, stagnation, singularity, unrepresentable answers and cases where refinement cannot help. Report missing or unreliable references explicitly.
- [x] Provide focused regressions and a deterministic versioned command retaining policy decisions, assumptions, bounds or indicators, attempt/correction counts, failed and unavailable outcomes, accuracy comparisons, and separate numerical/checking/offline-reference costs.
- [x] Publish an evidence-backed adoption recommendation and supported-case limits. If no viable online alternative is established, record that negative result and the concrete remaining gate; repeating the earlier offline refinement comparison alone does not satisfy this ticket. Do not promote the experimental path operationally in this slice.

## Context and scope

The integrated foundation-v3 study retains faer provisionally. Strong transpose
refinement candidates can solve the supplied rounded systems accurately while
missing their generating vectors, and all strong operational bases still fail
the existing joint conditioning gate. This ticket addresses online confidence
and the meaning of input sensitivity, rather than assuming those diagnostic
passes justify acceptance.

Use the existing basis-solve seam. Preserve historical evidence, the parent
specification and experimental eta cap 8. Exact operational solving and general
exact certification remain outside the f64 prototype scope. Completion supplies
evidence for ticket 15; it does not itself resolve the foundation gate or approve
LP-engine planning.


## Comments

Established a restricted sufficient online rule using weighted strict diagonal
dominance and enclosed original-coordinate residuals. A separate error-equation
witness preserves cancellation; its accuracy is checked through an enclosed
defect rather than trusted from the solve. All arithmetic remains f64, with
explicit rounding margins and subnormal allowances. The request is bounded by
six raw solves, three shared corrections and one numerical fresh factorization;
the witness cannot reset budgets or trigger another recovery.

The declared input model fixes coefficient bits and optionally supplies absolute
RHS perturbation bounds. Unknown sensitivity remains unavailable. Explicit fixed
RHS and example EPSILON-relative RHS-box assumptions are recorded separately;
neither implies recovery of an unknown generating vector or covers uncertain
coefficients. Supplied-system accuracy decisions do not depend on the model.

The versioned `online-accuracy-v1` release command preserves the complete
24-system ticket-12 baseline and evaluates its 112 configurations under three
input models: 336 experimental trials. Results are 252 research supported,
24 rejected by accuracy bounds, 36 without a sufficient dominance proof and
24 without a candidate. All supported candidates pass independent supplied-bit
references. Of 312 returned candidates, 276 are independently accurate and 36
are inaccurate; no inaccurate candidate is supported.

All eight max-norm/binary strong transpose configurations with three corrections
have supported forward bounds near 8.6e-17; all eight corresponding budget-zero
cases remain rejected despite small backward errors. Unscaled strong transpose
and near-singular stagnation cases remain unsupported by this sufficient rule.
Original operational gates still reject all strong bases. Recommend evaluating
this supported alternative through the complete lifecycle in ticket 15; no
operational acceptance, parent-spec, ADR or default eta-cap change is made here.

Validation includes observed red/green seam tests, five new regressions, full
Rust suite (72 passed), typecheck, formatting, Clippy (only existing unused
`Infeasible`), complete independent exact-reference/bound/sensitivity evaluation,
source/executable provenance, and equality of all 917 historical baseline
non-timing records. Missing result/step/attempt records, truncated study,
tampered enclosures and excess solve counts are checked negatively. The report
links raw observations, complete offline analysis and separate oracle timing.
Separate Standards and Spec reviews have no remaining findings. Resolved the
optional string-based outcome accounting with a private enum and exhaustive
counting. Refreshed evidence preserves all 2,941 non-timing baseline/online
records, unchanged classifications, work bounds and numerical results.
Independent review reproduced the final analysis byte for byte and verified
all 24 source hashes, executable, timing rows, counts and sensitivity results.
Its mathematical audit and 8,484 exact-rational scratch residual-enclosure checks
found no correctness issue under the documented arithmetic assumptions.
