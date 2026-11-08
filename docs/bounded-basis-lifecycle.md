# Bounded supplied-system policy across the basis lifecycle

Ticket 15 adopts ticket 14's supported accuracy rule as an **explicitly selected
`BoundedBasis` policy** at the sparse basis-solve seam. It supports initialization,
eta updates, replacements, rollback, scheduled refactorization, bounded numerical
recovery and continued normal/transpose requests. The retained 32-replacement
healthy, moderately scaled and strongly scaled sequences complete at all four
caps under max-norm and binary scaling.

All **1,876 returned answers** meet independently evaluated supplied-system
accuracy and backward limits. **24 failures and 24 unavailable requests** remain
unsolved. This is a supported restricted policy, with the same arithmetic and
matrix-class limitations as [the online accuracy assessment](online-accuracy-policy.md).
Independent conditioning stress and the integrated readiness decision remain
tickets 16 and 17. No LP-engine planning verdict follows from this ticket alone.

## Readiness and acceptance contract

`BoundedBasis::factor` takes owned actual sparse columns, fixed scaling factors
and a bounded policy. A ready basis has a completed sparse LU and positive
weighted strict diagonal-dominance bounds **in both directions**, computed from
the actual original coefficients. Readiness establishes the supported matrix
class and mathematical nonsingularity; it does not promise accuracy for every
possible RHS or imply feasibility or optimality of an LP.

Every returned request separately needs the ticket-14 arbitrary-witness error
enclosure in original coordinates. The candidate and its witness are checked
using exact supplied coefficient/RHS bits interpreted as real numbers, with
f64 outward error accounting. Existing strict coefficient/RHS transformations,
checked answer mapping and original residual checks remain in use. The new
enclosure measures errors of the actual returned vectors, including those from
eta application, scaling and correction addition; no kernel or witness accuracy
is assumed by that enclosure.

Default limits remain **backward 1e-12, supplied-system forward 1e-10, three
shared corrections and cap 8**. Configurations can tighten these limits; they
cannot loosen them, exceed three corrections or set a zero update cap. The
relative pivot safeguard stays in [1e-12,1); higher thresholds tighten it, and
lower or nonfinite thresholds are rejected. The
interface accepts no known vector or exact reference. Supplied-system and
generating-vector reporting thresholds remain distinct; neither is silently
redefined to make the strong family appear accurate for its generating vector.

The earlier `SafeguardedBasis` policy remains available with its heuristic joint
conditioning floor. Selecting `BoundedBasis` explicitly replaces that floor
with the sufficient two-direction matrix proof and mandatory per-request bounds.
It does not treat a small computed residual as proof or turn a condition lower
estimate into a certified upper bound. Among the **24 generated initial
configurations**, the earlier policy accepts eight healthy bases and rejects
sixteen moderate/strong ones; the selected bounded policy accepts all 24.
Matrices outside the sufficient class can still be declined even when a
different policy or factorization could solve a particular request.

The f64 arithmetic assumptions, TwoSum/FMA residual enclosure, product-underflow
allowance, denominator lower bounds and witness theorem are unchanged from
ticket 14. General exact certification and uncertain-coefficient models remain
outside this prototype contract. ADRs 0003 and 0008 and the parent spec remain
appropriate and unchanged.

## State transitions and bounded work

For a replacement, the implementation stages actual original and transformed
columns. Below the cap it tries the eta path, then checks readiness against the
actual candidate in both directions. Failed candidate checks roll back the
staged eta and column. A failed eta path permits one fresh candidate attempt;
the update cap schedules that fresh path directly. Candidate readiness must pass
before a completed fresh LU can replace the accepted state. Invalid inputs and
lossy coefficient transformations fail before numerical recovery.

Each replacement performs at most **one transformed entering-column solve and
one fresh-factorization attempt**. A singular or unsupported candidate remains
unsolved and leaves original columns and eta count intact. Rejected readiness
can stop the fresh path before LU; attempt counts therefore differ from
completed-factorization counts.

For a request, a raw original-coordinate candidate is followed by a witness
solve for its computed residual. If its enclosed forward/backward errors pass,
the answer is returned. Otherwise the same witness can be applied as the next
correction, using the shared correction budget. Computed zero without a
sufficient bound, stagnation, budget exhaustion and numerical errors stop an
attempt. One fresh factorization can retry the **same actual basis, RHS and
direction**, without resetting the correction budget.

A fresh request representation is committed only after its requested answer
passes. A failed request preserves the prior columns **and eta state**; its
diagnostics still retain failed fresh work. No accepted result from one direction
serves as unchecked acceptance for the other.

With `R <= 3` applied corrections, two requested attempts and at most `R+2`
witness solves give **at most R+4 raw solves**, hence **seven** by default and
four at zero correction budget. There is at most one numerical fresh attempt
and no nested recovery or exhaustive unit probing. The retained run observes
maxima **6 raw solves, 2 corrections and 1 fresh attempt**. Initial readiness
uses matrix scans and zero solves; it is not an exhaustive inverse test.

Input sensitivity keeps ticket 14's meaning: supplied coefficients are fixed,
and an optional caller-provided componentwise absolute RHS box bounds solution
variation. An absent box reports unavailable sensitivity. The demonstration's
declared box is `next_up(EPSILON * |rhs_i|)` and is not asserted to bound all
RHS-generation or imported-data error. Bounds are recomputed against the current
actual basis after updates or refactorization. Invalid perturbation information
fails without a numerical request.

## Deterministic demonstration and independent audit

Run with Python assertions enabled:

```sh
python3 scripts/run_foundation_benchmark.py /tmp/lifecycle-v1.txt --lifecycle
python3 scripts/evaluate_lifecycle.py /tmp/lifecycle-v1.txt > /tmp/lifecycle-v1-analysis.txt
```

The locked release command intentionally exits **1** because failures and
unavailable operations remain in the corpus. Run the evaluator after that exit;
its exit 0 validates accuracy, bounds, state transitions and evidence coverage.
The runner's foundation and online-accuracy commands retain their meanings.

- [Complete raw lifecycle evidence](benchmarks/bounded-lifecycle-v1-2026-11-08.txt.gz).
- [Independent exact references, state/bound audits and cost summaries](benchmarks/bounded-lifecycle-reference-v1-2026-11-08.txt.gz).
- [Separate offline evaluation timing](benchmarks/bounded-lifecycle-reference-timing-v1-2026-11-08.json).

Measured 2026-11-08 on Apple M4, ten logical CPUs, 24 GiB physical RAM, macOS
26.6.2 (25G83), arm64, Rust/Cargo 1.99.1, LLVM 23.1.1 and Python 3.14.6.
faer 0.24.4 remains pinned, with Rayon disabled and explicit `Par::Seq`, f64 and
one numerical thread. Recorded release/target/Rust-flag overrides were unset.
Metadata records all **27** source hashes, executable hash, tool output and
build settings. Git base `04ccc43` identifies ticket 14's completed state;
the refreshed capture records implementation commit `f19e4ac` and source
hashes identify the final pivot-limit guard and regression. All measured
sources match their hashes directly; no archived analyzer exception is needed.

There are **60 sessions**. Three 64-row cyclic families use row-scale powers
0, 1 and 2, both max-norm/binary factors fixed from their initial matrices, and
caps 1/4/8/16. Each performs all 32 actual replacements, both solve directions
after every replacement, and additional alternating-sign/cancellation requests
at checkpoints 0/1/4/32 with declared RHS boxes. Actual matrices and RHS bits
match across caps and scale choices; independently owned harness columns are
updated only after accepted replacements.

Nine small controls repeat per cap: singular replacement/rollback and later
continuation; unusable-pivot candidate recovery; normal and transpose eta-overflow recovery; unrepresentable request
followed by valid requests; singular initialization; a matrix supporting only
one readiness direction; a tight-limit stagnation request; and the strong
transpose request with zero corrections. The latter rejects small-backward-error
inaccurate candidates. The stagnation fixture uses an explicitly tighter 1e-30
limit: its stalled request fails, while subsequent exact known-answer requests
pass that same limit. Request failure is not a permanent basis blacklist.

| Operation | Accepted | Failed | Unavailable |
| --- | ---: | ---: | ---: |
| Initialization | 52 | 8 | 0 |
| Replacement | 808 | 4 | 0 |
| Solve request | 1,876 | 12 | 24 |
| Total | 2,736 | 24 | 24 |

All **2,784** events is retained. Failures include eight refused initial
bases, four singular candidate rejections, four unrepresentable requests, four
stagnated tight-limit requests and four zero-budget strong transpose requests.
The 24 unavailable solves follow initial refusal. The evaluator checks the
complete case/operation manifest, every candidate column, accepted and rejected
state transitions, public eta counts, diagnostics, work bounds and matching
actual inputs across configurations.

All 1,876 returned answers pass exact supplied-system references, componentwise
enclosures and declared whole-RHS-box bounds. Maximum supplied-system relative
error is **3.546838e-11**, exact backward error **3.630987e-16**. Maximum
generating-vector error is **4.357352e-6**, retained separately from supplied
accuracy and exact RHS-generation error. The evaluator caches **252 distinct
supplied-system references**; three singular systems lack unique references
and one exact answer is outside finite f64 range. These reference counts are
distinct inputs, not operational solved counts.

The run records **312 fresh-path attempts**: 287 successful scheduled paths,
three successful candidate recoveries, six successful solve recoveries, twelve
failed solve recoveries and four failed candidate paths. Singular candidate paths can fail readiness before LU. There
are 304 applied corrections in total. All failure paths preserve their actual
accepted basis and eta count, and continuation is checked against those columns.

## Costs and scope of the evidence

The following milliseconds sum operation walls for each complete generated
sequence (one initialization, 32 replacements, 74 requests). These are **single
observations**, without warm-ups or repeated-trial inference. The first cap-1
observations include cold-start variation. They do not justify changing cap 8.

| Row-scale power / factors | Cap 1 | Cap 4 | Cap 8 | Cap 16 |
| --- | ---: | ---: | ---: | ---: |
| 0 / MaxNorm | 4.149080 | 1.547955 | 1.497292 | 1.535004 |
| 0 / Binary | 2.658452 | 1.535042 | 1.501457 | 1.523333 |
| 1 / MaxNorm | 2.192537 | 1.636621 | 1.566626 | 1.589456 |
| 1 / Binary | 1.844335 | 1.614585 | 1.555341 | 1.571915 |
| 2 / MaxNorm | 2.365915 | 2.212041 | 2.147745 | 2.177334 |
| 2 / Binary | 2.368001 | 2.183212 | 2.149537 | 2.165631 |

Representative cumulative microseconds for the complete **strong / Binary /
cap-8** sequence:

| Phase | Initialization (1) | Replacements (32) | Requests (74) |
| --- | ---: | ---: | ---: |
| Operation wall | 13.875000 | 254.124000 | 1881.538000 |
| LU | 10.042000 | 41.251000 | 0.000000 |
| LU solves | 0.000000 | 19.166000 | 118.503000 |
| Eta application | 0.000000 | 5.082000 | 30.123000 |
| Eta building | 0.000000 | 2.581000 | 0.000000 |
| Transforms/unscaling | 0.875000 | 31.126000 | 118.047000 |
| Original checks/bounds | 0.000000 | 0.000000 | 1492.751000 |
| Readiness/candidate check | 1.167000 | 106.582000 | 0.000000 |
| Correction addition | 0.000000 | 0.000000 | 0.666000 |
| Fresh path | 0.000000 | 59.709000 | 0.000000 |
| Answer mapping guard | 0.000000 | 0.000000 | 0.000000 |

Operation totals exclude external input/actual-model/RHS construction, logging,
the prior-policy comparison and offline validation. They include strict
transformations, copies, numerical work, online enclosures, sensitivity and
diagnostics. Original checking includes the enclosed residuals and witness
assessment; witness solves appear in LU/eta/scaling timers. Correction time
counts addition of the already-computed witness. Candidate-check time encloses
the eta attempt as well as readiness. Recovery includes its factorization and
retry. These phases overlap, and failed partial kernel components can be absent
even though failed work remains in operation wall and attempt counts.

Rust study wall, including old-policy comparisons, generation and reporting,
is **0.348150 s**; exact-child wall is **0.826974 s**,
user/system CPU 0.309251 / 0.042561 s. The cached release-build
step (2.540425 s) and metadata precede the child. Separate complete offline
evaluation takes **49.236039 s** in one observed process, covering raw I/O,
exact references, state/comparison/sensitivity/provenance audits and output.
Offline time is excluded from all numerical operation walls.

The exact-child peak RSS is **4,259,840 bytes (4.062500 MiB)**, including harness,
backend and runtime allocations, with 460 minor and zero major faults. It is
not per-cap or solver-only memory. Host snapshots and units remain in the raw
wrapper output. Ticket 17 supplies the broader repeated timing/memory study;
no whole-solver competitiveness or universal threshold follows here.

## Validation and review

Observed red/green cycles established the missing lifecycle seam and replacement
behavior. Seven focused seam regressions cover supported strong requests,
actual-column updates/rollback, candidate-pivot and both-direction eta recovery, failure/continuation,
zero correction budget and joint readiness, strict transformations/invalid
inputs/limits, and request-specific stagnation with a fixed tight limit.
Typecheck, formatting and Clippy pass, with only the existing unused
`Infeasible` warning; the full Rust suite passes **79 tests**.

All **2,941** non-timing ticket-14 baseline/online records remain identical.
Negative checks reject missing events, matrices, candidate columns, steps,
sessions or summary, invalid absolute bounds, excess solve counts and altered
eta-state reports. Complete independent evaluation passes. Historical studies,
parent specification and architectural decisions are preserved. Separate review
results are recorded with this ticket's completion notes.

Separate Standards review found no documented-rule or architectural violations.
It identified three optional maintenance suggestions: replace the harness's
string labels and long event argument list with a typed record; share repeated
result-to-diagnostic conversion; and share operation-diagnostic finalization.
These nonblocking cleanups are deferred to future harness maintenance.

Spec review found a pivot-configuration gap: callers could lower the relative
pivot threshold below the retained 1e-12 safeguard. An observed failing
configuration regression now passes after the policy guard; default and
tightened thresholds remain accepted. The full 79-test suite passes again.
All 6,746 non-timing lifecycle records are identical after this fix, with
refreshed source/executable hashes and timing observations.

Final independent Spec review has no remaining findings. It reproduced the
591,187-byte analysis byte for byte, verified all 27 source hashes and the
executable, all 24 cap-table values and 33 phase sums, total timings/resource
units, counts and work bounds. No blocking review findings remain.
