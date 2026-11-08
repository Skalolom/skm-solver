# 17: Reassess operational numerical readiness

**What to build:** Publish a new integrated accuracy, availability, timing and memory study that evaluates the supported lifecycle policy and independent conditioning families, and explicitly decides whether LP-engine planning can proceed or which numerical gates still block it.

**Blocked by:** 15 — Integrate the supported policy across the basis lifecycle; 16 — Challenge conditioning acceptance with independent matrix families.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. See [the integrated operational reassessment](../../../docs/operational-numerical-readiness.md). Verdict: retain faer provisionally; LP-engine planning remains blocked.

- [x] Combine the completed policy and evaluation slices through the basis-solve seam. Evaluate their actual outcomes, including any documented non-adoption or unresolved estimator findings; ticket completion must not be treated as proof that a numerical gate passed.
- [x] Provide a deterministic locked release-mode command with a new study version, source and executable provenance, pinned dependencies, hardware/OS/toolchain/build settings, numerical policies and explicit single-threaded execution. Record workload definitions, warm-ups, repeated measurements and cap/mode order.
- [x] Preserve all historical reports, inputs and raw observations. Retain the seven original controls, larger/differently sparse and scaled bases, longer update chains, all prior conditioning/subnormal/strong-scale and failure fixtures, and the new ticket-14–16 cases. Explain changed acceptance contracts or measurement boundaries that prevent direct timing or solved-count comparisons.
- [x] Independently validate every returned normal and transpose answer in original coordinates. Report backward and supplied-system/known/reference errors, online accuracy and sensitivity diagnostics with their assumptions, and strong-scale generating-vector/RHS-generation errors separately. Preserve missing, singular, unrepresentable and unreliable reference classifications.
- [x] Compare full refactorization and finite eta caps including 1, 4, 8 and 16 only on equivalent actual basis/RHS sequences. Separate operational checking, exhaustive validation and independent oracle costs; keep partial failures separate and do not select a cap from oracle-dominated totals.
- [x] Publish per-phase and total elapsed-time variation with warm-ups separate from measured samples. Cover input/storage conversion, scaling/unscaling, factorization, solves, eta work, acceptance/sensitivity checks, refinement, refactorization/recovery and independent validation; explain overlap, omitted partial components and total boundaries.
- [x] Report original/scaled basis storage, eta payload, process-memory measurements and host-memory observations with explicit units and boundaries. Distinguish owned storage from backend fill, dense work vectors, temporary copies, harness allocation and lifetime peaks; mark unavailable measurements explicitly.
- [x] Retain complete warm-up and measured failure/unavailable counts, validate corpus/reference/diagnostic completeness, verify correction/retry bounds and operational absence of exhaustive unit probing, and add negative checks for missing or truncated evidence. Separate operational answers, unaccepted diagnostic candidates and expected failure-handling outcomes.
- [x] Evaluate online supplied-system confidence, input-sensitivity meaning, lifecycle reliability, conditioning limitations and retained subnormal availability explicitly. Accurate offline candidates, conservative rejection and finite-family agreement must not automatically close these gates.
- [x] Publish reproduction instructions, complete raw observations, independent evaluation and an evidence-backed verdict: permit a later LP-engine breakdown, retain faer provisionally with concrete blockers, or recommend further backend evaluation. Record supported experimental policy choices without universal estimator/cap guarantees or whole-solver competitiveness claims. Update an affected architectural decision only if evidence changes it; leave the parent specification unchanged.

## Context and scope

This follows foundation-v3's provisional verdict. Tickets 15 and 16 gate this
study because their completed deliverables determine the operational policy and
additional evidence to assess; ticket 14 is a transitive prerequisite through
ticket 15. Negative results remain legitimate inputs to the decision.

Only an evidence-backed positive verdict permits a subsequent LP-engine ticket
breakdown. This ticket does not implement the LP engine, foreign-language
bindings, integer search or full-LP benchmarking.


## Completion notes

Implemented `--numerical-readiness-study`, `--readiness` in the locked runner,
an integrated actual-column/request/state/storage recorder and the independent
versioned evaluator. Existing corpus builders are reused for all foundation-v3,
subnormal, conditioning and failure cases, all ticket-15 lifecycle sequences,
all 167 ticket-16 matrices, and all ticket-12/14 diagnostic systems and input
models. The study runs 28 cap trials (2 warm-up and 5 measured rounds, rotating
1/4/8/16 and reversing comparison order), plus seven full diagnostic rounds and
supported fresh request sessions. No numerical policy or tolerance changed;
only read-only scaling-factor/storage access was added to numerical modules.
The parent specification, ADRs and historical data remain unchanged.

The fixed inventory retains 277,844 R_ operations: 157,836 accepted, 20,384 failed,
99,624 unavailable. All 114,128 returned answers have independently checked
original-coordinate point references or explicit sufficient error bounds.
Measured counts are 112,740 accepted / 14,560 failed / 71,160 unavailable;
warm-ups retain 45,096 / 5,824 / 28,464 separately. Maximum supported point error
is 4.354850e-11, large-system supplied-error upper bound 3.546838e-11, backward
error 5.414254e-16. Known-vector error reaches 4.357352e-6 and remains distinct
from supplied accuracy and RHS-generation error. Singular, nonfinite,
out-of-f64 and unavailable general sparse references remain explicit.

Supported policy accepts 70 independent challenge bases, compared with Legacy
49 and Exhaustive 48, under explicitly different acceptance contracts. The
new signed-dense missed legacy gate remains visible in every trial. Supported
accepts that case with independently verified per-answer enclosures, which does
not repair the historical heuristic or establish a universal condition bound.
The 1,024-row cyclic case has failed normal witness RHS transformations at
retained accepted bases, so subnormal availability remains a concrete blocker.
No failed/candidate/unavailable operation is promoted into a solved answer.

Five tests at the user-approved emitted-capture and offline-evaluator seams
cover missing/reordered trial inventory, missing matrices/records/diagnostics,
duplicate events, raw/exhaustive/correction/retry limits, a corrupted answer and
an invalid sensitivity enclosure. Five additional negative checks cover
metadata, study policy, omitted numerical provenance and truncated evidence.
A final negative test exposed optional lifecycle setup evidence; it is now
mandatory, and the capture was refreshed under all 34 final source/fixture
hashes. Executable SHA-256 also matches. Rust typecheck/rustfmt/Clippy pass
(only the existing Infeasible warning); all 79 Rust tests pass.
Historical command paths preserve 11,859 conditioning, 6,746 lifecycle and
2,941 online non-timing records exactly.

Per-case warm-up/measured phase spreads, actual-input cap eligibility, partial
failures, raw original/scaled/eta storage and separate exact-child/host memory
observations are retained. Operational maxima are 0/1/6 raw solves for
supported factor/replacement/request, within 0/1/7 bounds; no operational
exhaustive probing occurs. Independent cached exact work and evaluator memory
have separate boundaries and costs. Full refactorization and finite caps are
compared only for complete identical actual sequences; cap 8 remains experimental.

Verdict: retain faer provisionally with concrete readiness-domain,
input-sensitivity and subnormal-availability blockers. General historical
conditioning limitations remain open. No evidence-backed positive planning
verdict follows, no LP-engine tickets are created, and no backend replacement
or architectural change is justified by this finite study.


Separate Standards review reports no findings or actionable heuristic smells.
Separate Spec review independently verifies all 34 source/fixture hashes,
executable hash, complete warm-up/measured counts and shared setup spreads.
Its complete strict evaluator replay matches the retained VERIFIED summary.
Final doc-only cross-study reconciliation confirms 868 identical lifecycle matrix
snapshots and 1,912 matching known-vector records, while sparse-entry versus
historical dense-dot accumulation changes 892 RHS bit vectors and 96 boxes.
Earlier literal inputs remain archived, new cap comparisons require identical
emitted inputs, and direct historical timing/solved-count equivalence is not
claimed. Spec review confirms this disclosure leaves no actionable gap.
Raw gzip fragment assembly, hashes, CRC and all 2,779,056,681 decoded bytes match
the audited capture. Review totals: Standards 0 / Spec 0 findings.
