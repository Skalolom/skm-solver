# 23: Reassess readiness for LP-engine planning

**What to build:** Publish an integrated accuracy, availability and performance assessment of the revised lifecycle policy and independent challenges. Give the maintainer an explicit evidence-backed decision about whether LP-engine planning can proceed, which numerical gates remain, and whether further backend evaluation is warranted.

**Blocked by:** 21 — Validate the revised policies through the basis lifecycle; 22 — Challenge broader acceptance independently.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-10. See [the LP-planning readiness assessment](../../../docs/lp-planning-readiness.md). Verdict: retain faer provisionally and keep LP-engine planning blocked.

- [x] Integrate the completed investigations, including explicit non-adoption and unresolved findings. Identify the final selected policy and reconcile it with the frozen policy evaluated in ticket 22; replay affected challenges if integration changes their acceptance or accuracy behavior.
- [x] Provide a deterministic locked release-mode study with a new version, complete source/executable/dependency provenance, platform/toolchain/build settings and explicit single-threaded execution. Retain warm-ups separately from repeated measurements and record trial and cap/mode order.
- [x] Preserve historical evidence and retain the earlier healthy, scaled, larger sparse, long-update, conditioning, subnormal and failure controls alongside new cases from tickets 18–22. Record actual columns/RHSs and explain any changed contracts, inputs or measurement boundaries that prevent direct comparisons.
- [x] Independently validate every returned normal and transpose answer in original coordinates. Report supplied-system point errors or sufficient bounds, backward error, generating-vector and RHS-generation error, and uncertainty diagnostics separately. Keep missing, singular, unrepresentable and unavailable references explicit.
- [x] Report complete accepted, failed and unavailable operations for warm-ups and measurements, with operational answers separate from diagnostic candidates. Verify correction/retry/checking budgets and absence of operational exhaustive probing; reject missing, truncated, inconsistent or corrupted evidence.
- [x] Compare full refactorization with finite eta caps including 1, 4, 8 and 16 only on equivalent actual basis/RHS sequences. Separate partial failures and operational checking from independent oracle costs; keep eta cap 8 experimental unless measurements justify a change.
- [x] Publish per-phase and total elapsed-time variation, owned sparse/eta storage and process-memory observations with clear units and boundaries. State unavailable costs or measurements, and do not select policy/cap defaults from totals dominated by offline reference work.
- [x] Assess each retained gate explicitly: breadth of basis support, general conditioning/acceptance limitations, the meaning of imported-input confidence, and subnormal witness availability. Document residual restrictions and why they do or do not permit the next planning stage; accurate offline candidates and completed tickets alone do not close gates.
- [x] Publish reproduction instructions, complete raw observations, independent evaluation and a verdict to permit a later LP-engine breakdown, retain faer provisionally with concrete blockers, or investigate a demonstrated backend limitation. Update an architectural decision only if evidence changes it, and identify the reason.

## Context and scope

The previous integrated study retained faer provisionally and explicitly
blocked LP-engine planning. This assessment revisits that decision using the
approved follow-up investigations. A negative verdict is a valid completed
study and must name actionable remaining limitations.

Preserve the parent specification and historical reports. This ticket does
not implement the LP engine, bindings, integer search or full-LP benchmarks.
Only an evidence-backed positive planning verdict permits a subsequent
LP-engine ticket breakdown; no whole-solver competitiveness claim follows
from a basis-level study.


## Comments

### Implementation completed — 2026-11-10

The locked `planning-readiness-v1` study identifies the selected revised policy
and preserves the ticket-22 numerical-source map. All 47 independent-challenge
and 29 development matrices are replayed with identical supplied systems, RHSs,
scaling and budgets; no supported fresh request gains or loses support.

Across 25 cap trials and five separately framed replay rounds, 4,110 sessions
retain 80,430 operations and 55,235 returned answers. Every answer passes an
independent exact original-coordinate point or sufficient-bound audit. Failed
and unavailable operations, nonfinite/singular/outside-f64/unavailable references,
conditional input diagnostics and non-operational inaccurate candidates remain
explicit. Complete session transcripts freeze actual columns, RHSs, answers,
bounds, failed work and storage; corruption and truncation checks are included.

Full refactorization and caps 1/4/8/16 use equivalent actual sequences. The 23
complete lifecycle sequences are compared separately from 14 partial ones, with
warm-ups, repeated measurements, checking/reference costs, sparse/eta storage
and process memory retained. Experimental cap 8 and existing ADRs are unchanged.

Verdict: retain faer provisionally; LP-engine planning remains blocked by breadth
of sufficient acceptance, retained benign proof/search misses and remaining
strict-transform/reference availability limitations. Conditional input confidence
and demonstrated cyclic witness support do not establish universal guarantees.
No demonstrated backend defect warrants replacement, and no LP-engine breakdown
or whole-solver performance claim is made. Parent specification and historical
evidence remain unchanged.

Final validation: 96 Rust tests, five integrated-verifier tests and six original
lifecycle-verifier tests pass. Standards' one low metadata-parsing duplication
was resolved; final separate Standards and Spec reviews each have zero findings.
Spec independently replayed all retained operations/answers and verified source
and executable provenance. The metadata-only refactor preserves every non-cost
audit result; refreshed evidence retains the unchanged negative planning verdict.
