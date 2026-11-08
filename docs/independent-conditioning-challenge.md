# Independent conditioning challenge — independent-conditioning-v1

Ticket 16 exposes a **new missed operational conditioning gate** in an independent
signed-dense family. The operational mode accepts `signed-dense-n12-p350-s0`;
exact supplied-bit conditioning and exhaustive mode require rejection. Its eight
returned answers are accurate. This is an unresolved acceptance-policy blocker
for ticket 17, not evidence of an observed inaccurate returned answer or a repair.

## Pinned policy and reproduction

This study calls `SafeguardedBasis` in Operational and Exhaustive modes, with the
numerical implementation from commit `977c51b7bc806ebadfe56d3b3385b3fb983a1c64`.
No numerical source, estimator, tolerance, scaling rule or eta cap changed. It
assesses the existing multi-start policy independently of ticket 15's
`BoundedBasis` supported-system policy; it does not claim to evaluate that newer
policy. Ticket 17 must replay these matrices through the integrated policy.

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/independent-conditioning-v1.txt --conditioning-challenge
python3 -B scripts/evaluate_conditioning_challenge.py /tmp/independent-conditioning-v1.txt > /tmp/independent-conditioning-v1-analysis.txt
CONDITIONING_EVIDENCE=/tmp/independent-conditioning-v1.txt python3 -B -m unittest discover -s scripts -p test_conditioning_challenge.py
```

The runner intentionally exits **1**, after completing every operation, because
failures and unavailable requests remain. Run the next commands after that exit.
Evaluator exit 0 means complete independent assessment, including findings; it
does not mean numerical readiness. Its final `VERIFIED.findings` must be read.
Python assertions must be enabled. No third-party Python package is required.

Retained evidence:

- [Complete actual input bits, requests, returned values, failures, work and timing observations](benchmarks/independent-conditioning-v1-2026-11-08.txt.gz).
- [Complete independent conditions, request accuracy, classifications and costs](benchmarks/independent-conditioning-reference-v1-2026-11-08.txt.gz).
- [Explicit unresolved-case fixtures, including the new missed gate](benchmarks/independent-conditioning-fixtures-v1.json).
- [Validation record](benchmarks/independent-conditioning-validation-v1-2026-11-08.txt).

Metadata retains all Rust source, manifest, lockfile, evaluator, harness and
fixture SHA-256 hashes, binary hash, Git base, toolchain, build overrides and
process resource observations. Source completeness and current source digests
are checked before analysis. Historical replay requires its matching checkout.
The retained run uses Rust 1.99.1, faer 0.24.4, Python 3.14.6, default locked
release profile, explicit sequential faer, f64 and macOS 26.6.2 arm64. Apple M4,
10 logical CPUs and 24 GiB memory were separately read with `sysctl -n`; the
runner's sandboxed hardware query failed and is explicitly retained as unavailable.

## Deterministic corpus

Every case runs both modes on the same actual coefficient bits and the same
eight requests: alternating/moderate, cancellation, direct unit and zero RHS,
each in normal and transpose directions. Known generating vectors remain outside
the acceptance seam. Direct requests have no generating-vector oracle. Each
mode has one factorization and eight attempted requests, including explicit
Unavailable records after failed initialization. No replacements are included:
this is the conditioning assessment, not another lifecycle benchmark.

| Family | Construction and purpose | Cases | Accepted operational bases |
| --- | --- | ---: | ---: |
| Hilbert | `2^p/(i+j+1)`, dimensions 3/5/8/12, p=-400/0/400; cancellation and rounded rational data | 12 | 3 |
| Vandermonde | powers of clustered nodes `1+i*2^-p/n`, n=4/6/8, p=0/4/8; distinct polynomial near dependence | 9 | 1 |
| Near-row | identity with a signed first row and last row differing by 2^-p, p=14/18/20/22, n=4/8/12; near row dependence | 24 | 3 |
| Grcar | diagonal and three upper bands +1, lower band -1, n=5/8/12; nonsymmetry and inverse sign structure | 9 | 6 |
| Triangular | diagonal +1, all upper entries -1, n=8/16/20, common scales 2^-400/1/2^400; inverse growth despite unit diagonal | 9 | 3 |
| Arrowhead | leaves 1, couplings 1/8, center `(n-1)/64+2^-p`, n=5/9/13, p=0/16/20/24; small Schur complement | 24 | 9 |
| Signed-dense | deterministic integer entries in [-2,2] plus 2n on diagonal, n=8/12, four seeds and eight first-row scales; diffuse inverse sign structure | 64 | 18 |
| Poisson | tridiagonal -1, 2+shift, -1, n=64/256, shift=0/2^-12; sparse weak dominance and dimension growth | 8 | 4 |
| Drift | tridiagonal -1,3,-2, n=64/256; nonsymmetric sparse propagation | 4 | 2 |
| Controls | original counterexample, exactly singular, nonfinite, tiny 1x1 | 4 | 0 |

Near-row and arrowhead use row multipliers `2^(s*(i mod 3))` for s=0/4;
Grcar uses s=0/8/9 and Poisson/drift s=0/8. The signed-dense generator uses
64-bit wrapping LCG `state=6364136223846793005*state+1`, initial state
`12345+seed`, and `((state>>32)%5)-2` in row-major order. First-row scales are
1, 2^17, 2^18, 2^19, 2^20, and `2^17` times 1.5/1.625/1.75. Parameter codes
50/51/52 identify those final three levels; the case parameter is `100*seed+code`.
All generator choices and bits are retained; no runtime randomness is involved.

The initial 143-case replay revealed a roughly 7% underestimate in signed-dense
seed 3 at n=12. The final corpus adds 24 fractional-scale cases across **all**
eight signed-dense matrices to refine that crossing. Thus the final 167-case
sample includes an evidence-directed follow-up; it is not a preregistered random
sample. These families do not reuse the retained counterexample's inverse block,
permutations or transposes as their only variation. The original family,
historical reports and parent specification remain intact.

## Independent references and classification

For the 153 finite small bases (n<=20), Python `Fraction` elimination constructs
an exact inverse of the actual IEEE-754 bits. It checks every inverse column
against the original equations. Exact row/column absolute sums give both
supplied-system infinity condition numbers; exact inverse products solve every
requested RHS and are checked against the equations again. This is independent
rational arithmetic, not a second floating-point LU or exhaustive-mode oracle.

The 12 larger sparse cases use exact rational tridiagonal recurrences on their
emitted bits. The evaluator verifies positive diagonals, negative adjacent
entries, connectivity, weak row dominance and a strict boundary. These establish
nonsingular M-matrices with nonnegative inverse. Consequently solving against
ones gives the exact inverse infinity norm; the same argument applies to the
inverse transpose. Every reference solution is checked in the sparse original
equations. This stronger reference is specific to these families; it says
nothing about general large indefinite sparse matrices or arbitrary fill.

The singular control has no unique nonsingular reference. The nonfinite control
is unsupported and has no ordinary reference. The tiny control has exact
condition 1 and ordinary rational references, but its direct unit requests have
answers outside f64. Those four mode/direction requests are labeled OutsideF64,
not inaccurate solver answers. No reference computation was unavailable or
unreliable; unexpected reference failure aborts validation rather than dropping
the case. No ordinary reference is invented for singular/nonfinite input.

The unchanged conditioning policy requires **both** directional conditions times
f64 epsilon to be <=1e-10 (condition threshold approximately 450359.962737).
A basis accepted when the exact gate fails is MissedGate even if all returned
answers are accurate. A rejected finite nonsingular basis below that threshold
is ConservativeRejection, even when the implementation rejects an unsupported
transformation. Rejection above it is CorrectRejection; acceptance below it is
Agreement. These are comparisons to the conditioning gate, not claims that this
gate is itself a universal accuracy certificate.

Returned answers independently face supplied-system relative error <=1e-10
and normwise backward error <=1e-12. Relative errors use infinity norm divided
by `max(1, ||reference||inf)`. Generating-vector error and the difference between
the supplied-system reference and generating vector are reported separately;
rounded RHS generation never becomes the sole accuracy oracle. Inaccurate
answers would remain explicit findings rather than disappear behind expected
outcomes. Negative checks deliberately corrupt an answer and verify that path.

## Results and unresolved fixtures

There are **3,006 operations**: **873 accepted** (97 factors and 776 returned
answers), **237 numerical failures**, and **1,896 unavailable requests**. The
modes differ on nine operations: initialization and the eight later requests of
the newly exposed case. Every other paired outcome agrees. All 776 returned
answers pass exact supplied-system accuracy and backward checks. Maximum errors
are supplied/known **5.005552e-12** and backward **1.850372e-16**.

| Basis gate category | Operational | Exhaustive |
| --- | ---: | ---: |
| Agreement | 48 | 48 |
| MissedGate | 1 | 0 |
| CorrectRejection | 115 | 116 |
| ConservativeRejection | 1 | 1 |
| NoOrdinaryReference | 2 | 2 |
| Inaccurate returned answers (separate axis) | 0 | 0 |
| Unavailable / unreliable independent references | 0 / 0 | 0 / 0 |

`signed-dense-n12-p350-s0` has exact normal condition about **452816.323412** and
transpose condition **346122.272032**. The operational normal estimate is
**421160.520338**, about **93.0091%** of the true value; its condition*epsilon
indicator passes even though the exact normal gate fails. Exhaustive mode
rejects. All eight operational answers remain independently accurate. The
fixture retains all coefficient/RHS/answer bits and both-mode outcomes; it is an
explicit unresolved case, not a minimized universal estimator counterexample.
Its entire exposing generator family remains in the corpus.

A second actionable limitation is exhaustive-mode diagnostic accuracy: four
Vandermonde normal estimates differ from exact conditioning by more than 1e-8
relative. At n=8, p=8 both modes report approximately **5.375062e17** against
exact **3.748959e18**, a ratio of **0.143375**. Both still reject by a wide margin.
At n=6, p=8 the ratio is 0.710113; p=4 cases also have measurable underestimates.
All four are explicit unresolved fixtures. Exhaustive f64 unit probing is not an
independent high-accuracy reference merely because it enumerates every unit RHS.
No inaccurate requested answer escaped on these rejected bases.

The sixth fixture is the minimal-dimensional tiny-coefficient case `[1e-320]`:
condition 1, rejected before factorization because its max-norm row scaling is
nonfinite. Finite nonsingular input therefore remains unavailable despite its
benign normwise conditioning. Fixing that transformation or using a separately
justified policy is outside this assessment. Strong-scale operational
availability is not resolved by correct rejection on other cases.

## Work, cost and limits

All 1,503 operational operations report zero exhaustive solves. Observed maximum
raw counts are **50** for factorization and **2** for requests, within unchanged
hard bounds **70** and **77**. Exhaustive maxima are 516 and 2, within `2n+4` and
`2n+11`. Correction/retry counts and unavailable zero-work records are checked.
Source inspection confirms that operational estimation iterates over four fixed
starts and four paired steps, plus the fixed ramp and four original probes;
the dimension-dependent unit-RHS enumeration is only in the Exhaustive branch.
Counts describe work attempts, not dimension-independent wall time.

Raw events retain separate wall (including input/scaling setup), numerical total,
LU, LU solve, original-equation checking, condition, exhaustive and refinement
costs. Every failed and unavailable operation retains its partial/zero cost.
The reference report groups costs by family/mode/kind/outcome and reports
median [min,max] over operations of that group. These are one sequential replay,
without repeated-trial inference, warm-up, affinity or thermal control; mode order
is fixed. They are not a whole-solver comparison or additive timing partition.
The child resource record separates whole-driver cost from compilation and
Python analysis; driver printing and generated data also cost time.

Offline exact work stays outside the numerical path. `OFFLINE_COST.reference_ns`
times reference construction and reference solves; `total_evaluator_ns` also
includes validation, exact answer metrics, hashing and report output. These costs
are retained separately from operational/exhaustive timings. Checking a finite
sample supplies no universal estimator bound. This sample actually demonstrates
an unresolved miss. Default experimental eta cap **8**, earlier observations,
strong-scale/subnormal gates, ADR 0003 and ADR 0008 remain unchanged. Ticket 17
must assess this blocker under ticket 15's supported policy and preserve its
outcome even if that policy cannot support this matrix.

## Validation

Observed TDD cycles cover the separate missed-gate classification, explicit zero
categories, and complete numerical-source provenance. Eight Python seam tests
cover complete evidence, retained unresolved fixtures, missing records/families,
duplicate operations, omitted source evidence, excess work, operational unit
probing, altered cap and a corrupted returned answer. Rust typecheck, formatting,
Clippy and the full existing Rust suite (79 passed) are run; only the pre-existing unused
`Infeasible` warning remains. Separate Standards and Spec reviews are recorded
with the ticket completion notes.


## Standards review

No Standards findings. The diff follows the documented module, vocabulary,
tracker, numerical-validation and ADR requirements. No actionable baseline code
smells identified. The separate Rust corpus generator and Python expected-case
inventory serve independent completeness validation. All 31 retained source
SHA-256 hashes match current files.

## Spec review

No actionable Spec findings. The reviewer replayed the exact evaluator against
the retained gzip evidence with source verification enabled; its summary matches
the retained reference artifact. The current release binary hash matches
provenance. Independent supplied-bit conditioning of the new fixture is
452816.3234123008, above the pinned gate, while its eight answers remain accurate.
Six unresolved fixtures retain both modes' complete events and requests.
The diff fulfills the assessment scope without modifying numerical policy or
claiming readiness.

Review totals: Standards 0 findings; Spec 0 findings. Final tabulation against
the raw gates confirms 18 accepted operational signed-dense bases (49 across
all families); the family table includes the missed-gate acceptance.
