# Alternative certification contract — ticket 59

**Proposal `candidate-original-model-gate-v1` is sound when its checks succeed,
but is rejected as a sufficient general replacement.** It moves authority for
LP conclusions to an independent original-model gate and permits unverified
internal numerical candidates. It does not certify those candidates as basis
answers. A concrete representability obstruction below prevents this particular
binary64 point-witness gate from supplying general availability, even on a
one-variable LP. Ticket 60 should verify this negative result and measure the
specified bounded probes; it should not invent an adopted successor.

This is a proposal and mathematical assessment, not an implementation of an LP
engine, a new operational interface, or an architectural decision. Start from
[ticket 58](lp-engine-planning-permission-retained.md) at commit
`99a65c3eb38ac4318678248338a8d44fc4978f87`. Retain explicit opt-in
`combined-comparison-rounded-v1`, provisional faer 0.24.4, experimental eta cap 8,
and denied LP-engine planning. Operational additions/losses are both zero.
The [experiment inventory](benchmarks/alternative-certification-contract-v1.json)
pins authorities, actual request identities and all 206 original declines.
It is a plan, not a capture of new supported answers or completed experiments.

## What changes in the proposed obligation

The retained interface establishes directional comparison readiness and requires
every supported basis answer to have an original-coordinate forward and backward
bound. The proposed additional private interface would instead let a numerical
worker return a finite vector tagged **Candidate**, with no accuracy promise.
The worker may guide a bounded speculative search. Only an independent gate
over the immutable original LP and a supplied witness packet could authorize a
conclusion. The gate does not use basis factors or a basis-inverse assertion.
Existing **SupportedBasisAnswer** requests remain a separate, unchanged path.

This materially changes which internal computations require certificates; it
does not improve an inverse approximation, raise a cap, or rename an operational
refusal. Comparison loses signs; recursive interval elimination loses dependent
cancellation; energy needs a positive symmetric-part bound; ordering and
equilibration cannot create that property. Point-LU defect checks retain signs
in the defect but lose cancellation in absolute triangular inverse majorants.
Sparse polynomial inverse action keeps signs longer but can fail original-
coordinate contraction or exhaust work/fill limits. This proposal builds none
of these inverse proofs to authorize an LP status. Those historical approaches,
their union, and their unsuccessful evidence retain their distinct identities.

| Boundary | Required evidence | Failure meaning |
| --- | --- | --- |
| Candidate | Valid shape, finite binary64 values, exact model/basis revision and mapping identity, complete charged numerical work. Residuals are diagnostics. | Invalid input, absent candidate, range/transformation failure or budget exhaustion; never a supported answer. |
| SupportedBasisAnswer | Existing directional nonsingularity proof, original-equation enclosures, requested accuracy and separate confidence evidence. | Existing NumericalFailure/Unavailable/Invalid/Unsupported distinctions remain. A candidate can be accurate offline and still declined here. |
| Validated original-model conclusion | An immutable witness packet passes every gate condition below against supplied original bits and original bounds/objective. The gate independently computes its own enclosures. | Invalid packet, disproved condition, inconclusive enclosure, exhausted work or unsupported confidence; the proposed LP termination is NumericalFailure/limit with optional unverified iterate, never a guessed status. |

Successful factorization, an input-generating vector, small residuals, a solver's
own reported bounds, or agreement of two numerical solves do not cross either
certification boundary. Checked basis answers alone also do not certify an LP:
model normalization, feasibility, objective and decision claims need their own
arguments. Conversely, an independently proved LP statement need not assert
anything about the accuracy of the search's basis answers.

## Frozen operational obligations

For `C=B` or `B^T`, finite supplied binary64 bits denote exact real inputs.
Supported answers retain

```
||x_hat - C^-1 b||inf / max(1, ||C^-1 b||inf) <= forward_limit
||b - C x_hat||inf / (||C||inf ||x_hat||inf + ||b||inf) <= backward_limit
```

Zero numerator/denominator has backward value zero. Positive numerator with
zero denominator fails. Forward limits are `(0,1e-10]`; zero forward is invalid.
Backward limits are `[0,1e-12]`; zero backward is valid. All tighter valid caller
limits bind. Every returned componentwise/intermediate error bound must enclose
the original-coordinate error; passing a norm check cannot excuse a false
component bound. Candidate has no such promise and cannot satisfy a request for
SupportedBasisAnswer by relabelling the result.

Unknown source confidence stays Unavailable. Fixed remains a caller assertion,
not a measured property. Box needs a proof over the entire declared original
coefficient/RHS uncertainty box, including structural zeros and transpose radii;
nominal support and sampled corners cannot supply it. Malformed declarations
are Invalid; valid unproved boxes are Unsupported; no nominal answer gives
Unavailable. This proposal supplies **no new Box theorem**, including for LP
statuses. The new gate may report nominal evidence and Fixed-conditional
evidence only; a requested Box claim is Unsupported until separately proved.

Normal numerical scaling is `N=R B D`, `N y=R b`, `x=D y`; transpose is
`N^T y=D b`, `x=R y`. For proof ordering `P B`, normal RHSs use `P` and
transpose answer/error coordinates use `P^T`. Preserve finite reversible
coefficient, witness and correction transforms, and only the existing guarded
primary-RHS rounding with original-equation enclosures. Tiny/subnormal loss is
not permission to flush coefficients, witnesses or corrections to zero.
No operational allowance, confidence meaning or mapping changes in this ticket.

## Original-model gate and sufficient mathematics

Use a proof view of the original two-sided model:

```
minimize c^T x + c0,  G x <= h,  E x = f,  x free.
```

Each finite row upper bound becomes its original row in `G`; a finite lower
bound becomes its negation. Equalities may use `E`. Variable bounds become
signed unit rows. Infinite sides are omitted, never multiplied by zero.
Maximization negates the objective and reverses the reported bounds. Original
row/variable names, objective offset, signs and index maps must be retained.
This proof view uses only copying, exact negation and index mappings, not
subtractions of nearly equal bounds or lossy coefficient scaling. Duplicate
input normalization must preserve exact sums or refuse. Invalid/nonfinite
coefficients and inconsistent input shapes are rejected before search.

The first proposed gate accepts **point binary64** witnesses only. Arithmetic
is binary64 with gradual underflow and verified outward interval operations,
without fast math or reassociation. Finite input points are exact dyadics.
An enclosure proves `a<=0` only if its upper endpoint is `<=0`, proves `a<0`
only if that endpoint is `<0`, and proves `a=0` only if it is `[0,0]`.
Containing zero or being within a tolerance never proves equality. Rounded
multiply/add returning zero is not itself an enclosure. Overflow, unsupported
rounding semantics or nonfinite endpoints make the check inconclusive.

The conditions below are sufficient by direct substitution and weak duality.
They are deliberately stronger than a residual heuristic. The mathematical
background is [Boyd and Vandenberghe, *Convex Optimization*, chapter 5](https://www.seas.ucla.edu/~vandenbe/cvxbook/bv_cvxbook.pdf);
the explicit signs and gate obligations here are derived below, not delegated
to an external solver or a numerical theorem oracle.

**Feasible point.** Prove `G x<=h` and `E x=f` for the actual returned point.
Independently enclose its original objective. This proves existence, including
for fixed/free variables, without any basis inverse. If only configured
primal tolerance `tau_p` is met, report **ToleranceFeasible** with original
violation bounds, not existence of an exactly feasible point.

**Dual bound and optimality.** Supply `lambda>=0`, free `nu`, and prove
`c+G^T lambda+E^T nu=0`. For every feasible `z`,

```
c^T z+c0 = c0-lambda^T G z-nu^T E z
         >= c0-lambda^T h-nu^T f = L.
```

Together with a proved feasible `x` and `U>=c^T x+c0`, this gives `L<=p*<=U`.
Use a downward bound for `L` and an upward bound for `U`. Prove `U-L<=tau_gap`
for **ValidatedGap**, recording both bounds and the explicit absolute gap
tolerance. Claim exact **Optimal** only with zero proved gap. There is no
default invented optimality tolerance: ticket 60 uses zero for exact claims
and records any separate requested nonzero gap. Configured primal/dual
`1e-7` feasibility diagnostics from ADR 0003 remain diagnostics; they are not
substitutes for these equalities. Tighter valid tolerances bind.

A small stationarity residual is insufficient with an unbounded variable:
the omitted term `(c+G^T lambda+E^T nu)^T z` has no finite lower bound.
Finite variable boxes could bound that term by a support-function calculation,
but that is a **different, unimplemented contract**, not an assumption that all
variables have finite bounds. ToleranceFeasible/ToleranceDual diagnostics alone
authorize neither ValidatedGap nor exact Optimal. That proposed stronger status
requirement is an explicit change from tolerance-qualified numerical reporting,
not a retroactive strengthening of retained basis support.

**Infeasible.** Prove `lambda>=0`, `G^T lambda+E^T nu=0`, and
`h^T lambda+f^T nu<0`. Feasibility would imply
`0=lambda^T Gx+nu^T Ex<=lambda^T h+nu^T f<0`, a contradiction.
The strict negative margin must survive outward checking in original units;
tiny residuals or a failed ratio test cannot substitute. A certificate of
infeasibility of a perturbed or tolerance-relaxed model is a different claim.

**Unbounded.** Prove an original feasible point `x0`, a nonzero ray `d` with
`Gd<=0`, `Ed=0`, and `c^T d<0`. Then `x0+t d` is feasible for every `t>=0`
and its objective tends to minus infinity. The negative objective proves the
ray is nonzero. A recession direction alone does not establish primal
feasibility; a dual-infeasibility observation alone is not Unbounded.

These proofs need no strong-duality/existence assumption about the search's
basis and do not require every preceding pivot to be mathematically correct.
They do require a complete witness independent of every heuristic decision.
The gate never concludes Infeasible/Unbounded from an exhausted search.

## Pricing, ratio decisions and changing bases

In an exact standard-form pivot, `B x_B=b-A_N x_N` and `B^T y=c_B` connect
normal/transpose solves to primal basic values and reduced costs
`r_j=c_j-a_j^T y`. A correct improving direction also needs `B p=a_j`.
For minimization with a nonbasic variable at its lower bound, a negative reduced
cost is an improving price; upper-bound signs reverse and free variables need
zero reduced cost for dual feasibility. Every such assertion made as a checked
decision requires an original-coordinate interval excluding the wrong sign.
Supported answer error vectors can enclose dot products, but accuracy norms
alone do not decide nearly zero signs. All variables/bound sides must be
covered before asserting primal or dual feasibility.

A checked ratio test requires enclosures for current slacks and direction
entries, a denominator separated from zero, a step that does not cross any
bound, and a correctly mapped leaving variable. Overlapping ratio intervals
do not establish a unique winner. Degenerate zero steps, tied ratios and zero
reduced costs can remain undecidable within finite accuracy. They require
bounded refinement or a declared speculative decision; no numerical tie-break
is a certificate. In dual revised simplex the corresponding row direction,
dual step and primal leaving-bound signs have the same obligations with their
roles interchanged. No new anti-cycling/convergence theorem is claimed.

Under Candidate, pricing and ratio choices are explicitly **speculative** and
carry no maintained primal/dual feasibility, objective monotonicity, valid LP
bound or progress promise. A wrong pivot may waste work or enter a singular
basis; it must not justify fathoming a search node, removing constraints,
changing original bounds, discarding certificates, or reporting a status.
This is the missing bridge if an implementation still relies on intermediate
decisions for an irrevocable conclusion. The final gate validates complete
status witnesses only; it does not validate the pivot history or promise the
search will find witnesses. Bounded termination with NumericalFailure is part
of the contract, not a claim of general solving availability.

Keep owned original/scaled columns, basis indices/revision, scales/order maps,
factorization revision, eta chain and any directional proof in a transaction.
An accepted retained replacement commits all together after its existing
checks; any rejection leaves the previous usable basis and continuation
unchanged. The proposal must use separate private candidate state: a speculative
column replacement cannot overwrite a certified retained session or inherit
its readiness. Never combine a new matrix with old factors or old proof.
Recovery shares the operation's original numerical allowance and invalidates
all basis-derived candidates on a revision change. Same-basis refactorization
may replace factors/eta only consistently with that exact matrix; it cannot
upgrade candidate confidence. Interrupted/discarded work is still charged.

A basis warm start supplies indices and optional numerical hints, not
feasibility, nonsingularity or status. Validate shape, uniqueness, column
ownership, model revision, bound statuses and mappings; then re-establish any
promised retained readiness. Objective/bound changes invalidate affected dual,
primal and gate evidence even if factors remain reusable. An original-model
gate packet is bound to the full model/objective/bounds/declaration identity,
not just the basis. Results must own immutable snapshots. Ticket 59 proves
none of this lifecycle implementation; its absence remains an adoption blocker.

## Worked positive and decisive negative examples

The following one-variable exact calculations fix the signs and falsify unsafe
shortcuts. All stated inputs are exactly representable binary64.

| Probe | Model and packet | Required outcome |
| --- | --- | --- |
| P | `min x`, `-x<=-1`; `x=1`, `lambda=1`. | Primal feasible, stationarity `1-1=0`, `L=U=1`: exact Optimal. |
| I | `-x<=-1`, `x<=0`; `lambda=(1,1)`. | Stationarity zero, weighted RHS `-1<0`: Infeasible. |
| U | `min -x`, `-x<=0`; `x0=0`, `d=1`. | Feasible start, recession value `-1<=0`, slope `-1<0`: Unbounded. |
| N | `min x`, `3x=1`, `x` free. | Feasible with unique exact optimum `1/3`, but no binary64 point can prove primal equality; this gate must be Unavailable/inconclusive, never Infeasible. |
| F | `0*x<=-2^-40`. | Infeasible with `lambda=1`; a zero candidate's violation is below `1e-7`, which cannot prove feasibility. |
| D | `min 2^-40*x`, `x` free, no rows; proposed dual has no multipliers. | Stationarity is nonzero; the model is Unbounded towards negative x. Treating it as zero within `1e-7` falsely declares an optimum. |

Every finite binary64 point is `p/2^k` for a signed integer `p` and integer
`k>=0` (integers can use `k=0`). `3p=2^k` has no integer solution.
Thus N has **no point witness in the proposed representation**, regardless of
work caps, factor quality, scaling, basis ordering, exact offline reference or
more binary64 retries. Its dual stationarity also needs `nu=-1/3`. For the
nearest candidate `x_hat=float(1/3)`, a rounded product `3*x_hat` equals 1,
but the exact supplied-point residual is `1/2^54`. Its relative forward error
is far below `1e-10` and backward error below `1e-12`: a supported approximate
basis answer is mathematically possible while this LP point gate is unavailable.
Valid zero-backward basis support remains impossible for that particular point.
Rounding the product to equality is a false certificate, not a recovery.

Reproduce these examples with Python's standard library (exact rationals here
are **offline reference work**, never hidden inside the proposed gate):

```python
from fractions import Fraction as Q

x = Q(float(1/3))
r = 1-3*x
assert 3*float(x) == 1.0 and r == Q(1, 2**54)
assert abs(x-Q(1, 3)) < Q(1, 10**10)
assert abs(r)/(3*abs(x)+1) < Q(1, 10**12)
assert 1-1 == 0 and -1*(-1) == 1             # P: stationarity, dual value
assert -1+1 == 0 and -1+0 < 0               # I: Farkas packet
assert -1*0 <= 0 and -1*1 <= 0 and -1*1 < 0 # U: point, ray, slope
eps = Q(1, 2**40)
assert 0 > -eps and eps < Q(1, 10**7)        # F: small violation, infeasible
assert eps > 0 and eps*(-1) < 0             # D: no zero stationarity
print('CONTRACT_EXAMPLES_PASS')
```

This is an evidence-backed rejection of **v1 as a sufficient general
alternative**, not a proof that all original-model validation architectures
fail. Interval existence proofs or rational/expansion witnesses might remove
N, and tolerance-qualified reporting might choose a weaker claim. Each needs
a distinct proposal, accuracy/confidence semantics and resource argument;
none is silently installed here. Operational exact certification would
explicitly reconsider the scope of [ADR 0003](adr/0003-use-sparse-revised-simplex.md)
and the parent specification, which currently defer it. Internal unverified
candidates would also need an explicit decision replacing the present mandatory
basis-support integration assumption before any production use.

## General sparse domain and actual obstructions

The target remains general sparse dual revised simplex, including signed
paths/bands, nonnormal/indefinite and saddle/orthogonal bases, connected
rotations, independent row/column orderings, grading, fill and dimensions beyond
64. The gate theorem assumes none of comparison positivity, coercivity,
symmetry, narrow bandwidth, small blocks or finite variable boxes. Its
**witness availability and numerical-search behavior remain unproved** on
that domain. Replacing one restrictive sufficient proof by frequent gate
unavailability would not satisfy the planning gate.

| Retained actual input | Retained obstruction; proposed experiment interpretation |
| --- | --- |
| Independent `band-n129-natural` ops 25–30 and `band-n129-independent` ops 31–36 | Polynomial nominal/tighter successes already exist; zero-backward failures remain. Test a decision packet, not a renamed research gain. |
| `r1/extension:connected-n128-w3-independent:b0/Revised/chain` and b3 | Cancellation/order-sensitive contraction failure; budget-0 signed contraction about 1.61791. A smaller model residual alone cannot authorize a decision. |
| `r1/energy-nonnormal-n96:b0/Revised/chain` and b3; independent `nonnormal-n73` ops 37–42 | Noncoercive/cancellation and finite proof-work obstruction. No assumption of a positive symmetric part may enter the proposed domain. |
| `r1/extension:connected-n256-w1-graded:b3/Revised/chain` | Accurate actual ops 1/3/5/7 include original 206 declines; contraction about 1.000002 / 1.116279. Preserve original-coordinate bounds. |
| Corresponding `connected-n512-w1-graded:b3` | 20,000,000-term polynomial ceiling and historical LU amplification; b0 inaccurate candidates must remain distinct from b3 accurate ones. |
| `r1/challenge:star-n64:b0` and b3; independent `grid-n81` ops 61–66 and `grid-n144` ops 67–72 | Proof fill/work exhaustion; supplied sparsity, proposal fill and backend LU fill are different quantities. |

The inventory includes **every request** of these named retained sessions and
the listed independent cases, with original identity/direction/limits and
matrix/RHS/candidate hashes. It also retains all 206 original decline records
verbatim, including those outside this smaller probe cohort. Their basis,
RHS, configuration and declaration associations remain in the pinned supplied-
input archives and their identity formula; no regenerated family replaces them.
The complete historical 4,744-record study/challenge and signed saddle,
orthogonal/rotation and other counterexamples remain authoritative negative
evidence, not new tested cases. Untested obligations must say Unavailable.

Reproduce the inventory's input association check from the repository root:

```sh
python3 - <<'PY'
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from run_signed_sparse_action import supplied_inputs
from run_signed_lu_defect import digest
p = json.loads(Path('docs/benchmarks/alternative-certification-contract-v1.json').read_text())
for name, expected in p['authority_sha256'].items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
inputs, declines = supplied_inputs()  # decode retained bits, never generate candidates
index = {(s['cohort'], s['case'], s['op']): s for s in inputs}
assert declines == p['original_declines'] and len(declines) == 206
assert len(p['probe_requests']) == p['probe_request_count'] == 110
assert len({(r['cohort'], r['case'], r['op']) for r in p['probe_requests']}) == 110
assert set(p['probe_case_selectors']) == {r['case'] for r in p['probe_requests']}
for r in p['probe_requests']:
    s = index[r['cohort'], r['case'], r['op']]
    assert s['input_sha256'] == r['input_sha256'] and s['direction'] == r['direction']
    assert list(s['limits']) == r['limits']
    for field in ('matrix', 'rhs', 'candidate'):
        assert digest(s[field]) == r[field+'_sha256']
print('PROPOSAL_INPUT_ASSOCIATIONS_PASS', len(p['probe_requests']), len(declines))
PY
```

This checks pinned data and associations; it neither executes the proposed
gate nor independently repeats ticket 58's mathematical audit. The prior
`python3 scripts/reassess_planning_permission.py --verify` command remains
the complete retained audit, with its original validation record and costs.

## Finite complete-operation contract for ticket 60

Retained operations keep their shared allowances: initialization has zero raw
solves and one numerical LU attempt; initialization/replacement share at most
two proof orderings, 132 checks and 128 passes. Replacement shares one raw
solve and one fresh attempt across failed eta work and fallback. Requests share
at most three corrections, one fresh attempt and `budget+4<=7` raw attempts,
seven guarded mappings, 22 residual/defect passes and 39 coefficient sweeps
(40 with confidence). Confidence adds at most two inverse applications and two
visits per radius entry without numerical solves. Only initialization refusal
with zero LU/raw work permits the separate diagnostic `budget+2<=5` branch.
That branch cannot follow an already spent request. No gate, retry or reference
resets these allowances. Eta payload stays at most `8*n*(cap-1)` bytes.

For the **new offline experiment**, import the already captured candidate bits;
add **zero new numerical solves, factors, corrections or inverse proofs**.
Charge inherited failed/fallback work from each original request or reserve its
entire recorded bound when a phase count is absent; do not report an old
candidate's production as free. Each request has at most one proposed witness
packet and one gate invocation. No packet search, rational reconstruction,
unit-RHS probing, numerical retry or fallback certifier is authorized.

The proposed gate's explicit ceilings, to be implemented/instrumented in ticket
60 before reliance, are:

```
n <= 2048 variables; r <= 8192 canonical rows; z <= 262144 nonzeros
S = n+r+z+1                 # checked integers before dynamic allocation
new logical terms <= 64*S   # shared across proof-view construction and checking
live logical 8-byte slots <= 16*S
canonical stored entries <= z; no matrix-product or inverse fill
```

One logical term is one scalar arithmetic/comparison, index read/write, or
8-byte payload read/write; charge before the operation. Enclosing operations
charge their primitive operations. Copies, finite/limit validation, signs,
normal/transpose products, all residual/objective/margin sums, outward bound
checks and rejected/partial work share the same ledger. The constant preflight
reads only bounded headers; oversized dimensions/checked-integer overflow refuse
before input scans or allocation. Sorted unique sparse input avoids an unbounded
normalization sort. A streaming sparse canonical view and O(n+r) vectors
need no dense matrix. These ceilings are limits, **not a claim that a gate
implementation meeting them exists**; exhaustion must be published. Hashing,
serialization and decoding get separate bounded trace accounting, not free
gate terms. Each serialized packet is capped at 16 MiB; decode each pinned
archive once with a 512 MiB decoded-byte ceiling and at most 20,000 records.
Exceeding either is ResourceLimit, not permission to truncate the corpus.

Combined work is inherited complete numerical/proof/transform/check work plus
this new ledger, even if the gate fails immediately; no maximum-of-phases
accounting. Payload ceilings exclude allocator metadata and backend internal
allocations, so they are not process-memory guarantees. Backend LU can have
quadratic fill and cubic arithmetic; retained bounded call counts do not give
a sparse backend byte/time cap. Record backend fill/bytes as Unavailable when
uninstrumented. Supply separate original/proof/eta payload and process peak RSS
in bytes, successful/failed/discarded counts, total and phase wall nanoseconds,
timer overlap, serialization boundaries and unassigned process time. Use a
600-second worker limit and 1 GiB process-memory limit per probe process;
supervisor limit termination is an explicit incomplete outcome. These proposed
experiment limits do not change retained operational resource semantics.

Exact **offline references** are separate: reconstruct supplied bits as rational
numbers and use independently pivoted rational elimination plus exact
substitution, with the retained n512/four-million-update/262,144-bit limits for
the selected actual bases. Verify LP inequalities/status witnesses directly
over rationals. A reference limit is IndeterminateReference. Separate reference
time/memory/work from numerical/gate time; no rational operation authorizes a
gate claim that binary64 checking could not establish. A different, bounded
reference method must name its enclosure theorem and arithmetic. There is no
operational exhaustive probing or hidden exact checker in v1.

## Bounded ticket-60 protocol and decision criteria

1. Freeze this proposal, inventory, checker/runner sources, executable,
   dependencies/lockfile, arithmetic, representations, limits, mappings and
   declarations before running. Keep the original authority hashes and source
   identity rather than rebasing them to a changed target. Record the actual
   Python/Rust versions and platform; use sequential locked-release builds if
   any retained numerical replay is performed. Pin any optional differential
   solver before use; no unpinned external solver status is a proof authority.
2. Verify N, F and D first using independent exact supplied-point arithmetic.
   N's dyadic obstruction already rejects v1 for general availability; no
   timing study or successor integration is needed to reach that disposition.
   Exercise P/I/U as positive controls; retain every failed enclosure as well
   as exact offline truth. Under this negative branch continue only the finite
   replay/probes below to document the implications, not to seek adoption.
3. Decode the actual inventory records once, verifying matrix/RHS/candidate
   and full input identities. Preserve every configuration and source declaration.
   For each selected basis, pair Normal/Transpose requests by the same matrix,
   configuration, limits and within-direction request order; record both full
   identities. Missing partners or declarations remain Unavailable.
4. Construct a **probe LP**, not a reconstruction of an absent original LP:
   `min b_T^T x`, `B x=b_N`, x free, from those actual paired inputs. Use the
   captured Normal vector as x and the negated Transpose vector as nu. Also
   exchange roles using `B^T`, `b_T`, `b_N`. Freeze the derived original model
   bits and mapping to both historical records. These use actual retained
   obstructions in both directions without generated answers. Any claimed
   Optimal/ValidatedGap must pass the gate's feasibility, transpose pricing
   stationarity and objective check. For singular bases independently classify
   consistency; a singular reference is not automatically infeasible.
5. Use at most twelve additional tiny controls: P/I/U/N/F/D, a duplicate-active-
   row degenerate P, P with an explicit fixed variable, an inconsistent zero
   equality, a near-singular 2x2 equality, a power-of-two graded/permuted P,
   and a minimum-subnormal coefficient variant of N (`3*t*x=t`, t=2^-1074).
   Pin their exact bits/packets before running. The last retains x=1/3 and
   catches coefficient flushing. Direction sign, pricing sign, ratio-zero/tie
   and feasible-start omissions must be tested by packet corruption; a ratio
   failure itself never supplies a status. Do not infer lifecycle correctness
   from these small static probes.
6. Independently verify every supported basis answer and intermediate bound
   used as such under its original forward/backward limits; keep Candidate
   diagnostic accuracy separate. Verify every LP conclusion and failed bound
   against exact supplied-input references. Include corrupt objective/sign,
   transpose mapping, stale revision, omitted bound, false zero equality,
   missing identity, duplicate record and budget-exhaustion controls. If a
   checker accepts any false conclusion or invalid bound, reject on soundness.
7. Publish the exact tested inventory, successful and unsuccessful raw packets,
   references and reproduction command, plus all complete counts/costs. Report
   operational availability, accurate/inaccurate declined candidates,
   nominal versus unsupported source confidence, singular/indeterminate
   references and impossible versus unresolved approximate representability
   separately. N proves **exact point-witness impossibility**, not impossible
   approximate basis accuracy. None of the original 206 declines is erased by
   a successful probe or a changed label.

Passing means zero false conclusions/bounds, honest incomplete/reference
outcomes, correct transaction/mapping evidence where exercised, and complete
charged work. It demonstrates only those recorded claims. Any omitted selected
case fails completeness; a budget breach fails boundedness. No finite number
of positive probes overrides N or establishes general sparse breadth. The
prescribed outcome for v1 is **RejectGeneralReplacement; negative result merits
independent challenge**. The positive proof rules remain useful specifications,
not an adoptable interface. Ticket 60 must not promise a production LP solve or
equivalent full/eta lifecycle cost from these partial probes.

## Unresolved obligations and architectural disposition

The following remain explicitly unresolved: a broadly available, finitely
checked representation for equality/dual/ray witnesses; source-Box LP proofs;
a candidate search with useful success rates on the actual retained signed,
graded, ordered and fill cases; checked or safely speculative pricing/ratio
logic under degeneracy; separate transactional candidate state, recovery and
warm-start implementation; exact work/slot instrumentation and supervised
resource enforcement; and any differential or changing-basis validation.
The LP gate's soundness theorem resolves none of these availability/lifecycle
obligations. A broader witness representation or weaker tolerance-based status
meaning must explicitly list changed guarantees and affected original cases.

No domain narrowing is adopted. Restricting to dyadic feasible optima, all-finite
variable boxes, positive/coercive bases, <=64 dimensions or easy fill would
materially narrow the parent general sparse LP domain and require application
evidence plus a separate architectural decision. Calling every obstruction
NumericalFailure preserves soundness but fails the required availability case.

Retain all 206 identities, historical policies/captures and references,
the parent specification and ADRs unchanged. Any later proposal change needs
a new identity and replay of every affected original basis/RHS/direction/
configuration/declaration and constructed decision model before using its
evidence. Tickets 60–62 can verify, challenge and disposition this negative
proposal; none automatically authorizes adoption. Keep provisional faer,
experimental eta cap 8 and blocked planning, with no production LP-engine
breakdown, bindings, integer search or whole-LP competitiveness benchmark.
