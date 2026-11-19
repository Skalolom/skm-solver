# Replacement witness experiment — ticket 64

This is a bounded evaluation of ticket 63's `rational-original-model-witness-v1`,
not an architectural adoption. The retained policy, provisional faer 0.24.4,
experimental eta cap 8 and blocked LP-engine planning remain unchanged.
The parent specification, existing ADRs and all earlier evidence are preserved.

**Result: the frozen rational target merits independent challenge in ticket 65.**
The [raw evidence](benchmarks/replacement-experiment-v2.json.xz) accounts for
all 140 retained identities: 134 constructed equality LPs have independently
checked exact Optimal packets, and six refuse the logical payload reservation.
There are no false conclusions among the checked packets and no new supported
binary64 basis answers. This finite result supplies no general availability or
adoption guarantee.

| Cohort | Attempted | Exact Optimal | ResourceLimit | Untested |
| --- | ---: | ---: | ---: | ---: |
| Original planned | 110 | 110 | 0 | 0 |
| Additional ticket-61 | 30 | 24 | 6 | 0 |
| Total retained | 140 | 134 | 6 | 0 |

All six refusals are the actual `extra/orthogonal-n128` normal/transpose
requests at the default, tighter and zero-backward limit configurations. Each
requests 1,094,844,672 base logical bytes, exceeding 268,435,456 bytes; each
declines before reserving that payload or starting elimination. Preparation
still costs 133,128 steps per refused trial, and both inherited producer chains
and prior failed attempts remain charged. Zero construction arithmetic after
that refusal is not a zero-cost trial. The limit was not enlarged.

The independent supplied-bit references remain ExactRational for all 140:
114 original numerical candidates are accurate at their requested limits and
26 are inaccurate. Approximate binary64 representability is demonstrated for
the 114 accurate points and unresolved for the other 26; an inaccurate candidate
is not a proof of impossible approximation. No original retained reference is
singular or indeterminate. Two separate rank-zero construction controls retain
SingularConstruction refusals (consistent and inconsistent RHS), without
misclassifying either LP. Of the 134 Optimal packets, 114 have nonzero objective
bounds and 20 have zero bounds. All 21 status/control packets are preserved,
including the twelve original controls. Original N and subnormal-N remain
Inconclusive, and both rational replacements prove Optimal. Misleading residual
controls remain Inconclusive. Fixed is FixedConditional and Box is Unsupported
for source confidence.

The unchanged point-binary64 exact one-third witness remains mathematically
impossible; rational representation removes that exact obstruction. This
statement is distinct from unresolved approximate representability or finite
construction availability. None of the 206 original declines is erased or
promoted into a supported basis answer. Ticket 60 remains 30 tested / 80
Unavailable; all 30 additional identities remain separately labelled.

## Measured results and costs

The [cost ledger](benchmarks/replacement-experiment-v2-cost.json) and
[attempt trace](benchmarks/replacement-experiment-v2-attempts.jsonl) retain the
complete successful worker and enclosing measurement. The
[failed initial setup](benchmarks/replacement-experiment-v1-cost.json),
[initial freeze](benchmarks/replacement-experiment-v1-frozen.json),
[initial attempt](benchmarks/replacement-experiment-v1-attempts.jsonl) and
[original runner source](benchmarks/replacement-experiment-v1-runner.py.gz)
are separately preserved and pinned by v2.

| Boundary | Observed value |
| --- | ---: |
| Successful worker total | 55.234341167 s |
| Actual archive preflight | 0.448809583 s |
| Actual input parsing/association | 1.779633334 s |
| Pinned reference capture decode | 0.157787292 s |
| Retained construction and operational checking | 45.608845662 s |
| Fresh offline references and checking-trace re-executions | 6.287128329 s |
| Tiny controls | 0.002238458 s |
| Worker JSON serialization/output | 0.488111959 s |
| Other worker work, including identity hashes/checkpoints/singular probes | 0.461786550 s |
| Supervisor/compression enclosing run | 58.221083792 s |
| Failed initial preflight enclosing cost | 2.570438458 s |
| Combined enclosing time | 60.791522250 s |
| Successful sampled/OS high-water RSS | 459,243,520 bytes |
| Failed initial preflight sampled RSS | 427,081,728 bytes |
| Successful RSS samples | 1,042 at 50 ms requested interval |
| Peak accepted logical construction reservation | 183,572,016 bytes |
| Peak live elimination entries | 4,033 |
| Peak live entries above original count | 3,843 |
| Created fill insertions, all attempted eliminations | 456,724 |
| Peak constructed numerator/denominator length | 13,652 bits |

The four new archive decodes complete: 118,744 records / 106,889,734 decoded
bytes; 3,000 / 53,404,946; 3,001 / 7,275,998; and 4,746 / 63,426,289,
respectively for the ordering, signed-action, LU-defect challenge and
sparse-action challenge archives. Maximum line sizes are 37,789; 266,157;
215,518; and 265,815 bytes. These fit the frozen new decoder, not ticket 60's
20,000-record allowance. The initial failed preflight also performed decoding;
its partial logical phase breakdown is Unavailable, while its enclosing time,
stderr and sampled memory are retained.

The run charges 30,259,507 new exact logical steps including all controls and
singular attempts. Retained trial contributions are 1,781,536 preparation,
25,707,170 construction and 2,767,900 checking steps; the remaining 2,901 steps
are the tiny controls and singular attempts. Complete inherited numerical/proof
work is separately 3,990,016,562 historical terms. Fresh offline exact
substitution costs 2,037,902 updates; offline gate-trace re-execution adds
2,769,893 checking steps, explicitly outside operational budgets. No new
numerical solves, LU factors, corrections or eta updates occur.

All measured worker phases sum to the worker total. Process memory includes
the decoded corpus and reference capture, whereas logical construction payload
is a per-trial conservative rational reservation. Historical phase timing,
hard instantaneous memory and backend fill remain Unavailable. There is no
timing-variation estimate from this one successful run. The failed setup is a
separate unsuccessful attempt, not a second performance sample or a discarded
zero-cost warm-up.

## Reproduction and authority

The [freeze](benchmarks/replacement-experiment-v2-frozen.json) precedes the run
and pins the interpreter executable, platform, Cargo dependencies, Rust sources,
all Python scripts, original proposal and recursively retained authorities.
The [runner](../scripts/run_replacement_experiment.py) has separate `freeze`,
`run` and `verify` commands. It refuses to replace an existing freeze or repeat
an experiment with an existing attempt ledger. The constructor performs no
numerical solve, LU, eta update, search retry, inverse construction or reference
fallback. One sequential worker has 600 seconds, an enclosing 1800 seconds,
50 ms RSS sampling and a 1 GiB sampled stop threshold. Sampling is not an
instantaneous hard allocation bound.

Run the public validator with
`python3 scripts/evaluate_replacement.py evidence docs/benchmarks/replacement-experiment-v2.json.xz`.
It reconstructs all original input associations from the actual archives,
rechecks mathematics before checking traces, reconstructs both complete
directional producer chains and checks coverage and cost conservation. This is
an additional offline validation run; its costs are separate from the experiment.
For one extracted attempt use `attempt FILE.json`; for a constructed witness
packet use `packet FILE.json`. For one square equality probe's original model,
`python3 scripts/replacement_witness.py MODEL.json` constructs and checks a
packet, preserving failed construction work. The regression boundary is the
public experiment evidence validator, confirmed by the user for this ticket.

## What the experiment establishes

All 110 original planned requests, 30 additional ticket-61 requests and 206
original decline records retain their identities, actual basis/RHS/direction,
original limits, and raw session/configuration/declaration/result associations.
Both directional partner identities remain explicit. The original 206 declines
are not retroactively resolved by a different representation or constructed LP.
Ticket 60's original 30 tested / 80 Unavailable and failed resource obligations
remain intact; the new decoder is charged only to this experiment.

For a primary direction, construct `min c^T x; A x=b`, with free variables,
where `A` is the original basis or its exact transpose, `b` is its actual RHS
and `c` is the partner's RHS. The revision binds both original identities.
Reconstruct `x` by sparse rational elimination of `A x=b` and the dual by a
second elimination of `A^T y=-c`. A single exact allowance covers preparation,
both eliminations, witness formatting and the original-model checker.
No numerical candidate, generating vector or factor is used as a witness.
These are constructed equality LP probes, not recovered historical LPs.

An exact independently checked primal/dual witness can establish a nonzero
original-model conclusion without satisfying a requested binary64 basis-answer
contract. There are **zero new SupportedBasisAnswer claims**. Forward `1e-10`,
backward `1e-12`, tighter valid caller limits, valid zero backward and invalid
zero forward are unchanged. Original-coordinate and intermediate component
enclosures remain obligations of the retained basis interface; the experiment
publishes no substitute enclosures. Static exact packets do not exercise
guarded numerical scaling or certify a rounded transformed system as original.

## Finite work, fill and reference boundaries

Each retained trial reserves `8*(2*n+nnz+1)` preparation steps before model
construction. The remaining part of a single 2,000,000-step allowance covers
constructor reservation, original-bit decoding, owned sparse copies, pivot
tests, rational elimination/back substitution, transpose/objective negation,
witness formatting and checking. Rational operands are limited to 16,384 bits.
At most two eliminations run; an early singularity or exhausted allowance is a
refusal, not an LP status. There is no denominator search or replenished retry.
The checker retains the proposal's exact primal, dual, Farkas and feasible-start
ray conditions, including free, fixed and one-sided variables.

The constructor reserves `16*(2*n+nnz+1)*4112` logical bytes for original and
canonical matrices, both orientations, vectors and temporaries. Live
elimination entries reserve another 4112 bytes each, including supplied entries
and fill, within the same 256 MiB ceiling and 262,144-entry cap. Requested
reservations are distinguished from accepted reservations. Created fill counts
new sparse insertions across both eliminations; peak fill above the original
entry count is a different statistic and can be smaller. This conservative
logical reservation is not Python heap size, compressed artifact size or
backend LU fill. No new backend LU exists in this experiment; historical LU
fill remains Unavailable. Eta payload remains the unchanged historical
`8*n*(cap-1)` logical bytes; this experiment creates no eta state.

Every trial charges both full numerical producer ledgers, including failed
proof/fallback work and conservative original allowances where phase counts
were absent. Both directional ticket-61 failed gate attempts and the ticket-60
attempts where present are added separately. Inherited terms and new exact
steps are different logical units and are reported separately, not added into
a purported instruction count. The same producer may be charged conservatively
to multiple directional probes; this is not a deduplicated historical runtime.
Historical complete phase timing remains Unavailable; new phase timing cannot
repair it. Earlier gate and reference costs are preserved by pinned authorities.

The actual four-archive preflight uses new per-archive limits of 150,000 records,
512 MiB decoded and 16 MiB per line. A separate 256 MiB decoded limit applies
to the pinned ticket-61 reference capture. Each fresh reference substitution
permits dimension 512, 8,000,000 rational updates, 262,144-bit fractions and
262,144 logical live entries. It verifies the independently generated point
against the actual original equations and recomputes candidate forward and
backward error. Unique rank relies on the pinned ticket-61 independent
maximum-pivot elimination; there is no new offline reference factorization.
Those reference points never enter operational construction or acceptance.
Fresh exact packet substitution independently expands row and variable sides
and checks every claimed status and bound. Trace re-executions are separately
reported offline checking work, not free operational fallbacks. Both checking
implementations share Python integer/Fraction as a trusted dependency.

JSON parsing/serialization, compression, imports, hashing and supervisor work
are outside the logical step metric and inside the enclosing measured process
boundary as specified in the cost ledger. Per-trial checkpoints preserve
completed packets and a begin marker for interrupted work. An interrupted
phase's unmeasured work is Unavailable, never zero. The cost sidecar's own final
write is outside its enclosing measurement. There is one experiment sample,
with no warm-up/repeat timing distribution or complete equivalent lifecycle
cohort. The original v1 preflight failed before any trial due to JSON key-order
normalization in the harness identity comparison. Its original freeze, runner
source, stderr, sampled memory and 2,570,438,458 ns enclosing cost are retained.
The corrected v2 freeze binds those artifacts and adds that failed setup time
to the combined enclosing limit. No trial allowance was consumed or replenished
by that correction; the earlier partial decoding cost is not reported as zero.

## Controls and unresolved obligations

The twelve original decision controls preserve their supplied point bits.
Ticket 63's rational one-third and minimum-subnormal replacements are separate
packets: the original nondyadic binary64 packets remain unproved, while exact
rationals remove that representation obstruction. Added controls retain
misleading primal/stationarity residuals, a fixed variable, one-sided positive
gap, crossed bounds, Unknown/Fixed/Box semantics and singular consistent and
inconsistent constructions. The original degeneracy control has two tied
zero ratios; this static arithmetic check is not a pivot/anti-cycling proof.
Near-singular and graded/permuted controls and actual retained signed,
nonnormal, saddle, rotation, orthogonal, ordered, graded and beyond-64 inputs
retain their separate identities.

Unknown supplies nominal mathematics only. Fixed is conditional on the caller's
source-equality assertion. Even a zero-radius valid Box remains Unsupported
for source confidence: neither exact nominal success nor sampled corners proves
a whole-box LP theorem. Revision/model/mapping bindings must match; private
numerical candidates remain distinct from supported answers and LP conclusions.

No HiGHS/SCIP executable or Python binding is available in the experiment
environment. Pinned external differential evidence is Unavailable. Hard memory,
historical backend fill, historical LPs and generic construction availability
outside this finite corpus remain unresolved. Static packets establish none
of transactional changing-basis publication, rollback/continuation, recovery,
degeneracy progress or basis warm starts. Before adoption, independent breadth,
accuracy, availability and resource challenge, a separate architectural
decision and complete affected-case/lifecycle evidence would still be needed.
That includes the pinned sequential full-refactorization/eta-cap 1/4/8/16 study
with failures, warm-ups, repeats and complete/partial cohorts. No production
breakdown, bindings, integer search, whole-LP benchmark or competitiveness claim
follows here.
