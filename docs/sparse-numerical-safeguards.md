# Integrated sparse numerical safeguards — ticket 08

Implemented and evaluated 2026-11-08. `SafeguardedBasis` combines owned sparse
original columns, fixed reversible scaling, sparse LU and eta updates,
original-equation reliability checks, bounded refinement, and transactional
recovery. Its default operational mode has no exhaustive unit-RHS loop and no
dense square matrix. Explicit exhaustive mode remains a comparison path.

**The candidate checking policy is not approved for production.** The evaluation
retains a missed conditioning rejection and a conservative subnormal-transform
limitation. No inaccurate returned answer was observed in this finite corpus;
that is not a guarantee for other inputs. Ticket 09 must assess these blockers
before LP-engine planning. faer remains provisional; no ADR is changed.

## Reproduction and evidence

```sh
cargo run --locked --release -- --basis-safeguards-probe > /tmp/safeguards.txt
python3 scripts/evaluate_sparse_safeguards.py /tmp/safeguards.txt
cargo test --locked test_safeguarded_sparse_
```

The Rust command intentionally **exits 1** after running every case, because
failures, unavailable operations, and mode disagreements remain unresolved.
Run the evaluator as the next command even after that expected exit code.
It verifies paired coverage, counts, retry bounds, references, and the estimator
counterexample; its success does not turn failed requests into solved systems.

- [Complete retained output, gzip](benchmarks/sparse-safeguards-v1-2026-11-08.txt.gz)
- [Independent reference evaluation and cost summaries](benchmarks/sparse-safeguards-reference-v1-2026-11-08.txt)

Study `sparse-safeguards-v1` uses faer 0.24.4, `f64`, explicit sequential
execution, and the default release profile. The retained run used Apple M4,
10 logical CPUs, 24 GiB RAM, macOS 26.6.2 (25G83), Rust 1.99.1
(`58cf8f9c3`, 2026-10-13), and Cargo 1.99.1. Source hashes and environment
metadata accompany the raw data. Cases are synthetic. There is one measured
replay per mode, without warm-up, randomized mode order, isolated CPU affinity,
or repeated-trial statistical claims. Timing distributions describe different
operations within a sequence, not repeated measurements of one unchanged input.
The final retained replay ran after compilation and correctness checks finished.
The repeated benchmark/policy assessment belongs to ticket 09.

## Selected policy and original coordinates

The instance owns original sparse `B`, a scaled sparse `S = R B C`, its LU and
eta chain, and cached direction-specific conditioning information. Scaling
factors are finite, positive, invertible, and fixed for the instance's lifetime,
including replacements and recovery. `Scaling::equilibrate_sparse` performs the
same rows-then-columns max-norm pass as ticket 05, without densification.
Re-equilibration requires a new instance.

| Request | Scaled equation | Returned original values |
| --- | --- | --- |
| Normal | `S y = R b` | `x = C y` |
| Transpose | `Sᵀ y = C b` | `x = R y` |
| Actual replacement column `a` at `p` | `R a C[p,p]` | Retain actual `a` in original sparse storage |

The existing overflow, nonzero-to-zero underflow, and lossy subnormal round-trip
checks apply to coefficient, RHS, correction, and solution transformations.
No coefficient is silently discarded. Sparse original residuals use compensated
accumulation plus FMA product-error terms, entirely in operational `f64`.

Initial factorization and each candidate basis must pass:

1. Sparse input/scaling validation and the backend's factorization result.
2. The existing finite solve and scaled backward-error checks.
3. Normal and transpose original-equation checks for each of two fixed RHSs:
   all ones and alternating signs. These are internal probes, not known answers.
4. A finite, positive inverse-norm estimate in each direction, with
   `max(1, ||A||∞ * inverse_norm) * EPSILON <= forward_limit`, where requested
   original `A` is `B` or `Bᵀ`.

Operational mode estimates `||A^-1||∞` using a bounded Hager-style one-norm
iteration on `A^-T`: start with the uniform vector, alternate inverse and
inverse-transpose sign requests, stop on a repeated maximizing index or the
dual test, and allow at most four paired steps. An alternating-ramp probe is
also evaluated. This costs at most nine raw solves per direction. It can visit
selected unit vectors; it never enumerates every unit RHS as a function of `n`.
The algorithm is a small experimental variant, not an implementation of LAPACK's
routine. [LAPACK DLACON](https://www.netlib.org/lapack/explore-html/d7/db3/group__lacon_ga1a635889a2510c62b1d93480232bf8d5.html)
provides background on one-norm estimation and its lower-estimate character.

Exhaustive mode instead solves every original unit RHS in both directions,
checks each original equation, and accumulates absolute inverse entries by row.
It uses `O(n)` accumulation storage, not a dense inverse. Both modes use the
same LU/eta implementation and original checks, but different norm estimation.
Operational estimator solves retain scaled backward checks and mapping checks;
the four fixed probes supply original-equation checks. Exhaustive mode checks
original equations for every unit request. Neither procedure is an exact rank
test or a certificate, and operational estimates are not guaranteed upper bounds.

Default backward error remains **1e-12**, forward indicator and external known
or supplied-system error **1e-10**, update cap **8**, and correction budget
**3**. The integrated policy permits stricter backward/forward limits, rejects
looser limits, and permits at most five total corrections. A requested forward
limit cannot loosen the instance's configured limit. The existing relative eta
pivot check remains active. Known solutions are exclusively harness inputs.

## Requests, refinement, and transactional recovery

Successful acceptance of a basis caches both direction estimates. Each request
computes original `r = b - A x` and applies the ticket-06 criterion:

```text
backward_error = ||r||∞ / (||A||∞ ||x||∞ + ||b||∞)
rounding        = condition_estimate * EPSILON
forward         = rounding + inverse_norm * ||r||∞ / max(1, ||x||∞)
```

A zero backward denominator uses the absolute residual. Both criteria and all
finite checks must pass. When eligible, refinement solves for original residual
`r` using the same mapping as the request, adds the original correction, and
rechecks original equations. Stop on success, nonfinite arithmetic, failure to
halve the residual, exhausted corrections, or a rounding indicator already
above the requested limit. The correction count is shared across both attempts.

A failed initial request permits one fresh factorization of the accepted scaled
columns, basis validation, and one retry. Diagnostic and correction solves use
raw `Basis`, so they cannot start nested recovery. Fresh factors and their cached
estimates replace the old numerical representation only after validation; a
final failed request still preserves the accepted original columns.

For replacement, the actual original and scaled candidate columns are staged.
An eta candidate is additionally validated before acceptance. Rejection restores
both the previous actual scaled columns and eta count; the old LU is retained,
not cloned. Numerical rejection permits one fresh factorization of the actual
candidate. Scheduled refactorization uses that same bounded path. Original
columns and cached estimates commit only after applicable checks pass. Invalid
inputs use no refactor attempt, and failed replacements preserve later valid
operations. There is no additional unscaled LU/unit-RHS preflight hidden in
operational mode.

Hard per-operation bounds on attempted raw solves, using the maximum five
corrections (default three), include all validation and recovery work:

| Operation | Operational mode | Exhaustive mode |
| --- | ---: | ---: |
| Initial factorization | 22 | `2n + 4` |
| Replacement, including failed eta and one fresh attempt | 45 | `4n + 9` |
| Request, corrections, one fresh attempt and retry | 29 | `2n + 11` |

Refactor attempts are at most one per request/replacement. Exhaustive counts
can stop early on failure. Raw counts include attempted transforms/solves;
they are not counts of successful returned answers. Finite counts bound retries,
not wall-clock latency: each solve still depends on dimension, fill, and chain
length. Diagnostics retain trigger, final outcome, attempts, completed LU count,
corrections, condition estimates, per-iterate original accuracy, and errors.

## Corpus and independent validation

The probe replays all seven unchanged `basis-v1` sequences in both modes with
fixed row/column scaling and cap 8. When a basis cannot be accepted, later
operations are explicitly `Unavailable`; they are not timed as successful work.
The two scaled controls additionally factor their actual matrices at replacement
checkpoints 1, 4, and 32 as fresh snapshots, retaining the requested matrices
even when the original sequential path is unavailable.

Larger direct sparse cases use dimensions/lengths/caps `(64,40,64)`,
`(256,24,8)`, and `(1024,16,8)`. Row factors are `2^((i mod 5)-2)`. Initially
columns contain diagonal `4*factor(j)` and coefficient `-0.25*factor(next_row)`.
Replacements at `p=7*k mod n` use diagonal `(5+k/16)*factor(p)`,
`0.5*factor(neighbor(p,3))`, and, on odd `k`,
`-0.125*factor(neighbor(p,7))`. Cyclic neighbors wrap around `n`; an additional
1,024-dimensional control wraps inside each eight-row block. The known vector
is `(i mod 7)/4 - 0.5`. The cap-64 case retains a growing 40-eta chain;
cap-8 controls exercise scheduled refactorization. Factors stay fixed.

Small scenarios retain successful refinement, tightened-policy stagnation,
zero corrections, candidate rollback, singular/empty candidates, pivot recovery,
normal/transpose eta intermediate overflow, nonfinite requests, unrepresentable
answers, continuation, exactly singular originals that scaling rounds to apparent
rank, nearly singular bases, RHS rounding, and strict zero backward limits.

Independent flat coordinate equations and known vectors live outside the
operational seam. Each returned answer separately faces original backward and
known-vector checks; paired successful modes also compare their values.
For small cases, exact IEEE-754 input/output bits are emitted. The standard-library
Python evaluator reuses ticket 06's exact-rational Gaussian elimination for the
actual supplied rounded system and exact original backward error. It also computes
the conditioning counterexample's inverse norm exactly. This is an offline
oracle, not operational arithmetic or a new exact solver product.

## Outcomes and unresolved gates

Across **2,016 events**, 1,478 operations are accepted, 58 report numerical
failure, and 480 are unavailable after no basis was accepted. Accepted operations
include **988 solve answers**, 460 replacements, and 30 initial factorizations.
All 988 returned answers pass independent equations and known-answer checks.
All paired returned values agree within `1e-10`; none is an oracle failure.

| Mode | Factor accepted / failed | Replacement accepted / failed / unavailable | Solve accepted / failed / unavailable |
| --- | ---: | ---: | ---: |
| Operational | 16 / 12 | 234 / 12 / 64 | 512 / 8 / 150 |
| Exhaustive | 14 / 14 | 226 / 4 / 80 | 476 / 8 / 186 |

The evaluator verifies 92 reference records: 84 finite nonsingular systems,
including 62 accepted references; four exactly singular systems and four
nonfinite inputs have no ordinary nonsingular reference. All 62 accepted
references meet unchanged supplied-system and known-answer limits and exact
backward error. Missing references, summaries, paired modes, or excess retries
fail verification. All declared scenario expectations pass; this does not count
failed or unavailable operations as solved.

**Conditioning missed rejection.** A five-dimensional block example has a
leading block equal to the rounded inverse of the integer matrix with rows
`[3,-3,-2,2]`, `[-1,2,-3,-4]`, `[-4,-4,-4,2]`, `[4,4,-4,3]`; its last diagonal
is `100000/3`. Exact rational evaluation of the actual supplied matrix gives
normal infinity condition about **500,000**. Operational estimation gives about
**333,333**, passing the rounding gate, while exhaustive estimation gives about
500,000 and rejects it. The operational returned answers are accurate for the
tested RHSs. This is a concrete missed conditioning rejection, not an observed
false LP classification or proof of inaccurate answers. It produces one factor
disagreement and two accepted-versus-unavailable solve disagreements.

**Cyclic inverse-tail underflow.** The 1,024-row cyclic case is well-conditioned,
but inverse entries decay into the subnormal range. Exhaustive mode rejects an
original-coordinate transformation during unit probing. Operational mode accepts
the initial basis, then rejects eight candidates when its selected probes encounter
the same conservative transformation rule; accepted columns remain usable.
The modes therefore differ on all 51 requested operations for this case.
This is a validation/availability limitation, not evidence that its returned
solutions are inaccurate. The block-sparse 1,024-row control completes all
operations in both modes. The cyclic case remains intact in the data.

These two cases account for **54 outcome disagreements**, not 54 independent
root defects. The strong row-scaled original workload and its later snapshots
remain rejected by original-coordinate reliability checks in both modes. Earlier
ticket-06 supplied-rounded-system versus generating-vector evidence remains
unchanged and linked in [the reliability report](basis-reliability.md). This
integration does not recover information lost in RHS generation.

## Costs and measurement boundaries

Scaling factors are selected once for each of the seven controls and four
larger cases. Eleven `SETUP` records measure the temporary sparse input
conversion and equilibration separately; these costs are shared by both modes
and reused by snapshots. They are not charged to either mode's operation timer.
Selected single setup observations in microseconds:

| Case | Selection input conversion | Factor selection | Shared setup total |
| --- | ---: | ---: | ---: |
| cyclic-128-width3-steps64-scale-power0 | 18.583 | 5.833 | 24.500 |
| sparse-1024-steps16-cap8-Blocks8 | 49.125 | 8.208 | 57.333 |
| sparse-1024-steps16-cap8-Cyclic | 40.708 | 8.125 | 48.917 |

Selected 1,024-row block-sparse operation costs in microseconds, medians over
the recorded operations (one initial factor, 16 replacements, 34 solves per mode):

| Mode / operation | Scaling | Basis checks | Exhaustive part | Refinement | Fresh path | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exhaustive factor | 9902.413 | 38079.375 | 38005.959 | 0.000 | 0.000 | 38206.292 |
| Exhaustive replace | 9717.073 | 42234.312 | 42152.459 | 0.000 | 0.000 | 42308.084 |
| Exhaustive solve | 5.167 | 0.000 | 0.000 | 0.000 | 0.000 | 21.500 |
| Operational factor | 79.502 | 237.584 | 0.000 | 0.000 | 0.000 | 377.833 |
| Operational replace | 69.375 | 268.292 | 0.000 | 0.000 | 0.000 | 345.854 |
| Operational solve | 5.000 | 0.000 | 0.000 | 0.000 | 0.000 | 21.417 |

The table's replacement/solve medians aggregate different sequence positions.
They are not repeated-trial confidence estimates or a basis for a universal
update cap. Small matrices can cost more in operational mode because bounded
estimation uses more solves than enumerating a tiny matrix. Failed/partial and
unavailable operations have separate groups in the retained evaluation.

- `lu_ns` measures completed backend factorization; `lu_solve_ns`, `eta_ns`, and
  `eta_build_ns` report successful raw kernel phases. `scaled_check_ns` is the
  inner backward check, distinct from original checks.
- `scaling_ns` covers matrix/column/RHS transformations and answer unscaling.
  `factor_selection_ns` records the separate shared equilibration described
  above, and `selection_input_ns` records its temporary CSC construction. Fixed
  factors in small stress fixtures are supplied explicitly; their constructors
  perform no equilibration and remain harness setup. Each mode's actual basis
  input construction still precedes its operational timer; full import-cost
  accounting and repeated measurements remain ticket 09.
- `original_check_ns` covers compensated original residuals/norms;
  `condition_ns` includes estimator or exhaustive solves; `basis_check_ns`
  includes fixed probes, original checks, and conditioning.
- `exhaustive_ns` identifies unit validation cost. It overlaps raw solve,
  mapping, original checking, and condition costs; it is zero in operational mode.
- `refinement_ns` is correction solve/addition work, overlapping raw phases and
  scaling. The next original residual appears in original-check time.
- `recovery_ns` includes scheduled or numerical fresh factorization and basis
  validation. It overlaps factorization/checking; the trigger distinguishes them.
- `total_ns` includes operation glue, candidate copies, checks, failed work, and
  recovery. It ends before formatting/copying returned diagnostics and error boxing.
  Failed raw phases without a report omit partial kernel details; total time
  still includes them. `raw_wall_ns` retains attempted raw-request time, excluding
  transforms, but not the entering-column solve inside the eta helper.
- `oracle_ns` measures independent harness validation after the operation;
  reporting and offline rational reference work are excluded. Unavailable
  operations have zero operational times and cannot be compared as speedups.

These fields overlap and are not an additive decomposition. Sparse original and
scaled ownership, sparse candidate copies, dense work/eta vectors, and backend
fill still consume memory; this study does not measure RSS or peak memory.

## Validation

`cargo check --locked`, all ten focused safeguard regressions, the full
`cargo test --locked` suite (**55 tests**), formatting, and Clippy pass with
only the pre-existing unused `Infeasible` warning. All previous commands retain
their expected outcomes. The prior reliability probe's 475 non-timing lines are
unchanged. All historical reports and retained observations remain intact.
Review updates replace probe operation strings with a typed event kind and
record shared factor-selection setup separately. Typechecking, Clippy, the
refreshed probe, exact evaluation, and missing-setup completeness guards pass.
All non-timing outcomes remain unchanged. Separate Standards and Spec reviews
have no outstanding findings after re-review; the Spec reviewer independently
reproduced the retained evaluator results, including all eleven shared setups.
Ticket 08 is complete. The production numerical gate remains unresolved for
ticket 09 as described above.
