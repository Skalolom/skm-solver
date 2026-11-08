# 16: Challenge conditioning acceptance with independent matrix families

**What to build:** A reproducible conditioning-acceptance evaluation using matrix families structurally independent of the retained estimator counterexample. Show where bounded operational decisions agree with independent evidence, where conservative rejection limits availability, and whether new false acceptances expose unresolved reliability risks.

**Blocked by:** None (can start immediately; 13 — Reassess the numerical foundation is complete).

**Status:** ready-for-agent

**Implementation:** Complete — 2026-11-08. See [the independent conditioning challenge](../../../docs/independent-conditioning-challenge.md). A new missed conditioning gate remains an explicit reliability blocker for ticket 17.

- [x] Define deterministic families beyond row/column permutations, transposes and threshold variants of the existing counterexample. Explain their distinct construction and the conditioning or estimator behavior each is intended to exercise; vary scale, dimension and RHS behavior without relying solely on one known inverse pattern.
- [x] Run the pinned existing operational and exhaustive policies on identical actual bases and requests, in both normal and transpose directions. Include small systems suitable for high-accuracy independent analysis and representative sparse cases; record the policy/source version so this ticket can proceed independently of tickets 14 and 15.
- [x] For small systems, independently assess actual supplied-system conditioning and returned-answer accuracy from the emitted coefficient/RHS bits. For larger cases, use independent original equations and known vectors or other justified references, and state the limits of the reference evidence. Agreement with exhaustive mode or a second LU is not the sole accuracy oracle.
- [x] Distinguish a missed conditioning rejection from an inaccurate returned answer, a conservative rejection, a singular or unsupported input, and an unavailable or unreliable reference. Report all categories and thresholds explicitly; accurate answers do not erase a missed policy gate.
- [x] Verify operational work bounds and absence of exhaustive unit-RHS probing in operational acceptance. Preserve the existing limits and policy for the baseline evaluation; keep offline high-accuracy work outside the numerical path and separate its cost.
- [x] Turn each newly discovered failure into a minimal reproducible regression or explicit unresolved-case fixture, retaining the family that exposed it. A new estimator miss is a concrete blocker to assess, not a requirement to claim a universal estimator repair within this ticket.
- [x] Provide a deterministic versioned command, complete raw outcomes, corpus/reference completeness checks, negative checks for missing evidence, independent evaluation and separated operational/exhaustive/offline costs. Retain every failed and unavailable operation and state which cases have no ordinary nonsingular reference.
- [x] Publish findings and actionable limitations for the integrated reassessment. Preserve the original counterexample family, earlier observations, parent specification and experimental eta cap. Neither a clean finite sample nor expected rejection establishes a universal condition bound or resolves strong-scale operational availability.

## Context and scope

Foundation-v3 resolves the retained estimator counterexample and its tested
variants, but the bounded multi-start estimator remains heuristic. This slice
adds independent evidence and regression coverage rather than treating those
variants as broad reliability proof.

No new estimator algorithm or operational policy change is required to complete
this assessment. Any proposed repair must be justified separately; unresolved
findings remain visible to ticket 17. Historical policy provenance must remain
clear when that later study evaluates the ticket-15 policy against these cases.


## Completion notes

Implemented `--basis-conditioning-challenge`, the versioned locked release runner,
exact offline evaluator and eight tests at the user-confirmed command-output and
evaluator seams. No numerical policy, tolerance, original counterexample,
previous observation, parent spec or experimental cap changed. Source policy is
pinned to `977c51b7bc806ebadfe56d3b3385b3fb983a1c64` and retained by complete
source and executable hashes. This is the pre-existing `SafeguardedBasis`
operational/exhaustive comparison, not an implicit ticket-15 policy study.

The final 167-case corpus has Hilbert, clustered Vandermonde, near-row,
Grcar, triangular, arrowhead, deterministic signed-dense and large sparse
Poisson/drift families, plus singular, nonfinite, tiny and original controls.
Each mode receives identical actual bits and eight normal/transpose requests.
The initial 143-case replay exposed a signed-dense underestimate; 24 declared
fractional-scale follow-ups across all its seeds/dimensions exposed a missed
gate. The evidence-directed follow-up and independent constructions are explained
in the report rather than presented as a preregistered random sample.

All 3,006 operations remain visible: 873 accepted (97 factors, 776 answers),
237 numerical failures, 1,896 unavailable requests. Exact supplied-bit references
cover 153 small nonsingular matrices and 12 independently verified sparse
M-matrices. Singular/nonfinite inputs have no ordinary nonsingular reference;
the tiny control includes out-of-f64 direct answers. No offline reference is
silently missing or unreliable. All 776 returned answers meet 1e-10 supplied
forward and 1e-12 backward limits; maxima are 5.005552e-12 and 1.850372e-16.

New unresolved fixture `signed-dense-n12-p350-s0`: actual normal condition
452816.323412 exceeds the approximately 450359.962737 gate; operational mode
estimates 421160.520338 and accepts, while exhaustive mode rejects. Eight accurate
returned answers do not erase this missed policy rejection. The exposing family
and complete bit-level fixture are retained for ticket 17. No universal estimator
repair is claimed. Four Vandermonde fixtures retain inaccurate exhaustive
condition diagnostics (worst estimate/exact ratio 0.143375), despite correct
rejection; exhaustive f64 agreement is not an accuracy oracle. A sixth fixture
retains conservative scaling rejection of the condition-1 system `[1e-320]`.

Observed operational maxima are 50 factor and 2 request raw solves, within
unchanged 70/77 bounds, with zero exhaustive solves. Complete raw/reference
artifacts retain all work, partial failures, per-mode operation costs, separately
timed offline reference work and exact-child resource usage. Fixed mode order
and single-replay cost limits are explicit. Strong-scale availability and
numerical readiness remain unresolved. Ticket 17 must evaluate these cases
under the adopted ticket-15 supported-case policy and retain unsupported outcomes.

Validation: Rust typecheck, rustfmt, Clippy (only existing unused `Infeasible`),
79 passing Rust tests; eight Python seam tests, exact independent evaluation,
and completeness/negative checks for missing records/families/source evidence,
duplicates, work limits, operational exhaustive counts, policy cap and corrupted
answers. The evaluation exits successfully while reporting the unresolved miss;
it is not a readiness PASS.


Separate Standards review: no findings. Verified all 31 retained source hashes;
no actionable baseline smells or documented-rule breaches. Separate Spec review:
no actionable findings. Independently replayed the gzip evaluation, matched
source and executable hashes, verified the new fixture's exact supplied-bit
condition and accurate answers, and checked all six unresolved fixtures. Final
retained analysis reproduces byte for byte except separately measured offline
timing. Standards 0 / Spec 0 findings.
