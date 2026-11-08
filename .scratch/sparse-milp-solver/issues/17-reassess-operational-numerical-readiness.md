# 17: Reassess operational numerical readiness

**What to build:** Publish a new integrated accuracy, availability, timing and memory study that evaluates the supported lifecycle policy and independent conditioning families, and explicitly decides whether LP-engine planning can proceed or which numerical gates still block it.

**Blocked by:** 15 — Integrate the supported policy across the basis lifecycle; 16 — Challenge conditioning acceptance with independent matrix families.

**Status:** ready-for-agent

- [ ] Combine the completed policy and evaluation slices through the basis-solve seam. Evaluate their actual outcomes, including any documented non-adoption or unresolved estimator findings; ticket completion must not be treated as proof that a numerical gate passed.
- [ ] Provide a deterministic locked release-mode command with a new study version, source and executable provenance, pinned dependencies, hardware/OS/toolchain/build settings, numerical policies and explicit single-threaded execution. Record workload definitions, warm-ups, repeated measurements and cap/mode order.
- [ ] Preserve all historical reports, inputs and raw observations. Retain the seven original controls, larger/differently sparse and scaled bases, longer update chains, all prior conditioning/subnormal/strong-scale and failure fixtures, and the new ticket-14–16 cases. Explain changed acceptance contracts or measurement boundaries that prevent direct timing or solved-count comparisons.
- [ ] Independently validate every returned normal and transpose answer in original coordinates. Report backward and supplied-system/known/reference errors, online accuracy and sensitivity diagnostics with their assumptions, and strong-scale generating-vector/RHS-generation errors separately. Preserve missing, singular, unrepresentable and unreliable reference classifications.
- [ ] Compare full refactorization and finite eta caps including 1, 4, 8 and 16 only on equivalent actual basis/RHS sequences. Separate operational checking, exhaustive validation and independent oracle costs; keep partial failures separate and do not select a cap from oracle-dominated totals.
- [ ] Publish per-phase and total elapsed-time variation with warm-ups separate from measured samples. Cover input/storage conversion, scaling/unscaling, factorization, solves, eta work, acceptance/sensitivity checks, refinement, refactorization/recovery and independent validation; explain overlap, omitted partial components and total boundaries.
- [ ] Report original/scaled basis storage, eta payload, process-memory measurements and host-memory observations with explicit units and boundaries. Distinguish owned storage from backend fill, dense work vectors, temporary copies, harness allocation and lifetime peaks; mark unavailable measurements explicitly.
- [ ] Retain complete warm-up and measured failure/unavailable counts, validate corpus/reference/diagnostic completeness, verify correction/retry bounds and operational absence of exhaustive unit probing, and add negative checks for missing or truncated evidence. Separate operational answers, unaccepted diagnostic candidates and expected failure-handling outcomes.
- [ ] Evaluate online supplied-system confidence, input-sensitivity meaning, lifecycle reliability, conditioning limitations and retained subnormal availability explicitly. Accurate offline candidates, conservative rejection and finite-family agreement must not automatically close these gates.
- [ ] Publish reproduction instructions, complete raw observations, independent evaluation and an evidence-backed verdict: permit a later LP-engine breakdown, retain faer provisionally with concrete blockers, or recommend further backend evaluation. Record supported experimental policy choices without universal estimator/cap guarantees or whole-solver competitiveness claims. Update an affected architectural decision only if evidence changes it; leave the parent specification unchanged.

## Context and scope

This follows foundation-v3's provisional verdict. Tickets 15 and 16 gate this
study because their completed deliverables determine the operational policy and
additional evidence to assess; ticket 14 is a transitive prerequisite through
ticket 15. Negative results remain legitimate inputs to the decision.

Only an evidence-backed positive verdict permits a subsequent LP-engine ticket
breakdown. This ticket does not implement the LP engine, foreign-language
bindings, integer search or full-LP benchmarking.
