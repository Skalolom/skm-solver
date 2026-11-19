# Ticket 68 construction result

The frozen `bounded-active-set-v1` procedure constructs useful nonzero exact
Optimal and positive Gap witnesses for genuine two-sided-row LPs with variable
bounds. This is a **small vertex-LP experiment**, not a general sparse
constructor or an architectural adoption recommendation. The finite search
prefix, numerical pivot filter and logical storage cap impose real availability
losses. Ticket 70 should measure those limits rather than treating these results
as production readiness.

The [proposal, proof and predeclared limits](bounded-certificate-construction.md)
describe the algorithm. The [v2 freeze](benchmarks/bounded-certificate-construction-v2-frozen.json),
[complete capture](benchmarks/bounded-certificate-construction-v2.json) and
[raw invocation journal](benchmarks/bounded-certificate-construction-v2-journal.jsonl)
contain the source/dependency/executable/platform identities, actual numerical
candidates, original LPs, exact packets, independently worked references,
successful/failed outcomes and costs.

## Frozen outcome

| Outcome | Count | Interpretation |
| --- | ---: | --- |
| Optimal | 13 | Twelve nonzero objective values; one zero fixed-variable payload control |
| Gap | 2 | Positive absolute gap 1/3 in min and max original objective coordinates |
| Inconclusive | 7 | Above-limit valid gap, two infeasible primal hints, near-singularity, lineality, free nonzero cost, search-prefix exhaustion |
| Invalid | 4 | Three unsupported transformation adapters and one missing Box declaration |
| ResourceLimit | 3 | Composed Box storage, shared work, and dimension beyond 64 |
| Public verifier corruptions rejected | 10 | Model/revision/objective/sense, mapping/declaration, bound/gap/confidence, and rebound free-variable stationarity |

There are 29 construction calls and 39 independent verifier calls, including
10 rejections. Every claimed bound is independently checked. Refusals are
checked for **absence of mathematical authority**; the verifier does not turn
an operational refusal into an impossibility theorem.

The principal worked LP minimizes `x+z-w+5` with
`1 <= 3x+z+f <= 6`, free x, z>=0 with no upper bound, f=2, and w<=4 with no
lower bound. Eliminating the lower row gives objective at least
`2/3 + (2/3)z + (4-w)`. At `(x,z,f,w)=(-1/3,0,2,4)` the optimum is 2/3.
The constructed row-lower multiplier is 1/3, z-lower multiplier 2/3,
f-equality multiplier 1/3 and w-upper multiplier 1. The supplied feasible
Gap candidate `(0,0,2,4)` has objective 1 and gap 1/3. Negating cost and offset
proves max optimum -2/3 and interval [-1,-2/3]. This uses nontrivial inequality
multipliers and active variable bounds without a finite box on all variables.

Other controls cover an active upper row, a duplicate row, original-column
permutation, binary64 decimal input bits, one-third and subnormal arithmetic.
The subnormal model has `t<=3t*x<=2t`, c=t and t=2^-1074: the constructor
recovers x=1/3 and objective t/3 from numerical active-set information, without
an imported exact answer. Rounded binary64 1/3 violates the original lower
row by 2^-54, so its Gap request publishes no primal upper bound or gap.

A first numerically acceptable x=1 violates a stronger lower variable bound
by 2^-40. Exact checking discards it, and a second reconstruction succeeds at
`1099511627777/1099511627776`, with both attempts charged. A forged dual with
a one-ulp free-variable objective mismatch fails even after all hashes are
rebound: small stationarity residuals have no finite-bound authority.

The near-singular equality control has exact optimum 1 but refuses numerical
rank. The lineality control has an optimum and no vertex, and refuses.
The eight-variable box has optimum zero, but all first 256 active combinations
are singular. The beyond-64 example refuses before search. None is evidence of
infeasibility or a repaired original basis decline. Scaled, permuted and
fixed-eliminated **adapters** refuse; an explicitly permuted complete original
model is supported. No rounded transformed system is certified as original.

Unknown successes remain nominal/source Unavailable; Fixed is conditional.
Both zero-radius and positive-radius Box declarations retain nominal outcomes
with source Unsupported. No whole-box confidence theorem is supplied.

## Complete operational boundary and costs

| Resource | Frozen capture |
| --- | ---: |
| Shared logical construction steps | 251,159 / 128,000,000 cohort cap |
| Numerical active combinations / numerical solve attempts | 358 / 397 |
| Exact reconstructions | 19, including one discarded candidate |
| Independent verification reservation | 39,000,000 / 64,000,000 steps; full 1M allowance per call, including rejections |
| Construction CLI elapsed | 1.012471333 s |
| Independent CLI elapsed | 1.295665711 s |
| Enclosing operational run | 2.323459667 s, excluding freeze setup/imports and final serialization tail |
| Child / worker RSS high-water | 25,182,208 / 36,962,304 bytes |
| Largest admitted logical reservation | 31,448,576 bytes, below 33,554,432 cap |
| Refused Box reservation | 44,080,640 bytes requested, never allocated as an admitted logical workspace |
| Peak rational operand | 1,076 bits, under the 16,384-bit cap |
| Maximum dense workspace reservation | 144 scalar slots for two elimination matrices |

The empty-Box-coefficient eight-variable fixed-zero control fits the cap;
adding 192 coefficient radii crosses it. This isolates the composed storage
guard, rather than merely exceeding storage for unrelated candidate data.
A ResourceLimit ledger records the requested reservation as a diagnostic; it
is not an assertion that this many bytes were allocated.

Logical steps are bounded arithmetic/comparison/copy/hash/sorting reservations,
not CPU instructions. Phase-end step ledgers are retained; separate numerical,
reconstruction and checking wall times are unavailable within each CLI total.
Candidate numerical solve attempts include singular and nonfinite failures.
Search never imports offline witnesses. There is no retained numerical-engine
fallback, extra exact inverse, free retry, or replenished per-phase allowance.

All 68 raw invocations include startup, parsing, construction/checking and
serialization. Run bookkeeping is in the enclosing total. Backend LU fill is
Unavailable because no backend is invoked; dense construction workspace is a
reservation, not observed sparse fill. Logical payload, artifact bytes and RSS
are distinct. High-water RSS is measured per worker/child, not a hard transient
or aggregate process-tree bound. No hard memory bound is claimed.

The [freeze setup cost](benchmarks/bounded-certificate-construction-v2-freeze-cost.json)
is 0.990163625 s, separately charged. The [post-capture verification](benchmarks/bounded-certificate-construction-v2-verification.json)
is separate new work: 39 independent calls with at most 2M steps each (78M
reserved), zero reconstruction calls. Development/preflight/testing/review and
historical costs are separate from the run; the aggregate development cost and
first-freeze setup time remain Unavailable. This is complete **scoped run**
accounting, not a recovered complete historical/development total.

## Corrections, historical identities and retained architecture

Before any operational capture, independent reviews found a Box-inclusive
storage omission, candidate-storage underreservation, an unbounded verifier
file read and a nonexclusive run-acquisition race. All were corrected before
freezing v1. Review then recommended isolating the Box regression: n=12 already
exceeded the corrected cap even with no coefficient radii. Preserve the
[unexecuted v1 freeze](benchmarks/bounded-certificate-construction-v1-frozen.json)
and its [source snapshot and disposition](benchmarks/bounded-certificate-construction-v1-unexecuted.json).
No trial budget was consumed by v1. V2 changes only the regression fixture and
demonstration cohort plus its evidence version; construction mathematics,
acceptance, declarations and per-request limits are unchanged. All 29 final
successful/failed cases and 10 corruptions were captured under v2.

The new freeze pins every pre-existing benchmark artifact, including tickets
66/67, original counterexamples, negative rounded-third output, discarded
captures and unavailable-cost disclosures. The complete original identity
inventory remains in [ticket 66's disposition inventory](benchmarks/replacement-disposition-v1.json):
110 original requests, 30 additions, 206 declines, directional partners,
basis/RHS/configuration/declaration associations, 21 controls and two singular
refusals. These are retained identities, not absent historical LPs silently
replaced with new examples. None is resolved or reclassified here.

All Rust sources, Cargo files, parent specification and ADRs are pinned
unchanged. The new scripts have no call path from the retained readiness,
changing-basis lifecycle or whole-box code; affected operational source/case
lists are empty in both directions. Thus no retained operational replay is
claimed or required from a semantic correction here. The construction
experiment has its own new LP identities. The v1-to-v2 research fixture changes
are fully replayed by the final cohort. Historical source closures/captures are
preserved; prior complete-cost gaps remain unavailable.

Supported basis answers still require forward (0,1e-10], backward [0,1e-12],
tighter valid limits and original/intermediate-coordinate bounds. Zero backward
is valid, zero forward invalid. Unknown, Fixed and Box authority remain distinct.
No original decline becomes a supported basis answer, and the retained signed
inverse-bound obstruction remains. Operational exact construction would reopen
ADR 0003's exact-certification deferral through a separate maintainer decision;
this experiment adopts neither sparse revised simplex nor eta integration.
Ticket 66, provisional faer, experimental eta cap 8 and blocked LP-engine
planning remain unchanged. No production engine, bindings, integer search or
whole-solver claim is published.

## Reproduction and successor scope

Run `python3 scripts/demonstrate_bounded_certificate.py verify` to check frozen
source/history/dependency identities, invocation associations, reference
conclusions, original-model bounds, corruption rejections and cost conservation.
The checked-in run is immutable: `run` refuses a second attempt. To recapture
on the identical executable/platform, use a separate copy with the v2 frozen
manifest retained and the v2 capture/journal absent. Keep every historical and
unexecuted-v1 artifact; they are part of the identity. Other platforms require
a distinct evidence version/freeze. Dependencies use the inherited macOS
native-library identity routine; no cross-platform timing claim is made.

`python3 -m unittest discover -s scripts -p test_bounded_certificate.py` checks
the public construction and independent verification boundary. The full Python
and Rust validation and both independent reviews are recorded in the
[validation report](benchmarks/bounded-certificate-construction-v2-validation-2026-11-19.md).

The proposal's ticket-70 protocol is the bounded next evaluation, together
with ticket 69. Beyond-64, sparse signed/nonnormal/indefinite/orthogonal,
ordering, grading and fill breadth remain unsupported or unresolved here.
Pinned HiGHS/SCIP differential evidence is Unavailable. Transactional
integration, both directional operational basis obligations and equivalent
full-refactorization/eta lifecycle costs remain separate unresolved gates.
