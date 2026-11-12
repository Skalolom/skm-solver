# 29: Reassess the LP-engine planning gate

**What to build:** Publish an integrated accuracy, availability and performance assessment using the new lifecycle, independent challenge and reference findings. Give the maintainer an explicit evidence-backed verdict on LP-engine planning, the remaining numerical gates and whether a demonstrated backend limitation warrants further evaluation.

**Blocked by:** 26 — Establish references for declined sparse requests; 27 — Validate adopted changes through the basis lifecycle; 28 — Independently challenge the wider acceptance policy.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-12. See [the LP-engine planning-gate assessment](../../../docs/lp-engine-planning-gate.md). Verdict: retain faer provisionally; LP-engine planning remains blocked.

- [x] Identify the final selected policy and reconcile all adoption, non-adoption and unresolved outcomes with the ticket-23 baseline. Compare it with the frozen policy challenged in ticket 28 and replay affected challenges whenever integration changes acceptance, accuracy or relevant representation behavior.
- [x] Incorporate ticket-26 reference results without promoting accurate offline candidates to operational support. Preserve singular, out-of-range, indeterminate and unavailable reference/answer categories, and explain any remaining reference gaps and their effect on availability conclusions.
- [x] Provide a deterministic locked release-mode study with a new version, complete source/executable/dependency provenance, build/platform/toolchain settings and explicit single-threaded execution. Separate warm-ups from repeated measurements and retain trial, cap, mode and case order.
- [x] Preserve historical evidence and retain the earlier healthy, scaled, larger sparse, long-update, conditioning, subnormal and failure controls alongside the new investigation/challenge cases. Record actual supplied columns/RHSs and explain any contract, input or measurement-boundary changes that prevent direct comparisons.
- [x] Independently validate every returned normal and transpose answer in original coordinates using point references or sufficient rigorous bounds. Report supplied-system, backward, generating-vector, RHS-generation and conditional input-uncertainty results separately; inaccurate supported answers or invalid bounds fail the accuracy gate.
- [x] Report complete accepted, failed and unavailable operations for both warm-ups and measurements. Keep operational answers separate from diagnostic candidates and reference work. Verify all combined correction/retry/raw-solve/certificate/checking budgets and the absence of operational exhaustive probing; reject missing, truncated, inconsistent or corrupted evidence.
- [x] Compare full refactorization and finite eta caps including 1, 4, 8 and 16 only on equivalent actual basis/RHS sequences. Separate complete cohorts from partial failures and explain any equivalent full/cap-1 paths. Keep eta cap 8 experimental unless equivalent operational measurements justify a change.
- [x] Publish per-phase and total elapsed-time variation, owned sparse/eta storage and process-memory observations with clear units and boundaries. State unavailable measurements explicitly and keep offline-reference and recording overhead separate from operational comparisons; make no whole-solver competitiveness claim.
- [x] Define and justify the breadth and reliability criteria needed for the next planning stage, then assess them against observed evidence and residual restrictions. Address general acceptance/conditioning limitations, imported-input confidence semantics and tiny/subnormal availability explicitly; completed tickets and accurate rejected candidates alone do not close gates.
- [x] Publish reproduction instructions, complete raw observations, independent evaluation and a verdict to permit a later LP-engine breakdown, retain faer provisionally with actionable blockers, or investigate an independently demonstrated backend limitation. Change an architectural decision only if the evidence changes it, explaining why.

## Context and scope

Ticket 23 keeps LP-engine planning blocked and finds no demonstrated backend
defect warranting replacement. This assessment revisits that decision using
the approved follow-ups. A negative verdict remains a valid completed study
and must identify concrete next actions rather than imply readiness from
investigation completion.

The dependencies are the completed reference assessment, combined lifecycle
and independent challenge. Tickets 24 and 25 are already transitively required
through ticket 27. Preserve the parent specification and historical reports.
This work does not implement the LP engine, bindings, integer search or full-LP
benchmarks. Only an evidence-backed positive planning verdict permits a later
LP-engine ticket breakdown.


## Comments

### Implementation completed — 2026-11-12

Published the locked `planning-gate-v1` integrated assessment of selected opt-in
`combined-comparison-rounded-v1`. It preserves signed-proof non-adoption,
incorporates the independently reverified ticket-26 reference corpus without
promoting declined candidates, and replays all 75 frozen wider-challenge and
29 development matrices against identical actual inputs, scaling and budgets.

All 112,435 returned answers among 168,975 operations in 6,365 sessions pass
independent original-coordinate point or sufficient-bound checks. Warm-ups,
measurements, failed/unavailable work and non-operational candidates remain
separate. No historical supported operation or frozen supported request loses
support; eight formerly rejected challenge requests gain support per round.
Selected historical reference gaps are closed offline; broader indeterminate
candidate references and unavailable operational answers remain explicit.

The five-mode full/eta-1/4/8/16 study compares 25 complete equivalent lifecycle
families separately from 23 equivalent partial families. It retains actual
columns/RHSs, phase/total variation, source/executable/dependency provenance,
owned storage, process memory, full-work bounds and complete chunked raw evidence.
The final capture's non-cost audit results match the initial verified capture.
Experimental cap 8, parent specification, historical evidence and ADRs remain.

Verdict: the breadth gate still fails for benign signed-cancellation bases.
Retain faer provisionally; no independently demonstrated backend defect warrants
replacement. The report defines the next planning criteria and concrete sparse
proof/transformation follow-ups; no LP-engine breakdown is authorized.

Validation: 101 Rust tests; full Python suite (32 passes, 58 historical-evidence
skips); all five focused evidence/provenance/corruption tests pass. Typechecking,
rustfmt, Clippy and diff checks pass (only the existing unused Infeasible warning).
Independent Standards review has no documented-rule violations and one deferred
low-priority recorder-duplication note; Spec review has zero findings. Final
publication verification confirms 57 source hashes, 74 dependency package
identities, executable identity and all 1,766,730 packaged capture records.
