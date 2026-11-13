# Controlled-dependency fresh-request certification — ticket 40

**Do not adopt the energy checker as the general sparse fresh-request policy.**
`sparse-energy-gershgorin-v1` resolves the retained natural width-3 n128 proof
exclusion: all 48 actual requests across three rounds are certified and
independently accurate. Its positive symmetric-part restriction still excludes
ordinary independently permuted and nonnormal bases. Retain operational
`combined-comparison-rounded-v1`, faer provisionally, experimental eta cap 8,
the parent specification/ADRs, and the blocked LP-engine planning gate.

## Frozen policy and actual-input replay

The starting commit is `ca79973cb12735f61221341980033dc8eb9cb5d1` (ticket 39).
The [fixture](benchmarks/dependency-controlled-fixtures-v1.json) pins the
selected policy's numerical source identity, historical artifacts, complete
non-timing transcript, executable, lockfile, dependency packages, toolchain,
platform, release environment and exact replay-input digest.

The [runner](../scripts/run_dependency_controlled.py) reads supplied matrix,
RHS, scaling and reference-data bits from ticket 35's immutable archive,
SHA-256 `681746363f708fcfabc704bad9e5b727f6c012be52ffa59f1fb90ed8110eb911`.
It never reconstructs retained inputs from family names or generating vectors.
Each original session is initialized again under the selected policy, and each
original request is executed numerically again, in its original direction,
order, correction budget and limits. The evaluator compares every retained
supplied bit, candidate, returned answer, proof, outcome, work counter and
failure-detail inventory. Complete failure strings remain in the raw trace.
The frozen old archive and source inventory preserve the unsuccessful
`signed-schulz-v1`, `sparse-block32-neumann-v1` and `connected-interval-lu-v1`
experiments, including their counterexamples and non-adoption findings.

The new proof has identity **`sparse-energy-gershgorin-v1`**. The explicit research
union **`combined-comparison-rounded-energy-v1`** selects a returned operational
answer first; otherwise it accepts the existing diagnostic candidate only when
the energy proof passes. It never installs a new operational basis/readiness
policy or invokes the earlier research proofs as extra fallbacks.

## Sufficient proof and dependency control

Interpret supplied finite binary64 bits as exact real numbers. For the actual
matrix in either direction let `S=(A+A^T)/2`. For each unordered off-diagonal
pair, enclose the signed sum first, then take its absolute magnitude:

```
s_ij = (a_ij + a_ji)/2
alpha <= min_i (a_ii - sum_{j != i} |s_ij|)
```

Missing coefficients are exact zero. Exact opposite supplied bits cancel to
exact zero before any interval widening. Other sums and half-products use
outward-rounded intervals. If `alpha > 0`, Gershgorin gives `S >= alpha I`.
For any real vector `v`, Cauchy–Schwarz gives
`||Av||2 ||v||2 >= v^T A v = v^T S v >= alpha ||v||2^2`.
Thus `A` is nonsingular and `||A^-1||2 <= 1/alpha`; the transpose has the same
symmetric part. This proof also applies to unequal diagonals and nonzero signed
symmetric off-diagonals; exact skew symmetry is not a recognition requirement.

Enclose the original residual `r=b-A*x` with outward arithmetic and compute:

```
rho = upward(sqrt(n) * ||r||inf / alpha)
||x_exact-x||inf <= rho
relative_upper = upward(rho / max(1, downward(||x||inf-rho)))
```

A separate backward bound divides the residual upper bound by a downward bound
on `||A||inf ||x||inf + ||b||inf`. Both bounds must meet supplied-system relative
forward `<=1e-10` and backward `<=1e-12`, as well as configured tighter/zero
limits. No small-residual heuristic, generating vector, exact reference,
numerical inverse or second f64 solve authorizes acceptance.

Arithmetic assumes IEEE binary64 nearest operations and square root, gradual
underflow, correct adjacent-float operations and no reassociation/fast math.
The existing outward interval primitives enclose subnormal products and refuse
nonfinite endpoints. Dimensions must be nonempty and exactly convertible to
binary64 (`n<=2^53`); shape, finite vectors and configured limits are validated.
Nonpositive/nonfinite Gershgorin margins, enclosure overflow and budget overflow
refuse support. Completed valid proofs whose bounds exceed limits are Rejected.
A zero RHS does not bypass the nonsingularity proof.

All coefficients, residuals, norms and error bounds stay in original coordinates;
there is no proof scaling or ordering transform. Unlike interval elimination,
this method has no recursively widened pivots or triangular enclosures. It
controls the decisive cancellation analytically before magnitudes, rather than
repeating elimination with larger fill/work caps. It deliberately trades
elimination breadth for a sufficient symmetric-part condition. A nonsingular
matrix, or even one with positive definite symmetric part but a nonpositive
Gershgorin margin, may be refused.

## Finite work, storage and shared numerical budgets

Let `n` be dimension, `m` supplied nonzeros and `L=bit_length(m)` (zero when
`m=0`). Before proof allocation, checked integer arithmetic derives:

```
F = m                         copied sparse coefficient entries; no new fill
T = m*(L+16) + 24*n + 64       maximum charged proof terms
H = 24*m + 48*n bytes         conservative live proof payload on 64-bit hosts
```

Reject unrepresentable byte/work bounds before allocation. Input entries are
already ordered by column/row; binary search finds each transposed partner
without sorting or a dense workspace. At most `L` comparisons are charged per
lookup. Column-metadata counting, copying, vector validation/initialization, pair arithmetic,
margin scans, every residual term and final norm/bound application are charged,
including failed proposals. A bounded constant preflight and `24*n+64` metadata
budget precede the nonzero count; finite-vector scans are charged before they
can refuse, without allocating proof payload. Construction is `O(n+m log(m+1))`, residual checking
`O(n+m)`, and scalar bound application constant work after norms. `T` bounds
their sum, with checks before each bounded block/lookup step. Stored entries
cannot exceed `F`; `H` covers the copied triples and simultaneous diagonal,
symmetric-row-sum, interval-residual and directed-norm vectors, with slack.
`heap_peak` reports this conservative envelope, not measured allocator RSS.
There is no inverse construction, exhaustive unit-RHS probing or proof cache.

The baseline always runs first with unchanged two-ordering/132-check/128-pass
limits and zero initialization RHS solves. Its request path retains at most
three shared corrections, one numerical fresh-factorization attempt and seven
raw solves, counting failures, transforms, witnesses, checking and fallback.
Only initialization refusal with **zero initial numerical LU/raw solves**
permits the separate diagnostic path: at most `budget+2<=5` raw solves, one
initial numerical LU and one fresh attempt. It is never appended to an already
spent operational request. The observer sees only the returned/diagnostic
candidate, performs one charged proof, and cannot restart numerical budgets.
The [evaluator](../scripts/evaluate_dependency_controlled.py) enforces both
branches independently and verifies the complete unsuccessful-work inventories.

Original/scaled sparse storage and bounded comparison passes retain their
`O(n+m)` payload/work-per-pass bounds; vector mappings are `O(n)` per bounded
attempt. Numerical LU calls remain bounded separately; backend fill can be
quadratic and work cubic in `n`. Supplied `m`, copied proof entries and backend
LU fill are separate quantities. Backend LU fill/storage, allocator metadata,
backend-only RSS and pure stdout/serialization cost are unavailable. No improved
backend complexity or elapsed-time ceiling is claimed. Dense reconstruction in
the stdin recorder, trace formatting and offline exact references are outside
the proof payload; their real work remains in process observations.

## Complete corpus and independent validation

The three sequential rounds contain one warm-up and two measured rounds:
**1,275 sessions, 8,718 requests and two explicit inaccurate controls**. They
replay all 8,094 retained requests, including every natural width-3 n96/n128 and
skew-path n96/n128 direction/RHS/budget, all historical signed/singular/scaled
cases and the original progression through n512. The retained progression
covers sizes 16,31,32,33,37,64,96,128,256,512; widths 1/3 through n128, width 1
above it; natural, independent row/column permutation and grading variants.

The additional 624 requests use dimensions 17/48/80/128 and widths 1/2/5, with
unequal positive diagonals and unequal opposite-sign off-diagonals (nonzero
symmetric off-diagonals). An ordinary connected n96 nonnormal band supplies an
explicit nonpositive-margin refusal. Both directions, four independently
supplied RHS patterns, budgets 0/3 and exact supplied bits are recorded.
The new progression cannot establish general sparse support by itself.

The independent offline evaluator reconstructs exact rationals from supplied
bits and performs pivoted sparse rational LU, without the energy proof,
operational numerical factors, reported margins or generating vectors.
Nonsingular points are checked by exact substitution; singular references have
nonzero exact null witnesses. Every Supported and Rejected completed certificate
is checked against the exact original solution and exact backward error; its
reported positive margin is also checked with exact rational arithmetic.
Every returned baseline componentwise enclosure and relative/backward bound is
also checked directly against that independent exact point and the configured
limits, including the new cohort with no historical certificate inventory.
Unsupported/unavailable cases receive independent references too. References
are cached only offline. Limits are n512, four million factor updates and
262,144-bit factor fractions; any unresolved reference remains explicit and
cannot authorize a supported answer.

All references resolve in this capture: **zero indeterminate references,
inaccurate supported answers or invalid bounds**. The complete per-round
partition is below (the two measured rounds have identical counts):

| Retained 2,698 requests | Baseline | New research union |
| --- | ---: | ---: |
| Supported and independently accurate | 928 | 1,298 |
| Accurate declined candidate | 1,349 | 979 |
| Inaccurate declined candidate | 175 | 175 |
| No candidate, representable exact point | 80 | 80 |
| No candidate, exact point outside f64 range | 38 | 38 |
| No candidate, exactly singular | 128 | 128 |
| Indeterminate reference | 0 | 0 |

Of the union's inaccurate declines, two are Rejected and 173 Unsupported;
all 979 accurate declines are Unsupported. Its energy proof alone supports 772
retained requests and refuses 526 baseline successes; union selection preserves
all baseline successes. The additional per-round cohort has 192 supported
accurate answers and 16 accurate Unsupported candidates. Two retained explicit
inaccurate-small-residual candidates are separately Unsupported, outside
operational acceptance. Tight/zero limits, tiny/subnormal RHSs, unsafe transforms,
near singularity and out-of-range controls retain their actual outcomes.
Of the 38 out-of-range exact points per round, 36 prove approximate
representability impossible and two remain unresolved; exact out-of-range
status alone does not prove approximate impossibility.

Research support delta against the operational baseline is **370 additions,
zero losses per retained round**. Against the *previous research interval
union*, it retains 1,232 successes, adds 66 and loses 760 (1,298 versus 1,992).
The earlier experiment is preserved, not relabelled as adopted. Selected
operational delta remains **zero additions and zero losses**.
Maximum independently observed relative point error is `9.536597e-11` for
union support and `1.769152e-14` for energy support. These observations never
replace configured bounds.

Every one of the 16 width-3 natural n128 requests per round now passes, as do
natural width-3 n96 and retained skew paths n96/n128. Natural width-1 paths pass
through n512. Nevertheless independently permuted width-3 n128 remains 16
accurate Unsupported requests per round; its supplied matrix is a row/column
permutation of the benign natural system. Grading, saddle/orthogonal systems,
rotations and other non-accretive systems remain excluded. The additional
nonnormal n96 control has 16 accurate Unsupported requests per round. These
are proof-domain limitations, distinct from exceptional numerical failures.

## Observed costs and measurement boundaries

The final macOS ARM64 capture used one numerical thread, one warm-up and two
measured rounds. Values below are aggregate milliseconds per measured round,
including unsuccessful work across retained and additional requests.

| Phase | Round 1 | Round 2 |
| --- | ---: | ---: |
| Selected baseline total | 63.887 | 70.721 |
| Baseline numerical LU | 5.043 | 6.144 |
| Baseline numerical solves | 2.153 | 2.525 |
| Baseline proof work | 13.133 | 14.197 |
| Baseline checking | 32.232 | 34.715 |
| Baseline scaling/transforms | 2.760 | 3.222 |
| Separate diagnostic numerical total | 80.106 | 93.406 |
| Diagnostic transforms (within that total) | 6.961 | 9.921 |
| Energy proof construction | 23.391 | 29.423 |
| Energy residual/bound checking | 4.700 | 5.139 |
| Complete energy proof call | 28.280 | 34.754 |
| Recorder import | 71.405 | 78.465 |
| Candidate-generation wrapper | 198.082 | 228.665 |
| Candidate serialization | 9.458 | 10.091 |
| Complete observer call | 307.710 | 352.442 |

Rows are nested observations and must not be summed. The generation wrapper
includes the separate diagnostic work, another recorder import and diagnostic
formatting/output. The observer includes recorder costs and the energy proof;
the baseline solve occurs outside it. Pure stdout/serialization cost is not
isolated by the recorder timer. No proof reuse or cache is introduced.

The complete benchmark child took 2.327 seconds and peaked at 11,943,936 bytes
RSS; this includes recorder storage/output and backend factors. Maximum supplied
nonzeros and copied proof fill were 1,534, the conservative live proof payload
was 61,392 bytes, and charged terms peaked at 32,660. Backend LU fill/storage
remain unavailable. Offline validation took 77.188 seconds, including 33.044
seconds for inventory/provenance checks and 43.597 seconds for references and
mathematical checks. These are finite-corpus observations, with no whole-solver
or backend performance conclusion.

## Decision for ticket 41

The controlled pairing resolves the narrow retained dependency counterexample,
with finite sparse work/storage and independent exact validation. It does **not**
establish general sparse revised-simplex breadth, signed readiness, uncertainty
boxes or changing-basis integration. Recommend **non-adoption as the general
policy**, while retaining this sufficient checker for further bounded research.
A special energy theorem and finite successes cannot justify a narrower LP target.

Ticket 41 should evaluate bounded ordering/equilibration with original-coordinate
error guarantees and shared budgets, replaying these exact supplied-bit
permutation/grading exclusions. Its decision must account for both the energy
proof's symmetric-part restriction and the interval proof's dependency/fill
restrictions; neither a coordinate trick nor a larger cap is an adoption
argument by itself. No backend replacement, LP engine, binding or integer
search work is authorized by this experiment.

## Reproduction and artifacts

The final capture and independent revalidation ran on 2026-11-13; artifact
filenames retain the experiment's initial 2026-11-12 identity. Review exposed
and fixed uncharged invalid-vector scans and a missing independent check of new
baseline enclosures. Both regressions failed before their fixes and pass in the
final validation. Numerical candidates, support outcomes and the verdict are
unchanged; charged proof terms and source/executable provenance were recaptured.

```sh
python3 -B scripts/run_dependency_controlled.py /tmp/dependency-controlled.txt
python3 -B scripts/evaluate_dependency_controlled.py /tmp/dependency-controlled.txt
DEPENDENCY_EVIDENCE=docs/benchmarks/dependency-controlled-v1-2026-11-12.txt.xz python3 -B -m unittest discover -s scripts -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The fixture pins a particular capture's source/build provenance. Ordinary
replays must use the matching sources/environment/toolchain and executable.
Every capture retains its actual Git revision; the evaluator requires one
successful 40-hex revision record, allowing that observational revision alone
to differ after a source-equivalent commit. All source, executable, dependency,
environment, transcript and history checks remain mandatory. `--freeze` is
explicit offline fixture maintenance, not a way to bless changed evidence.
The archived trace is self-contained for actual inputs/candidates/failures;
the evaluator also checks the pinned predecessor archive and current sources.

Artifacts: [locked raw trace](benchmarks/dependency-controlled-v1-2026-11-12.txt.xz),
[independent evaluation](benchmarks/dependency-controlled-reference-v1-2026-11-12.txt.gz),
[fixture and provenance](benchmarks/dependency-controlled-fixtures-v1.json),
[validation record](benchmarks/dependency-controlled-validation-v1-2026-11-12.txt).
