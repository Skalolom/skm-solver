# 12: Assess recovery for strongly scaled solves

**What to build:** Establish an evidence-backed bounded recovery or supported-case policy for the retained strongly scaled basis. Return solutions only when accuracy for the actual supplied system is supported, distinguish that accuracy from error relative to a generating vector, and explicitly retain unsupported or unreliable cases.

**Blocked by:** None (can start immediately; 09 — Measure the revised numerical foundation is complete).

**Status:** ready-for-agent

- [ ] Reproduce the foundation-v2 scale-power-2 control at initialization and replacement checkpoints 1, 4, and 32 in both solve directions. Preserve the eight retained transpose accuracy failures, the original IEEE-754 systems, and the distinction between legacy backward-only results and integrated initial-basis rejection.
- [ ] Compare no scaling and row/column scaling against independent high-accuracy references for the actual rounded coefficients and RHSs. Separately report supplied-system solve error, generating-vector error, RHS-generation error, original residual/backward error, and reliability diagnostics; agreement with fresh LU is not the independent oracle.
- [ ] Evaluate at least one justified bounded recovery or scaling/refinement alternative against the existing behavior, with deterministic experiments that can show improvement or rule the alternative out. Explain whether failure comes from basis acceptance, the numerical solve, transformation, correction stagnation, or the information already lost in the supplied RHS. Repeating the existing report without a new tested alternative does not satisfy this criterion.
- [ ] If an alternative is supported, integrate it through the basis-solve seam and test both directions, replacements, rejection/rollback, recovery, and continuation. If no alternative is supported, publish the comparison evidence and an explicit supported-case policy, including diagnostic regressions and the remaining gate; do not label the numerical problem solved merely because rejection is expected.
- [ ] Preserve the original backward limit of 1e-12 and external supplied-system and generating-vector reporting thresholds of 1e-10. Define the acceptance contract explicitly: a supplied-system solution must not imply recovery of its generating vector, and an inaccurate or unavailable answer must not be counted as solved. Do not loosen limits or hide failures to obtain a positive verdict.
- [ ] Keep operational arithmetic within the existing f64 prototype scope. Bound every new attempt and correction path, retain at most one numerical fresh-factorization attempt per operation and a shared finite correction budget, and report actual solve counts. High-accuracy reference arithmetic remains an offline oracle, not a new exact-solver feature.
- [ ] Add focused regressions and a documented deterministic command retaining complete raw outcomes, unavailable references, accuracy comparisons, diagnostic steps, and separated operational/recovery/oracle costs. Retain well-conditioned controls and failed cases, including cases where refinement cannot help.
- [ ] Preserve earlier studies and version changed experiments. Record the resulting supported-case policy, unresolved risks, and any affected architectural decision. Keep the parent spec and experimental update cap unchanged; the later integrated reassessment decides whether any remaining gate blocks LP-engine planning.

## Context and scope

This addresses the third numerical-policy gate retained by ticket 09. The
experiment must not promise to reconstruct information lost during RHS
generation. It can complete with evidence supporting explicit numerical failure
for some inputs, while leaving the foundation provisional. Changes to the
conditioning estimator and subnormal policy are independent work; evaluate
against the available policies and record their versions without waiting for
tickets 10 or 11. Their combined behavior is assessed by ticket 13.
