# Independent frozen-policy challenge — frozen-policy-challenge-non-adoption-v1

Ticket 44 confirms ticket 42's negative-predecessor decision. Retain the explicit
opt-in `BoundedPolicy::adopted()`, `combined-comparison-rounded-v1`. Neither
`sparse-energy-gershgorin-v1` nor `ordered-equilibrated-energy-v1` justifies a
successor. Operational support changes by zero additions and zero losses.
No new initialized signed session or uncertainty guarantee follows. LP-engine
planning remains blocked; ticket 45 owns that reassessment. Preserve the parent
specification, ADRs 0003/0008, provisional faer 0.24.4 and experimental eta cap 8.

## Frozen target and replay identity

The target is the **retained baseline**, frozen before this challenge by the
[ticket-42 handoff](benchmarks/reusable-readiness-inventory-v1.json). Its
executable SHA256 is
`42fabb8209cc9f1f0374715592f2334ff3a23cc133e6fc76bcc6c2122e149fcb`.
The [challenge inventory](benchmarks/frozen-policy-challenge-inventory-v1.json)
pins the handoff, exact contract, executable, replay protocol, non-timing
transcript and all 425 actual session/matrix/ordered-request configurations.
The inventory is reconstructed independently for each of the three rounds
before collapsing them. Family names alone never establish input identity.

The fresh [ordering capture](benchmarks/frozen-policy-challenge-ordering-v1-2026-11-13.txt.xz)
retains every original coefficient/RHS/scaling bit, candidate, certificate,
decision, unsuccessful attempt, work counter and complete failure string.
Its source/dependency/platform/build metadata must match the frozen identity;
only source-equivalent Git revision and observation times are normalized.
The [evidence manifest](benchmarks/frozen-policy-challenge-evidence-v1.json)
pins compressed and decoded captures, reference output and challenger sources.
No Rust, dependencies, earlier fixtures or historical evidence are changed.

The [retained readiness contract](reusable-basis-readiness.md) remains normative:
IEEE binary64 nearest arithmetic, gradual underflow, FMA, adjacent outward
rounding and no reassociation; owned original/scaled sparse columns, an ordered
original proof matrix and directional weights around sparse LU. Coefficients,
witnesses and corrections require strict reversible finite transformations.
Only the explicit primary-RHS path may round finite underflow, with an
original-equation enclosure. Normal numerical mapping is `N=R B D`,
`N y=R b`, `x=D y`; transpose mapping is `N^T y=D b`, `x=R y`.
Proof row permutations and transpose error coordinates are checked separately.
Historical `Default`, `revised()`, signed-Schulz, block-32 and connected-interval
identities and their unsuccessful actual-input counterexamples remain intact.

## Independent verification and decisive restrictions

The [independent evaluator](../scripts/evaluate_frozen_policy_challenge.py)
first checks provenance, complete evidence and supplied-bit handoff identity.
It checks both reusable comparison proofs for **every** successful
initialization, including initialized sessions with no later answer, and checks
that refusals leave no session. It then uses the frozen full-corpus rational
evaluator to validate every supplied-system point, returned componentwise
enclosure and completed research certificate/mapping, including certificates
whose candidate was rejected. Operational numerical LU and generating vectors
are never reference authorities. Offline exact work cannot authorize support.

A separate reference verifies the decisive graded width-1 n256/n512 systems.
It exactly removes the declared index grading, identifies a unique positive
`1/8` coefficient in each row, proves that these entries form a column
bijection, and reconstructs the signed path graph from the remaining actual
coefficients. It verifies connectedness, skew pairing and every coefficient;
it does not regenerate a matrix from the family name or reuse the proposed
ordering. Positive leading continuants

```
D[-1]=1, D[0]=a[0,0]
D[k]=a[k,k] D[k-1] - a[k,k-1] a[k-1,k] D[k-2] > 0
```

prove nonsingularity because diagonal entries are positive and adjacent pairs
have negative products. Exact forward recurrence and back substitution give
the unique point. Both normal and transpose inverse grading/permutations are
checked in the original equations with exactly zero residual. The independent
generic rational reference checks these same supplied systems separately.
Across all rounds it classifies 72 graded diagnostic candidates as accurate
and 24 as inaccurate; all 96 remain declined. This preserves inaccurate
evidence alongside the accurate original-coordinate counterexamples.

For natural width-3 n128, a distinct exact coercivity argument verifies
`A=alpha I+K`, `K^T=-K`, `alpha>0`, and encloses candidate error using
`||A^-1 r||inf <= n ||r||inf/alpha`. This supplies rigorous sufficient accuracy
without any factorization or proposed energy certificate. It verifies the
retained baseline refusal alongside the research energy success. All original
direction/RHS/budget/round combinations are retained.
All 48 width-3 n128 cases pass this additional rigorous accuracy enclosure.

These are structural proof restrictions, not evidence that the supplied systems
are singular or that an unverified diagnostic candidate is recoverably available.
The energy proof's symmetric-part Gershgorin positivity excludes ordinary
nonnormal and independently permuted systems. Two finite orderings and two-pass
equilibration do not repair that domain. Even a valid transformed theorem may
be too weak after original-coordinate scaling. All graded n256/n512 requests
remain declined by the research union, including independently accurate
candidates. Natural width-3 n128 research success supplies no reusable baseline
session. Historical star ordering/fill limitations, skew paths, dimension-37
cycles, rotations, saddles and orthogonal controls remain in the complete replay.

There is no justified new candidate, so the ticket's conditional additional
family-construction and new-session requirements are inapplicable. No large
speculative corpus is introduced. The retained corpus already covers varied
bandwidth/nonzero patterns, natural/independent/graded ordering and dimensions
through 512. Finite successes establish no general sparse breadth. The remaining
decision is a bounded signed inverse-action proof with useful original-coordinate
componentwise bounds, or reconsideration of the certification interface.

## Complete outcomes and confidence

Each of one warm-up and two measured rounds contains 425 initializations and
2,906 independent normal/transpose requests with zero/three correction budgets.
There are 207 accepted initializations and 218 refusals per round. Ten accepted
initializations per round return no answers; their readiness proofs are still
verified. Requests partition into 1,120 accepted, 118 numerical failures and
1,668 unavailable operations.

| Supplied-system classification per round | Retained 2,698 | Additional 208 |
| --- | ---: | ---: |
| Operational support, independently accurate | 928 | 192 |
| Accurate declined diagnostic candidate | 1,349 | 16 |
| Inaccurate declined diagnostic candidate | 175 | 0 |
| No candidate, representable exact point | 80 | 0 |
| No candidate, out-of-range exact point | 38 | 0 |
| No candidate, exactly singular | 128 | 0 |
| Indeterminate reference | 0 | 0 |

Unsupported proof domains and completed-but-rejected bounds retain separate
research statuses and full reasons in the exact output. The two additional
inaccurate-small-residual controls remain declined. Of 38 out-of-range points
per round, 36 prove approximate representability impossible at the requested
limit; two remain unresolved. An exact point outside f64 range alone does not
prove impossibility at a nonzero relative tolerance.

Forward `1e-10`, backward `1e-12` and tighter limits are preserved. The selected
configuration permits forward limits in `(0,1e-10]` and backward limits in
`[0,1e-12]`; zero-forward configuration is invalid. Research zero-limit controls
remain separately identified. No inaccurate operational support, invalid
certificate or indeterminate reference is permitted to pass.

All ordering-corpus input-confidence declarations remain Unknown/Unavailable.
Nominal supplied-system accuracy, generating-vector discrepancy and RHS-generation
rounding remain distinct. The fresh [baseline lifecycle capture](benchmarks/frozen-policy-challenge-lifecycle-v1-2026-11-13.txt.xz)
and independent exact evaluation separately validate Unknown, Fixed assertions,
conditional coefficient/RHS boxes, invalid/unsupported declarations and absent
nominal answers. Transpose boxes use transposed coefficient radii and the
correct original-coordinate proof permutation. Whole-box contraction and
variation bounds, rather than a few successful RHSs or corner samples, establish
each supported claim. There is no new signed/energy input-box guarantee.

## Combined resources and observations

Initialization has zero raw solves and at most one LU attempt, two proof
orderings, 132 comparison checks and 128 weight passes. Requests reuse the proof
with no renewed initialization search: at most three shared corrections, one
fresh numerical attempt and `budget+4<=7` total raw solves, including failed work.
Only initialization refusal with zero initial raw/LU work permits the separate
diagnostic branch (`budget+2<=5` raw solves); it supplies no operational session
and is never appended to an exhausted operational budget.

The retained checking derivation bounds seven guarded mappings, 22 residual/
defect evaluations and 39 coefficient sweeps, 40 with input comparison.
Conditional confidence adds at most two inverse-bound applications, two visits
per radius entry and fixed vector passes, without numerical solves. Initial
proof work is `O(n+m)` per bounded pass, sparse ordering at most `O(n+m log n)`;
owned sparse/proof payload is `O(n+m)` apart from backend LU. These are finite
dimension/sparsity bounds, not a new configurable total byte cap. Backend LU
can have quadratic fill and cubic work. Isolated backend fill, memory and
allocator metadata remain unavailable.

The unchanged research work is also charged: energy ceiling
`E=m*(bit_length(m)+16)+24*n+64`; complementary total ceiling
`3*n+2*(E+32*m+80*n)`, per-proposal fill `m`, live payload ceiling
`128*m+512*n+64` bytes on the recorded 64-bit platform. Source inspection verifies
checked arithmetic and reservations before proposal scans/allocation. Failed
matching, transformations and proof attempts consume the reservation. Cap
regressions independently reject exceeded work, fill, storage and attempts.
Exact references and exhaustive unit-RHS probing remain offline.

| Measured baseline aggregate, milliseconds | Round 1 | Round 2 |
| --- | ---: | ---: |
| Initialization total | 10.605 | 10.553 |
| Initialization proof | 7.707 | 7.635 |
| Initialization LU | 2.026 | 2.053 |
| Requests total | 26.268 | 26.178 |
| Request checking | 18.831 | 18.746 |
| Request numerical solves | 1.224 | 1.243 |
| Request fresh LU | 0.735 | 0.739 |
| Request proof construction | 0 | 0 |

Phases are nested observations, not additive independent totals. Complete
warm-up, phase, research construction/checking, failed-operation, recorder and
reference observations remain in the pinned outputs. Maximum owned original/
scaled sparse payloads are 35,072/25,120 bytes, supplied stored nonzeros 1,378,
eta payload zero. Additional proof state is `O(n+m)` without an isolated
capacity measurement. Research supplied nonzeros/proposal fill reach 1,534,
work reservation 289,172 and live payload ceiling 458,560 bytes.

The sequential numerical children took 1.788 s / 9,928,704 peak RSS bytes for
ordering and 2.087 s / 13,434,880 bytes for the lifecycle. RSS includes backend,
recorder and temporaries. Pure serialization and backend-only metrics are
unavailable; offline reference/test executions overlap and their elapsed times
are not kernel timings. No whole-solver competitiveness claim follows.

## Reproduction and integration handoff

```sh
python3 -B scripts/run_ordering_equilibration.py /tmp/ticket44-ordering.txt
python3 -B scripts/evaluate_frozen_policy_challenge.py /tmp/ticket44-ordering.txt
python3 -B scripts/run_foundation_benchmark.py /tmp/ticket44-lifecycle.txt --adopted-lifecycle
python3 -B scripts/evaluate_adopted_lifecycle.py /tmp/ticket44-lifecycle.txt
ADOPTED_EVIDENCE=/tmp/ticket44-lifecycle.txt \
  python3 -B -m unittest discover -s scripts -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
```

The new supplied-bit reference/readiness/inventory regressions use the confirmed
existing evaluator seam. Existing ordering, dependency and adopted-lifecycle
regressions cover false bounds, wrong directions/mappings, mathematical
invalidity, provenance corruption, missing/duplicate/truncated records and
exceeded work/fill/storage/correction/refactorization budgets. Inventory publication
is an explicit offline action (`--inventory`); evaluation never updates authority.
Ticket-40 capture-dependent tests remain explicitly skipped: their original
recorder source predates ticket 41, so its preserved archive fails the current
source-identity guard. The complete current-source frozen evaluator still
checks every retained ticket-40 non-timing record, energy certificate and budget.

Ticket 45 receives the exact retained target and stable actual-input keys from
the challenge inventory, full historical identities and all failed evidence.
Any lifecycle integration affecting acceptance, transformations, confidence,
work or storage must replay every affected indexed case in both directions.
A numerical correction requires a distinct identity and replay of all affected
frozen cases. Challenge completion alone permits neither LP-engine planning
nor backend replacement. Validation and independent two-axis review are recorded
in the [validation record](benchmarks/frozen-policy-challenge-validation-v1-2026-11-13.txt).


## Standards review

No residual findings. One reproduction-command inconsistency was corrected and
independently rechecked. No documented-standard violations, material code smells
or ADR conflicts were found.

## Spec review

No findings. The independent reviewer verified compressed/decoded artifact hashes,
frozen handoff, all initialization proofs and all 144 blocker references, both
coordinate mappings, classifications, confidence separation and resource scope.
Review fixed point: `19303d3b6fee4cc25b9324cb8d1fcf6ff260e9ac`, scoped staged
changes before commit. Totals: Standards 0 residual findings; Spec 0 findings.


Validation passes 113 Rust tests and 65 Python tests; 73 historical capture tests
are explicitly skipped. All six new challenge, seven ordering and seven
adopted-lifecycle regressions execute. Typechecking, rustfmt, Clippy, compressed/
decoded capture and executable/source hashes, inventory and local links pass.
Clippy retains only the pre-existing unused `Infeasible` warning.
