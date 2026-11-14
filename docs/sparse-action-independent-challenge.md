# Independent signed sparse-action challenge — ticket 53

**Reject general adoption and retain explicit opt-in
`combined-comparison-rounded-v1`.** Ticket 52's bounded
`sparse-polynomial-signed-action-v1` experiment has real cancellation-sensitive
successes, but does not justify a successor for general sparse dual revised
simplex. All original **206 accurate full-union declines** remain. No supported
domain or certification-interface revision is adopted. Faer 0.24.4 remains
provisional, eta cap 8 experimental, and LP-engine planning blocked.

This is the negative-predecessor branch of ticket 53. The
[ticket-52 decision](signed-sparse-action-decision.md) proposes no adoptable
successor; this challenge independently verifies that conclusion rather than
inventing one for another integration cycle. The recommendation to ticket 54
is baseline retention, with no new signed readiness/session/cache or recovery
allowance. A separate explicit architectural decision remains necessary before
changing the reliability interface or narrowing the parent product target.

## Frozen target and mathematical contract

The [frozen identity](benchmarks/sparse-action-challenge-frozen-v1.json) pins
task-start commit `f1da87dcb9eb96daaac4c85098f65c149cfa8d73`, the actual research
source and Python executable, ticket 51's selected operational source/build
identity, supplied-input captures, and every challenger Python source. Freezing
precedes the challenge; historical sources, hashes, evidence and unsuccessful
outcomes are unchanged. The research union is
`combined-comparison-rounded-energy-ordered-lu-defect-sparse-action-v1`.
It is an offline selection over existing numerical candidates, not an
operational basis session.

For exact real interpretations of supplied binary64 coefficients, let `C=A` or
`A^T`, `r=b-Cx` and `R` be any finite point proposal. Outward enclosures
`d >= |I-RC|*1`, `t >= |Rr|` and `q >= max(d) < 1` imply

```
||C^-1 b-x||inf <= max(t)/(1-q)
|C^-1 b-x| <= t + d*max(t)/(1-q).
```

The proof follows directly from the Neumann series of `I-(I-RC)` and substitution
in `e=Rr+(I-RC)e`; invertibility of `RC` implies invertibility of square `C`.
It does not require coercivity, symmetry, a particular ordering, or an exact
inverse proposal. It also does **not** guarantee that the bounded construction
finds a contraction on every nonsingular sparse matrix.

The actual construction seeds a sparse transpose normalized by point row/column
norms, then takes exactly eight pairs of dropped matrix-polynomial products,
with at most 32 retained entries per row and coordinate-index tie breaking.
Dimension eligibility is 1–512. The intermediate `2I-CR` has at most 33 entries
per row. Both directions construct their own exact sparse directed view and
proposal. There is no answer scaling, implicit permutation, basis probe or
exact operational reference. Rounding/dropping may prevent convergence; final
outward original-system checks alone authorize acceptance.

IEEE binary64 nearest arithmetic, gradual underflow, finite checks and adjacent
`nextafter` widening are unchanged. Zero/unit/sign and opposite-point identities
are exact; other products and interval sums widen. Overflow or nonfinite
enclosures refuse. No fast-math/reassociation is assumed. The original-coordinate
relative bound uses `max(v)/max(1,||x||inf-max(v))`, with upper numerator and lower
denominator. The backward bound encloses the original residual divided by
`||C||inf*||x||inf+||b||inf`. Forward limits `(0,1e-10]` and backward limits
`[0,1e-12]` bind, including tighter valid limits, valid zero backward and invalid
zero forward. Completed insufficient bounds are Rejected; unavailable inputs,
noncontraction, arithmetic failures and exhausted work are Unsupported.

Nominal acceptance concerns supplied bits. Unknown source confidence stays
Unavailable; no whole-source-box promise follows. Existing Fixed assertions,
Box Supported/Unsupported/Invalid/Unavailable distinctions and original-equation
variation proofs remain with the retained operational policy. The challenge
rechecks their actual lifecycle evidence, including guarded tiny primary-RHS
rounding and strict reversible coefficient/witness/correction mappings.

## Independent evidence and retained failures

The [challenger](../scripts/challenge_sparse_action.py) reconstructs the actual
supplied matrix, RHS, candidate, direction and limit bits from immutable captures.
It replays every proposal/refusal and its complete work rather than replacing
retained counterexamples with generated family examples. It checks exact rational
`I-RC` signed row sums, `R(b-Cx)`, contraction, every completed theorem bound,
normalization and acceptance, without using ticket 52's checker or interval
calculations as authority. Separate rational original-system elimination and exact substitution
reference every available candidate. Proposed inverses, numerical factors,
generating vectors and residual size alone are never answer authorities.
Rejected completed bounds receive the same original-coordinate checks.

The complete operational baseline audit separately repeats ticket 50's
1,275 initializations, 8,718 requests, both proofs even for accepted sessions
returning no answer, 144 continuant/coercivity referenced decisive requests,
and ticket 49's 31,488 changing-basis events. Original-model confidence,
transformation losses, rollback, continuation and failed work are checked.
The full historical LU-defect research replay also checks its 2,998 records and
2,586 completed bounds under the unchanged original guard.

The new research replay includes all 2,908 retained records, all 90 ticket-47
independent requests, **all 1,728 ticket-50 additional requests** (three rounds,
unchanged scales, declarations and 0/3 budgets), and 18 new requests. The latter
use asymmetric signed n67 bands, a distinct independent row/column permutation,
and supplied binary64 n128 Sylvester orthogonal structure, arbitrary RHS bits,
both directions and nominal/tighter/zero-backward limits. Their bounded binary64
numerical proposal is untrusted and separately charged. These new references
are not generated solutions.

Detailed partitions, standalone/union additions and losses, every failure string,
complete counters and all 206 verbatim original decline identities are published
in the [inventory](benchmarks/sparse-action-challenge-inventory-v1.json) and
[complete capture](benchmarks/sparse-action-challenge-v1-2026-11-14.jsonl.xz).
Repeated limits/rounds are requests, not distinct solved matrices. For ticket
47's independent cohort the predecessor is its actual LU result; absent
operational/energy/ordering evaluations are not invented. The new cohort has
no historical comparison denominator.

All **4,744 records** pass. All **610 completed bound vectors**, including 32
Rejected results, satisfy independent exact original-coordinate inequalities;
there is no inaccurate standalone or union support and no invalid bound.
Nine ticket-50 Rejected candidates are actually accurate: a sufficient bound
may refuse an accurate answer. The remaining 23 Rejected candidates are
inaccurate at their actual limits. Unsupported does not assert either outcome.

| Cohort | Supported / accurate | Rejected accurate / inaccurate | Unsupported accurate / inaccurate | No candidate / indeterminate |
| --- | ---: | ---: | ---: | ---: |
| Retained 2,908 | 418 | 0 / 0 | 2,067 / 177 | 246 / 0 |
| Ticket-47 independent 90 | 16 | 0 / 8 | 38 / 16 | 6 / 6 |
| Ticket-50 additional 1,728 | 144 | 9 / 15 | 387 / 255 | 918 / 0 |
| New independent 18 | 0 | 0 / 0 | 14 / 4 | 0 / 0 |

The absent ticket-50 candidates separate into 534 exact representable points,
240 out-of-range exact points and 144 singular systems across all three rounds.
The retained absent partition is 80 representable / 38 out-of-range / 128
singular; the ticket-47 cohort has six singular and six indeterminate cases.

| Cohort / actual predecessor | Previous support | Standalone additions / losses | Proposed-union additions / losses |
| --- | ---: | ---: | ---: |
| Retained / operational comparison-rounded | 1,120 | 304 / 1,006 | 1,159 / 0 |
| Retained / historical energy-ordering union | 1,490 | 240 / 1,312 | 789 / 0 |
| Retained / historical full LU-defect union | 2,279 | 0 / 1,861 | 0 / 0 |
| Ticket-47 independent / actual LU result | 29 | 10 / 23 | 10 / 0 |
| Ticket-50 additional / actual comparison-energy union | 288 | 48 / 192 | 48 / 0 |

Standalone replacement loses substantial existing support. The proposed union
preserves all earlier successes but resolves **zero** original-206 declines.
Its 48 additional ticket-50 gains are the supplied n16 orthogonal requests
(24 per direction, including repeated rounds/configurations); they are not
48 matrices. All 18 new n67 band/permutation and n128 orthogonal requests
exhaust construction terms: accurate nominal candidates in both band orderings
reach the 2,315,264-term ceiling, and the larger orthogonal system reaches
20,000,000. No final contraction/bound is claimed on them. These ordinary
signed-band and representation/fill restrictions reinforce the negative verdict
despite the genuine smaller orthogonal gains.

## Breadth and decisive actual cases

| Structure | Independently challenged outcome and implication |
| --- | --- |
| Natural/permuted n129 signed band | Actual nominal/tighter requests in both directions improve; zero-backward requests reject nonzero exact residuals. These are real gains, not a general sparse theorem. |
| Natural n128 width-3 band and independent permutation | Historical energy/natural and LU/permuted successes stay in the union. The new polynomial refuses the actual independent permutation with `q` about 1.61791; cancellation/truncation remains a restriction. |
| Nonnormal n96 | Both retained budget-0 directions exhaust their 4,742,912-term ceiling. Earlier LU support remains; no final new bound or inaccurate solution is inferred from this refusal. |
| Original-coordinate graded n256 | The actual budget-3 operations 1/3/5/7 in the original 206 remain accurate declines. New contractions about 1.000002/1.116279 fail; coordinate-separated polynomial construction is inadequate. |
| Original-coordinate graded n512 | The corresponding four actual budget-3 original declines exhaust 20,000,000 terms. Earlier LU's amplified original-coordinate bounds remain visible. Exhaustion proves no contraction, singularity or solution inaccuracy. |
| Fill/orderings | Actual retained star n64 and independent grids n81/n144 exhaust complete proposal budgets. Sparse input does not imply sparse inverse action; dropping/order dependence changes availability. Backend LU fill remains a separate unavailable quantity. |
| Indefinite/saddle, rotations/orthogonal | Ticket-47/50 systems and the new n128 orthogonal structure retain all outcomes. Special-family successes cannot establish arbitrary indefinite/nonnormal breadth or justify restricting support to them. |
| Dimensions/tiny/range | Retained coverage extends to n512, lifecycle to n1024; the research proposal refuses dimension 513. Tiny/subnormal nonfinite seeds and guarded operational transform refusals remain distinct from ordinary signed-basis exclusions. |

The historical prose ambiguity about n512 budget 0 versus budget 3 is not used
to replace an input. Actual archived keys/hashes are authority: budget-0 odd
requests are inaccurate; budget-3 odd requests are the accurate original-206
declines. Both directions and budgets remain in the evidence.

Absent candidates remain partitioned into exact representable points,
exact points outside binary64, singular systems and indeterminate references.
Exact range overflow is not proof of impossible approximate representability.
The retained operational 38 out-of-range cases keep the established 36 impossible
and two unresolved classifications; ticket-50 additional approximate
representability remains unresolved. No new research classification erases them.

## Complete-operation limits and corruption checks

Each proposal has one counter
`T=min(20,000,000,128*(n+1)*(nnz+n))` and
`S=4*nnz+12*n*min(n,32)+64*n+64` logical scalar/index slots. Validation,
directed input copies, seed arithmetic, all 16 products, sorting/pruning,
residual/defect/action checks and normalization spend the same counter, including
partial failures. Every accumulation charges before arithmetic/insertion;
pruning reserves `k*(bit_length(k)+3)+1`. Each temporary row has at most `n`
entries. Three simultaneous product/proposal buffers and the intermediate
diagonal fit the published slot allowance, including initial transposed input.
The checker verifies all captured limits/counters and reconstructs the combined
ledger independently.

The retained union ledger adds the entire inherited proof work, including failed
proposals/fallback, to new work without resetting budgets. Ticket-50's extension
likewise preserves its actual prior energy proof and operational/diagnostic
counters. Independent numerical drivers reserve their complete dense work and
storage before proposals; these reservations are included with new proof work.
There are no added raw solves/corrections/fresh attempts on historical inputs.
Shared numerical corrections remain at most three, fresh attempts at most one,
and actual raw limits remain `budget+4<=7` operational or `budget+2<=5`
diagnostic after zero-initial-LU/raw refusal. No exhaustive probing or exact
reference enters the operational path.

Original initialization limits remain two orderings, 132 checks, 128 weight
passes and one numerical LU with zero raw RHS solves. Original checking limits
remain seven mapping checks, 22 residual/defect evaluations, 39 coefficient
sweeps (40 with confidence comparison); confidence adds at most two inverse
applications/two visits per radius entry and no numerical solves. Backend work
and fill can be cubic/quadratic. Logical proof payload excludes Python allocator
overhead, caller data, serialization and offline rational references; `8*S`
does not claim process memory or isolated backend storage. This challenge adds
no operational benchmark or competitiveness claim.

Across all cohorts the maxima are 20,000,000 new spent terms, 235,576 new
logical slots, 43,082,481 combined spent/prior-reserved terms within a
47,273,536 combined ceiling, and 4,941,968 bytes of conservative combined logical
payload. Maxima may occur on different requests. There are 2,371 complete-term
refusals, 343 completed noncontractions and six nonfinite-arithmetic refusals;
all their partial work remains charged and visible.

Confirmed certification/evidence seams have regression checks for false signed
action, defect rows, componentwise bounds, normalization, backward bounds,
acceptance and confidence, plus changed storage/fill/product ceilings, partial
failures, hidden solves/retry resets, and missing/duplicate/changed inputs.
These fail without relying on a capture hash. Frozen hashes additionally
detect changed source/build/input authority.

## Handoff and reproduction

Ticket 54 should retain the existing conditional baseline readiness. General
sparse dual revised simplex remains the requirement under
[ADR 0003](adr/0003-use-sparse-revised-simplex.md) and the
[parent specification](../.scratch/sparse-milp-solver/spec.md). Neither finite
successes nor special-domain theorems permit a materially narrower product.
The sparse inverse representation, coordinate separation, contraction and
complete-resource obstructions are concrete; larger caps alone do not justify
another integration cycle or prove that all possible signed verifiers fail.

A separate certification-interface decision would need replacement correctness
evidence for pricing, ratio tests, basis changes, recovery, feasibility,
optimality, infeasibility/unboundedness and warm starts, with adversarial
original-model primal/dual validation and differential LP evidence. A domain
restriction would need explicit application/workload justification and an ADR.
Neither decision is adopted by this challenge; the planning gate stays blocked.

From the repository root with assertions enabled:

```
python3 -B scripts/challenge_sparse_action.py /private/tmp/sparse-action-challenge.xz
python3 -B scripts/challenge_sparse_action.py /private/tmp/sparse-action-challenge.xz --verify
python3 -B scripts/challenge_signed_lu_defect.py docs/benchmarks/signed-lu-defect-challenge-v1-2026-11-14.jsonl.xz --verify
python3 -B -m unittest discover -s scripts -p test_sparse_action_challenge.py -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

Use the published capture path with `--verify` for strict publication replay.
The frozen file was created with `--freeze` before challenge execution; changing
that file is a new identity, not reproduction of this audit. The
[validation record](benchmarks/sparse-action-challenge-validation-v1-2026-11-14.txt)
records counts, checks and independent Standards/Spec review against the
confirmed task-start fixed point. Only ticket-53 files are committed.

Strict complete replay passes, including frozen provenance, all 4,744 actual
records, every proposal/refusal/counter and the complete summary. Typechecking,
rustfmt, Clippy, 113 Rust tests and 86 executed Python tests pass. The full Python
suite has 159 tests with 73 explicit historical-capture-dependent skips; retained
lifecycle evidence is enabled. The existing unused `Infeasible` warning remains.

## Standards

Independent Standards review found no documented-standard violations or
actionable heuristic smells. Naming, ticket/status/comment conventions and
glossary vocabulary conform; the recommendation preserves ADRs 0003/0008.
Repeated mathematical/ledger calculations provide deliberate independent
verification. Pending replay/publication fields were finalized after success.

## Spec

Independent Spec review found zero missing/partial requirements, scope creep or
incorrect implementations. It reaggregated all 4,744 records, reconstructed
4,726 historical supplied-input identities, verified all 206 verbatim declines,
and checked additions/losses, complete-work maxima and all 610 bound records.
Four focused regressions and 14 selected exact original-system checks passed,
covering both directions, tighter/zero limits, accurate rejected candidates and
the new band/permutation/orthogonal cases. No unauthorized narrowing is adopted.

Review totals: Standards 0, Spec 0; no worst issue within either axis.
