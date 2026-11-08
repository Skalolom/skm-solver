# Checked answer quantization — subnormal-v1

Ticket 11 resolves the retained 1,024-row cyclic inverse-tail availability case
in the integrated sparse basis-solve seam. Both operational and exhaustive modes
now accept its initial basis, all sixteen actual replacements, and all 34 normal
and transpose requests. Every returned answer passes independent original
equations and known-solution checks. **This is a targeted transformation-policy
improvement, not approval of the LP foundation.** Strong-scale recovery and the
integrated reassessment remain tickets 12 and 13.

## Policy

Coefficient transformations, incoming RHSs, and incoming correction RHSs keep
the historical strict rules: reject nonfinite arithmetic, overflow, a nonzero
product rounding to zero, or a subnormal product that fails its exact floating
round trip. Original sparse columns, fixed scaling factors, and transactional
replacement semantics are unchanged. The historical dense scaled-basis adapter
also keeps its strict transformations; the new policy belongs to the integrated
sparse seam.

Only **answer unscaling**, including returned correction vectors and internal
diagnostic solves, can use an additional path. A finite product that rounds into
the subnormal range, or from a nonzero value to zero, can be retained if the
following original-equation check passes. Overflow and nonfinite answers still
fail. Zero inputs are ordinary exact zeros, not an underflow allowance.

For each component rejected by the old round-trip rule, assign absolute mapping
uncertainty `delta[i] = 2^-1074`, the minimum positive binary64 subnormal; other
components have zero additional uncertainty. Under gradual underflow, a product
rounded to nearest loses at most half that quantum. One full quantum is a
representable conservative allowance. The
[Oracle numerical guide](https://docs.oracle.com/cd/E60778_01/html/E60763/z4000ac020351.html)
describes this absolute error behavior under gradual underflow. The retained
run uses ordinary IEEE arithmetic without flush-to-zero or fast-math settings;
no support for a changed floating-point environment is claimed.

Using the actual original operator `A = B` or `B^T`, propagate the extra error
as `u = |A| delta`. Positive multiplication and addition round upward using
[Rust's next-up operation](https://doc.rust-lang.org/std/primitive.f64.html#method.next_up).
The original matrix norm and backward-error denominator are separately
accumulated downward for this guard. Accept only when the ordinary compensated
original backward check passes and

```text
(computed_original_residual_inf + ||u||inf) / lower_backward_scale <= configured_backward_limit
```

The numerator and division also round upward. A zero lower scale or nonfinite
allowance fails closed. A configured zero backward tolerance therefore cannot
accept nonzero mapping uncertainty, even when ordinary division would underflow
to zero. Upward/downward padding can conservatively reject a case; it never
silently increases the configured tolerance.

This bounds the **additional answer-mapping error**. It is not interval
certification of LU, residual accumulation, conditioning, or the whole solve.
Existing scaled checks, original checks, heuristic forward indicators, and
bounded refinement/recovery still apply. The forward/independent accuracy limit
remains 1e-10 and backward limit at most 1e-12, including stricter configurations.
Tiny values carrying a meaningful RHS or equation cannot be discarded merely
because their absolute magnitude is small.

The same raw-solve path checks rounded answer products during fixed probes,
inverse-norm estimation, exhaustive validation, ordinary requests, and correction
solves. It receives the appropriate actual candidate or accepted original basis.
It adds sparse passes and O(n) temporary vectors, not an inverse, dense basis
storage, new raw solves, nested recovery, or re-equilibration. Operational raw
solve bounds remain **70 / 141 / 77** for factorization/replacement/request,
including the maximum permitted shared corrections and one numerical fresh
attempt. Default eta cap **8** is unchanged.

## Evidence and reproduction

From the repository root, with Python assertions enabled:

```sh
cargo run --locked --release -- --basis-subnormal-probe > /tmp/subnormal-v1.txt
python3 scripts/evaluate_subnormal.py /tmp/subnormal-v1.txt > /tmp/subnormal-v1-analysis.txt
```

The probe completes the corpus and intentionally exits **1** for retained
numerical failures/unavailable operations. Run the evaluator after that exit.
Its successful exit validates accuracy, corpus completeness, paired modes,
mapping diagnostics, exact small references, and retry budgets; it does not
turn an expected failure into a solved system.

- [Complete retained raw observations](benchmarks/subnormal-v1-2026-11-08.txt.gz).
- [Independent reference evaluation and costs](benchmarks/subnormal-reference-v1-2026-11-08.txt.gz).

Metadata records source/executable hashes, implementation base `469ebfe`,
capture HEAD, toolchain, platform, and build settings. The run used Apple M4,
10 logical CPUs, 24 GiB RAM, macOS 26.6.2 (25G83), Rust 1.99.1, faer 0.24.4,
locked default release settings, f64, and explicit sequential execution. Recorded
Rust flags and optimization/LTO overrides were unset. This is one replay without
warm-up, repeated-trial inference, thermal isolation, or a new memory benchmark.

Historical studies and observations remain intact. Their generators and exact
input definitions are preserved. Changed current commands identify
`sparse-safeguards-v3`, `conditioning-v2`, or `foundation-v2-subnormal-v1`, so
changed policies cannot emit observations under an old study label. No repeated
foundation reassessment is claimed here. Historical evaluation selects the old
bounds and expectations from its study tag; the historical conditioning-v1
analysis remains byte-identical. Strict historical foundation source-hash checks
require the matching historical checkout, as documented in the earlier report.

## Corpus, before and after

The command includes the seven original controls, four larger sparse controls,
all recovery/refinement/rollback/failure scenarios, and the 200 conditioning
variants from ticket 10. The cyclic and block controls retain their actual
1,024-row matrices, row factors `2^((i mod 5)-2)`, sixteen replacements, and
known vector `(i mod 7)/4 - 0.5`; fixed row/column scaling remains unchanged.
This is not a replacement by a more convenient matrix.

| Policy / cyclic case | Operational | Exhaustive |
| --- | --- | --- |
| foundation-v2, cap 8 | Initial basis and 34 solves pass; 8 replacements pass, 8 fail | Initial basis fails; 50 later operations unavailable |
| conditioning-v1 | Initial basis and 34 solves pass; all 16 candidates fail | Initial basis fails; 50 later operations unavailable |
| subnormal-v1 | Initial basis, 16 replacements, 34 solves pass | Initial basis, 16 replacements, 34 solves pass |

The foundation-v2 row was independently recovered from its retained cap-8
measured replay. The red regression reproduced the later operational candidate
failure before this change. The new regression verifies original answers in
both modes before and after a replacement, while the release corpus verifies
the entire unchanged sequence. The block control also completes in both modes.

Maximum cyclic absolute residual is **2.276e-15**, original backward error
**6.147e-17**, and known-vector error **1.111e-16**. Corresponding block-control
maxima are 2.276e-15, 5.907e-17, and 2.221e-16. These are independently computed
from flat actual-coordinate equations outside the operational seam. Large cases
do not use an exact dense inverse; small systems use exact rational supplied-bit
references offline. Paired returned values agree within the unchanged limit.

Additional small cases exercise:

- A two-dimensional diagonal system with a dominant companion equation: one
  answer tail rounds to zero and another to a nearby subnormal, while the
  original allowance remains acceptable. Zero and minimum-normal RHS components
  are also retained.
- The same tiny magnitude carrying the entire RHS, strict incoming-RHS loss,
  and overflow/check-scale failure: these requests fail explicitly, followed
  by accurate continuation against the retained basis.
- A candidate coefficient that would round to zero: rejection occurs before
  refactorization, and both subsequent directions solve the old actual basis.
- A correction solve whose tiny returned tail rounds: refinement still meets
  original backward/forward criteria, with at least two mapping checks.
- A zero backward-tolerance instance: a positive mapping allowance is rejected
  with one bounded fresh attempt; later exactly representable requests pass.

Existing singular-original/scaling-rounded-rank, near-singular, pivot recovery,
eta-overflow recovery, zero-correction, and stagnation cases remain in the corpus.
The conditioning family still accepts all 100 lower-condition variants and
rejects all 100 higher-condition variants per mode, with exact reference checks.

## Complete outcomes and diagnostics

Across **3,284 operations**, **2,190** are accepted, including **1,462 returned
solve answers**, with **262 numerical failures** and **832 unavailable
operations**. All returned answers pass independent original equations and
known-answer checks when available. All **502 accepted small references** pass
exact supplied-system/backward checks. There are 942 reference records: 934
finite nonsingular systems, four exactly singular systems, and four nonfinite
inputs. Missing or unreturned answers remain absent rather than becoming zeros.

There are **zero mode outcome disagreements**, zero paired returned-value
disagreements above 1e-10, and zero oracle failures. This does not mean every
workload is solved: higher-condition variants, strong-scale controls and
snapshots, and deliberate invalid/unreliable requests remain failed or
unavailable. Those outcomes are counted explicitly, and expected failure
handling is distinguished from accurate returned solves.

`MAPPING` accompanies every operation, including failures and unavailable
requests. It reports rounded answer components/zeros, guard calls, maximum
propagated residual and combined backward allowances, and guard time. This run
contains **50,541** rounded answer components, including **7,849** nonzero-to-zero
products, over **9,940** guarded raw solves. These counts include internal
diagnostic/correction solves and both modes; they are not counts of returned
answers or lost coefficients.

Each operation with rounding also emits its first `ROUNDING` example, including
direction, component, and exact scaled-value/factor/mapped-value bits. Offline
rational multiplication verifies every retained example's nonzero error is at
most one minimum subnormal. The examples sample each operation, not every
component; complete aggregate counts remain in `MAPPING`. Missing mapping or
example records and invalid error examples fail evaluation. Maximum observed
operational raw-solve counts remain 46 / 77 / 43, within the unchanged bounds.

## Costs and limitations

Selected costs in microseconds, median [min,max] across operations of the stated
kind in this one replay. They describe sequence-position variation, not repeated
measurements of an unchanged input.

| Case / mode / operation | Samples | Mapping guard us | Conditioning us | Operation total us | External oracle us |
| --- | ---: | ---: | ---: | ---: | ---: |
| sparse-1024-steps16-cap8-Cyclic / Operational / factor | 1 | 0.000[0.000,0.000] | 739.958[739.958,739.958] | 946.834[946.834,946.834] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Cyclic / Exhaustive / factor | 1 | 2993.834[2993.834,2993.834] | 48900.541[48900.541,48900.541] | 49117.291[49117.291,49117.291] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Cyclic / Operational / replace | 16 | 28.208[14.708,50.668] | 767.896[630.084,1053.417] | 934.167[769.000,1231.375] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Cyclic / Exhaustive / replace | 16 | 4233.029[4002.631,4552.659] | 53129.750[44091.584,60573.917] | 53294.125[44356.625,60755.209] | 0.000[0.000,0.000] |
| sparse-1024-steps16-cap8-Cyclic / Operational / solve | 34 | 0.000[0.000,0.000] | 0.000[0.000,0.000] | 22.771[16.291,25.833] | 6.250[5.416,6.709] |
| sparse-1024-steps16-cap8-Cyclic / Exhaustive / solve | 34 | 0.000[0.000,0.000] | 0.000[0.000,0.000] | 24.708[17.875,31.333] | 6.354[5.541,6.917] |
| rounded-correction / Operational / solve | 3 | 0.000[0.000,0.542] | 0.000[0.000,0.000] | 1.125[1.042,1.833] | 0.167[0.125,0.208] |
| rounded-correction / Exhaustive / solve | 3 | 0.000[0.000,0.375] | 0.000[0.000,0.000] | 1.000[0.875,1.459] | 0.083[0.083,0.125] |

Mapping guard time includes compensated original residual checks and sparse
propagation of the additional uncertainty. It overlaps original-check time and
the enclosing conditioning/basis-check, refinement, recovery and operation
timers as applicable. Answer multiplication itself remains in unscaling time.
External oracle time follows the operation; offline rational work and reporting
are excluded. Component fields are not additive. The repeated-study evaluator
also retains the separate mapping phase for the new policy version.

The exhaustive path still enumerates unit RHSs and can incur many guards;
operational checks retain a dimension-independent raw-solve budget but each
guard costs O(nnz+n) work. No per-operation wall-time bound, speedup, universal
subnormal rule, certified conditioning, or whole-solver performance claim is
made. Refused coefficient/RHS transformations can still cause conservative
availability loss on other inputs. Fixed-factor scaling, work-vector storage,
and backend fill remain limitations of the current prototype.

The targeted cyclic availability gate is resolved for the retained sequence and
controls. Conditioning remains heuristic and strong-scale reliability remains
open. ADRs 0003 and 0008, the parent spec, and the experimental eta cap are
unchanged; tickets 12 and 13 still gate the foundation decision.

## Validation

Observed red/green cyclic regression; focused answer-boundary, coefficient
rollback, rounded-correction and zero-tolerance regressions; typecheck;
`cargo test --locked` (**63 passed**); formatting; and Clippy pass. Only the
pre-existing unused `Infeasible` warning remains. The complete independent
release evaluation and missing/invalid-diagnostic negative checks pass.

Separate Standards and Spec reviews found no issues. Independent review
reproduced the reference analysis byte for byte, verified all measured source
and executable hashes and all eight cost rows, reran the full 63-test suite,
and checked exact error examples, negative completeness checks, historical
failure counts, rollback, and shared retry budgets. No review fixes were needed.
