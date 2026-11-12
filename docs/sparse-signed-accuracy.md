# Sparse signed accuracy investigation — sparse-signed-v1

**Do not adopt `sparse-block32-neumann-v1` as the general fresh-request policy.**
This completed negative adoption experiment demonstrates a sufficient sparse
signed proof beyond absolute comparison, including large sparse saddle and
orthogonal bases. Its structural block limit still excludes benign connected
skew paths and graded/permuted cycles. Retain `combined-comparison-rounded-v1`
and faer provisionally, experimental eta cap 8, and the blocked LP-engine
planning gate. This fresh-request investigation establishes neither basis
readiness nor lifecycle or input-confidence guarantees.

## Frozen identities and replay

The numerical baseline is ticket 29's `combined-comparison-rounded-v1`, selected
by `BoundedPolicy::adopted()`, at starting commit
`e01ca8ab77b79843291a09b70c4a0bc2eb9acf0f`. The verifier compares every numerical
source against ticket 29's frozen policy digest map, allowing only the new
module declaration. No baseline arithmetic changes. It also checks every
historical development/challenge matrix, scaling, RHS, generating-vector
record and initialization/request outcome against ticket 29's actual fixture.
The selected baseline retains all historical successes and failures.

Ticket 24 remains **`signed-schulz-v1`**, with its original non-adoption verdict,
zero-RHS refusals, graded-cycle misses and dense cubic/dimension-64 limitations.
Its report, fixture and raw evidence are pinned unchanged, alongside ticket
29's fixture and complete compressed raw bundle. This experiment has the
distinct identity **`sparse-block32-neumann-v1`**. The explicit research union is
**`combined-comparison-rounded-block32-v1`**; neither identity is installed into
the basis lifecycle. The baseline Session recorder gains only an observer of
the already returned answer, with no effect on its numerical computation.

All 76 ticket-24 matrices, four patterns, both directions and budgets 0/3 are
replayed from their actual bits. Development Cancellation/Zero requests occupy
separate sessions so ticket 29's original operation sequence remains identical.
The evaluator reconstructs and compares every ticket-24 case/system digest,
including dense fixture bits and fixed numerical scalings. New ticket-28
Hadamard, weak-diagonal skew-path and grid cases are also retained. Larger
extensions at dimensions 96 and 128 include saddle, block-orthogonal,
weak-diagonal skew-path, graded-cycle and independently permuted rotation
matrices. Controls retain healthy, strongly scaled, near-singular, singular,
tiny/subnormal and outside-f64 systems, zero RHSs, zero/tighter limits and an
explicit inaccurate-small-residual candidate. NaN/infinity imports fail before
numerical work. Generating vectors are recorder-only data.

## Sufficient proof and arithmetic contract

Let `A` be the original supplied matrix in the requested direction, `b` the
supplied RHS, `x` the candidate, and `M` a finite f64 proposal interpreted as
exact real binary64 bits. Outward intervals prove

```
q >= ||I - M A||inf,  q < 1
rho >= ||M||inf ||b - A x||inf / (1-q)
relative <= rho / max(1, ||x||inf-rho).
```

The contraction proves nonsingularity by the Neumann series; the last
denominator lower-bounds `max(1,||x_exact||inf)`. Signed cancellation is retained
inside each defect entry. The independent backward bound uses the original
residual and a downward lower bound on `||A||inf ||x||inf+||b||inf`. Acceptance
requires both requested limits, no looser than relative supplied-system
forward `1e-10` and backward `1e-12`.

The proposal uses connected components of the undirected supplied nonzero
graph: an entry `(i,j)` joins coordinates `i` and `j`. Union by size refuses at
the first attempted component above **32**, before allocating inverse rows or
performing block elimination. Permuting each component's coordinates produces
a block diagonal matrix without changing the original-coordinate equations.
Within each component, finite f64 partial-pivoted Gauss-Jordan proposes an
inverse. Its convergence, pivot quality and computed inverse are never proof.
The final defect and residual are checked against the original sparse bits.
There are no unit-RHS factor solves, exhaustive probing, references, fixture
exceptions or dimension-based dense inverses in this path.

Supported computational inputs are finite square sparse systems and matching
finite vectors, finite nonnegative requested limits within the defaults, and
components of at most 32 coordinates. There is no global dimension cap. Zero
proposal pivots, nonfinite arithmetic, overflowing enclosures, noncontracting
defects or unusable residual scales refuse support. Conservative valid bounds
above either configured limit are Rejected. A structural refusal is an
unsupported proof domain, not a singularity or inaccuracy classification.

Arithmetic assumes IEEE binary64 round-to-nearest, gradual underflow, correct
FMA and adjacent-float operations, and no fast-math/reassociation. Each nonzero
product and interval addition expands outward by adjacent floats, including
subnormal results. Adding an exact zero interval is exact. Consequently an
exact zero candidate/RHS can have zero error bounds even with zero limits,
once nonsingularity is proved. This differs from the preserved ticket-24
implementation and has its own identity. No input-uncertainty claim is made.

## Candidate and total-work contract

The baseline runs first. A returned answer is retained regardless of whether
the signed checker supports it. A refused baseline initialization has zero
raw solves and zero LU attempts; only then may `refinement_trial` generate a
diagnostic candidate using the same supplied matrix, fixed scaling and budget.
It selects the smallest computed original residual among backward-valid
iterates and retains every step, attempt and full error. The verifier checks
candidate membership and selection against those records. A baseline request
failure after accepted initialization never starts another numerical path.

Thus no request spends both numerical solve budgets. Baseline requests retain
at most **7 raw solves, 3 shared corrections and 1 fresh-factorization attempt**
after initialization. The diagnostic path uses at most `budget+2 <= 5` raw
solves, one initial LU and at most one fresh numerical attempt, without a
witness solve. Baseline comparison work stays within two orderings, 132 checks
and 128 weight passes; at most one additional signed defect check is made.
Failed work counts against these same budgets. There is no additional
comparison search on the diagnostic path. Diagnostic primary transformations
remain strict; this experiment does not silently adopt new tiny-RHS rounding.

Let `n` be dimension, `m` supplied nonzeros and `B=32` the enforced component
limit. Sparse import, component construction and bookkeeping cost
`O(n+m log B)`; bounded local proposals cost at most **`2 B^2 n` scalar
divisions/FMA updates**, including failed work. Proposal fill is at most **`Bn`
entries**. Signed defect checking uses at most **`Bm` product terms**, residual
checking at most **`m`**, plus `O(Bn+m)` norm/initialization work. These bounds
follow from the component limit checked before block allocation/work, not
from an increase to a dimension cap. The local dense workspace has a constant
`B`-by-`2B` size; it is not an unconditional dense cubic replacement.

Additional checker heap payload is bounded conservatively by **`32m+768n`
bytes on the measured 64-bit target**, plus a fixed error string below 64 bytes.
The bound includes imported directed rows (geometric capacities), component
vectors, union arrays, local-index arrays and inverse row capacities. The
maximum of live owned capacities is measured at component, proposal and check
stages and independently checked against this bound on every request, including
early failures. The additional fixed local stack workspace is below 20,000
bytes. Type headers/scalar state are fixed-size; allocator metadata and
temporary internals of the allocator are excluded from owned-capacity counts.
Caller inputs, baseline LU/storage and the recorder are separate.

Outside the signed checker, each numerical raw solve has bounded sparse
residual/mapping scans and length-`n` vector transformations. The baseline's
existing sparse proof/refinement/LU bounds and timings are unchanged; no new
bound on backend LU fill is asserted. Diagnostic coefficient transformation
occurs once, with refactorization reusing those scaled columns. Raw vector
transformation attempts are bounded by the raw-solve budget; emitted mapping
checks cannot exceed it. All initial and failed transformations remain charged
to baseline or diagnostic work. The study records the numerical, transformation,
proposal construction, interval checking, sparse import and certificate-format
costs separately. Recorder fixtures/RHS generation use dense arrays and child
wall/RSS includes this harness overhead; that is not sparse acceptance storage
or a whole-solver performance claim.

## Independent evidence and outcome

The retained macOS arm64 run contains **5,502 requests**, over three rounds
(one warm-up, two measured), plus two explicit non-operational inaccurate
candidates. Repeated rounds are not new systems. Counts per identical round:

| Outcome | Selected baseline | Signed alone | Explicit union |
| --- | ---: | ---: | ---: |
| Supported | 912 | 730 | 1,242 |
| Additional accurate support over baseline | — | 330 | 330 |

All 912 baseline successes remain supported. Signed alone would lose 512 of
them (157 bound-rejected and 355 unsupported), which is why the explicit union
is essential. The union still declines 244 accurate candidates and 102
inaccurate ones, with 246 unavailable answers: 128 singular, 38 outside-f64
exact points and 80 representable-point requests. There are no indeterminate
references in this capture and **zero inaccurate supported answers**. Maximum
supplied-system point error is `9.536596677e-11` for the union,
`2.516475917e-12` for signed-supported answers and `1.624431584e-15` for added
answers. Requested limits remain binding.

Large saddle and block-orthogonal extensions each support all 16 requests per
matrix (directions, four patterns and two budgets), including zero RHSs, at
both n96 and n128. Accurate skew paths at n96/n128 and permuted rotations at
those dimensions remain declined. Graded cycles at n96/n128 retain accurate
declines and explicit unavailable zero-budget attempts. The n37 historical
cycles exceed the component bound, including the accurate ungraded gain-1
case supported by ticket 24's dense proposal. Smaller graded/permuted cycles
also retain conservative original-coordinate bound refusals, even when their
actual candidates are accurate. General connected sparse systems and
coordinate-sensitive bounds therefore remain concrete limitations, rather
than reasons to relabel this proof as general readiness.

Observed checker maxima are **1,024 inverse entries, 44,032 live heap payload
bytes, 31,250 proposal terms, 8,192 defect terms and 1,024 residual terms**.
Every request meets its dimension/nonzero-specific bound, including refusals.
The recorder separately retains complete baseline work (maximum six raw
solves, two corrections, one retry, two orderings, 66 checks and 64 passes) and
diagnostic failed work. These observed maxima do not replace declared budgets.

Across the two measured rounds, baseline numerical totals are 112.831 ms,
diagnostic generation is 88.185 ms, sparse checker construction 24.383 ms and
interval checking 34.408 ms. Sparse input import is 41.213 ms and certificate
formatting 66.767 ms. The enclosing signed `proof_ns` includes construction,
checking and fixed wrapper overhead; those timings must not be added twice.
Diagnostic generation includes its separately recorded transformation/numerical
subphases and failure-record emission, so it is not an isolated kernel timing.
Baseline nested proof/check/LU/mapping timings similarly overlap its total.
The complete measured child, including warm-up, fixture construction and all
record emission, takes **1.716 seconds**, with **15,777,792 bytes peak RSS**.
Offline verification, run concurrently with the test suites, takes 50.788 s:
29.754 s evidence/provenance auditing and 20.632 s original-bit reference and
certificate work. These are separate observations, not a backend speed claim.

The Python verifier reconstructs exact rationals from every supplied f64 bit.
It recomputes each emitted sparse inverse's signed defect and norm, verifies
the residual/error/relative/backward inequalities, and verifies supported
answers against independent exact original-system points. Sparse rational
elimination is bounded independently; its full exact pivots prove uniqueness,
and exact substitution checks each point. A nonzero exact null vector proves
singularity. Larger baseline answers can instead use the existing independently
verified comparison enclosure; every answer in this capture has an exact point
reference. Neither another f64 solve nor generating-vector agreement can grant
support. References never enter the Rust acceptance path.

Accurate declined, inaccurate, unsupported-domain, indeterminate-reference and
unavailable-candidate outcomes remain separate. Exact-point norm above f64
range is recorded as OutsideF64. The verifier separately compares the exact
distance to the finite f64 box with the requested forward limit: only a
distance above that limit proves representability impossible. Near-range
controls whose distance does not do so remain
ApproximateRepresentabilityUnresolved, rather than being declared impossible.

The versioned fixture pins all non-timing records, their order, full errors,
actual inputs, candidates and certificates. Ordinary verification cannot
regenerate it. Missing, duplicate, altered, truncated and orphan evidence is
rejected; the fixture separately pins the binary/build identity, toolchain and
complete verifier dependency hashes. The capture also hashes the fixture
itself, without a self-referential fixture hash. Child resource records require
complete fields and consistent RSS units.
Regressions independently test a mathematically false certificate and budget
excesses with frozen-transcript comparison disabled. Historical artifacts are
never overwritten. This is a finite corpus investigation, not a universal
conditioning or lifecycle guarantee.

## Reproduction

```
python3 -B scripts/run_foundation_benchmark.py /tmp/sparse-signed.txt --sparse-signed
python3 -B scripts/evaluate_sparse_signed.py /tmp/sparse-signed.txt
SPARSE_SIGNED_EVIDENCE=/tmp/sparse-signed.txt python3 -B -m unittest discover -s scripts
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The evaluator's `--freeze` is an explicit offline fixture-maintenance operation,
never operational acceptance or ordinary reproduction. Freeze a development
capture, then recapture so metadata pins the completed fixture as well.

Artifacts: [raw capture](benchmarks/sparse-signed-v1-2026-11-12.txt.gz),
[independent references and costs](benchmarks/sparse-signed-reference-v1-2026-11-12.txt.gz),
[fixture](benchmarks/sparse-signed-fixtures-v1.json) and
[validation](benchmarks/sparse-signed-validation-v1-2026-11-12.txt).

## Standards

No actionable Standards findings. The proof logic remains under `simplex`;
focused regressions use its existing test module. Numerical limits, interval
arithmetic, refusal conditions and experimental scope are explained. The
changes preserve the sparse direction and eta policy in ADRs 0003/0008 and
use macOS ARM64 reference measurements consistently with ADR 0005. No
meaningful new baseline smell warrants a finding.

## Spec

The initial review found incomplete provenance validation: a binary hash was
checked only for length and some imported verifier source hashes were omitted.
The corrected fixture pins build/toolchain identity and the complete verifier
source map; valid-JSON metadata corruption and incomplete resource records
have focused regressions. This is an evidence-checking correction, with no
Rust numerical or frozen request-transcript changes. The reviewer confirmed
the finding is resolved and found no remaining concrete Spec gap. The Neumann
theorem, outward arithmetic, component-limited work/storage, candidate selection,
baseline preservation and explicit negative adoption meet the ticket's scope.

Final validation: all 104 Rust tests passed; the full Python suite passed 96
tests (58 unrelated capture-dependent tests skipped), including the complete
capture and provenance/budget/corruption regressions. Formatting and Clippy
passed, with only the existing unused `Infeasible` warning.

Final review: Standards 0 remaining findings; Spec 0 remaining findings.
