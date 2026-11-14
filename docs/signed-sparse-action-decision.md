# Resolve signed certification — ticket 52

**No general successor is justified.** Keep explicit opt-in
`combined-comparison-rounded-v1`, provisional faer 0.24.4, experimental eta cap 8,
and the blocked LP-engine planning gate. The new bounded research experiment
improves the actual natural n129 counterexample, but resolves **zero of the 206
accurate full-union declines retained by ticket 51**. Those 206 identities and
all prior successes/failures remain intact. No readiness/lifecycle integration,
backend replacement, supported-domain revision or certification-interface change
is adopted.

## Starting point and material difference

Start at ticket 51 commit `c7ccdf8286f0653444bc250affabaf99eb384c75`, its
[verified non-adoption assessment](lp-planning-permission-reassessment.md) and
[integrated inventory](benchmarks/planning-reassessment-inventory-v1.json).
The [parent specification](../.scratch/sparse-milp-solver/spec.md) and
[ADR 0003](adr/0003-use-sparse-revised-simplex.md) still require general sparse
dual revised simplex. Restricted comparison readiness is not that breadth.

The distinct experiment is **`sparse-polynomial-signed-action-v1`**, study
**`signed-sparse-action-study-v1`**. Its research union is
**`combined-comparison-rounded-energy-ordered-lu-defect-sparse-action-v1`**:
preserve the preceding full research union, then add new certified candidates.
For the independent ticket-47 cohort, previous support means that challenge's
LU-defect result; no absent baseline/energy/ordering experiment is invented.
It is not an operational policy or a reusable basis session.

Absolute comparison discards coefficient signs. Interval elimination repeats
uncertainty along dependent elimination paths. Energy needs coercivity; ordering
cannot manufacture it. The LU-defect proof retains signs in `PA-LU`, then
absolute triangular inverse-action majorants can amplify cancellation and graded
residual enclosures. This experiment instead retains signed entries throughout
sparse matrix-polynomial proposal construction, signed original-system defect
dots and signed preconditioned residual dots. No symmetry or energy assumption
enters its sufficient theorem.

The approximate-inverse argument itself is established: see
[Rump, Verification methods, theorem 10.2](https://www.tuhh.de/ti3/rump/intlab/ActaNumerica2010.pdf).
This is not a claim of a new mathematical theorem. Historical
[signed-schulz-v1](bounded-signed-accuracy.md) already used a dense version at
n≤64 with a scalar product-of-norms residual bound. The material experiment here
is a **fixed sparse representation with dropping at every product**, connected
systems beyond a block boundary, and signed residual action/componentwise
bounds. Increasing a dense dimension cap is not the justification. Historical
[sparse-block32-neumann-v1](sparse-signed-accuracy.md) refused connected components
above 32; 32 here limits entries per row, not component size. All historical
policies, zero-RHS failures, exclusions and captures keep their original identities.

## Sufficient theorem and complete candidate-to-acceptance path

Let `C=A` for Normal and `C=A^T` for Transpose, using the **original supplied
binary64 bits as exact real coefficients**. Let `x` be the untrusted retained
binary64 candidate, `r=b-Cx`, and `R` any square finite point binary64 matrix.
Compute outward nonnegative enclosures

```
D >= |I-RC|, d >= D*1, q >= max(d), t >= |Rr|.
```

If `q<1`, `RC` is nonsingular by its Neumann series, hence so are `C` and `R`.
For `e=C^-1 b-x`, `(I-(I-RC))e=Rr`, so

```
||e||inf <= beta = max(t)/(1-q)
|e| <= t + d*beta = v                    (componentwise).
```

The implementation streams each row of the outward signed defect to obtain `d`;
it need not retain a dense `D`. The second inequality follows by substituting the
first into `e=Rr+(I-RC)e`. It is in original coordinates, not an error estimate in
normalized or equilibrated coordinates. The final sufficient acceptance bounds are

```
forward <= max(v) / max(1, ||x||inf-max(v))
backward <= ||b-Cx||inf / (||C||inf*||x||inf+||b||inf).
```

Numerators round up, denominators down. Residual zero permits backward zero even
when its denominator is zero. A zero denominator with positive residual refuses.
A successful contraction above either requested accuracy bound is Rejected;
missing candidates, invalid inputs, unproved contraction, overflow or exhausted
work are Unsupported. Refusal does not assert singularity or inaccuracy.

The computational domain is finite unique-index square sparse rows, dimensions
1–512, matching finite vectors, Normal/Transpose, forward limits `(0,1e-10]` and
backward limits `[0,1e-12]`. All tighter valid caller limits bind, including valid
zero backward and invalid zero forward. The theorem imposes no band, symmetry,
normality, ordering or diagonal-dominance condition. **Computational eligibility
is not promised proof availability** on arbitrary matrices in that domain.

`R` is an untrusted proposal: seed a sparse transpose with point values
`(C_ji/row_norm)/column_norm`. Exactly eight passes form

```
H = drop32(CR)
R = drop32(R(2I-H)).
```

`drop32` retains the largest 32 magnitudes in each row (coordinate-index tie
break); zeros can be removed. The intermediate `2I-H` has at most 33 entries
per row. Every accumulator holds at most `n` entries. Dropping and binary64
rounding may destroy convergence; only the final outward original-bit check can
prove anything. There is no convergence search, fixture exception, inverse
column probing, factor solve, or exact arithmetic in this module. Arithmetic
spent constructing `R` is explicit proof-proposal work, not a free numerical solve.

[The certifier](../scripts/signed_sparse_action.py) uses IEEE binary64 nearest
arithmetic with gradual underflow, correctly rounded elementary operations and
adjacent `nextafter`. Nontrivial products and interval sums widen outward;
exact zero/unit/sign and opposite point cancellation identities are preserved.
Subnormal products are enclosed by adjacent subnormal values; nonfinite bounds
refuse. No fast-math/reassociation is assumed. Neither normal nor transpose
uses coefficient scaling or an answer-coordinate transform: transpose constructs
its own exact directed sparse view and independently proposed `R`. No permutation
mapping or multiplication by a global worst coordinate scale is hidden.

For actual `band-n129-natural`, Normal operation 25 and Transpose operation 28,
the recorder consumes ticket 47's supplied coefficients, arbitrary RHS bits and
one already computed binary64 candidate. No regenerated family or generating
vector supplies the answer. Both final contractions are approximately `0.0559861`;
original-coordinate relative bounds are about `7.91e-16 / 8.68e-16`. Independent
original-system rational elimination/substitution and exact `RC`/`Rr` checks
validate both bounds and requested accuracy. These actual nominal requests were
previously declined. Tighter `1e-14/1e-14` requests also succeed; the same
rounded candidates under zero-backward limits are Rejected/inaccurate. The
independently permuted n129 system also succeeds. This is the complete bounded
numerical-candidate-to-acceptance path and an explicit limit-specific refusal,
not merely a small-residual or family-label argument.

## Actual retained inputs, unsuccessful evidence and decision

The [recorder](../scripts/run_signed_sparse_action.py) verifies ticket 51's
source/predecessor/publication hashes and ticket 47's compressed archive identity.
It decodes all **2,908 retained request/control records plus 90 independent
request records** from those historical archives. Original keys/directions,
configurations, declarations, supplied bits and candidates are unchanged.
Each record publishes the inherited supplied-input identity, separate matrix,
RHS and candidate hashes, previous proof identity, new full proposal/refusal,
complete work, reference classification and independent point/bound checks.
Full supplied bits remain in the immutable linked predecessor captures; these
hashes refer to those actual records rather than replacement generated examples.

The [new capture](benchmarks/signed-sparse-action-v1-2026-11-14.jsonl.xz) and
[inventory](benchmarks/signed-sparse-action-inventory-v1.json) retain every outcome.
The 206-element decline inventory is partitioned into resolved and remaining
lists **using the entire historical identity records verbatim**; resolved is
empty and remaining contains all 206. Repeated accuracy-limit requests are not
counted as distinct matrices.

| Cohort | Supported/accurate | Rejected/inaccurate | Unsupported/accurate | Unsupported/inaccurate | No candidate / indeterminate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Retained 2,908 | 418 | 0 | 2,067 | 177 | 246 |
| Independent 90 | 16 | 8 | 38 | 16 | 12 |

All **442 completed bound vectors** pass independent checks, with zero inaccurate
support and zero invalid bounds. Standalone proposal coverage is much worse than
the prior union and must not replace it. The extended research union adds **10
independent-cohort requests**, **zero retained-cohort requests**, and loses none.
The 246 absent retained candidates remain 80 representable exact points, 38 exact
points outside binary64 and 128 singular systems. The independent cohort has six
singular/unavailable and six dimension-513/indeterminate cases. Exact range
overflow does not establish impossible approximate representability; ticket 51's
finer distinctions are preserved, not reclassified by this experiment.

| Decisive actual input | Outcome and obstruction |
| --- | --- |
| Natural/permuted n129 width-2 band | Both directions supported at nominal/tighter limits. Signed defect cancellation survives bounded sparse construction. Ordering changes rounding/ties, not the sufficient theorem. Zero-backward requests reject their nonzero exact residuals. |
| Retained independently permuted width-3 n128 | Both budget-0 directions refuse contraction, `q≈1.61791`, after 9,837,218 charged terms (ceiling 16,710,144). The row-32 truncation/finite polynomial fails to approximate its signed inverse sufficiently. Previous LU successes stay supported in the union. |
| Retained nonnormal n96 | Budget-0 Normal/Transpose exhaust 4,742,912-term ceilings at 4,742,908 / 4,742,907 spent terms. Signed proposal fill/drop work, rather than an observed invalid final bound, is decisive; no new contraction is claimed. Prior LU support remains in the union. |
| Original-coordinate graded width-1 n256 | Both budget-3 directions, including original-206 operations 1/3/5/7, refuse: `q≈1.000002 / 1.116279`, despite accurate retained candidates. Global point normalization and finite sparse polynomial cannot resolve widely separated coordinate scales. No overflow implies no success theorem. |
| Original-coordinate graded width-1 n512 | Both budget-3 directions, including original-206 operations 1/3/5/7, hit the 20,000,000-term ceiling before a certificate. No contraction or new bound is claimed; this is a resource refusal, not demonstrated inaccuracy or singularity. Earlier LU original-coordinate amplification counterexamples remain untouched. |
| Fill-producing grids n81/n144 | All independent requests hit the complete-operation ceiling, retaining partial products/drops/counters. There is no final contraction evidence. Retained star n64 budget-0 directions also exhaust 2,113,280-term ceilings after 2,112,788 terms and 4,479 dropped entries. Historical fill refusals remain in the full retained corpus. Supplied sparsity, proposal fill and unavailable backend LU fill are separate quantities. |
| Tiny/subnormal n3 | Accurate nominal candidates refuse nonfinite seed arithmetic; inverse magnitudes cannot be represented by this proposal. Guarded existing transformations are unchanged. |

Identity clarification: historical ticket-47/51 prose labels n512 operations
1/5 as accurate at budget 0. The actual archived records classify budget-0
operations 1/3/5/7 as Inaccurate; the corresponding **budget-3** operations are
Accurate and belong to the preserved 206 declines. Budget-0 even operations are
Accurate but already supported by the preceding union. This report uses actual
case/budget/op/hash records as authority and leaves historical prose/captures
unchanged. Both budgets encounter the same new matrix-contraction/resource
obstruction; no original decline is replaced or erased.

These outcomes do not prove that no possible sparse signed verifier can work.
They prove that **this fully specified bounded candidate is not a materially
justified general successor**: no original-206 exclusion is resolved, and
coordinate-separated systems and the finite sparse inverse representation remain
concrete obstacles. Larger term/fill caps would be a new experiment, not evidence
that these mathematical restrictions disappear.

## Complete-operation resource contract

For `n` and supplied `m=nnz`, define `F=n*min(n,32)`. A fresh attempt has

```
T = min(20,000,000, 128*(n+1)*(m+n)) logical charged terms
S = 4*m + 12*F + 64*n + 64 logical scalar/index slots.
```

Validation, directed copies, point norm/seed arithmetic, all 16 matrix products,
sorting/pruning, final original residual/defect/action, normalization and checking
share one `T` counter. Charge checks precede arithmetic/insertions; partial
failures keep their spent work. Sorting reserves `k*(bit_length(k)+3)+1` logical
terms. Each sparse multiply accumulation reserves eight logical terms, each
interval defect accumulation sixteen. These are specified weighted logical
operation units, not CPU instructions or elapsed-time predictions. Bounded
loops and row/dimension caps also bound validation and exceptional exits.

The three simultaneous sparse product/proposal buffers have at most `F` entries
each, plus at most `n` intermediate diagonal entries. Construction may initially
hold a transposed seed with `m` entries. The `4*m` slot allowance covers the
directed input plus initial transpose, excluding the caller's already supplied
input. Each row accumulator/sort has at most `n` entries. `12*F+64*n+64` covers
simultaneous sparse buffers, sorting copies, interval rows and vectors, with
slack. Scalar/index slots exclude Python object/container/allocator overhead,
caller data and recorder serialization. `8*S` is an eight-byte payload ceiling,
not process memory. No backend LU storage or process RSS is inferred from it.

For retained requests the combined proof ledger adds new spent terms/ceiling to
the inherited **whole prior union** ledger; ordering counts are already cumulative
and are not reset. Combined payload conservatively sums inherited proof payload
and `8*S`, including failed/fallback work. For independent requests the entire
prior numerical/proof driver reservation is charged before adding new work.
Parent operational numerical kernels are bounded by their inherited raw-solve
contract, not converted into fictitious scalar proof terms. Original numerical
transformations and checking retain ticket 51's pinned complete-operation limits.
The new proof adds exact-direction copies and outward original-coordinate checks
only; it adds no lossy coefficient/RHS/answer transformation.

At most three **shared** corrections and one fresh numerical attempt remain.
Each actual retained request is checked against its own `budget+4≤7` operational
raw limit or, following zero-LU/raw initialization refusal, `budget+2≤5`
diagnostic limit; corrections cannot exceed the actual 0/3 budget. Controls add
zero. Independent historical drivers retain one bounded numerical attempt and
no corrections. This experiment adds **zero raw solves, zero fresh attempts,
zero corrections and no fallback/retry allowance**. Polynomial construction is
charged in addition to, never hidden in, those numerical counts.

There are 1,957 retained and 36 independent term-limit refusals; 283 retained
and 12 independent completed noncontractions. The maxima are 20,000,000 new spent terms, 235,576 new logical slots,
43,082,481 combined spent/prior-reserved terms, a 47,273,536 combined ceiling,
and a 4,941,968-byte conservative combined payload ceiling. Maxima may come
from different requests. The inventory records every counter, including invalid limits, absent candidates and tiny
failures. Offline rational references, reference caches, transcript decoding and
serialization are evidence costs outside the proposed online proof. No exact
reference, exhaustive probe or offline cache authorizes operational acceptance.

## Accuracy, confidence and architectural next decision

Nominal forward **1e-10**, backward **1e-12** and tighter caller limits are
unchanged. Unknown source confidence stays **Unavailable**. A nominal proof of
the exact supplied bits gives no whole-source-box guarantee. Existing Fixed,
Invalid and valid-but-Unsupported box distinctions, guarded tiny/subnormal
primary-RHS transformations, strict reversible coefficient/witness/correction
requirements and original-equation transformation-loss enclosures remain as in
ticket 51; no new box, representability or tiny-input promise is inferred.

**Ticket 53 should verify this negative outcome**, including the actual n129
improvement and all 206 unchanged declines, rather than challenge an invented
adoptable successor. No readiness, changing-basis or timing integration cycle is
justified. Preserve [ADR 0008](adr/0008-start-with-eta-basis-updates.md), faer and
eta cap 8 until separate evidence supports changing them.

The concrete next decision is a separate architectural review of the
certification interface while preserving general sparse dual revised simplex as
the default requirement. A candidate proposal could allow distinct validated
original-model primal/dual feasibility and optimality diagnostics without
requiring this particular uniform componentwise basis-inverse certificate for
every internal solve. That would change the reliability argument for pricing,
ratio tests, basis updates, infeasibility/unboundedness decisions and warm starts;
small basis residuals alone cannot justify those decisions. Before adoption it
needs an explicit replacement correctness contract, adversarial original-model
primal/dual and status validation (including both directional basis solves,
coordinate grading, degeneracy and recovery), differential LP evidence, complete
costs and a maintainer-approved ADR. No such replacement contract is implemented
or approved here.

Alternatively restricting support to comparison-dominant or selected ungraded
bands would exclude legitimate general sparse bases and weaken the parent
product target. There is no application evidence here justifying that choice.
It likewise needs a separate explicit domain decision and representative workload
coverage; renaming these refusals NumericalFailure does not satisfy breadth.

## Reproduction and validation

Run ordinary non-optimized binary64 Python from the repository root:

```
python3 -B scripts/run_signed_sparse_action.py /private/tmp/signed-sparse-action.xz
python3 -B scripts/run_signed_sparse_action.py /private/tmp/signed-sparse-action.xz --verify
python3 -B -m unittest discover -s scripts -p test_signed_sparse_action.py -v
cargo check --locked
cargo test --locked
cargo fmt --check
cargo clippy --all-targets --locked
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

`--verify` recomputes every proposal, failure and counter and checks all records,
metadata and the summary with no missing/extra evidence. Exact rational signed
products independently validate the sufficient inequalities; separate rational
original-system elimination and exact substitution validate accuracy and
componentwise bounds, including rejected vectors. Cache reuse is confined to
this offline mathematical evaluator. False action/bounds/acceptance/confidence,
changed/missing/duplicate inputs, both mappings, tighter/zero limits, subnormal
refusals and partial resource failures have seam regressions. Tests use actual
archived n129/grading inputs, not regenerated family examples.

See the [validation record](benchmarks/signed-sparse-action-validation-v1-2026-11-14.txt)
for complete commands/results, source/build identities, review and final integrity.


## Standards

Independent fresh-context review found **0 documented-standard breaches and
0 actionable heuristic smells**. The scripts remain separate from production
solver logic and preserve glossary/ADR conventions. The reviewer checked charge
checks before arithmetic, partial-failure counters, finite sparse buffer bounds,
inherited whole-union work and the absence of added numerical work. Logical
payload slots remain distinct from Python allocator memory/RSS. Separate
binary64, rational proof and original-system reference paths justify their
independence and retained frozen-code duplication. Worst issue: none.

## Spec

Independent fresh-context review found **0 missing/partial requirements,
0 scope-creep findings and 0 incorrect implementations**. The reviewer checked
the theorem, both directional original-coordinate bounds, sparse-Schulz
material differences, complete accounting and negative recommendation. All
2,998 identities and summary/maxima were independently reaggregated; all 206
historical decline identity records remain verbatim. Five focused tests passed,
and retained n128, nonnormal n96 and graded n256/n512 rational checks were
independently recomputed. The historical b0/b3 narrative clarification above
makes the decisive references explicit without changing evidence or verdict.
Worst issue: none.
