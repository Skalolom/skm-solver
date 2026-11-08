# 13: Reassess the numerical foundation

**What to build:** Publish a new versioned accuracy, reliability, timing, and memory study of the combined numerical policies from tickets 10–12, with an explicit evidence-backed verdict on whether LP-engine planning can proceed or which numerical gates remain unresolved.

**Blocked by:** 10 — Strengthen conditioning acceptance; 11 — Validate subnormal coordinate transformations; 12 — Assess recovery for strongly scaled solves.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. See [the integrated reassessment](../../../docs/numerical-foundation-reassessment.md).

- [x] Integrate the three completed policy slices and verify their combined behavior through the basis-solve seam, including policy interactions during initialization, normal/transpose requests, accepted replacements, rollback, refinement, scheduled refactorization, and bounded numerical recovery. Ticket completion is not evidence that every retained numerical gate has passed.
- [x] Provide a deterministic locked release-mode command with a new study version. Record source and executable provenance, pinned backend/dependencies, hardware, OS, toolchain, build settings, numerical policies, explicit single-threaded execution, workload definitions, warm-ups, repeated measurements, and cap/mode ordering.
- [x] Preserve all historical reports and raw observations. Retain the seven original controls, larger and differently sparse/scaled bases, longer replacement chains, and every conditioning, subnormal-transformation, strong-scale, rollback, and stagnation/failure case from foundation-v2, plus the new regression families from tickets 10–12. Explain any changed measurement boundaries or acceptance contract that prevents direct comparison.
- [x] Independently validate every returned normal and transpose answer in original coordinates, using known vectors and high-accuracy small supplied-system references as applicable. Report missing/unreliable references, backward and forward/known/reference errors, reliability diagnostics, and strong-scale supplied-system versus generating-vector/RHS-generation errors without silently changing criteria.
- [x] Compare full refactorization and multiple finite eta caps, including 1, 4, 8, and 16, only on equivalent actual basis sequences and RHSs. Separate operational checks, exhaustive validation, and external oracle costs. Retain partial failures separately and do not use oracle-dominated total timings to choose an update cap.
- [x] Publish per-phase and total elapsed-time variation, with warm-ups separate from measured samples, for import/storage conversion, scaling/unscaling, LU, solves, eta application/building, checks, refinement, refactorization/recovery, and independent validation. Explain overlapping and incomplete component timers and which work each total includes.
- [x] Report original/scaled basis storage, eta payload, available process-memory measurements, and host-memory observations with explicit units and boundaries. Distinguish owned storage from backend fill, dense work vectors, temporary copies, harness allocation, and process-lifetime peaks; mark unavailable observations rather than inventing them.
- [x] Retain every failed and unavailable operation in complete raw data and summary counts, including warm-ups. Verify corpus and reference completeness, retry/correction bounds, and operational absence of exhaustive unit probing. Distinguish expected failure-handling tests, accurate returned answers, unsupported inputs, and unsolved problems.
- [x] Publish reproduction instructions, independent evaluation, complete raw observations, and a reasoned verdict: permit a later LP-engine breakdown, retain faer provisionally with named blockers, or recommend further backend evaluation. Evaluate each of the three prior gates explicitly; continued conservative rejection must not automatically count as a resolved availability or accuracy gate.
- [x] Record supported experimental policy choices and remaining limitations without claiming universal estimator guarantees, a universal eta threshold, or whole-solver competitiveness. Update an affected architectural decision only if the evidence changes it; leave the parent spec unchanged. This ticket does not implement the LP engine, bindings, integer search, or full-LP benchmarking.

## Context and scope

This is the integrated follow-up to ticket 09 and the numerical-policy slices
approved as tickets 10–12. Its blockers require those slices' deliverables, not
an assumed positive outcome. If the evidence still cannot establish a reliable
foundation, record that verdict and the concrete next gates rather than opening
LP-engine work on the strength of ticket closure alone.


## Comments

Completed the `foundation-v3` locked release study of the combined ticket-10–12
policies. Retained 28 primary suite trials (two warm-ups and five measurements
per cap 1/4/8/16), plus seven complete supplemental recovery replays. Numerical
runtime sources were fixed during measurement; source/executable hashes and
the measured offline-analyzer snapshot are retained with the raw observations.
The final postprocessor adds full corpus/answer/header coverage checks while
checking every other measured source directly against its metadata hash.

All 127,400 primary operations remain in the record: 96,768 accepted operations,
including 64,568 independently checked solve answers, 7,336 numerical failures
and 23,296 unavailable requests. Outcome and returned-value mode disagreements
are zero. The 200 conditioning variants have expected outcomes; both 1,024-row
inverse-tail paths complete at all caps. Strong diagnostic refinement improves
supplied-system accuracy, but all strong operational gates still fail; their
requests and lost generating-vector information remain explicit limitations.
Supplemental diagnostic candidates and legacy controls are excluded from primary
operational answer counts.

Verdict: retain faer provisionally, keep default cap 8, and block LP-engine
planning pending a justified online accuracy/input-sensitivity policy for the
strong family. The finite condition estimator remains heuristic. No LP engine,
bindings, integer search, parent-spec change or architectural change is made.

Validation: typecheck, formatting, Clippy (only existing unused `Infeasible`),
full Rust suite (67 passed), cap-1/cap-4 preflights, complete exact/reference
analysis, historical conditioning-output equality, and negative checks for
missing benchmark/mapping/answer records, a whole omitted case with consistent
summary counts, absent recovery attempt records, and a truncated study.
Raw observations, per-case/per-phase repeated summaries, exact references,
progress, offline-evaluation timing and memory boundaries are linked from the
report.

Separate Standards and Spec reviews are complete. Standards found no rule
violations and two optional duplicated-code cleanups (replay phase labeling and
recovery identity formatting), deferred to preserve the documented measurement
and analyzer hashes. Spec found no missing, incorrect or out-of-scope work. It
independently reproduced the analysis byte for byte, verified all 22 source
hashes and the executable, and matched the complete raw counts and every cap,
representative phase, storage and suite-wall table entry. No blocking findings
remain.
