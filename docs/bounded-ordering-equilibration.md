# Bounded ordering and equilibration at the fresh-request boundary

Ticket 41 evaluates `ordered-equilibrated-energy-v1` as a complementary research
proof. The selected operational policy remains `combined-comparison-rounded-v1`;
faer remains provisional and the experimental eta cap remains 8. No reusable
basis readiness, changing-basis adoption or LP-engine planning follows from this
experiment. The general sparse revised-simplex target and ADRs remain intact.

## Predecessors and policy identities

Ticket 39 selected the comparison/rounded policy. Ticket 40's
`sparse-energy-gershgorin-v1` resolves all retained natural width-3 n128 requests
but receives a negative general-adoption verdict because ordinary independently
permuted and graded systems remain excluded. Its explicit research union is
`combined-comparison-rounded-energy-v1`. This experiment keeps both outcomes
unchanged and adds a separately identified research union,
`combined-comparison-rounded-energy-ordered-v1`: select the operational answer,
then ticket 40's energy-certified candidate, then the same candidate only if one
of the two new mapped proofs passes. There are no extra numerical candidates.

The runner replays ticket 40's complete protocol from actual supplied bits,
including its additional cohort. The evaluator compares every predecessor
candidate, decision, failure string and work counter (except timings), then
independently checks the answers and bounds. Historical signed-Schulz, block-32
and connected-interval experiments, their counterexamples and unsuccessful
verdicts remain pinned through the predecessor's history manifest. None is
silently promoted into a new fallback.

## Two finite proof proposals

The proposals are deterministic and fresh for each request:

1. Keep supplied row and column order; perform one row-max and one column-max
   power-of-two equilibration pass.
2. For each supplied row choose its largest-magnitude supplied coefficient,
   breaking ties by lowest supplied column index. Require these choices to form
   a bijection; otherwise refuse. Move these columns onto the diagonal, with
   the same two equilibration passes. There is no matching search or retry.

Rows retain supplied order. Let `p[i]` be the supplied column chosen as new column
`i`, `Q` its permutation matrix, `R=diag(rows)` and `D=diag(columns)` indexed by
supplied columns. The proof matrix is `C=R A D Q`. Row factors are
`2^-clamp(floor(log2(row_max)), -512, 512)`; column factors use column maxima
after the row pass. Zero maxima use factor one; subnormal maxima use the lower
exponent clamp. The exponent is extracted from bits, without logarithms.

Every intermediate nonzero coefficient multiplication must be finite, nonzero
and reverse exactly to its supplied operand. The same requirement applies to
RHS and candidate mappings, with exact zero allowed. A failed reverse check is
an explicit unsafe/lossy-transform refusal. Normal power-of-two factors and their
reciprocals are exactly representable. Under IEEE nearest arithmetic and gradual
underflow, the reverse check excludes rounded subnormal coefficient loss.
No coefficient is rounded into a different proof problem.

These are **proof transformations**. They do not replace the numerical scaling,
orderings, factorization or recovery of the selected policy. Numerical candidates
are obtained once using the existing unchanged path. The two proof proposals
cannot generate answers, invoke LU, request corrections or restart a numerical
budget. They add no fill: each transformed matrix has exactly the supplied
nonzero count. The row-maximum heuristic is deliberately incomplete; a failed
bijection is not a singularity conclusion.

## Original-coordinate guarantees

For a normal request `A x = b`, use `C y = R b` with
`y[i]=x[p[i]]/columns[p[i]]`. For a transpose request `A^T x=b`, use
`C^T y=Q^T D b` with `y[i]=x[i]/rows[i]`. The inverse mappings are respectively
`x=D Q y` and `x=R y`.

Ticket 40's outward-rounded signed-pair energy theorem supplies a positive
Gershgorin lower margin `alpha` for `(C+C^T)/2` and a transformed absolute error
bound `rho >= sqrt(n)*||transformed residual||inf/alpha`. The new certificate
returns an original-coordinate scalar bound:

```
normal:    absolute = upward(max(columns)*rho)
transpose: absolute = upward(max(rows)*rho)
relative = upward(absolute / max(1, downward(||supplied candidate||inf-absolute)))
```

A separate outward-rounded residual and downward norm denominator in the
**original supplied directed matrix** bound normwise backward error. Both
original-coordinate bounds must meet configured forward `<=1e-10` and backward
`<=1e-12` limits, including tighter and zero limits. A favorable transformed
error alone cannot authorize support. Symmetric-part positivity is sufficient,
not necessary; unsupported energy domains remain ordinary proof exclusions.

Arithmetic retains the predecessor's binary64 nearest-operation/sqrt,
correct-adjacent-float, gradual-underflow and no-reassociation assumptions.
No operational exact reference, inverse construction, exhaustive unit-RHS probe
or alternative f64 answer is used to decide support.

## Combined resource contract

Let `n` be dimension, `m` supplied nonzeros and `L=bit_length(m)`. The unchanged
energy proof ceiling is `E=m*(L+16)+24*n+64`. The complementary proof budget is

```
P = E + 32*m + 80*n       reservation per proposal, including failure
T = 3*n + 2*P            complete complementary request ceiling
F = m                    maximum nonzeros per transformed proposal
H = 128*m + 512*n + 64   conservative simultaneous heap payload, bytes on 64-bit hosts
```

Checked integer arithmetic derives the ceilings before proposal allocations.
The initial `3*n` covers column metadata counting; no coefficient scan is used
to count sparsity. Each proposal reserves all of `P`, its required fill and its
full live payload **before** scanning coefficients or allocating. Failed matching,
transforms, energy construction and checking all consume the reservation. At
most two reservations succeed. Reducing a cap refuses before allocation. There
is no lazy attempt that can reset the shared request budget.

The `32*m+80*n` envelope covers metadata recounting, vector validation, both
maxima scans, ordering and bijection checks, prefix counts, permutation copying,
all coefficient transformations and their reverse checks, sparse CSC import
validation/copies, vector transforms, and original residual/norm checking. The
nested energy proof reserves `E` in addition. Each coefficient is visited a
constant number of times here; only the energy partner lookup is logarithmic.
There is no sorting, pivot search, densification or elimination fill in these
proposals. Two discarded proposals cost at most `2*P`; cumulative proposal
nonzeros are at most `2*m`, distinct from the live single-matrix count `m`.

The full added proof work is bounded by ticket 40's `E` plus this `T`, rather than
three independent resettable requests. Live transformed CSC, construction
buffers, nested energy copies, all mapping vectors and original checking vectors
fit `H`; the original sparse input and recorder storage are separate. Allocator
metadata, backend factor storage and exact recorder overhead are not part of
this conservative payload envelope. The recorder prints successful original
mappings and every failed proposal/reason. Failed and successful work both have
separate transform/proof/check timings; timers are observations, not ceilings.

The operational path still permits at most three shared corrections, one fresh
numerical attempt and seven raw solves. Only initialization refusal with zero
initial LU/raw work permits the distinct diagnostic path, at most `budget+2<=5`
raw solves, one initial LU and one fresh attempt. The evaluator checks all
attempt/detail inventories. Ordering cannot restart either branch. Numerical
LU may still have quadratic fill and cubic work; backend LU fill, backend-only
RSS, allocator metadata and pure serialization cost remain unavailable.

## Independent validation and retained controls

The full corpus comprises 1,275 sessions, 8,718 requests and two explicit
inaccurate-small-residual controls, in one warm-up and two measured sequential
rounds. It includes the actual graded width-1 n256/n512 and star-ordering n64
counterexamples, natural width-3 n128, skew paths, independent permutations,
rotations, dimension-37 cycles and saddle/orthogonal controls. The retained
progression includes dimensions 16/31/32/33/37/64/96/128/256/512 and natural,
permuted and graded widths 1/3; ticket 40 adds unequal-diagonal widths 1/2/5 at
17/48/80/128 and a nonnormal n96 band. All direction/RHS/budget combinations,
tiny/subnormal, unsafe transformation, singular, near-singular, out-of-range
and tighter/zero-limit controls are replayed, without regenerating historical
matrices from family names.

The offline evaluator uses exact rational supplied-bit pivoted sparse LU and
exact substitution, with the same n512/four-million-update/262144-bit reference
limits as ticket 40. Singular references require a nonzero exact null witness.
For every completed new certificate it independently reconstructs the specified
permutation/scaling and exact transformed coefficients/RHS/candidate. It checks
both the original exact point enclosure and the mapped theorem itself via
`absolute^2*alpha^2 >= n*||transformed residual||inf^2*max(output_scale)^2`,
without using approximate square roots or operational factors. All predecessor
energy certificates and returned baseline componentwise enclosures are also
checked. An indeterminate reference cannot authorize acceptance.

Nominal answer accuracy does not supply a box guarantee. The retained
conditional input-confidence statuses remain visible; the new proof makes no
new input uncertainty declaration. Accurate declines, unavailable candidates,
ordinary unsupported proof domains and exceptional numerical failures remain
separate. An exact point outside f64 range is classified as approximately
impossible only when its distance from the range exceeds the configured forward
limit; otherwise approximate representability remains unresolved.

## Reproduction

```sh
python3 -B scripts/run_ordering_equilibration.py /tmp/ordering-equilibration.txt
python3 -B scripts/evaluate_ordering_equilibration.py /tmp/ordering-equilibration.txt
python3 -B -m unittest discover -s scripts -p test_ordering_equilibration.py
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The fixture pins source, executable, lockfile, dependency packages, release
settings, platform, toolchain, exact replay protocol, full non-timing transcript
and historical artifacts. A source-equivalent Git revision may differ; its
actual valid revision remains recorded. `--freeze` is explicit offline fixture
maintenance, not acceptance of changed evidence.

## Result and policy decision

**Do not adopt the complementary candidate.** Across the complete measured
round, it adds zero successes and loses zero successes against ticket 40's
research union. The operational delta is also zero additions and zero losses:
`combined-comparison-rounded-v1` remains selected. The explicit new research
union is preserved as a negative experiment, not presented as a broader policy.

Per round, the retained cohort has this complete partition (the additional
cohort is shown separately):

| Retained 2,698 requests | Selected baseline | New research union |
| --- | ---: | ---: |
| Supported, independently accurate | 928 | 1,298 |
| Accurate declined candidate | 1,349 | 979 |
| Inaccurate declined candidate | 175 | 175 |
| No candidate, exact point representable | 80 | 80 |
| No candidate, exact point outside f64 range | 38 | 38 |
| No candidate, exactly singular | 128 | 128 |
| Indeterminate reference | 0 | 0 |

The 208 additional requests per round retain 192 supported accurate answers and
16 accurate declined candidates. The two inaccurate-small-residual controls
remain declined. Of the 38 out-of-range points per retained round, 36 prove
approximate representability impossible and two remain unresolved. Nominal
input-confidence statuses remain Unavailable; no box guarantee is inferred.

The research union adds 370 retained successes and loses zero against the
selected baseline, exactly as in ticket 40. Against ticket 39's connected-interval
research union, it adds 66 and loses 760 retained successes per round. These
historical losses remain explicit; the interval experiment is not overwritten.
The two new proposals alone support 951 requests per full round, but provide
no support outside the preceding operational/energy union. Their results cannot
justify new numerical attempts, larger fill caps or adoption.

All natural width-3 n128 requests remain supported through ticket 40. The star
n64 cases also remain supported, including the actual orderings that defeated
the connected-interval research fill cap despite operational support. The new
zero-fill proposal does not establish that the older elimination problem is
solved. All graded width-1 n256/n512 requests remain declined by the research
union: these include the independently accurate retained original-coordinate
bound counterexamples. Independently permuted width-3 n128, permuted dimension-37 cycles,
rotations and selected saddle/orthogonal controls retain ordinary proof exclusions.

The structural limitation is concrete: two-pass row/column max equilibration
need not produce a positive symmetric Gershgorin margin. The row-maximum
bijection heuristic can fail or choose a permutation whose symmetric part is
unsuitable. Even a successful transformed energy theorem can yield a weak
original-coordinate error after multiplication by the largest output scale.
Simultaneous permutations cannot change the energy margin; arbitrary independent
permutations need not be undone by row maxima. More fill cannot fix a zero-fill
energy-domain failure, and more heuristic attempts would require a new policy
identity and budget rather than imply general breadth.

This evidence **does not warrant integrating this candidate into reusable basis
readiness**. Ticket 42 may assess the retained policy, but has no adopted
ordering/equilibration candidate to initialize or cache. The next mathematical
or architectural decision is whether a bounded signed inverse-action proof can
produce useful original-coordinate componentwise enclosures on ordinary
nonnormal/indefinite sparse systems, or whether the certification interface must
be reconsidered. A new special-family theorem, wider caps or speculative
changing-basis integration is not authorized by these negative findings.

Artifacts: [complete locked trace](benchmarks/ordering-equilibration-v1-2026-11-13.txt.xz),
[independent classifications](benchmarks/ordering-equilibration-reference-v1-2026-11-13.txt.gz),
[fixture/provenance](benchmarks/ordering-equilibration-fixtures-v1.json),
[validation and review](benchmarks/ordering-equilibration-validation-v1-2026-11-13.txt).

## Observed costs and review

The final locked-release capture used macOS ARM64, one numerical thread, one
warm-up and two measured rounds. Aggregate costs below include discarded and
unsuccessful proposals; nested phases must not be summed as disjoint totals.

| Phase, milliseconds | Round 1 | Round 2 |
| --- | ---: | ---: |
| Selected baseline total | 58.238 | 57.543 |
| Baseline LU | 4.995 | 5.039 |
| Baseline numerical solves | 2.027 | 2.080 |
| Baseline proof | 11.685 | 10.769 |
| Baseline checking | 28.995 | 28.875 |
| Baseline numerical scaling | 2.582 | 2.689 |
| Separate diagnostic numerical work | 70.479 | 70.209 |
| Diagnostic transforms, within numerical work | 6.191 | 6.112 |
| Complementary proof transformation/search | 17.606 | 17.370 |
| Complementary energy proof | 26.594 | 26.413 |
| Complementary original-coordinate checking | 7.679 | 7.558 |
| Complementary calls including recording wrapper | 62.104 | 61.298 |
| Recorder input reconstruction | 63.945 | 62.812 |
| Candidate-generation wrapper | 174.072 | 183.458 |
| Candidate serialization | 8.438 | 8.184 |

Recorder input reconstruction is the dense-to-sparse observation adapter, not
operational proof storage. The candidate wrapper includes diagnostic numerical
work, recording and another import. Complementary wall time includes formatting
between calls; pure stdout cost is unavailable. The raw trace separately records
ticket 40's unchanged energy construction/check costs and full observer wall
cost, which now also includes the complementary calls.

The benchmark child took 2.304 seconds and peaked at 12,140,544 bytes RSS,
including recorder and backend storage. Maximum supplied nonzeros and proposal
fill were 1,534; maximum complementary reserved terms were 289,172 and the
conservative live payload ceiling was 458,560 bytes. Backend LU fill/storage
remain unavailable. Offline exact validation took 122.497 seconds, including
52.545 seconds of inventory/provenance checks; it ran alongside the Python
regression suite, so these offline timings are recorder/reference observations,
not numerical-kernel measurements. No whole-solver performance claim follows.

Independent exact evaluation found zero inaccurate supported answers, invalid
bounds or indeterminate references. Maximum supported relative point error was
`9.536596676795298e-11`, inherited from the retained union. Validation passed
113 Rust tests and 54 Python tests; 78 historical capture-dependent Python tests
were explicitly skipped. All seven ticket-41 Python tests ran without skips.
Typechecking, rustfmt and Clippy passed; Clippy reports only the pre-existing
unused `Infeasible` variant.

### Standards review

No documented-standard breaches or actionable numerical defects were found.
One optional Duplicated Code smell remains: original-coordinate residual and
normalization arithmetic is repeated from the predecessor energy proof. A
shared helper could reduce maintenance sites, but changing the frozen prior
arithmetic source is outside this experiment's necessary scope. The new site is
independently checked against exact supplied-bit references in both directions.

### Spec review

No missing substantive requirements, scope creep or incorrect implementation
was identified. The reviewer verified both mappings, conservative original
bounds, exact power-of-two transformations, failed-work reservations, unchanged
numerical ceilings, independent validation and preserved predecessor outcomes.
Publication and outcome tables were completed after the code review and checked
against the final evaluator output.

Review totals: Standards 0 hard findings and 1 optional maintainability note;
Spec 0 findings. The optional note does not change the negative policy verdict.
