# Subnormal witness availability — subnormal-witness-v1

Recommend the opt-in zero-witness fallback for the existing restricted
`BoundedBasis` policy. It completes the retained cyclic sequence in both solve
directions, including the normal request after two replacements under cap 1.
This is evidence for ticket 21's lifecycle integration, not broader basis
acceptance or LP-engine readiness. The default policy, historical evidence,
faer 0.24.4, the parent specification and experimental eta cap 8 remain intact.

## Treatment and proof

`BoundedPolicy::zero_witness_on_failure` defaults to false. With it enabled,
the primary request still uses strict coefficient and RHS transformations,
the current LU/eta solve, and the existing answer-mapping guard. A failed
primary request still fails that attempt. A successful primary request still
attempts its ordinary numerical witness solve. If that witness fails, record
the failure and assess the primary values with an explicit zero witness.
Never apply that zero as a correction. If its enclosure is insufficient,
fail the attempt and permit only the existing single fresh-factorization retry.

For the actual supplied matrix M (or its transpose), positive comparison
weights w and strict weighted row dominance with contraction q < 1 give

```
rho = max_i |b - M*x - M*z|_i / |M_ii*w_i| / (1-q)
|M^-1*b - x|_i <= |z_i| + w_i*rho.
```

The witness z can be arbitrary: its solve accuracy is never assumed.
Setting z=0 uses the full original-equation defect b-M*x. It neither transforms
that defect into a lossy RHS nor deletes its subnormal components from the
proof. This also permits fallback after other numerical witness errors;
the failed witness values are discarded, and the same enclosure must succeed.
No primary success, condition estimate or mode agreement establishes acceptance.

The existing f64 enclosure recomputes original-coordinate products with FMA
remainders, compensated TwoSum accumulation and outward bounds. Each nonzero
product carries an additional whole minimum subnormal allowance, including
possible product-remainder underflow; discarded low accumulation terms also
enter the bound. Positive numerators round outward and comparison denominators
round downward. Existing quantized answer mappings retain their separate
original-coordinate guard. The exact offline audit checks the full arbitrary
witness remainder and enclosure against rational arithmetic on the actual
supplied f64 bits. It independently checks backward error, and small cases
also have exact point solutions. Large cyclic answers use sufficient error
bounds, not point references or a second floating-point LU.

Acceptance still requires backward error <= 1e-12 and supplied-system forward
error <= 1e-10, or the configured tighter limits. The relative enclosure uses
`||bound||inf / max(1, ||x||inf-||bound||inf)` to bound error relative to
`max(1, ||exact_solution||inf)`. Coefficient transformations and primary RHSs
still reject underflow loss and overflow. Unrepresentable primary answers fail
explicitly. No exact arithmetic or exhaustive unit probes enter acceptance.

## Bounded work and state

For R configured shared corrections, 0 <= R <= 3, a request attempts at most
two primaries and R+2 witnesses: **R+4 <= 7 raw solves**, counting attempted
transforms that fail before reaching LU. Each applied correction consumes
one numerical witness already computed. A fallback adds only one enclosure,
no raw solve and no correction; it terminates that attempt with acceptance or
failure. There is at most one numerical fresh-factorization attempt per
operation. Initialization needs zero solves, replacement at most one.
The observed maxima here are **0 / 1 / 4** for initialization/replacement/request
under both policies. Zero-budget requests remain within four attempts.

Fresh factors are committed only on successful requests. Failed requests
preserve both original columns and prior eta state. The regression suite
checks a tight-limit failure after two accepted updates followed by a supported
zero request on that same basis in each direction. The recorder separately
retains initial/fresh attempt, primary success/failure, witness success/failure,
fallback use and enclosure acceptance, including failed work and recovery costs.

## Reproduction and historical identity

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/subnormal-witness-v1.txt --witness
python3 -B scripts/evaluate_witness.py /tmp/subnormal-witness-v1.txt > /tmp/subnormal-witness-analysis-v1.txt
WITNESS_EVIDENCE=/tmp/subnormal-witness-v1.txt python3 -B -m unittest discover -s scripts -p test_witness.py
```

The release capture exits 0 after recording the entire study. This indicates
completed recording, not universal numerical success. Debug builds decline it.
The offline evaluator exits 0 only when completeness, state, budgets, supplied
bits and all returned answers pass. No third-party Python packages are needed.

There are 78 sessions and 1,554 operations: one warm-up round and two measured
rounds, reversing policy order on the middle round. Each policy replays the
same 1,024-row cyclic initial columns, all 16 replacements and both requests
at each basis, at caps 1 and 8 with correction budgets 0 and 3. Fresh snapshots
after 2, 8 and 16 replacements use the inherited original scaling factors and
include RHS-box sensitivity checks. Controls retain zero/minimum-normal/nearby
subnormal RHSs, answer quantization, lossy entering coefficients, tight limits,
unrepresentable solutions, singular initialization and supported continuation.

The [fixture manifest](benchmarks/subnormal-witness-fixtures-v1.json) pins
the SHA-256 of ticket 17's first raw fragment and digests of its actual original
matrix snapshots, candidate columns, scaling factors and RHS/known-vector bits
for caps 1 and 8. Every new cyclic input is compared against those historical
digests, not merely a generator name. The manifest additionally pins all new
inputs and outcomes. The baseline reproduces historical outcomes operation by
operation. In particular op 7 fails normally at cap 1; cap 8 instead fails at
ops 25, 31 and 49. Both schedules are retained without changing the cap default.

The capture records all source digests, executable digest, locked build,
toolchain, host, environment and exact child process resources. Its source
manifest requires the matching source checkout for re-evaluation.

## Results and adoption boundary

Measured outcomes, across two rounds:

| Operation / policy | Accepted | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Initialization / baseline | 24 | 2 | 0 |
| Initialization / fallback | 24 | 2 | 0 |
| Replacement / baseline | 130 | 2 | 0 |
| Replacement / fallback | 130 | 2 | 0 |
| Request / baseline | 266 | 90 | 4 |
| Request / fallback | 322 | 34 | 4 |

Across warm-up and measured rounds together, 1,344 operations are accepted,
198 fail numerically and 12 are unavailable. All **882 returned answers** pass
independent original-system audits (588 measured, 294 warm-up). The maximum
large-system supplied-error upper bound is **1.366429e-16**, maximum original
backward error **6.146045e-17**, and maximum known-vector error **1.110224e-16**.
Maximum small point-reference error, rounded to f64 in the report, is about
4.941e-324.
These references establish supplied-bit accuracy; known-vector comparisons
and RHS-generation error are reported separately.

Per round the four cyclic sessions improve from 116/136 accepted requests to
136/136. All six fresh-snapshot requests now pass, versus three previously.
The nearby controls gain five requests. The tight controls retain explicit
failure: a successful primary plus a failed witness does not suffice when
the zero-witness enclosure exceeds the configured limit. Two unrepresentable
requests per policy/round still fail, followed by accurate supported requests.
Lossy coefficient replacement still fails and leaves the previous basis usable.
Singular initialization still leaves its requests unavailable.

The supported domain remains matrices with the existing sufficient weighted
strict diagonal dominance in **both** directions and strict safe coefficient
transforms. A caller's primary RHS must transform safely; answer mappings and
original-coordinate enclosures must be representable and meet the configured
limits. Within that domain, a failed witness no longer necessarily prevents
an answer. Outside these requirements conservative failure remains an
availability cost. This is not a safe general transformation rule for arbitrary
subnormal RHSs or coefficients, and those broader failures are not resolved.

## Evidence and costs

- [Complete raw capture](benchmarks/subnormal-witness-v1-2026-11-10.txt.gz).
- [Independent evaluation and per-outcome timing distributions](benchmarks/subnormal-witness-reference-v1-2026-11-10.txt.gz).
- [Validation and review record](benchmarks/subnormal-witness-validation-v1-2026-11-10.txt).

Operational process resources exclude compilation, metadata and Python audit.
The reference report separately records whole evaluator time and cached exact
accuracy-audit time, including cache lookups. The latter excludes completeness
and state audits, which can also construct exact small references. Neither is
charged to an operational policy. There are 21 cached matrices and 198 distinct
answer-audit signatures. Per-phase numerical timers and every failed/retried
operation remain in the raw capture; per-case/outcome median/min/max costs
are in the reference report. Timers overlap and should not be summed.
The short repeated study does not establish a speedup, a universal eta cap,
or a wall-time guarantee. Copying/recording diagnostics and output are included
in child process wall time; numerical operation walls are recorded separately.

Use this fallback in ticket 21's combined lifecycle evaluation. Retain the
broader acceptance, input-uncertainty and independent challenge gates; this
study does not change their conclusions or establish general LP readiness.
