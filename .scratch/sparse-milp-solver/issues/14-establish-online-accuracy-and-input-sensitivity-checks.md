# 14: Establish online accuracy and input-sensitivity checks

**What to build:** A bounded experimental basis-request path that evaluates accuracy for the actual supplied strongly scaled system using only information available during solving, while reporting input sensitivity separately. Establish which answers have justified online support and which cases must remain explicit numerical failures before considering operational adoption.

**Blocked by:** None (can start immediately; 13 — Reassess the numerical foundation is complete).

**Status:** ready-for-agent

- [ ] State the acceptance contract for the actual supplied coefficient and RHS bits. Keep supplied-system solve error, generating-vector error and RHS-generation error distinct; an accurate supplied-system answer must not imply recovery of information lost before the request.
- [ ] Develop and evaluate a new operationally computable accuracy bound or explicitly justified acceptance rule for fresh checkpoint bases. Explain its assumptions, rounding treatment and limitations. A small computed residual, heuristic condition estimate or accurate offline diagnostic candidate alone is insufficient justification.
- [ ] Reproduce the retained strong and healthy controls at initialization and replacement checkpoints 1, 4 and 32, in both normal and transpose directions. Compare the proposed rule with the existing joint conditioning gate and bounded refinement behavior on the identical supplied systems.
- [ ] Evaluate input sensitivity under an explicitly stated coefficient/RHS perturbation model. Identify what perturbation information is assumed or supplied, and report unavailable conclusions when that information is absent. Do not infer the unknown generating vector from the computed solution.
- [ ] Keep experimental operational arithmetic in f64. Preserve the original backward limit of 1e-12 and supplied-system and generating-vector reporting thresholds of 1e-10. Bound all solves and correction work, retain at most one numerical fresh-factorization attempt per operation and a shared finite correction budget, and keep known vectors and high-accuracy references outside the acceptance path.
- [ ] Independently evaluate every returned experimental answer against original-coordinate equations and high-accuracy references for the actual supplied systems. Include inaccurate small-residual candidates, computed-zero residuals, stagnation, singularity, unrepresentable answers and cases where refinement cannot help. Report missing or unreliable references explicitly.
- [ ] Provide focused regressions and a deterministic versioned command retaining policy decisions, assumptions, bounds or indicators, attempt/correction counts, failed and unavailable outcomes, accuracy comparisons, and separate numerical/checking/offline-reference costs.
- [ ] Publish an evidence-backed adoption recommendation and supported-case limits. If no viable online alternative is established, record that negative result and the concrete remaining gate; repeating the earlier offline refinement comparison alone does not satisfy this ticket. Do not promote the experimental path operationally in this slice.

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
