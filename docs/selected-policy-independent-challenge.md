# Independent selected-policy challenge — ticket 50

**Pass retained nominal accuracy and conditional readiness; reject general
readiness.** Retain the explicit opt-in `BoundedPolicy::adopted()`,
`combined-comparison-rounded-v1`, with zero operational additions or losses.
This completes ticket 50's non-adoption branch. The solver, dependencies,
historical policies, fixtures and evidence are unchanged. Provisional faer
0.24.4, experimental eta cap 8 and the blocked LP-engine planning decision
remain. Ticket 51 alone owns that reassessment.

## Actual frozen target

The [ticket-48 inventory](benchmarks/selected-readiness-inventory-v1.json)
and [ticket-49 inventory](benchmarks/selected-changing-basis-inventory-v1.json)
pin the target. The [challenge inventory](benchmarks/selected-policy-challenge-inventory-v1.json)
records both predecessors, sources, captures and exact outcomes. The executable
SHA256 remains
`42fabb8209cc9f1f0374715592f2334ff3a23cc133e6fc76bcc6c2122e149fcb`.
All 103 predecessor source identities and 144 distinct frozen direct pins pass;
compressed and decoded predecessors are checked separately. Ticket 47's
transitive ticket-45 research pins also pass. The two new offline challenger
sources bring the fresh ordering metadata to 105 entries. Their explicit
addition is checked against disk; every existing source and every remaining
normalized build/dependency/platform field must match ticket 48. Historical
`Default`, `revised()` and all research identities remain separate.

The unchanged historical metadata guard still refuses this fresh source map
with `changed provenance`. It is neither modified nor re-frozen. The new
evaluator checks the complete source extension, actual executable, entire
non-timing ordering transcript and all 425 supplied-input configurations before
running unchanged mathematical checks with that historical metadata comparison
disabled. No mathematical or actual-input check is waived.

The [readiness contract](reusable-basis-readiness.md),
[selected readiness restrictions](selected-policy-basis-readiness.md) and
[lifecycle contract](selected-policy-basis-lifecycle.md) remain normative.
Arithmetic is binary64 nearest rounding, gradual underflow, FMA, adjacent outward
rounding and no reassociation. Owned original/scaled sparse columns, proof row
permutation, directional weights and numerical factors describe the actual
basis. Both comparison proofs establish sufficient nonsingularity before an
RHS; a small residual or a generating vector supplies no readiness authority.
For proof matrix `C=P B`, normal RHSs use `P` and transpose solution/error
coordinates use `P^T`. Numerical `N=R B D` maps normal requests by
`N y=R b, x=D y` and transpose requests by `N^T y=D b, x=R y`.
Proof weights are distinct from numerical scales.

Coefficient, witness and correction transformations remain strictly reversible
and finite. Only primary RHSs may round finite tiny/subnormal values, with an
original-equation enclosure accounting for the loss. Forward error is at most
`1e-10`, backward error at most `1e-12`, with all tighter valid limits preserved.
Zero backward is valid; zero forward is invalid configuration. Unknown source
confidence is Unavailable; Fixed is a caller assertion. A supported Box needs
the whole-box contraction, nonsingularity and variation theorem including
nominal error and structural-zero coefficient radii. Nominal readiness supplies
no new box guarantee.

## Independent mathematics and complete outcomes

The [offline challenger](../scripts/challenge_selected_policy.py) reconstructs
matrices and RHSs from their recorded binary64 inputs. Exact rational references
use original equations, independently of numerical factors, proposed proof
assertions and generating vectors. Every accepted initialization needs both
directional proofs, including sessions returning no answers. Every returned
normal/transpose point and componentwise original-coordinate bound is checked.
Trace checks also validate intermediate enclosures and guarded mapping losses.
Offline references and caches never enter operational acceptance.

The fresh retained ordering replay preserves **1,275 initializations and 8,718
requests**, plus two inaccurate-small-residual controls: 621 initializations
accepted, 654 refused, and 30 accepted sessions with no subsequent answer.
Each round has 1,120 operational answers, 118 failed requests and 1,668
unavailable requests. All 425 configurations and all non-timing records,
including complete failure strings, match the frozen predecessor. There is
zero inaccurate operational support, invalid checked bound or indeterminate
reference. The retained per-round cohort includes 1,349 accurate diagnostic
declines, 175 inaccurate declines, 80 absent candidates with representable exact
points, 38 absent candidates with out-of-range exact points and 128 singular
cases; the additional predecessor cohort preserves 192 successes and 16 accurate
declines. Of those 38 out-of-range points, 36 prove approximate representability
impossible at the requested limits; **two remain unresolved**.

The separate supplied-input continuant/path reference and coercivity argument
recheck all **144** decisive graded n256/n512 and width-3 n128 blocker requests.
Both original-coordinate mappings and every supplied coefficient are verified.
Permutation, grading, star/fill, nonnormal, indefinite, rotations, orthogonal,
near-singular, tiny and range controls remain in the complete replay.
Ticket 47 is separately recomputed in strict `--verify` mode: 2,908 retained
records, 90 independent requests and 2,586 completed bound vectors pass, while
**206 accurate full-union declines** retain its rejection verdict.

The new bounded challenge adds **12 explicit matrices / 96 configurations /
576 requests per round**, with three repeated rounds. Dimensions range from
2 to 29: a dominant band, independent row/column permutations, original-coordinate
grading, nonnormal and indefinite bands, a fill-producing arrow, a binary64
rotation, a dense orthogonal control, tiny-primary and subnormal-coefficient
transformations, an out-of-range diagonal and a singular matrix. Each uses
independent supplied RHSs in both directions, zero/three correction budgets,
nominal limits, tighter `1e-14` limits, zero backward and invalid zero forward.
There is no generated solution in the input. All **72 distinct directed
supplied systems** receive exact rational elimination and exact substitution;
singular references return a verified nonzero null vector.

| New outcomes per round | Count |
| --- | ---: |
| Operational answer, independently accurate | 96 |
| Failed operational request, no answer | 120 |
| Unavailable, accurate diagnostic candidate | 84 |
| Unavailable, inaccurate diagnostic candidate | 90 |
| Unavailable, absent candidate, representable point | 70 |
| Unavailable, absent candidate, out-of-range point | 68 |
| Unavailable, exactly singular | 48 |

The 96 new initializations per round split into 36 accepted and 60 refused;
12 accepted sessions return no answer. Whole-operation failures, diagnostic
candidates and research energy bounds are all retained and independently
checked, without selecting only successes. New out-of-range classifications
describe exact points; approximate representability is **unresolved** there.
All new requests declare Unknown/Unavailable source confidence. These small
successes and failures supply bounded challenges, not a general breadth theorem.

The unchanged [ticket-49 lifecycle](selected-policy-changing-basis.md) is
independently re-evaluated: **996 sessions, 31,488 events, 19,353 answers, 13,620
intermediate enclosures, 1,536 updated/fresh pairs and 8,046 supplementary
corners**. All 20 stable audit fields match. Whole-box proofs, rather than corner
sampling, justify supported confidence; invalid/unsupported/unavailable states
remain distinct. Actual basis ownership, replacements, rollback, continuation,
eta limits and recovery pass. Ticket 49 changes no relevant behavior relative
to ticket 48: corrections and integration-affected cases are both `[]`.

## Work, storage and exclusions

Source-matching and independent operation checks preserve initialization raw
solves zero, LU attempts at most one, two proof orderings, 132 checks and 128
weight passes. Every request shares at most three corrections, one fresh
attempt and `budget+4<=7` total raw solves, with no proof-search restart.
Only a zero-LU/raw initialization refusal permits the separate diagnostic
branch (`budget+2<=5` raw solves); it exposes no usable session and is never
appended to an operational budget. Failed transforms, discarded work, checking
and fallback remain charged. Guarded mappings are at most seven, residual/defect
passes 22 and coefficient sweeps 39, or 40 with input comparison. Confidence
adds at most two inverse-bound applications and two visits per radius entry,
without numerical solves. Exhaustive probing and exact references stay offline.

Proof passes cost `O(n+m)`; sparse ordering/copies cost at most `O(n+m log n)`.
Owned sparse/proof storage is `O(n+m)` apart from backend LU, and eta storage
remains bounded by the configured chain cap. The separate research energy
work/fill/storage ceilings are checked even on failed proposals. There is no
new configurable total byte cap. Backend fill/work can be quadratic/cubic;
isolated backend fill, backend memory, allocator overhead and isolated proof
capacity remain unavailable. Arrow structure is a fill challenge, not an
isolated fill measurement. Process RSS includes backend, recorder and temporaries;
phase observations overlap, and validation runs may overlap offline checking.
No kernel-speed, full/eta comparison or whole-solver competitiveness claim follows.

General signed cancellation, independent permutations, nonnormal/indefinite and
orthogonal structures can defeat the finite comparison search. Original-coordinate
grading can defeat useful bounds even after a transformed proof passes. Tiny
coefficient transforms, near singularity and out-of-range answers retain
explicit refusals. The research union's graded width-1 n256/n512 declines remain
decisive, despite contraction below `6e-12`; its independent permuted and
nonnormal successes stay research evidence. Special-family success does not
expand the retained LP domain or approve a successor.

## Reproduction and handoff

Run from the repository root with assertions enabled:

```sh
python3 -B scripts/challenge_selected_policy.py --capture /tmp/ticket50-additions.txt
python3 -B scripts/run_ordering_equilibration.py /tmp/ticket50-ordering.txt
python3 -B scripts/challenge_selected_policy.py --evaluate /tmp/ticket50-additions.txt /tmp/ticket50-ordering.txt
python3 -B scripts/challenge_signed_lu_defect.py docs/benchmarks/signed-lu-defect-challenge-v1-2026-11-14.jsonl.xz --verify
python3 -B -m unittest discover -s scripts -p test_selected_policy_challenge.py -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The archived additions and ordering `.xz` captures can be passed directly to
`--evaluate`; all original inputs, decisions, proof traces, failures, numerical
and research work are retained. The compressed input protocol is separately
pinned. [Validation and inventory reproduction](benchmarks/selected-policy-challenge-validation-v1-2026-11-14.txt)
include the full-suite lifecycle environment, TDD results, integrity program
and independent review. Hashes supplement the mathematical checks.

Ticket 51 receives the exact unchanged target and both retained/new actual-input
inventories. A later correction needs a distinct identity and replay of every
affected supplied basis, RHS, direction, configuration and declaration, including
readiness, mappings, nominal/intermediate/whole-box bounds, rollback,
continuation and complete failed work. This challenge cannot approve a changed
lifecycle policy. A stronger bounded signed inverse-action verifier or an explicit
certification interface/domain revision remains a separate architectural decision.

## Standards

No documented-standard violations or actionable baseline smells. The reviewer
independently verified publication integrity: 144 frozen pins and 105 current
sources. Numerical ownership, offline exact references, unchanged eta policy,
unavailable backend metrics and measurement boundaries conform to the repository
ADRs. Standards: **0 hard violations, 0 judgment findings**; no worst issue.

## Spec

No missing/partial requirement, scope creep or incorrect implementation. The
reviewer independently reran the full archived mathematical audit, all six new
corruption regressions and the publication-integrity program. Retained ordering,
144 blockers, unchanged lifecycle, all 288 added sessions and 1,728 requests
pass. Spec: **0 findings**; no worst issue.

Review fixed point: `4b2042cfc479e815225549ee3e3e404fbe65a0a4`, scoped staged
precommit review by two separate fresh-context agents. Validation passes 113
Rust tests and 77 enabled Python tests, with 73 explicit historical evidence
skips. Typechecking, rustfmt and Clippy pass with the existing unused `Infeasible`
warning. Final publication links and compressed/decoded integrity pass.
