# 41: Validate bounded ordering and equilibration

**What to build:** Evaluate whether ticket 40's proposed proof can justify accurate answers across original-coordinate grading, independent permutations and sparse fill. Deliver a bounded ordering/equilibration experiment and a justified final fresh-request policy selection, or preserve non-adoption with concrete restrictions.

**Blocked by:** 40 — Evaluate sparse certification with controlled dependency.

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-13. See the
[experiment and decision](../../../docs/bounded-ordering-equilibration.md) and
[validation record](../../../docs/benchmarks/ordering-equilibration-validation-v1-2026-11-13.txt).

- [x] Reconcile ticket 40's exact outcome with ticket 39's retained baseline. Preserve every unsuccessful policy and actual counterexample. Any changed acceptance, arithmetic, representation, transformation or work-limit contract receives a distinct identity and replay of every affected retained fresh-request case.
- [x] For a justified candidate, implement explicitly bounded ordering/equilibration and its reversible mappings at the fresh-request boundary. Demonstrate both normal and transpose requests, proving all answer/error bounds against the original supplied equations. Numerical scaling and proof transformations must have distinct documented roles; unsafe or lossy coefficient transformations remain explicit refusals.
- [x] Exercise the actual graded width-1 n256/n512 and star-ordering n64 counterexamples alongside natural width-3 n128, skew paths, independently permuted rotations, dimension-37 cycles and saddle/orthogonal controls. Use a deterministic size/sparsity/grading/ordering progression beyond dimension 64. Explain remaining structural restrictions and ordering sensitivity; raising component/fill caps or selected narrow-band successes cannot establish general breadth.
- [x] Independently validate every supported answer and claimed original-coordinate enclosure from actual supplied bits. Preserve forward 1e-10, backward 1e-12 and tighter/zero limits. Replay retained successes and report all additions/losses separately for the operational baseline and research union. Any inaccurate supported answer or invalid bound fails the study.
- [x] Bound the combined ordering search, equilibration, proof proposals, numerical attempts, transformation, checking and storage, including discarded orderings and unsuccessful work. Enforce limits before exceeding work or allocation. Preserve at most three shared corrections, one numerical fresh attempt and explicit existing raw-solve ceilings; retrying an ordering cannot reset a request budget. Keep exact references and exhaustive probes offline.
- [x] Retain exceptional numerical controls and conditional input-confidence statuses without inferring a box guarantee from nominal accuracy. Publish complete operational/research/reference classifications, including accurate declines, unsupported proof domains, unavailable answers, indeterminate references and impossible/unresolved approximate representability. Ordinary signed-family proof exclusions must remain separate from exceptional failures.
- [x] Publish a deterministic locked-release sequential capture with original inputs/mappings, candidates, decisions, full failures and complete build/platform provenance. Provide independent mapping/bound checks and false-certificate, wrong-direction, corruption and work/fill/storage-budget regressions. Separate proof/transform costs, recorder/reference overhead, supplied sparsity, proposal fill and unavailable backend metrics.
- [x] State the exact selected fresh-request policy and whether evidence warrants reusable-readiness work. If ticket 40 is negative, bounded complementary ordering/equilibration investigation may still be evaluated, but no adopted candidate or success is presumed; verified negative findings and retained-baseline checks can complete this ticket. Identify the next mathematical or architectural decision rather than launch speculative integration.

## Context and scope

Ticket 39 retains six accurate graded bound rejections per size per round and
16 star-ordering research fill refusals despite baseline support. These expose
original-coordinate and ordering limitations that fixing the width-3 witness
alone does not resolve. This ticket owns fresh-request breadth and reversible
transformations; ticket 42 owns initialization and reusable state.

Keep the general sparse revised-simplex target. A materially narrower domain
requires explicit justification and architectural reconsideration, not a
relabeled acceptance gate. Preserve faer provisionally, experimental cap 8,
historical evidence, the parent specification and ADRs. No LP-engine planning
or implementation is authorized by this result.


## Comments

### Implementation completed — 2026-11-13

Implemented research proof `ordered-equilibrated-energy-v1` and explicit union
`combined-comparison-rounded-energy-ordered-v1`. Two deterministic column-order /
exact power-of-two equilibration proposals reuse the existing candidate, add no
numerical attempts or fill, reserve failed work before allocation and map both
directions' bounds to the original supplied equations. Full original mappings,
failed proposals and transform/proof/check costs are captured.

Replayed ticket 40's entire exact-bit corpus and complete non-timing outcomes,
including its additional cohort: 1,275 sessions, 8,718 requests, two inaccurate
controls and three sequential locked-release rounds. Independent rational
validation checks every supported answer, completed mapped proof and baseline
componentwise enclosure. Zero inaccurate support, invalid bounds or indeterminate
references. The actual graded n256/n512, star-ordering n64, natural width-3 n128,
permutations, cycles, rotations and exceptional numerical controls remain visible.

Negative verdict: the complementary proposals support 951 requests per round
but add zero support beyond ticket 40's research union. That union's retained
370 additions / zero losses against the operational baseline remain unchanged;
against ticket 39's interval research union, 66 additions and 760 losses remain
explicit. Selected operational policy stays `combined-comparison-rounded-v1`,
with zero operational additions/losses, provisional faer and experimental cap 8.
No candidate reusable-readiness integration or LP-engine planning is warranted.
The next decision concerns a sufficiently general bounded signed inverse-action
proof with original-coordinate componentwise bounds, or reconsidering the
certification interface; no speculative integration was launched.

Validation: 113 Rust tests and 54 Python tests pass; 78 historical capture-dependent
Python tests are explicitly skipped. All seven ticket-41 Python regressions run
without skips. Typechecking, formatting, Clippy and source/evidence integrity
checks pass. Two-axis review: Standards 0 hard findings, 1 optional duplication
note; Spec 0 findings. Detailed resource ceilings, measured costs, provenance,
classifications and reproduction commands are in the linked report/artifacts.
