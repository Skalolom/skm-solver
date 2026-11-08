# Scaled basis reliability — ticket 06

Implemented and measured 2026-11-08. The new `ScaledBasis::solve_reliable`
request applies explicit experimental reliability checks in original
coordinates. It reports numerical failure for unresolved requests and retains
diagnostics through `last_reliability()`. This is a dense prototype evaluation,
not approval of a production LP foundation. Historical backward-only `solve`
and ticket-05 evidence remain available for comparison.

## Reproduce and inspect

```sh
cargo run --locked --release -- --basis-reliability-probe > /tmp/basis-reliability.txt
python3 scripts/evaluate_basis_reliability.py /tmp/basis-reliability.txt
cargo test --locked test_reliable_scaled_basis
```

The probe **exits 1** because it retains numerical failures. It runs all cases
before exiting; `scenario_expectations=true` means the expected success/failure
behavior matched, not that failed systems were solved.

- [Full release output, including exact input bits](benchmarks/basis-reliability-v1-2026-11-08.txt.gz)
- [Independent reference evaluation and timing summaries](benchmarks/basis-reliability-reference-v1-2026-11-08.txt)

The retained output was regenerated after the review-stage `ProbeRequest`
refactor; all non-timing output matches the prior run. It includes current
source hashes and environment metadata. It uses
faer 0.24.4, Rust 1.99.1 (`58cf8f9c3`, 2026-10-13), Cargo 1.99.1,
macOS 26.6.2 (25G83), `aarch64-apple-darwin`, default release optimization,
`f64`, and explicit sequential faer execution. Three repetitions include the
first cold observation; they are cost observations, not a benchmark with a
warm-up policy, statistical confidence intervals, or cross-platform claims.

## Selected experimental policy

For the requested direction, let `A` be the actual original `B` or `Bᵀ`.
Every attempt obtains an approximate inverse infinity norm `ν` by solving all
unit right-hand sides through the existing scaled factorization and eta chain,
unscaling every answer, and summing absolute inverse entries by row. Then
`κ_est = ||A||∞ ν`. Both the matrix norm and inverse estimate concern original
coordinates; the direction changes both norms.

The residual `r = b - A x` is accumulated from the supplied original entries
using compensated summation and FMA product-error terms. Operational arithmetic
remains `f64`. The indicators are

```text
rounding_indicator = κ_est * f64::EPSILON
forward_indicator  = rounding_indicator + ν * ||r||∞ / max(1, ||x||∞)
backward_error     = ||r||∞ / (||A||∞ * ||x||∞ + ||b||∞)
```

A zero denominator uses the absolute residual. Nonfinite values, overflow,
unusable inverse estimates, and lossy scaling transformations fail explicitly.
An attempt succeeds only when the original backward error meets the supplied
recovery policy (default **1e-12**) and the forward indicator is at most
**1e-10**. A custom forward limit can tighten this value, never loosen it.
External generating-vector and supplied-system checks also retain **1e-10**.
Known solutions never enter the operational reliability API.

These are **estimates, not guaranteed bounds or certificates**. The approximate
inverse uses the same backend as the request, and `κ_est * EPSILON` is a chosen
rounding-sensitivity gate rather than a rigorous dimension-dependent arithmetic
error bound. It deliberately remains positive even when a floating residual is
zero. It screens sensitivity to normwise coefficient/RHS perturbations and can
reject accurate answers. No claim is made that this formula guarantees the
requested forward accuracy for arbitrary inputs or accounts for an unknown
RHS-generation process. Exact supplied-system references provide the independent
evidence for this finite workload.

## Refinement and bounded recovery

When the backward/forward checks fail but rounding sensitivity is below the
selected limit, solve for a correction against the original residual:

| Direction | Correction request for `S = R B C` | Original correction |
| --- | --- | --- |
| Normal | `S dy = R r` | `dx = C dy` |
| Transpose | `Sᵀ dy = C r` | `dx = R dy` |

Apply `x += dx`, then recompute the original residual and both acceptance
checks. The default correction budget is **three total per request**, shared
across the current and fresh-factorization attempts. Configuration permits zero
through five corrections. Stop on success, budget exhaustion, nonfinite
arithmetic, or a correction whose residual fails to halve. A rounding indicator
above the limit skips corrections because they cannot repair that criterion.

After any failed initial attempt, make **at most one** fresh-factorization
attempt of the accepted scaled columns using the existing refactorization and
exhaustive validation path, then retry with the remaining correction budget.
Diagnostic and correction solves call the raw basis; they cannot recursively
invoke recovery. At dimension `n`, direct numerical requests are bounded by
`2(n+1)+5`, plus at most `2n` unit checks inside the one refactorization.
The original scaled backward check still applies to every raw solve; if that
check fails, refinement is not attempted until a fresh factorization succeeds.
This conservative restriction is retained rather than bypassing earlier checks.

Failures retain each computed residual/backward/forward step, whether that step
used fresh factors, the initial failure, final criterion, correction count,
refactor attempts, completed LU count, raw solve count, and measured costs.
Failed requests never change the accepted original columns. A successful fresh
factorization may replace their numerical representation even when the final
request still fails. Tests verify subsequent requests, valid replacements, and
rejection of singular candidates in both directions.

## Independent reference and outcomes

The probe emits matrix, RHS, generating vector where available, historical
answer, and reliable answer as IEEE-754 bit patterns. The standard-library-only
Python evaluator converts each finite value to an exact rational and performs
Gaussian elimination with exact rational arithmetic. Thus its answer is for
the **actual supplied rounded system**, independently of faer, scaling,
compensated operational residuals, and eta updates. It also computes exact
original-equation backward errors. This offline oracle is outside the `f64`
operational algorithm and outside reported solve costs.

Every trial-zero request has a corresponding reference record. The evaluator
checks completeness, summary counts, expected statuses, and every accepted
reference against the unchanged supplied-system, generating-vector (when
present), and backward limits. Later repetitions repeat the same input and
deterministic outcomes. There are **36 finite reference requests, eight accepted
references, and two nonfinite inputs for which no exact reference exists**.

Across three repetitions, **24 of 114 requests are accepted and 90 remain
numerical failures**. Three additional singular factor attempts are rejected.
All scenario expectations pass; failures remain unsolved.

| Workload | Observation in both directions |
| --- | --- |
| Hand-checked `[[4,1],[2,3]]`, answer `[1,2]` | Accepted without refinement; `κ_est = 3`, supplied forward errors at most `1.67e-16`. |
| `[[1,1],[1,1.00001]]`, answer `[1,1]` | One correction per direction; initial indicators `1.83e-10` / `1.11e-10` become `8.88e-11`; exact supplied-system error becomes zero. Historical errors were `2.47e-11` / `6.17e-12`, already within the external accuracy limit; refinement repairs the failed indicator, not a claimed externally failed answer. |
| `[[1,1],[1,1+2^-50]]`, answer `[1,1]` | Historical forward errors **0.28 / 0.36** despite backward error below `1e-12`; reliability rejects rounding sensitivity after one fresh attempt, without futile refinement. |
| `diag(1,1e7)` | Historical answers are exact; reliability still rejects `κ_est * EPSILON ≈ 2.22e-9`. Retained conservative rejection. |
| `[[1,0],[1e16,1]]`, generating vector `[1,1]` | Supplied normal answer is `[1,0]`, transpose `[0,1]`; historical solves are exact for the supplied system but generating-vector error is 1. Reliability rejects sensitivity; refinement cannot restore information already rounded out of the RHS. |
| Strict stagnation, RHS `[0.1,0.2]` in the refinement matrix | Forward limit tightened to `8.881874e-11` solely to expose stagnation. Residual improves then repeats; history records stagnation, and fresh retry exhausts the shared three-correction budget. This is a strict-policy failure, not failure at the default threshold. |
| Zero correction budget | Failed indicator remains a numerical failure after one fresh attempt; policy does not silently add corrections. |
| Normal/transpose eta intermediate overflow | Both accepted after exactly one fresh factorization, no corrections; exact supplied errors below `8e-17`. |
| Nonfinite RHS / unrepresentable solution / continuation | Nonfinite input fails before recovery; overflow fails after one fresh attempt; the following representable request succeeds on the accepted basis. |

The nine focused regressions also cover updated and freshly refactorized bases,
singular candidate preservation, invalid reliability policies, and a deliberately
zero backward limit. The scalar `3*x=1` fixture shows why a rounded zero residual
is insufficient: ordinary `f64` multiplication rounds to one, while the
compensated original residual remains nonzero and the zero limit is preserved.

### Retained strongly scaled workload

Use the unchanged 64-dimensional cyclic width-3, scale-power-2 workload from
ticket 05, its same known vector and 32 replacements, fixed row/column
equilibration, and update cap 4. Evaluate initial state, eta checkpoint 1,
scheduled-refactor checkpoint 4, and final checkpoint 32, on both the maintained
and fresh paths, in both directions. All 48 requests across repetitions fail
the reliability gate; they are not counted as solved.
Each checkpoint/direction replays its own replacement sequence, so recovery
from one failed request cannot clear another request's eta chain or alter the
scheduled refactorization checkpoints.

For transpose requests, exact supplied-system historical forward errors range
from **8.44e-6 to 1.28e-5**, while reference-versus-generating-vector errors range
from **3.33e-6 to 4.35e-6**. Both solve error and RHS-generation error contribute.
The initial transpose historical exact backward error is `8.76e-17`, so a
backward check alone does not settle forward accuracy.
Normal historical supplied-system errors stay below `3.54e-16` yet are also
rejected by the conservative original-coordinate conditioning gate. Scaling
and fresh LU do not establish reliability for these requests under this policy.

## Observed costs and remaining gate

Selected median request costs in microseconds across three repetitions; full
`median[min,max]` rows for every direction/checkpoint are retained in the
reference output. These totals exclude initial basis construction, replacement
preflight, historical comparison solves, exact reference work, and printing.

| Request | Condition diagnostic | Original residuals | Fresh recovery | Total request |
| --- | ---: | ---: | ---: | ---: |
| Hand, normal / transpose | 0.875 / 0.791 | 0.084 / 0.042 | 0.000 / 0.000 | 1.500 / 1.291 |
| One refinement, normal / transpose | 0.750 / 0.750 | 0.125 / 0.082 | 0.000 / 0.000 | 1.750 / 1.625 |
| Strict stagnation, normal / transpose | 1.417 / 1.500 | 0.251 / 0.167 | 2.083 / 2.083 | 6.125 / 6.084 |
| Eta overflow, normal / transpose | 0.792 / 0.792 | 0.041 / 0.042 | 1.833 / 1.958 | 3.833 / 8.750 |
| Strong initial maintained, normal / transpose | 328.709 / 495.541 | 8.417 / 9.458 | 340.792 / 352.542 | 683.500 / 845.250 |

`condition_time` includes its raw unit solves and therefore **overlaps**
`numerical_time`; do not add those columns. Numerical time includes scaling,
raw scaled backward checks, and unscaling for initial/diagnostic/correction
requests, but excludes the refactorization's unit validation, which is included
in `refactor_time`. `total_time` covers the request through the final check,
before final error-prefix formatting and copying diagnostics to the result.
Reported zero durations mean timer resolution, not free operations.

The dense inverse estimate adds `n` raw solves per attempt, and failed requests
often repeat them after an unnecessary-in-hindsight refactorization. The current
unscaled candidate preflight and exhaustive validation costs also remain.
These costs and false rejections leave a concrete production gate: evaluate
appropriate sparse diagnostics, sensitivity estimates, residual arithmetic,
and safeguards in the later integration work. This experiment introduces no
LP classifications, storage redesign, or production-readiness claim.

## Validation

`cargo test --locked` passes **37 tests**, including nine reliable-request
regressions. `cargo check --locked`, `cargo fmt --check`, and
`cargo clippy --locked --all-targets` pass with only the pre-existing unused
`Infeasible` warning. The release reliability probe retains exit code 1 and the
independent evaluator verifies its complete output. Separate Standards and Spec
reviews have no outstanding findings after the probe's named-field refactor
and policy wording clarification. Final integrated release output independently
reproduces all 114 outcomes; the exact evaluator and retained source hashes
pass verification. Ticket 06 is complete; the production numerical gate remains
unresolved as described above.
