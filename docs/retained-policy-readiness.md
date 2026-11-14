# Retained policy readiness — ticket 54

**Retain explicit opt-in `combined-comparison-rounded-v1`, with zero operational
additions and zero losses versus ticket 51.** [Ticket 53](sparse-action-independent-challenge.md)
independently rejects general adoption of the signed sparse-action proposal.
This is ticket 54's no-successor branch. No signed session, proof cache, added
recovery or new source-confidence guarantee is installed. Historical `Default`
and `revised()` policies retain their distinct identities. Faer 0.24.4 remains
provisional, eta cap 8 experimental, and LP-engine planning blocked. The parent
specification and ADRs 0003/0008 remain unchanged.

The new identity `retained-readiness-handoff-v1` names an **offline freeze and
verification**, not a replacement operational policy. The
[frozen handoff](benchmarks/retained-readiness-frozen-v1.json) and
[complete replay](benchmarks/retained-readiness-replay-v1.json) are for tickets
55 and 56. The [checker](../scripts/freeze_retained_readiness.py) fails on changed
source/build/contract/input authority, incomplete pins, or changed outcomes.
It preserves historical guards and evidence rather than re-freezing them.

## Actual owned readiness and request contract

The [retained contract](reusable-basis-readiness.md) and
[source-confidence contract](input-uncertainty-contract.md) remain normative.
`BoundedBasis::factor` owns the supplied original sparse columns, numerical
scaling, checked policy, numerical basis and private `FreshProof`. It strictly
transforms the actual coefficients, establishes both directional comparison
proofs, and attempts at most one numerical LU before any RHS. Initialization
performs zero raw RHS solves. Refusal returns diagnostics without a session.
Accepted readiness includes sessions whose every later request fails.

For ordered supplied matrix `C=P B`, each directed matrix `M=C` or `C^T` has
positive weights `w`, downward-enclosed `D[i]=abs(M[i,i])*w[i]` and an upward
contraction enclosure:

```
q = max_i sum_(j!=i) abs(M[i,j])*w[j]/D[i] < 1
abs(M^-1 r)[i] <= w[i]*max_j(abs(r[j])/D[j])/(1-q).
```

Weighted strict diagonal dominance independently proves nonsingularity without
an RHS. Both directional proofs bind the actual owned matrix, ordering and
configuration. Requests reuse those weights/orderings with zero new proof
search. A failed request preserves them for subsequent valid requests.

For numerical matrix `N=R B D`, normal requests use `N y=R b`, `x=D y`;
transpose requests use `N^T y=D b`, `x=R y`. Proof ordering maps normal RHSs by
`P`, and transpose output/error coordinates by `P^T`. Numerical scales and
proof weights have separate roles. Answers and intermediate enclosures are
checked in original supplied coordinates. Relative forward limits `(0,1e-10]`
and backward limits `[0,1e-12]` bind, including tighter valid limits. Zero
backward is valid; zero forward is invalid and exposes no session.

Arithmetic remains binary64 nearest rounding with gradual underflow, FMA and
adjacent outward rounding, without reassociation. Coefficient, witness and
correction transforms must remain finite and reversible. The opted-in primary
RHS may round finite tiny/subnormal inputs only with loss enclosed in the
original equations. Readiness does not promise every RHS can be transformed,
represented or accepted. Small residuals and generating vectors are not proof.

Unknown source confidence stays Unavailable; Fixed is a caller assertion.
Box declarations use finite nonnegative original-coordinate coefficient radii,
including structural zeros, and directed RHS radii. Supported boxes additionally
need whole-box perturbation contraction, nonsingularity and outward variation
including nominal error; transpose radii and mappings must follow the owned
proof. Valid unproved boxes are Unsupported, malformed declarations Invalid,
and valid declarations lacking an answer Unavailable. Nominal readiness and
corner sampling supply no whole-box guarantee.

## Complete work and retained exclusions

Initialization allows two orderings, 132 checks, 128 weight passes and one LU,
without RHS solves. Each check/pass costs `O(n+nnz)`; ordering/copy work is
`O(n+nnz log n)`. Original, transformed and ordered sparse copies, weights,
permutations and temporary construction payload cost `O(n+nnz)`, apart from
backend fill. These are finite work derivations, not an allocation byte cap.

Each request retains at most three shared corrections, one numerical fresh
attempt and `budget+4 <= 7` total raw solves. Proof reuse does not replenish a
spent allowance. Failed mappings, candidates, corrections, checks and fallback
remain charged. Separate requests receive their own bounded budgets.
Checking allows seven guarded mappings, 22 residual/defect evaluations and
39 coefficient sweeps (40 with confidence comparison). Confidence adds at most
two inverse-bound applications and two visits per radius entry, without raw
solves. Only initialization refusal with zero initial LU/raw work permits the
separate diagnostic `budget+2 <= 5` path; it never creates a session or extends
an operational request's allowance. Offline rational references and exhaustive
probes do not enter acceptance.

Backend fill may be quadratic and factorization cubic. Backend-only fill and
isolated memory remain unavailable; logical sparse/proof payload and process
RSS have different measurement boundaries. This ticket adds no operational
benchmark, timing comparison or whole-solver performance claim.

The supported domain remains the supplied bases for which **both** bounded
weighted absolute-comparison searches succeed, followed by request-specific
original-coordinate bounds and mappings. It is materially narrower than general
sparse dual revised simplex. Ordinary signed bands/paths, independent orderings,
nonnormal/indefinite and orthogonal structures can fail this sufficient test.
Grading can make original-coordinate bounds unusable. Singular/near-singular,
unsafe coefficient/witness/correction mapping, guarded tiny RHS, tighter/zero
limits and out-of-range outcomes remain explicit. The 206 original accurate
full-research-union declines preserve their complete actual identities.
The research polynomial's n129 gains do not repair its permuted width-3 n128
noncontraction, nonnormal n96/graded n512 term ceilings, graded n256 coordinate
separation or fill limitations. Research results are not reusable sessions.

## Freeze, replay and handoff

Every difference from ticket 53's independently challenged selected operational
target is empty: acceptance, confidence, arithmetic, representations,
transformations, mappings, configuration, budgets, source, build and supported
domain. The affected-original-case inventory is therefore empty. Nevertheless
strict replay repeats every predecessor research record in both directions and
the entire source-matching operational mathematical audit. Actual matrix/RHS
bits, configuration, limits, declarations, refusals and partial work remain
authoritative; generated family substitutes are not used.

The freeze includes actual release-executable and selected-source hashes,
dependency/platform/build metadata, normative contracts, 425 retained actual
configurations, the independent explicit protocol inventory, compressed/decoded
captures and predecessor pins. The original complete challenge capture retains
all 4,744 research input identities, all 610 completed bounds, every refusal and
all 206 unresolved decline records. It remains under its historical identity.
Fresh audits use these archived actual inputs; no new operational run is claimed.

The original mathematical auditors independently check both readiness proofs
for all accepted initializations, every returned nominal answer and original
bound, intermediate enclosure, confidence theorem and complete numerical work.
The additional reuse check requires unchanged proof/order bits on every request,
zero search work, fixed actual basis revisions and refusal without stored state;
it counts successful requests following failures without discarding failures.

From the repository root, with assertions enabled and the frozen release binary:

```
python3 -B scripts/freeze_retained_readiness.py /private/tmp/retained-readiness.json
python3 -B scripts/freeze_retained_readiness.py docs/benchmarks/retained-readiness-replay-v1.json --verify
python3 -B -m unittest discover -s scripts -p test_retained_readiness.py -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

`--freeze` was used once before final replay. Reproduction must not replace a
frozen identity; any later correction needs a distinct identity and replay of
all affected original inputs in both directions. Tickets 55 and 56 receive
conditional retained readiness, its actual exclusions and the unchanged gate.
Neither a certification-interface revision nor a narrower product domain is
adopted; either needs a separate justified architectural decision.

## Validation

The fresh full operational audit passes all original-system mathematics and
matches every predecessor summary field except its two named offline evaluator
durations. The retained ordering capture has 1,275 initializations and 8,718
requests across three rounds: 621 accepted initializations (30 returning no
answer) and 654 refusals. Each round retains 1,120 answers, 118 failed requests
and 1,668 unavailable requests. The independent additional capture retains 288
initializations and 1,728 requests, including 288 accepted answers. These are
request/configuration observations, not solved LPs or distinct matrices.

The lifecycle audit checks 996 sessions, 31,488 events, 19,353 answers and
13,620 intermediate enclosures, with 1,536 updated/fresh pairs and 8,046
supplementary corners alongside whole-box proofs. No inaccurate support,
invalid bound or stale state is accepted. Out-of-range exact points retain
the historical 36 impossible and two unresolved approximate-representability
classifications per retained round; range overflow alone is insufficient.

The [validation record](benchmarks/retained-readiness-validation-v1-2026-11-14.txt)
records the completed replay, regression checks, full suites and independent
Standards/Spec review. It also distinguishes the failed initial handoff-checker
attempt from the final zero-forward-refusal handling. No historical guard,
fixture, numerical policy or captured failure is changed.

The final `--verify` pass repeats the complete mathematical audit and checks
every field of the published replay JSON exactly. All 4,744 research records and
610 completed bounds reproduce, with zero inaccurate support or invalid bounds;
all 206 original declines remain. The reuse check records 144 accepted answers
after earlier failed requests. All 113 Rust tests and 90 executed Python tests
pass, with 73 explicit historical-capture skips. Typechecking, rustfmt and
Clippy pass with the existing unused `Infeasible` warning.

## Standards

Independent review found **zero documented-standard violations**. Domain
vocabulary and experimental/readiness boundaries agree with the applicable ADRs.
One nonblocking heuristic finding remains: possible duplicated capture-integrity
validation in `snapshot()` and `verify_frozen()`. Replay decompresses/hashes the
captures twice. A shared helper and one check per path could remove this minor
offline cost. It changes neither operational acceptance nor numerical budgets;
the frozen verifier source is retained. Standards: **0 hard, 1 heuristic**;
worst issue within this axis is minor duplication.

## Spec

Independent review found **zero findings**: no missing/partial requirements,
scope creep or incorrect implementation. It independently verified all 140
frozen pins, 105 selected source identities, 425 configurations and the four new
handoff regressions. The no-successor branch preserves the selected policy,
readiness/exclusions, shared budgets, supplied-input authority and blocked gate.
Spec: **0**; no worst issue within this axis.

The scoped staged precommit review uses task-start fixed point
`a22249671ad3b763d390b39283f00d34b1c91054` and separate fresh-context
Standards/Spec agents. Unrelated user staging is excluded. Review totals:
Standards **1 nonblocking heuristic**, Spec **0**.
