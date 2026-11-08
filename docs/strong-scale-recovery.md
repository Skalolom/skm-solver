# Strong-scale recovery assessment — strong-recovery-v1

Ticket 12 evaluates a new bounded alternative: power-of-two equilibration and
forced refinement using compensated original residuals, with fresh-factorization
retry. **Do not enable it as an operational acceptance path yet.** It improves
accuracy for the actual supplied rounded systems, but does not satisfy the
existing original-basis conditioning gate or reconstruct information lost when
the RHS was formed. The explicit supported-case policy remains: return an
operational answer only after all existing basis/request checks pass; otherwise
report numerical failure or an unavailable request.

This ticket completes the requested assessment and diagnostic regressions. The
strong-scale foundation gate remains open for ticket 13's integrated verdict.
Accurate diagnostic candidates and expected rejection are not evidence that
the operational numerical problem has been solved.

## Experiment and rationale

The retained scale-power-2 case spans row factors 1e-6 through 1e6. Reproduce its
actual matrices at initialization and replacement checkpoints 1, 4, and 32, in
both directions. The original sixteen backward-only controls are replayed
unchanged: both no scaling and max-norm row/column scaling, with eight retained
transpose accuracy failures. Their actual matrix/RHS/generating-vector bits and
outcomes are checked against foundation-v2's retained observations.

The new comparison factors each **actual checkpoint matrix freshly**. It uses
three factor choices, selected from the initial matrix and fixed across
checkpoints: no scaling, the existing max-norm equilibration, and a new binary
equilibration. Fresh snapshots deliberately test a recovery alternative; they
are not the historical eta-replay numerical representation. This explains, for
example, why an unscaled fresh checkpoint can differ from its legacy eta answer
despite solving the identical supplied equations.

Binary equilibration selects reciprocal powers of two from the leading bits of
row maxima, then column maxima of the row-scaled matrix. Factor exponents are
clamped to [-1023,1023] so factors and reciprocals remain finite. Without clamping,
the pass places the maxima in [1,2). Strict coefficient transformations still
reject overflow or information loss. The rationale is to avoid additional
coefficient-rounding error from arbitrary scale factors, as discussed for
[LAPACK DGEEQUB](https://www.netlib.org/lapack/explore-html/df/d0a/group__geequb_gaef3a3015d58122ab3d4d018422b93b90.html).
This is a small experimental selector, not an implementation of DGEEQUB, and
does not guarantee improved conditioning.

For every checkpoint/direction/scale, compare zero corrections against a maximum
of three shared corrections. Residuals are computed with the existing original
sparse compensated/FMA equations in f64. A correction solves for that original
residual and is added in original coordinates, using the existing scaling and
checked answer mapping. Stop on computed zero residual, failure to halve the
residual, budget exhaustion, or numerical failure. A nonzero/failed first
attempt allows at most one fresh factorization and one retry; corrections are
shared across both attempts. Retain all iterates and both stop reasons.

This is a diagnostic experiment outside conditioning acceptance. The module
does not receive a generating vector, exact reference, or expected answer. It
chooses its candidate only by the smallest computed original residual among
backward-valid iterates. Offline reference accuracy never selects the candidate.
Both diagnostic accepted flags remain false. `ComputedZero` describes a computed
residual, not certified accuracy. The unchanged operational seam is evaluated
separately in both checking modes.

The distinction matters: working-precision refinement can improve residuals
without a general accuracy guarantee; see
[LAPACK Working Note 165](https://www.netlib.org/lapack/lawnspdf/lawn165.pdf).
Our experiment uses only f64, including compensated residual arithmetic. It
does not implement an extra-precision solver or an exact operational fallback.

## Reproduction and retained evidence

From the repository root, with the committed lockfile and Python assertions:

```sh
cargo run --locked --release -- --basis-strong-recovery-probe > /tmp/strong-recovery-v1.txt
python3 scripts/evaluate_strong_recovery.py /tmp/strong-recovery-v1.txt > /tmp/strong-recovery-v1-analysis.txt
```

The probe completes all cases and intentionally exits **1**: historical accuracy
failures and unsupported strong operational requests remain. Run the evaluator
after that exit. A successful evaluation verifies the experiment and its
accounting, not universal reliability or operational acceptance of candidates.

- [Complete raw observations](benchmarks/strong-recovery-v1-2026-11-08.txt.gz).
- [Exact independent references and cost summaries](benchmarks/strong-recovery-reference-v1-2026-11-08.txt.gz).
- [Separate offline evaluator timing](benchmarks/strong-recovery-reference-timing-v1-2026-11-08.json).

The raw metadata records source and executable SHA-256 values, implementation
base `555cc05`, capture HEAD, toolchain/platform, and build settings. The retained
run used Apple M4, 10 logical CPUs, 24 GiB RAM, macOS 26.6.2 (25G83), Rust
1.99.1, faer 0.24.4, locked default release settings, f64 and explicit sequential
execution. Recorded Rust flags and optimization/LTO overrides were unset.
This is one deterministic replay without warm-up, repeated-trial inference,
thermal control, or performance competitiveness claims.

Original studies and observations remain intact. Existing numerical policies,
commands and study meanings are unchanged; the new diagnostic experiment has its
own version. The preceding subnormal probe's **16,011 non-timing lines** remain
identical. Strict historical source-hash evaluation still requires its matching
historical checkout. No parent specification or ADR is changed.

## Accuracy for supplied systems and generating vectors

Offline Python elimination uses exact rationals from the emitted IEEE-754 bits,
not idealized generator coefficients or agreement with a second LU. It computes
the exact solution of each supplied matrix/RHS, exact backward error of returned
vectors, and error relative to the generating vector when one exists. Normwise
errors use infinity norm divided by `max(1, ||reference||inf)`.

The new comparison has 24 independently referenced systems: sixteen checkpoint
systems from strong and well-conditioned controls, plus eight small normal/
transpose systems for stagnation, computed-zero termination, unrepresentable
solutions, and singularity. Two singular systems lack a unique nonsingular
reference. Two other exact rational solutions exist outside finite f64 range;
their missing diagnostic values are explicit failures, not missing oracle work.

Worst candidate errors across the four checkpoints:

| Direction / scaling | Zero corrections: supplied error | Three corrections: supplied error | Zero corrections: generating error | Three corrections: generating error |
| --- | ---: | ---: | ---: | ---: |
| Normal / None | 2.129e-11 | 5.889e-13 | 2.129e-11 | 5.890e-13 |
| Normal / MaxNorm | 3.538e-16 | 2.186e-16 | 3.553e-16 | 2.665e-16 |
| Normal / Binary | 1.883e-16 | 1.613e-16 | 2.665e-16 | 1.776e-16 |
| Transpose / None | 7.875e-06 | 8.603e-17 | 8.394e-06 | 4.354e-06 |
| Transpose / MaxNorm | 1.276e-05 | 8.603e-17 | 1.609e-05 | 4.354e-06 |
| Transpose / Binary | 1.554e-05 | 8.603e-17 | 1.221e-05 | 4.354e-06 |

In particular, all twelve strong transpose candidates with three corrections
meet the supplied-system 1e-10 and backward 1e-12 criteria. All twelve without
corrections fail supplied-system accuracy. Binary scaling alone is sometimes
worse than either control. Refinement, rather than a special scale choice,
produces the main observed supplied-system improvement.

For strong transpose systems, the three-correction results versus their actual
RHS-generation error are:

| Checkpoint | Maximum supplied error after three corrections | Maximum generating error | RHS-generation error |
| ---: | ---: | ---: | ---: |
| 0 | 8.603e-17 | 4.354e-06 | 4.354e-06 |
| 1 | 8.603e-17 | 4.354e-06 | 4.354e-06 |
| 4 | 8.603e-17 | 4.354e-06 | 4.354e-06 |
| 32 | 8.538e-17 | 3.329e-06 | 3.329e-06 |

The refined candidates agree with the exact supplied-system solutions to about
working precision, while their generating-vector error closely tracks the
3e-6 to 4e-6 RHS-generation error. No method solving those fixed rounded
equations accurately can also recover the discarded generating information to
1e-10 in these cases. Both errors stay visible; a supplied-system pass never
implies a generating-vector pass. Normal errors also improve with refinement;
the table retains both solve directions and scaling controls.

## Operational decision and all outcomes

There are **96 independent operational basis/request paths** across both modes.
All 48 well-conditioned paths return independently accurate answers. All 48
strong paths fail initial basis acceptance, leaving 48 requests unavailable.
Their normal condition estimates range from about 1.177e12 to 1.209e12, so the
unchanged `condition_estimate * EPSILON <= 1e-10` gate fails before request
refinement can begin. These are estimates, not certified upper bounds. Joint
basis validation requires both directions; a good diagnostic normal answer
does not authorize a partially accepted basis.

The experiment therefore supports a diagnostic improvement, **not an adopted
operational recovery policy**. Removing the conditioning floor, treating a
small computed residual as proof, or admitting candidates based on offline
answers would change the acceptance contract. None is done here. New evidence
supports retaining explicit numerical failure for these instances until a
justified online reliability policy is established.

The 112 diagnostic trials retain 104 candidate vectors: **92 pass** exact
supplied-system/backward criteria and **12 fail accuracy**. Eight trials return
no candidate: four singular and four unrepresentable-solution trials. The 92
accurate diagnostic vectors are not added to the 48 operational answers.
Final diagnostic stop counts are 88 budget exhaustion, 12 stagnation, four
computed-zero residuals and eight numerical failures; intermediate attempt
outcomes and all iterate errors remain in the raw/evaluated records. A stop or
expected failure is not a successful solve classification.

All eight historical transpose accuracy failures remain in the separate legacy
controls. Their eight normal passes also remain diagnostic evidence, separate
from operational gate decisions. No failed candidate or unavailable answer is
replaced by a zero vector or removed from counts.

## Bounds and costs

Each diagnostic snapshot has at most one initial LU. Its request has at most
three shared corrections and two requested attempts, hence **five raw solves**
and **one numerical fresh-factorization attempt**, including failed work.
There is no nested recovery, operational exact arithmetic, or exhaustive unit
enumeration in the diagnostic alternative. Trace storage is a constant number
of O(n) vectors, not a dense inverse. Invalid controls fail before numerical work.

The unchanged operational bounds remain 70 / 141 / 77 for initial factorization,
replacement and request, and unchanged exhaustive bounds apply only to its
explicit validation mode. Default eta cap 8, original backward limit 1e-12,
external supplied/generating reporting threshold 1e-10, stricter configured
operational requests, and existing shared budgets are preserved.

Selected strong-system three-correction observations in microseconds, median
[min,max] across the **four different checkpoint matrices**, not repeated trials:

| Scaling / direction | Startup total us | Initial LU us | Request total us | Original checks us | Corrections us | Fresh path us |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None / Normal | 12.500[11.792,13.250] | 9.688[9.084,10.084] | 22.458[21.291,22.500] | 1.584[1.416,1.626] | 3.583[3.250,5.292] | 17.459[16.084,17.833] |
| None / Transpose | 12.375[11.792,13.750] | 9.521[8.917,10.417] | 21.375[19.625,23.875] | 1.417[1.250,1.750] | 3.812[2.959,5.124] | 16.521[15.792,17.417] |
| MaxNorm / Normal | 12.541[11.583,12.667] | 9.604[8.875,9.792] | 22.521[20.041,24.167] | 1.792[1.416,1.833] | 4.749[3.292,5.500] | 16.458[15.875,17.334] |
| MaxNorm / Transpose | 11.729[11.541,13.875] | 8.916[8.792,10.833] | 22.938[19.583,24.333] | 1.564[1.334,1.668] | 4.938[3.084,5.209] | 16.792[15.625,17.708] |
| Binary / Normal | 12.646[11.667,13.083] | 9.771[8.917,9.959] | 23.166[21.084,27.000] | 1.730[1.458,1.916] | 5.168[3.250,5.541] | 17.251[15.833,20.167] |
| Binary / Transpose | 12.291[11.667,12.708] | 9.459[8.834,10.000] | 22.541[21.666,23.750] | 1.584[1.498,1.710] | 4.833[4.666,5.251] | 16.458[15.792,17.209] |

Startup time includes coefficient transformation, import, and initial LU, but
excludes harness input construction and the separately recorded initial factor
selection. Request total includes raw attempts, original residuals, correction
addition, retained-iterate copying, and fresh recovery. Fresh-path time includes
its factorization and retry, overlapping raw-solve/check/refinement phases.
Original-check time excludes selection and oracle work. These phases overlap
and cannot be added to reconstruct a total. Partial/error paths remain separate
in the complete evaluated summaries.

Operational `GATE` and `OPERATIONAL` records separately retain their actual
factor/check/request times and counts, including zero requested work after
initial rejection. Legacy replay and metadata costs are outside those timers.
The child study total includes legacy controls, generation, selection, both
operational modes, diagnostics and reporting; it excludes compilation and
offline references. The separate complete offline evaluator process took
3.316580 seconds, including input/history I/O, exact arithmetic,
checks and formatting. Its time is not part of the numerical request cost.
No speedup or update-cap decision is drawn from these one-replay observations.

## Supported-case policy and subsequent gate

Keep the existing operational policy. Power-of-two factors and forced
refinement remain research-only alternatives, without automatic promotion to
accepted results. On supported well-conditioned controls they return accurate
original-coordinate values through the existing seam; on the strong family,
the conservative joint basis gate still produces numerical failure. On singular
or unrepresentable cases, the diagnostic experiment also preserves explicit
failure. Existing operational replacement, rollback, recovery and continuation
behavior is unchanged and remains covered by the full regressions.

The strong numerical problem is not declared resolved. Original-system
conditioning, online confidence in supplied-system error, and the meaning of
input-rounding sensitivity require an explicit later foundation decision.
Changing LU backend alone is not justified by this synthetic evidence. ADRs
0003 and 0008, the parent spec and the default update cap remain unchanged.
Ticket 13 must assess the combined evidence before LP-engine planning proceeds.

## Validation

Red/green tests cover the new binary-factor seam and bounded diagnostic
refinement. Focused regressions preserve strong-scale initial rejection at all
four checkpoints and unrepresentable failure without accepted-result flags.
Typechecking, formatting, Clippy, the full `cargo test --locked` suite
(**67 passed**), independent reference evaluation, historical-input matching,
and missing-system/iterate/attempt and excess-correction negative checks pass.
Only the pre-existing unused `Infeasible` warning remains.


Separate Standards and Spec reviews found no remaining issues. Independent
review reproduced the reference output, verified source/executable provenance,
accuracy/cost tables and accounting, and confirmed the ticket's explicit
unsupported-case completion branch. The optional repeated stop-label formatting
was consolidated into one probe helper. After that cleanup, typecheck,
formatting, Clippy and the refreshed complete release/reference replay pass;
all non-timing numerical records are unchanged and final timing rows use that
refreshed replay.
