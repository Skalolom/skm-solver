# Independent signed-policy challenge — signed-challenge-non-adoption-v1

**Retain `combined-comparison-rounded-v1`; signed adoption remains blocked.**
Ticket 31 selected the existing baseline after ticket 30 recommended against
general adoption of `sparse-block32-neumann-v1`. This challenge independently
confirms the negative evidence and retained baseline under ticket 33's explicit
non-adoption branch. It introduces no numerical policy, signed session,
readiness cache, input-confidence guarantee or acceptance change. Operational
support changes by zero additions and zero losses. Keep faer provisional,
experimental eta cap 8, the parent specification and ADRs 0003/0008 unchanged.
Completion does not permit LP-engine planning; ticket 34 owns that decision.

## Frozen policy and evidence

The starting revision is `260b47c436c6ac943178e04c1b711ad7b1e799cd`.
The [unchanged ticket-30 fixture](benchmarks/sparse-signed-fixtures-v1.json)
pins all numerical Rust sources, Cargo manifests/lockfile, recorder, existing
offline verifier dependencies, build environment, toolchain, executable and
complete non-timing transcript. Its selected baseline is
`BoundedPolicy::adopted()`, identity `combined-comparison-rounded-v1`.
The release executable SHA-256 is
`684bdad91b9fa4de1263093f52f3372bb0ba3d452c1c56131d5e1310eff51692`;
the frozen transcript SHA-256 is
`cc5d79c90226ce13eeb77e891e09d337d64697f2d9e75e9d4f75508e0b26910e`.

`sparse-block32-neumann-v1` remains a fresh-request experiment, and
`combined-comparison-rounded-block32-v1` remains its research union. Neither
is the selected operational policy. Ticket 24 remains `signed-schulz-v1`,
including its negative decision, dense dimension-64 restriction and original
counterexamples. The verifier checks the unchanged ticket-24 report, fixture
and raw archive, ticket-29 history and every historical actual matrix, scaling,
RHS and outcome. No fixture is regenerated or numerical algorithm repaired.

The [fresh locked-release capture](benchmarks/signed-challenge-v1-2026-11-12.txt.gz)
retains complete supplied coefficient/RHS/scaling bits, candidate availability,
original-coordinate certificates, full failure text, initialization and repeated
requests, diagnostic work and process observations. It reproduces the frozen
non-timing transcript. The [challenge reference output](benchmarks/signed-challenge-reference-v1-2026-11-12.txt.gz)
adds exact blocker errors, independent condition bounds, baseline-only counts,
initialization checks, timing variation and owned column-storage ranges.
The [validation record](benchmarks/signed-challenge-validation-v1-2026-11-12.txt)
pins the new evaluator/tests and retained artifacts separately from the
unchanged policy identity.

## Independent negative-evidence check

The new [offline evaluator](../scripts/evaluate_signed_challenge.py) checks a
specific mathematical claim underlying non-adoption: the actual connected
skew-path matrices at dimensions 96 and 128 are nonsingular, with finite
rigorous condition bounds, and their declined diagnostic candidates are
accurate. This is a new independent reference calculation on preserved inputs,
not a new development corpus or a claim of broader operational support.
The conditional new signed-family construction/session requirements of ticket
33 do not apply after non-adoption.

For each actual directed matrix it verifies the full supplied sparse structure
and the identity `A = alpha I + K`, `alpha > 0`, `K^T = -K`, with connected
tridiagonal off-diagonal structure. Thus, over real vectors,
`v^T A v = alpha ||v||2^2`, so Cauchy-Schwarz gives
`||A v||2 >= alpha ||v||2`. This proves nonsingularity independently of
both comparison acceptance and the experimental inverse proposal. It also gives
`||A^-1||inf <= sqrt(n)/alpha <= n/alpha`, hence the rigorous sufficient bound
`condition_inf(A) <= ||A||inf n/alpha`. The actual supplied bits have
`alpha = 1/8` and `||A||inf = 17/8`, giving bounds **1,632** and **2,176**.
These are conservative upper bounds, not condition-estimator outputs or exact
condition numbers; transpose satisfies the same argument.

Exact rational tridiagonal elimination, using only supplied binary64 bits,
solves each actual RHS independently of the operational LU, signed proposal
and existing general elimination reference. Every exact pivot is positive,
and exact substitution checks the result. The evaluator compares each supplied
candidate to that exact point and computes its exact normwise backward error.
Generating vectors never enter either this calculation or acceptance.

All **96** retained skew-path requests (32 per round, two sizes, both
directions, four RHS patterns and budgets 0/3) have accurate candidates under
their configured limits. Baseline initialization declines all 12 sessions,
with zero raw RHS solves and zero LU attempts. Repeated baseline requests
remain Unavailable; subsequent candidates belong to a separately recorded
diagnostic experiment. The experimental signed proof reports Unsupported
because the connected component exceeds 32. These candidates cannot be used
as operational answers or evidence of an initialized session.

This independently confirms a concrete benign connected-family exclusion.
It does not prove that every failed comparison search is mathematically
impossible, nor that every declined candidate in another system is accurate.
Larger permuted rotations and historical n37 cycles also exceed the structural
limit; smaller graded/permuted cases retain conservative original-coordinate
bound failures. Large block saddle/orthogonal experimental successes do not
remove these restrictions or establish signed readiness/input confidence.

## Whole-capture accuracy and availability

The unchanged independent evaluator checks every retained supported answer
and original-coordinate enclosure from exact supplied bits. It reconstructs
ordering and both comparison proofs, recomputes signed inverse defects and
error bounds, and establishes exact points or rigorous sufficient references.
The challenge additionally checks **every successful initialization** for both
directional readiness proofs, even if its subsequent requests return no
answer. Failed initialization never supplies a usable session.
Each round has 181 successful and 110 failed initializations.

Counts per identical round (1,834 requests; repeats are not new systems):

| Actual candidate/reference category | Selected baseline | Research union |
| --- | ---: | ---: |
| Supported, independently accurate | 912 | 1,242 |
| Accurate declined candidate | 574 | 244 |
| Inaccurate declined candidate | 102 | 102 |
| Unavailable answer, exact representable point | 80 | 80 |
| Unavailable answer, singular system | 128 | 128 |
| Unavailable answer, outside-f64 exact point | 38 | 38 |
| Indeterminate reference | 0 | 0 |

There are also two explicit inaccurate-small-residual controls, both declined,
and two nonfinite imports, rejected before numerical work. Every one of the
5,502 request records is retained. **Zero inaccurate supported answers** were
found. The 330 research-only additions per round remain operational declines.
The exact-point/outside-f64 distinction is preserved: 36 requests per round
have a proved distance incompatible with the forward limit, while two remain
unresolved for approximate representability. Outside-f64 points alone do not
prove approximate answers impossible. No unverified decline is counted as
recoverable accuracy. Unknown input confidence and unsupported coefficient/RHS
boxes retain ticket 31's separate semantics.

## Work, storage and measurement boundaries

Operational limits remain supplied-system forward `1e-10`, backward `1e-12`
and configured tighter limits. Initialization has zero RHS solves, at most two
orderings, 132 comparison checks and 128 weight passes. Each request has at most
three shared corrections, one fresh-factorization attempt and seven raw solve
attempts, including failures; requests do not restart readiness search. Retained
checking derivations bound a request by 22 residual/defect evaluations and 39
coefficient sweeps (40 with input comparison). Exact references and exhaustive
unit-RHS probing remain outside operational acceptance. The audit checks
initialization and request work separately, including continuation/refusal.

The research diagnostic candidate path can run only after baseline initialization
failed before LU, and uses at most `budget+2 <= 5` raw solves, one initial LU,
one fresh attempt and the shared correction limit. A failed operational request
cannot start a second numerical budget. The experimental signed checker keeps
its component cap 32, at most `32n` inverse entries, `2*32^2*n` proposal terms,
`32*nnz` defect terms, `nnz` residual terms and `32*nnz+768n` owned heap bytes
on this 64-bit target. Failed proposals and fallback work remain charged.

Observed baseline maxima are six raw solves, two corrections, one retry,
two orderings, 66 checks and 64 weight passes. Observed signed-checker maxima
are 1,024 inverse entries, 31,250 proposal terms, 8,192 defect terms, 1,024
residual terms and 44,032 owned heap bytes. These observations do not replace
proved caps. No such checker work is newly adopted into the retained policy.

The new auditor checks complete per-operation owned-column storage records,
actual `nnz`, zero fresh-session eta payload, absence of usable storage after
failed initialization and a conservative `88n+32nnz` byte bound for each
original/scaled column container on the frozen 64-bit build. The bound uses
24-byte Vec headers, 16-byte index/value pairs and geometric column capacity;
it excludes proof weights, transient work, LU fill and allocator metadata.
Full proof storage remains O(n+nnz) as previously derived. Reported column
payload ranges are observations, not total process memory. At n16 the retained
initialized matrices vary from 48 to 136 nonzeros, 1,408–3,200 original-column
bytes and 1,152–2,560 scaled-column bytes. Unsupported sessions are excluded
from these initialized-storage ranges and reported separately as refusals.
Backend LU fill/storage is not instrumented here and remains unavailable;
there is no new bound on faer's internal allocations.

The unchanged recorder explicitly sets `faer::Par::Seq`, uses no rayon feature,
and executes one warm-up plus two measured rounds sequentially in locked release
mode. Rust/Cargo, dependency/source hashes, platform, build environment and
executable identity are preserved. Fresh child wall/RSS include warm-up, dense
fixture construction, diagnostic experiments and recording; they are not
isolated operational measurements. Offline auditing, exact references and the
additional tridiagonal check have separate costs in the reference output.
Nested phase timings overlap and must not be summed twice. This is a finite
challenge, with no whole-solver performance or universal readiness claim.

Fresh measured round totals (milliseconds; the warm-up is retained separately):

| Boundary | Round 1 | Round 2 |
| --- | ---: | ---: |
| Baseline operational total | 25.100 | 25.071 |
| Diagnostic candidate generation | 16.992 | 17.546 |
| Signed proposal construction | 5.638 | 5.662 |
| Signed interval checking | 8.313 | 8.530 |
| Sparse checker input import | 9.341 | 9.305 |
| Certificate recording | 15.852 | 15.717 |

The enclosing child takes 1.173 seconds with 16,007,168 bytes peak RSS.
The full offline challenge takes 20.484 seconds, including 0.222 seconds for
the additional exact tridiagonal references. These are observations on the
recorded macOS arm64 machine, not portable performance guarantees.

## Reproduction and ticket 34

```sh
cargo check --locked
cargo test --locked test_bounded_basis_
python3 -B scripts/run_foundation_benchmark.py /tmp/signed-challenge.txt --sparse-signed
python3 -B scripts/evaluate_signed_challenge.py /tmp/signed-challenge.txt
SIGNED_CHALLENGE_EVIDENCE=/tmp/signed-challenge.txt python3 -B -m unittest discover -s scripts -p test_signed_challenge.py
SPARSE_SIGNED_EVIDENCE=/tmp/signed-challenge.txt python3 -B -m unittest discover -s scripts -p test_sparse_signed.py
cargo test --locked
python3 -B -m unittest discover -s scripts
cargo fmt --check
cargo clippy --all-targets --locked
```

The new focused regressions exercise hand-solved normal/transpose references,
inaccurate candidate classification, missing blocker evidence, forged blocker
answers, false nonsingularity structure, invalid readiness and exceeded
initialization work. Mathematical checks run without transcript matching so
a hash alone cannot mask an invalid claim. The unchanged full evidence suite
also rejects missing/duplicate/altered/truncated records, provenance corruption,
false certificates, invented candidates and exceeded work/storage budgets.

Ticket 34 should reconcile this negative challenge with ticket 32's retained
lifecycle validation. Representative signed-family availability remains the
decisive blocker, with no demonstrated backend defect justifying replacement.
A successor must justify a broader bounded proof and readiness contract under
a distinct policy identity and replay the frozen corpus, including these
independently checked negative witnesses. Any lifecycle change to arithmetic,
acceptance, representation or budgets requires replay of affected cases.

## Standards

No documented-standard violations or actionable baseline smells. Independent
review confirmed the explained mathematical bounds/tolerances, offline-reference
boundary, retained backend/eta decisions and observation-versus-cap distinction.
Both compressed artifacts and their recorded provenance match validation.

## Spec

No missing/partial requirements, unrequested scope or incorrect implementation
identified. Independent review confirmed the non-adoption branch, exact
tridiagonal references, nonsingularity/condition arguments in both directions,
and separation of operational support from diagnostic accuracy. A separate
full archived evaluator replay and all six focused tests passed.

Review fixed point: `260b47c436c6ac943178e04c1b711ad7b1e799cd`, scoped to
the seven ticket-33 files in the staged pre-commit change. Final findings:
Standards 0; Spec 0. All 104 Rust tests, the 102-test Python suite (62 unrelated
capture-dependent skips), six separately enabled archived-evidence tests,
formatting and Clippy passed. Only the existing unused `Infeasible` warning
remains.
