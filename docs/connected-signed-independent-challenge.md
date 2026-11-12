# Independent connected signed challenge — connected-challenge-non-adoption-v1

**Confirm non-adoption.** Ticket 38 challenges the exact policy selected by
[ticket 36](connected-signed-basis-readiness.md): opt-in
`BoundedPolicy::adopted()`, identity `combined-comparison-rounded-v1`, retained
after ticket 35's negative finding. There is no adopted connected signed
session. Operational additions and losses against tickets 34/36 are both zero.
Retain faer provisionally, experimental eta cap 8, the parent specification and
ADRs. LP-engine planning remains blocked; ticket 39 owns its reassessment.

## Frozen identity and reproducible inputs

The task-start checkout is `2cd29c80179df060c9297ebd1fd554ea6002cf2e`.
No numerical source, arithmetic, representation, ordering, acceptance rule,
mapping, budget, dependency or historical fixture is changed by this challenge.
Ticket 37 also changed no numerical policy. The exact challenged build and
actual-input index are published in the
[inventory](benchmarks/connected-challenge-inventory-v1.json). Its `build`
contains every original source digest, Cargo manifest/lock digest, executable
digest, release command/profile/environment, rustc/Cargo identity, platform and
process-metadata command results. The full supplied bits, scaling, requests,
certificates, intermediate candidates, decisions and unabridged failures remain
in the indexed [raw archive](benchmarks/connected-signed-v1-2026-11-12.txt.xz).

Archive SHA-256:
`681746363f708fcfabc704bad9e5b727f6c012be52ffa59f1fb90ed8110eb911`.
Frozen non-timing transcript SHA-256:
`cf92bfaa672733b270346513168833c8da5c2ccbe389ee063613bbce396ee03a`.
The manifest indexes each session, supplied matrix, request, scaling/case,
historical replay link and diagnostic control by its complete-record digest.
Actual bits are read from the archive, never regenerated from family names.
Ticket 39 can locate every affected session/request by these stable keys.

Historical `signed-schulz-v1` (ticket 24), `sparse-block32-neumann-v1`
(ticket 30), `connected-interval-lu-v1` (ticket 35), their inputs, counterexamples
and non-adoption decisions stay distinct. The last candidate's research union
is `combined-comparison-rounded-interval-lu-v1`; it remains diagnostic. Ordinary
evaluation verifies predecessor hashes, the full original non-timing transcript
and build identity. It cannot regenerate the frozen fixture or inventory.

The retained arithmetic assumes IEEE binary64 nearest rounding, gradual
underflow, correct FMA/adjacent-float operations and no fast-math reassociation.
Original/scaled matrices use owned sparse columns, with numerical sparse LU,
eta columns and comparison-proof weights. Numerical scaling and proof weights
are separate. The research checker uses sparse outward-rounded interval LU
of the directed original matrix; this challenge does not repair it.

## Independent mathematical challenge

The [evaluator](../scripts/evaluate_connected_challenge.py) first runs the
complete existing exact supplied-bit point/certificate checker. It checks every
supported research/baseline answer and original-coordinate enclosure, exact
factor entries/pivots, configurations, baseline preservation and failed work.
It additionally audits **every** retained initialization with independent
rational comparison proofs for both directions: 549 accepted and 648 refused
across three rounds. This includes 30 accepted sessions whose subsequent
requests all fail. Refusal exposes no usable session and performs zero raw RHS solves.

The new independent challenge uses a different sufficient theorem on actual
natural connected bands and retained skew paths. It verifies from supplied bits
that `A = alpha I + K`, `alpha > 0`, `K^T = -K`, in each direction. Then

```
v^T A v = alpha ||v||2^2
||A^-1||2 <= 1/alpha
rho = n ||b-Ax||inf / alpha >= ||x_exact-x||inf
relative_upper = rho / max(1, ||x||inf-rho)
condition_inf_upper = n ||A||inf / alpha
```

The conservative `n >= sqrt(n)` keeps all calculations rational. Exact
supplied-bit residuals and the theorem together certify accuracy; residual size
alone does not. No generating vector, proposed interval factor, numerical LU,
second f64 solve or unit-RHS probe enters this reference. A sufficient bound
exceeding the limit remains unresolved by this theorem rather than being
classified inaccurate or recoverable. The complete point checker separately
resolves the historical corpus's exact-error classifications.

All **192** requests on natural width-3 n96/n128 and retained skew-path n96/n128
pass this independent accuracy check: three rounds, budgets 0/3, both directions
and four independent RHS patterns including zero. Every retained baseline
initialization refuses these matrices. For natural width-3 n128, all **48**
requests across rounds also have research status Unsupported with full failure
`Some("no interval pivot excluding zero")`. Its sufficient infinity-condition
bound is below 3,883, and its largest sufficient relative-error bound is below
`1.062e-12`, versus the configured `1e-10`. Thus this is a concrete benign
connected proof exclusion, independently of exceptional numerical failures.

No additional development corpus or speculative signed session is needed for
the negative-predecessor branch. Existing actual rotations, dimension-37 cycles,
saddle, orthogonal, graded/permuted, healthy, near-singular, singular, strongly
scaled, unsafe-transform, inaccurate-small-residual, tiny/subnormal, out-of-range
and tight/zero-limit controls remain part of the full checked inventory.

## Support, declined candidates and remaining restrictions

Per round, on 2,698 requests, the retained operational baseline has:

| Operational outcome | Independent classification | Requests |
| --- | --- | ---: |
| Supported | Accurate exact supplied-bit point | 928 |
| Declined | Accurate diagnostic candidate | 1,349 |
| Declined | Inaccurate diagnostic candidate | 175 |
| No candidate | Representable exact point | 80 |
| No candidate | Exact point outside binary64 range | 38 |
| No candidate | Exactly singular | 128 |

No inaccurate supported answer, invalid bound or indeterminate reference is
found. Offline accurate candidates do not establish operational availability.
Of 38 out-of-range points, 36 prove approximate representability impossible;
two leave approximate representability unresolved. Outside-range exactness alone
does not settle approximate representability. Two explicit inaccurate diagnostic
controls are separately refused, outside the per-round counts.

The research union supports 1,992 requests per round, preserving all 928 baseline
answers and adding 1,064 diagnostic answers. It still declines 285 accurate
candidates: 209 bound rejections and 76 unsupported proofs. In addition to the
independently verified natural bands, grading/permutation causes six accurate
bound rejections each for width-1 n256/n512; the n64 star ordering exceeds the
linear proof-fill cap on all 16 requests despite baseline support. Exact
references verify those distinctions. Narrow ungraded paths through n512,
rotations and selected RHS successes do not establish general signed readiness.
The restrictions concern ordinary bandwidth, ordering and original-coordinate
grading as well as proof fill. They are not evidence of a faer defect.

## Readiness, mappings and input confidence

Retained initialization proves both directional weighted comparison bounds
before any RHS and privately binds proof, original basis, policy, ordering and
scaling. For `C=P B`, normal requests permute the RHS and retain solution
coordinates; transpose requests retain the RHS and map solutions/error bounds
with `P^T`. Each answer must additionally prove original-system relative forward
error at most `1e-10`, backward error at most `1e-12`, and any tighter/zero limits.
Readiness does not guarantee every RHS is transformable or representable.

A fresh unchanged locked-release retained-lifecycle replay separately checks
19,353 returned answers, 13,620 intermediate enclosures, mapping, continuation
after failure, zero/tight limits and conditional input confidence. Counts span
historical Selected and current Combined modes; they are not signed additions.
Unknown declarations remain Unavailable. Fixed remains a caller assertion.
Original-coordinate coefficient/RHS boxes use transpose-aware radii and require
proved perturbation nonsingularity plus variation bounds. Unsupported boxes
remain Unsupported independently of nominal accuracy. Invalid declarations and
absent answers retain their statuses. No new signed uncertainty or reusable
readiness claim follows from this challenge.

## Resource and measurement boundaries

Initialization allows two orderings, 132 comparison checks and 128 weight
passes, zero raw RHS solves and at most one numerical factorization attempt.
Each request shares at most three corrections and one numerical fresh attempt,
with at most `R+4 <= 7` raw solves; failed work and fallback count. Existing
checking bounds retain seven mapping checks, 22 residual/defect evaluations and
39 coefficient sweeps, 40 with optional input comparison. Input confidence adds
at most two inverse-bound applications and two visits per radius entry.
Comparison/transform passes cost `O(n+m)`; owned sparse/proof state costs
`O(n+m)`, and eta payload has at most `cap-1` columns. Backend LU may have
quadratic fill/storage and cubic work; its internal allocation/fill metrics are
unavailable, not zero.

The non-adopted interval experiment enforces `F=8m+16n` proof entries,
`T=32nF+32m` charged terms and `H=24F+96n` live payload bytes, including failed
proposals and before excess work/allocation. Observed maxima are 6,280 entries,
733,351 terms and 184,560 payload bytes. These are distinct from supplied
nonzeros, backend fill, caller-owned storage, allocator overhead and process
RSS. Full raw records retain supplied nnz and proof fill for each operation.
Retained-session observations peak at 576 stored nonzeros, 17,920 original
sparse bytes and 10,752 scaled sparse bytes; eta payload is zero in this fresh
connected capture. These payloads exclude backend LU and comparison weights.
Operational acceptance uses neither exact references nor exhaustive unit RHSs.

The frozen release capture is sequential f64/faer (rayon disabled), with one
warm-up and two measured rounds. Its measured baseline totals are 29.259/29.189
ms, research factor construction 196.634/195.958 ms, residual/triangular checking
15.538/15.503 ms, diagnostic generation 110.464/110.377 ms, sparse import
38.879/38.814 ms and certificate formatting 161.645/161.846 ms. Full child wall
is 2.964 s, peak RSS 47,710,208 bytes, including warm-up, generation and recording.
Nested phases overlap; formatting excludes stdout emission. These frozen
observations are reused rather than rerunning a large study without a new
policy claim. The new evaluator publishes all three round totals and the
original process observation, separately from offline reference/audit costs.

Fresh retained-baseline child wall is 5.154 s, peak RSS 10,305,536 bytes. This
includes its recorder and warm-up under concurrent offline audit load. Full
phase variation, resources and fresh provenance are retained in the
[validation record](benchmarks/connected-challenge-validation-v1-2026-11-12.txt)
and [baseline evaluation](benchmarks/connected-challenge-baseline-v1-2026-11-12.txt.gz).
These are finite-corpus validation observations; there is no whole-solver
competitiveness claim or adopted signed construction/reuse measurement.

## Reproduction and planning handoff

```sh
python3 -B scripts/evaluate_connected_challenge.py docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz
python3 -B scripts/run_foundation_benchmark.py /tmp/retained-lifecycle.txt --adopted-lifecycle
python3 -B scripts/evaluate_adopted_lifecycle.py /tmp/retained-lifecycle.txt
xz -dc docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz > /tmp/connected-signed.txt
CONNECTED_CHALLENGE_EVIDENCE=/tmp/connected-signed.txt CONNECTED_SIGNED_EVIDENCE=/tmp/connected-signed.txt ADOPTED_EVIDENCE=/tmp/retained-lifecycle.txt SIGNED_CHALLENGE_EVIDENCE=docs/benchmarks/signed-challenge-v1-2026-11-12.txt.gz python3 -B -m unittest discover -s scripts -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The [challenge evaluation](benchmarks/connected-challenge-reference-v1-2026-11-12.txt.gz)
retains all new independent exclusion bounds and complete frozen outcome counts.
Regressions cover mathematical invalidity without relying on transcript hashes,
false initialization proofs, provenance corruption, missing/duplicate/truncated
records and exceeded numerical/proof/storage budgets. No fixture is regenerated.

Ticket 39 should compare its final numerical sources/configuration with the
manifest, replay every integration-affected case by indexed key, and retain a
distinct identity for any numerical correction. Investigate controlled-dependency
sparse certification with bounded justified ordering/equilibration; neither a
larger fill cap nor a few selected signed RHSs resolves general readiness.

## Standards

No documented-standard breaches or actionable heuristic smells. Independent
review confirms the sufficient coercivity/relative-denominator argument,
original tolerances, numerical/offline boundaries and preserved ADRs.

## Spec

No findings. Independent review finds the negative-predecessor branch
sufficiently challenged, with complete retained evidence and a separate
mathematical argument for the decisive ordinary-family exclusions. No signed
adoption or unnecessary new corpus is introduced.

Review fixed point: `2cd29c80179df060c9297ebd1fd554ea6002cf2e`, scoped staged
review before commit. Findings: Standards 0; Spec 0.

Final validation: 107 Rust tests pass; the full Python suite discovers 115 tests,
executes/passes 58 and skips 57 requiring unrelated historical captures.
All six new challenge tests and all applicable connected, retained-lifecycle
and historical signed-challenge evidence tests execute. Typechecking, rustfmt,
Clippy, local links, original-source identity and whitespace checks pass.
The existing unused `Infeasible` warning remains. Complete commands and costs
are in the validation record.
