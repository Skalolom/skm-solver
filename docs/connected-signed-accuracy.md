# Connected sparse signed proof investigation — connected-signed-v1

**Do not adopt `connected-interval-lu-v1` as the general fresh-request policy.**
Retain `combined-comparison-rounded-v1`, faer provisionally, experimental eta cap
8, and the blocked LP-engine planning gate. This experiment removes the old
component-size exclusion for useful connected families, but exposes ordinary
bandwidth, ordering and original-coordinate grading limitations. No signed
readiness, lifecycle or input-confidence policy is adopted.

## Frozen contracts and experiment boundary

The starting checkout is `9cb13d9d034e614341ba15d8a509b039287be75c`.
Ticket 34's selected baseline remains **`combined-comparison-rounded-v1`**.
The evaluator checks its numerical source digests against ticket 29, allowing
only declarations of the two experimental modules in `safeguards.rs`.
All ticket-30 supplied inputs, baseline initialization and request outcomes,
returned values, bounds, witnesses, failed work and request ordering are replayed
and compared with its retained raw capture. Ticket-29 actual-input/outcome
fixtures and ticket-24 matrix/RHS fixtures are independently checked as well.
Historical artifacts are preserved under their original identities:
**`signed-schulz-v1`** (ticket 24) and **`sparse-block32-neumann-v1`**
(ticket 30), both with their non-adoption findings and counterexamples.

The successor is **`connected-interval-lu-v1`**. Its explicit research union
is **`combined-comparison-rounded-interval-lu-v1`**: retain every returned
baseline answer; otherwise accept an existing diagnostic candidate only when
the new proof succeeds at the requested limits. The union is observed outside
the selected policy and never installed into basis initialization or updates.
Sharing the historical recorder's schedule and diagnostic generator avoids
changing numerical acceptance or introducing another candidate-generation path.

## Sufficient signed proof

Write `A` for the supplied matrix in the requested direction, `b` for the
supplied RHS, and `x` for the candidate. Interpret every binary64 bit pattern
as an exact real number. Sparse interval Gaussian elimination encloses the
exact factorization `P A = L U`. At each column the checker chooses the remaining
row whose pivot interval has the largest strictly positive distance from zero.
Every division uses an interval excluding zero; thus induction proves that
all exact pivots are nonzero and the supplied matrix is nonsingular. Row
exchanges include previously computed lower-factor entries. The output column
coordinates never change.

Compute an interval enclosure of the original residual `r = b - A x`, then
use the certified triangular factors to enclose `A^-1 r`:

```
L z = P r
U e = z
x_exact - x belongs to e
rho = max_i max(abs(e_i.lower), abs(e_i.upper))
relative_upper = rho / max(1, ||x||inf - rho)
```

The last denominator lower-bounds `max(1, ||x_exact||inf)` by the reverse
triangle inequality. An independent backward bound divides an outward residual
norm by a downward lower bound on `||A||inf ||x||inf + ||b||inf`.
Both bounds must satisfy the configured limits, at most supplied-system
relative forward `1e-10` and backward `1e-12`. Tighter and zero limits are
preserved. This is a signed elimination proof, not a small-residual heuristic.
No approximate inverse, exact reference, generating vector, unit-RHS probing or
another numerical solve participates in acceptance.

Each interval multiplication/division evaluates all four endpoint combinations,
expands the minimum/maximum by adjacent floats and refuses nonfinite endpoints.
Addition expands each endpoint outward. Exact-zero products and sums with an
exact-zero interval stay zero. Arithmetic assumes IEEE binary64 round-to-nearest,
gradual underflow, correct elementary operations and adjacent-float operations,
and no fast-math or reassociation. Products that round to zero are still enclosed
by adjacent subnormals. Pivots containing zero, enclosure overflow, exhausted
proof limits and malformed/nonfinite inputs refuse support. Conservative valid
bounds exceeding requested tolerances are reported as Rejected.

All proof arithmetic uses the supplied coordinates, including transpose, residual
norms, factor intervals and error enclosures. There is no proof transformation
or lossy coordinate map. This addresses original-coordinate validity directly;
it does not promise availability under extreme grading. Interval dependency
and pivot choices can make a valid bound too wide or obscure a nonzero pivot.
That failure remains visible, even when the numerical candidate is accurate.

## Finite work and storage

Let `n` be dimension and `m` supplied nonzeros. Before allocating factors, the
checker uses checked integer arithmetic to derive

```
F = 8 m + 16 n               maximum stored interval factor entries
T = 32 n F + 32 m           maximum charged proof terms
H = 24 F + 96 n bytes       conservative extra live payload on 64-bit targets
```

Overflow in these expressions or an unrepresentable allocation size refuses
before allocation. There is no dimension or connected-component cap. Sorted
sparse rows store both lower multipliers and upper coefficients. Before each
new entry, the checker enforces `F`, charges insertion/copy work and requests
exact capacity. It never allocates a dense inverse or an `n`-by-`n` workspace.
The bound includes explicit zero intervals retained by elimination. A pivot-row
clone has at most `n` entries. `H` covers row headers, row permutation, pivot
clone, transient row reallocation, residual/error intervals and row norms;
allocator metadata/padding and caller-owned inputs are excluded.

Charged terms cover row scans, pivot searches, interval divisions/products/sums,
row copies and entry shifts, including failed work. One interval operation uses
a fixed number of scalar binary64 operations. Sorted-row lookup adds a
`log(n+1)` factor, so proof work is `O(n+m+T log(n+1))`; factor payload is
`O(n+F)`. `fill` records actual stored entries. `heap_peak` conservatively uses
actual final row capacities plus the workspace envelope, not allocator RSS or
a measured peak of backend internals. All row capacities are retained, so
final capacities bound every earlier stage. Supplied `nnz`, proof fill and
backend LU fill are separate fields; backend fill is explicitly unavailable.

The fill budget is proportional to supplied sparsity, rather than component
size. Narrow paths can continue to grow without crossing the old component-32
boundary. High-fill orderings can still be refused, and interval widths can
grow even with small fill. Those are substantive restrictions against the
general sparse LP direction, not a justification for silently narrowing it.

The baseline runs first. If initialization is unavailable, its factor event
has zero numerical LU attempts and raw solves; only then may the retained
`refinement_trial` generate a diagnostic candidate. If a request fails after
successful initialization, no new numerical path starts. Thus the entire
request retains at most three shared corrections, one numerical fresh
factorization attempt and seven raw solves. The diagnostic branch uses at most
`budget+2 <= 5` raw solves, one initial numerical LU and one fresh attempt.
Failed transformations, failed corrections, mappings and retries remain
charged to the same numerical budget. The proof elimination is one separately
bounded sufficient-checking pass; it never generates/replaces a candidate or
restarts a numerical budget. Baseline proof search retains at most two
orderings, 132 checks and 128 weight passes. No exhaustive probing occurs.

Beyond the new checker, import and vector transformation/residual scans use
`O(n+m)` work/storage per bounded attempt; inherited comparison search has
`O(n+m)` work per bounded pass. The numerical path inherits the baseline's
bounded factorization calls and sparse LU representation, with worst-case
dense fill/quadratic storage and cubic elimination work in `n`; no improved
backend bound or internal backend measurement is claimed. Backend work is
separately timed. Recorder dense fixtures/bit formatting and offline references
are outside operational acceptance storage. Child RSS includes those costs.

## Corpus and independent evaluation

The deterministic release schedule has three sequential rounds: one warm-up
and two measured. It retains all historical development/challenge cases,
96/128 saddle, block-orthogonal, skew-path, graded-cycle and independently
permuted rotation extensions, both directions, four actual RHS patterns and
budgets 0/3. Historical dimension-37 cycles are retained with their exact bits.

The additional connected progression uses dimensions
16, 31, 32, 33, 37, 64, 96, 128, 256 and 512. Widths 1 and 3 are exercised through
128; width 1 continues through 512. Natural and independent row/column
permutations are accompanied by a separately graded/permuted variant, with
coefficient factors spanning powers `2^-40` through `2^40`. These are
nonsymmetric signed skew bands with a positive `0.125` diagonal before grading
and permutation. Their symmetric part proves nonsingularity, but that family
fact is not used by operational acceptance. The wider band includes the actual
binary64 values of `1/3`, rather than ideal rational coefficients.

Controls retain healthy, strong scaling, near singularity, exact singularity,
unsafe transforms, inaccurate candidates with small residuals, tiny/subnormal
RHSs, exact zero RHSs, tighter/zero limits and out-of-range solutions. Every
failure message and intermediate numerical candidate remains in the capture.
Unknown input confidence remains unknown; this proof makes no input-box claim.

The offline evaluator reconstructs exact rationals from actual supplied bits.
For each completed interval factorization it independently computes sparse
exact factors of `P A`, checks every interval against those exact coefficients,
proves nonzero pivots and solves/substitutes an exact point. Exact original
errors must lie within every emitted component interval, and all norm bounds
must dominate their exact counterparts. The retained independent rational
elimination also supplies references through dimension 128. Larger completed
factorizations have their own exact-factor reference; unsupported larger cases
may remain IndeterminateReference. Reference arithmetic has independent
finite update/fraction-size limits and never enters acceptance.

Every supported answer must have an exact point or a rigorous independently
checked retained-baseline enclosure. Accurate/inaccurate declined candidates,
unsupported proof domains, unavailable answers and indeterminate references
are separate. Exact solutions outside f64 range retain a separate check of
distance to the finite binary64 box: only a distance exceeding the requested
forward limit proves representability impossible; otherwise approximate
representability remains unresolved.

The fixture pins the entire ordered non-timing transcript, actual bits,
source/dependency hashes, executable identity, toolchain and platform. It
also pins predecessor artifacts. Ordinary evaluation cannot refreeze evidence.
Corruption regressions cover missing/duplicate/truncated records, metadata,
invalid exact factor/error enclosures and exceeded numerical/proof/storage
budgets with transcript comparison disabled.

## Result and next decision

The locked macOS arm64 capture contains **8,094 requests plus two explicit
non-operational inaccurate candidates**, with three identical rounds of 2,698
requests. All references resolve to exact points or exact singularity witnesses;
there are **zero indeterminate references, inaccurate supported answers or
invalid bounds** in this capture. Counts per round are:

| Outcome | Baseline | Signed alone | Research union |
| --- | ---: | ---: | ---: |
| Supported | 928 | 1,796 | 1,992 |
| Added support over baseline | — | 1,064 | 1,064 |
| Baseline answers lost | 0 | 196 | 0 |

The union declines 285 accurate candidates (209 Rejected, 76 Unsupported) and
175 inaccurate candidates (131 Rejected, 44 Unsupported). It has 246 unavailable
answers: 128 singular, 38 outside-f64 exact points and 80 representable-point
requests. Of the 38 outside-f64 requests, 36 prove approximate representability
impossible and two remain ApproximateRepresentabilityUnresolved. The two
explicit inaccurate-small-residual controls are separately Rejected.
Maximum point error is `9.536596677e-11` for the union,
`1.727732898e-11` for signed-supported answers and `1.624431583e-15` for additions.
These are observed errors; configured limits and certified bounds still govern.

The old 96/128 skew paths, independent rotations, saddle and block-orthogonal
controls each support all 16 requests per matrix. Ungraded historical n37 cycles
support all requests at each retained gain; graded/permuted n37 variants still
have accurate and inaccurate declines. Natural and independently permuted
width-1 paths support all 16 requests at every progression size through 512.
At width 3, natural n96 has two supports and 14 accurate declines, and natural
n128 has **16 accurate Unsupported candidates**, because interval pivots include
zero. Independent n128 supports ten and bound-rejects six accurate candidates.
Its graded variant has 12 accurate unsupported candidates and four inaccurate
ones. Graded width-1 n256/n512 each retain six accurate bound rejections, six
supports and four inaccurate candidates. Thus even a nonsingular, benign
connected band family shows growing interval dependency and ordering sensitivity.

The proof-fill limit independently excludes all 16 requests of the retained
64-dimensional star ordering. All are accurate baseline successes, preserved
by the union. This illustrates why a linear fill budget is a real availability
restriction: connectivity is no longer capped, but sparse input alone cannot
guarantee small elimination fill. The experiment does not claim a fill cap
solves general sparse readiness.

Observed maxima are **6,280 proof entries, 733,351 charged terms and 184,560 bytes
of conservative live-payload envelope**. Every dimension/nonzero-specific
budget holds, including failed work. Baseline maxima remain six raw solves,
two shared corrections, one fresh attempt, two orderings, 66 checks and 64 passes.

| Phase, milliseconds per measured round | Round 1 | Round 2 |
| --- | ---: | ---: |
| Baseline total (nested numerical/proof work) | 29.259 | 29.189 |
| Diagnostic generation, including failure recording | 110.464 | 110.377 |
| Diagnostic numerical work, nested in generation | 44.753 | 44.647 |
| Diagnostic transformations, nested in numerical work | 3.722 | 3.692 |
| Sparse input import | 38.879 | 38.814 |
| Interval factor construction/pivot checking | 196.634 | 195.958 |
| Residual and triangular error checking | 15.538 | 15.503 |
| Certificate formatting | 161.645 | 161.846 |

There is no separate approximate-inverse proposal or proof transformation;
these stages have zero work by construction. Interval factor construction is
the proof-construction stage. `proof_ns` encloses construction/checking and
wrapper overhead; baseline and diagnostic subphases overlap their totals.
Formatting timers end before stdout emission; emission and fixture construction
are included in child wall/RSS. Do not add nested phases twice. Full child wall,
including warm-up and all recording, is **2.964 seconds** with **47,710,208 bytes
peak RSS**. Independent evaluation takes **246.621 seconds**: 18.259 seconds
of evidence auditing and 228.031 seconds of exact reference/certificate work,
plus wrapper overhead. These are finite-corpus observations, not solver speed
or competitiveness claims.

The selected operational policy has zero additions/losses because this is a
non-adoption experiment. The research union preserves every retained baseline
answer by selection, even where the new checker alone refuses it.

The candidate demonstrates useful connected sparse breadth beyond component
32, including the original skew-path and permutation blockers. It still
fails to justify readiness: ordinary wider-band connected cases and graded
coordinates remain acceptance-proof exclusions, with pronounced ordering
sensitivity. Further work should evaluate a sparse signed proof with controlled
interval dependency and a bounded, justified ordering/equilibration strategy,
while preserving original-coordinate error certification and shared budgets.
Simply increasing `F`, selecting successful RHSs or treating offline points
as operational support would not resolve this finding. Tickets 36–39 must
respect this non-adoption. There is no demonstrated reason here to replace
faer, implement an LP engine or change the parent specification/ADRs.

## Reproduction

```
python3 -B scripts/run_foundation_benchmark.py /tmp/connected-signed.txt --connected-signed
python3 -B scripts/evaluate_connected_signed.py /tmp/connected-signed.txt
CONNECTED_SIGNED_EVIDENCE=/tmp/connected-signed.txt python3 -B -m unittest discover -s scripts
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

`--freeze` is an explicit offline fixture-maintenance operation. Freeze the
development capture, then recapture to include the completed fixture hash.

Artifacts: [complete raw capture](benchmarks/connected-signed-v1-2026-11-12.txt.xz),
[exact evaluation](benchmarks/connected-signed-reference-v1-2026-11-12.txt.gz),
[frozen fixture](benchmarks/connected-signed-fixtures-v1.json) and
[validation record](benchmarks/connected-signed-validation-v1-2026-11-12.txt).
The raw capture uses XZ to retain the complete 366 MiB transcript compactly;
use `xz -dc docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz > /tmp/connected-signed.txt`
before evaluating the archived capture.

## Standards review

The independent Standards reviewer found no documented-rule violations against
AGENTS.md, the domain instructions/glossary or ADRs 0001, 0003, 0005 and 0008.
Proof logic stays under `simplex`; tolerances, refusals, original-coordinate
validation and the existing sparse/eta direction remain explicit.

Two nonblocking heuristic suggestions were reported, separately from hard rules:

- **Duplicated Code:** interval multiplication and division repeat finite-endpoint
  checks and outward minimum/maximum expansion. A private endpoint-enclosure
  helper could centralize that contract while retaining each operation's zero
  and denominator rules.
- **Data Clumps:** the shared recorder's nine-argument observer signature carries
  request/case metadata, direction, budget, availability, candidate and two limits.
  A named observation struct could make future recorder extensions easier to audit.

Neither suggestion identifies incorrect behavior or a repository breach. The
explicit arithmetic and existing observer signature are retained for this frozen
experiment; broader recorder/API refactoring is not needed for its conclusion.

## Spec review

The independent Spec reviewer found no missing/partial requirements, scope creep
or implemented-but-incorrect requirements. Recorder extraction supports replay
and independent verification while preserving the historical policy. The interval
LU proof and outward arithmetic support sufficient original-coordinate bounds;
numerical fallback shares its correction/refactorization budget and proof
fill/work/storage have separately enforced limits. The evaluator checks exact
supplied-bit factors, points, error enclosures and acceptance limits. Baseline
preservation, controls and frozen history are covered. The connected-band,
ordering and grading exclusions justify the permitted non-adoption outcome.

The Spec reviewer ran the three focused Python certificate tests; the root
agent separately ran the archived full evaluation and complete enabled suite.

Review summary: Standards **2 nonblocking heuristic suggestions**, no documented
violations (numerically significant endpoint duplication is the main suggested
refactoring); Spec **0 findings**. The two review axes are kept separate.


Final validation: **107 Rust tests pass**. The full Python suite discovers 109
tests, executes/passes 44 and skips 65 unrelated historical-capture tests; all
seven connected-signed tests run, including complete exact replay, malformed
records, provenance corruption and exceeded-budget checks. Typechecking,
rustfmt, Clippy, archive byte-for-byte round trips, local links and diff checks
pass. Clippy reports only the pre-existing unused `Infeasible` warning.
