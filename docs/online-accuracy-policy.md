# Online supplied-system accuracy — online-accuracy-v1

Ticket 14 establishes a **supported restricted online rule for fresh snapshots**.
It does not adopt that rule in `SafeguardedBasis`. Max-norm and binary-scaled
strong transpose requests with three corrections have independently validated
online error bounds below 1e-10 at all four retained checkpoints. Zero-correction
answers with small backward errors remain rejected. Unscaled strong transpose
and the near-singular fixture lack the sufficient dominance proof and remain
unsupported by this rule.

Recommend evaluating this bounded alternative through the complete lifecycle in
ticket 15. This evidence covers fresh actual checkpoint bases, not accumulated
eta state, rollback or production basis readiness. Ticket 17 still decides
whether LP-engine planning can proceed. The parent spec, ADRs, default cap 8
and existing operational acceptance policy remain unchanged.

## Contract and sufficient rule

The requested mathematical system uses the **actual supplied finite f64 bits**
as exact coefficients and RHS. For `M = A` or `Aᵀ`, return a research-supported
candidate only when its online original backward bound is at most **1e-12** and
its supplied-system forward bound is at most **1e-10**. Forward reporting uses
`||candidate - exact||∞ / max(1, ||exact||∞)`. The exact solution is used only
offline; the online denominator is bounded below from the candidate and its
absolute error bound.

The starting candidates still come from ticket 12's bounded f64 refinement:
zero or three shared corrections, at most two requested attempts and one
numerical fresh factorization. Selection uses computed original residual only.
The new path then makes **one additional raw solve**, proposing an error witness
`z` for `M z ≈ b - M x`. It never adds this witness to the candidate, and never
assumes that the witness solve is accurate. No known vector or exact reference
enters the numerical interface.

Positive comparison weights `w` are the existing column factors for normal
requests and row factors for transpose requests. Define

```
d_i = |M_ii| w_i
q   = max_i sum_(j != i) |M_ij| w_j / d_i
```

The rule requires positive representable diagonal lower bounds and an upward
bound `q < 1`. This proves nonsingularity by strict weighted row diagonal
dominance, independently of LU agreement or a heuristic condition estimate.
It is a sufficient matrix-class restriction, not a general condition estimator.
For any residual vector `r`, the weighted infinity norm gives

```
|(M^-1 r)_i| <= w_i * max_j (|r_j| / d_j) / (1-q).
```

Compute an enclosure of the exact remainder `t = b - M x - M z` directly from
the original coefficient bits, without rounding `x+z`. Since
`exact - x = z + M^-1 t`, a componentwise absolute bound is

```
E_i = |z_i| + w_i * max_j (upper(|t_j|) / lower(d_j)) / lower(1-q).
```

The relative bound divides `||E||∞` by a downward lower bound on
`max(1, ||x||∞ - ||E||∞)`. A separate enclosed residual `b-Mx` and downward
original norm scale establish backward error. A positive residual enclosure
without a positive denominator lower bound is declined, including the new
minimum-subnormal regression. Overflow, a vanished weighted diagonal or failed
dominance also produces an explicit unavailable bound.

The witness matters: the direct residual/norm bound was about **4.706e-5** on
the retained refined strong transpose regression. The witness preserves
information about cancellation while its independently enclosed defect controls
its own error. A tiny computed residual alone never sets the supported flag.

## Rounding assumptions and limits

All numerical work remains f64. Residual accumulation uses TwoSum and explicit
FMA product remainders, retaining a two-component sum plus an upward bound on
discarded components. Every nonzero product receives one minimum-subnormal
allowance for possible underflow of its FMA remainder. Nonnegative bound sums,
products and divisions round upward using adjacent f64 values; positive
denominators round downward. Nonfinite intermediates fail explicitly.

The EFT ingredients and their underflow qualifications follow
[Ogita, Rump and Oishi, Accurate Sum and Dot Product](https://www.tuhh.de/ti3/paper/rump/OgRuOi05.pdf),
especially TwoSum and TwoProductFMA. The bound here additionally accounts for
discarded accumulation components and product underflow. It assumes normal
IEEE round-to-nearest operations, correctly rounded FMA and gradual underflow;
flush-to-zero or unsafe reassociation is outside the supported environment.
No extra-precision type, exact operational fallback, dense inverse, exhaustive
unit probing or general exact-certification feature is introduced.

Online support is conditional on that arithmetic model and the tested sufficient
proof. Nonsingular matrices with no usable diagonal dominance can still be
unsupported. The existing condition estimator remains heuristic. A supported
supplied-system answer implies neither insensitivity to changed inputs nor
accuracy for an unknown generating vector.

## Input sensitivity is a separate statement

The declared perturbation model holds **all supplied coefficients fixed**.
When the caller supplies nonnegative componentwise absolute RHS bounds `delta`,
the same comparison theorem bounds variation between exact solutions of `b`
and every `b+change` satisfying `|change_i| <= delta_i`. This needs no extra
solve. It covers the whole declared RHS box, rather than one sampled direction.

Three modes are recorded for every experimental request:

- **Unknown:** no perturbation information; sensitivity is unavailable, not zero.
- **Fixed:** caller explicitly declares zero RHS perturbation; variation is zero.
- **RhsBox:** caller assumes `delta_i = next_up(EPSILON * |b_i|)`. This is a
  declared example model, not an assertion that it bounds arbitrary RHS
  generation, cancellation or imported-data error.

Coefficient uncertainty and unknown input history are outside this model.
Neither mode infers the generating vector. The candidate, witness, supplied
accuracy decision and bound are identical across the three modes; only input
variation changes. Invalid bound dimensions, negative values or nonfinite
values are rejected.

On refined strong transpose requests, maximum absolute RhsBox variation bounds
over the four checkpoints are about **6.477e-4** with max-norm weights and
**7.352e-4** with binary weights. These conservative sensitivity bounds remain
visible beside supplied-system error bounds near 8.6e-17. They do not establish
generating-vector accuracy at 1e-10. Actual generating-vector and RHS-generation
errors remain about 3e-6 to 4e-6 in the independent reference records.

## Complete corpus and results

The command retains the complete unchanged ticket-12 comparison: **24 supplied
systems**, 96 existing operational paths, 112 baseline diagnostic trials and
the sixteen legacy controls. Strong and healthy checkpoint systems at 0, 1, 4
and 32 use normal/transpose directions, no/max-norm/binary scaling and budgets
zero/three. Stagnation, computed-zero, singular and unrepresentable cases remain.

The new rule evaluates every baseline trial under all three input models:
**336 experimental trials**, representing 112 numerical configurations.
Models repeat numerical work to make each record self-contained; these are
not 336 distinct input systems or independently restarted measurements.

| Input model | Research supported | Bound rejects accuracy | Sufficient proof unavailable | No candidate |
| --- | ---: | ---: | ---: | ---: |
| Unknown | 84 | 8 | 12 | 8 |
| Fixed | 84 | 8 | 12 | 8 |
| RhsBox | 84 | 8 | 12 | 8 |
| All records | 252 | 24 | 36 | 24 |

All **252** supported candidates pass independent supplied-system and exact
backward limits. Among **312** returned candidates, **276** are independently
accurate and **36** fail accuracy; none of those inaccurate candidates is
supported. The 36 unsupported records include accurate candidates that lack a
sufficient proof. Missing candidates remain absent: twelve singular and twelve
unrepresentable records across models. The underlying corpus has two singular
reference systems and two exact solutions outside f64 range.

For each input model, strong transpose outcomes are:

| Scaling | Zero corrections | Three corrections |
| --- | --- | --- |
| None | 4 unsupported | 4 unsupported |
| MaxNorm | 4 rejected | 4 supported |
| Binary | 4 rejected | 4 supported |

The eight supported strong transpose configurations have relative upper bounds
from **8.538e-17 to 8.603369e-17**. Max-norm zero-correction bounds range from
8.437e-6 to 1.2763e-5; binary bounds range from 1.5131e-5 to 1.5536e-5. Their
small backward errors do not override failed forward bounds. Healthy and strong
normal configurations and computed-zero identity controls are supported;
the near-singular stagnation fixture lacks strict dominance.

The existing operational path still has **48 accurate healthy answers** and
**48 rejected strong basis gates with unavailable requests**. Its policy is
unchanged. The sixteen legacy controls still have eight normal passes and
eight transpose accuracy failures. Neither these controls nor new research
supported candidates are added to operational solved counts.

## Reproduction and provenance

With assertions enabled, run from the repository root:

```sh
python3 scripts/run_foundation_benchmark.py /tmp/online-accuracy-v1.txt --online-accuracy
python3 scripts/evaluate_online_accuracy.py /tmp/online-accuracy-v1.txt > /tmp/online-accuracy-v1-analysis.txt
```

The first command builds `cargo build --locked --release` and intentionally
exits **1**, retaining the baseline accuracy failures and unsupported requests.
Run evaluation after that exit; evaluator exit 0 validates evidence, not
operational promotion. The runner's default command remains foundation-v3.

- [Complete raw observations](benchmarks/online-accuracy-v1-2026-11-08.txt.gz).
- [Independent exact references, bound audits and costs](benchmarks/online-accuracy-reference-v1-2026-11-08.txt.gz).
- [Separate offline evaluator timing](benchmarks/online-accuracy-reference-timing-v1-2026-11-08.json).

Measured 2026-11-08 on Apple M4, 10 logical CPUs and 24 GiB RAM, macOS 26.6.2
(25G83), arm64; Rust 1.99.1, LLVM 23.1.1, Cargo 1.99.1 and Python 3.14.6.
faer remains pinned to 0.24.4, Rayon disabled, f64 and explicit `Par::Seq`.
Recorded release-profile/target/Rust flag overrides were unset. Metadata retains
all **24** source hashes, executable hash, installed tool output and build
settings. Work starts from approved ticket commit `76aeef8`; the refreshed capture
records implementation commit `fa8ff3e` plus the final source hashes. Those
hashes identify the subsequent outcome-accounting cleanup. Every measured source
matches directly; no analyzer
snapshot exception is needed. Historical hash checks require their matching
checkout, and prior studies remain intact.

## Bounds, costs and validation

At most one initial LU, one numerical fresh factorization, three shared applied
corrections and **six raw solves** are allowed: two requested attempts, three
corrections and one witness. Budget zero permits at most three raw solves.
The witness cannot trigger another retry or reset the correction budget.
Checking and sensitivity use a fixed number of O(nnz+n) scans and O(n) vectors.

Selected timings below are microseconds, median [minimum, maximum] over the
**four different strong transpose checkpoints**, budget three, model Unknown.
They are one replay, not repeated-trial variation or a cap comparison.

| Phase | MaxNorm | Binary |
| --- | ---: | ---: |
| Initial factor setup | 12.750000 [12.667000, 13.208000] | 12.020500 [11.416000, 13.583000] |
| Request/refinement plus witness | 25.083500 [23.458000, 26.750000] | 25.417000 [25.084000, 26.834000] |
| Witness only, nested in request | 2.021000 [1.833000, 2.083000] | 2.063000 [1.958000, 2.167000] |
| Online enclosure and sensitivity check | 13.833000 [12.292000, 14.416000] | 13.520500 [13.458000, 14.167000] |
| Complete experimental call | 53.104000 [51.459000, 55.791000] | 53.104000 [51.917000, 55.875000] |

Initial time includes coefficient transformation, import and LU; request time
includes bounded attempts, original checks, corrections, copies, fresh recovery
and the witness. Online checking encloses both original residual expressions,
derives comparison bounds and, when supplied, RHS-box variation. Total includes
internal model/scaling copies and diagnostics, but excludes external matrix
construction/import, shared factor selection, formatting and the offline oracle.
Witness time overlaps request and original-check/raw-solve work. Baseline phase
timers and all error-path costs remain in the raw comparison records.

Rust study wall including baseline, experiments, generation and reporting is
**0.178403 s**; exact-child wall **0.652799 s**, user/system CPU
0.171470 / 0.014545 s. Compilation **2.218790 s** and metadata precede that
child. Separate complete offline evaluation takes **14.309758 s** in one
observed process, including baseline/history I/O, exact solves, bound audits,
completeness/provenance checks and output. None of these totals establishes a
speedup or universal cap choice.

The independent evaluator solves actual supplied-bit systems with exact
rationals, verifies every candidate/iterate, checks componentwise enclosures
against exact solutions, and separately audits the comparison theorem and
rounding margins using exact arithmetic. For declared RHS boxes it verifies the
whole-box comparison bound, not just sampled perturbations. It also checks
complete model/step/attempt coverage, reference availability, candidate selection,
budgets, unchanged baseline outcomes and source provenance.

Five new seam regressions cover accurate supplied answers with unknown
sensitivity, bounded refined strong transpose support, small-residual rejection
and nonzero RHS sensitivity, unsupported matrices/invalid models, and a vanished
subnormal backward scale. Observed red/green cycles include the missing seam,
the pessimistic direct bound and the vanished-scale regression. Typecheck,
formatting, Clippy and the full suite pass (**72 tests**); only the existing
unused `Infeasible` warning remains. Negative completeness/tampering checks and
independent reviews are recorded with the ticket completion notes.

Separate Standards and Spec reviews have no remaining findings. The optional
string-based outcome-accounting suggestion was resolved with an exhaustive
private enum, preserving serialized labels. The refreshed capture retains all
2,941 non-timing baseline/online records exactly, and the report uses its new
timing observations and hashes.

Spec review independently reproduced the complete analysis byte for byte,
verified all 24 source hashes and executable hash, the ten timing cells, study
and reference times, sensitivity maxima, outcomes and 6/3/1 work bounds. Its
mathematical audit found the conditional enclosure conservative under the stated
arithmetic assumptions; additional exact-rational scratch checks validated
8,484 finite residual enclosures spanning extreme exponents, cancellation and
subnormals. Operational promotion and lifecycle validation remain ticket 15.
