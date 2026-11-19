# Bounded status construction — ticket 69

`bounded-status-construction-v1` is a separate research proposal starting from
ticket 67's corrected checker and ticket 66's retained architecture. It imports
neither ticket 68's constructor nor its unfinished results. The intended domain
remains general sparse LPs; the supported experiment is small original binary64
LPs, with no imported feasible points, rays, multipliers or exact answers.

## Finite construction and argument

Decode the original supplied bits. Expand upper sides as a*x<=u and lower
sides as -a*x<=-l. Keep equality multipliers free. For Infeasible, form the
auxiliary conic system G^T*y=0, h^T*y=-1, y>=0, splitting each free equality
multiplier into positive and negative parts. For Unbounded, first construct an
original feasible point: split each free coordinate x=x_plus-x_minus and
introduce a nonnegative slack for every inequality in G*x+s=h. Then construct
a recession direction by the analogous homogeneous system, with c*d=-1 for
minimization and -c*d=-1 for maximization. Equalities have no slack. An offset
does not affect a ray. Both start and ray are required.

Each auxiliary problem is E*z=b, z>=0. Exact Gauss–Jordan elimination detects
inconsistent equations and retains a full row rank system. Enumerate basic
column sets in deterministic lexicographic order, reconstruct each square
system exactly, and accept only nonnegative solutions. If a nonnegative
solution exists, one with independent support exists: any dependent support
can be reduced along a null direction until a component vanishes. Extend that
support to a row-rank-sized basis using zero coefficients. This rational
existence argument does not guarantee a basis lies in the finite search
prefix or fits the bit/work/storage limits. Singular candidates, inconsistent
auxiliary equations and search exhaustion prove no original LP status.

Map split coordinates and free multipliers back exactly; final checking uses
the original model and ticket 67's status predicates. Nonnegative inequality
multipliers, exactly zero combined coefficients and negative combined RHS
prove infeasibility by contradiction. A feasible start and feasible recession
ray with strictly improving objective prove LP unboundedness. A ray alone,
small residual, singular solve, failed search or failed feasible-start
construction proves neither status. No LP certificate proves a MILP status.

Only the complete Original model is accepted. Original row/column permutations
are new model inputs, not transformation adapters. Scaled, permuted,
fixed-eliminated and other adapter declarations refuse. Min/max normalization
is exact sign negation of the original objective and offset, independently
checked by the verifier. Full original model/objective/bounds/revision and
request/confidence/mapping identities bind the certificate and public result.
Crossed bounds remain mathematical contradictions rather than malformed input.

## Predeclared finite limits

Per request: 1 MiB input; 6 variables, 12 rows, 72 row nonzeros, 24 expanded
sides; 1,024 total basic-column attempts across all auxiliary systems, at most
three rank reductions. One shared allowance <=2,000,000 logical steps covers
decoding, search, elimination, reconstruction, mapping, final checking and
serialization. There is no numerical candidate phase or external solver:
candidate generation and reconstruction are both exact and fully charged.
Failed, singular, discarded and fallback work consumes the same allowance;
there is no fallback or automatic retry. A caller may lower the allowance to
zero. Exhaustion clears all certificate authority.
If exhaustion occurs before hashing (including zero work), the refusal has no
model/request binding; verification labels that diagnostic Unavailable/None,
never a model status. The run journal still associates its actual input.
Before conversion/hash work, conservatively reserve 327,684 logical steps for
all encoding/formatting blocks (12 input, 8 packet and 4 result envelopes).
Packet/result limits are 512 KiB/1 MiB; the final result envelope includes
ledger/error fields. These charged reservations can exceed actual encoding
work. Failed reservations perform no input/witness encoding or hashing. This also covers
the inherited checker's encodings when its own later reservation exhausts.
Separately reserve 64 control steps per constructor call (4 KiB envelope in
64-byte blocks), including emission of a zero-work refusal. This finite control
allowance cannot fund or replenish search/checking. Report it separately from
the caller's mathematical-work ledger; all CLI/control wall time is measured.

Rational numerator/denominator limits are 16,384 bits; arithmetic temporaries
before reduction are bounded by 32,770 bits. Reserve <=32 MiB logical payload
at 4,112 bytes per rational scalar, including expanded rows, auxiliary and
elimination workspaces, split vectors, Box declarations and final checker live
storage. Dense fill is a scalar-slot reservation, not sparse LU fill or Python
heap. Backend fill and hard instantaneous/process-tree memory are Unavailable.
Report process high-water RSS separately, with platform units.

The frozen demonstration allows <=64 construction calls, <=128M construction
steps, <=128 public calls, <=64M independent checking reserved steps, <=120 s
and <=4,096 constructor control reserved steps,
enclosing wall time, <=512 MiB observed child high-water RSS and zero retries.
Every invocation records actual input, stdout, stderr, allowance and elapsed
time in an exclusive append-only attempt journal. Persist the input and allowance
before each launch, including a failed launch's terminal error and reserved work.
A failed capture is retained
and cannot acquire a fresh allowance. Offline references, freezing, tests,
verification and reviews are separate work; unavailable development and
historical aggregates remain explicitly Unavailable.

## Acceptance and preserved boundary

Any incorrect claimed status fails accuracy regardless of availability.
Demonstrate nontrivial signed Farkas combinations and nonzero feasible starts
and rays on two-sided rows and mixed free/fixed/one-sided variables, including
nondyadic/subnormal bits and inconsistent equalities/crossed bounds. Independently
verify original sides through a public verifier importing no constructor or
producer arithmetic. Rebound sign/residual/start/ray/bound/objective/mapping,
revision and confidence corruptions must reject. Unsupported size, storage,
search and work cases remain visible refusals; finite breadth is not general
sparse availability. No uncertified objective difference or gap is published.

Unknown has nominal authority only (source Unavailable); Fixed is conditional
on supplied bits; Box success is nominal/source Unsupported, even for zero
radii. No whole-box theorem, irreversible node action or integer status follows.
The basis interface is unchanged: both directions retain forward (0,1e-10],
backward [0,1e-12], tighter valid limits, valid zero backward/invalid zero
forward, and original/intermediate-coordinate bounds. No original decline is
resolved by a rational LP certificate.

All 110 original and 30 additional request identities, 206 declines, partners,
configuration/declaration/limit identities, controls and failed captures remain
pinned through ticket 66's inventory and historical artifacts. No Rust or
operational policy changes, so affected operational readiness/lifecycle/whole-box
replay is empty. Parent spec, ADRs and historical evidence stay unchanged.
Operational exact construction would conflict with ADR 0003's deferred exact
certification and needs a separate maintainer architectural decision. Provisional
faer and experimental eta cap 8 remain; planning is blocked, successor lifecycle
and cost work inapplicable. No engine, bindings, integer search or whole-LP
benchmark is authorized by this experiment.

## Bounded ticket-70 reconciliation

Freeze 68 and 69 as distinct targets. Before a combined cohort, reconcile status
and confidence rules, model/request identities, min/max restoration, supported
adapters, bit/storage/work limits and independent verification. Reserve one
cohort allowance, debiting every constructor, failed candidate, feasible-start
search, reconstruction and check; sequential attempts at 68 then 69 must not
replenish it. Retain old freezes and replay all affected inputs after any change.

Use <=64 new LPs, <=128 constructor calls, <=256 independent public calls,
<=256M total constructor steps, <=256M independent reserved steps, <=300 s and
<=512 MiB observed child high-water RSS, zero retries. Challenge signed paths,
bands, nonnormal, saddle/indefinite, orthogonal/rotation, graded, independently
ordered and fill-producing families and dimensions beyond 64. Current size and
search refusals stay refusals. Preserve original 110+30/206 identities distinctly
from new LPs, every control and original negative/cost-unavailable evidence.
Require original-bit references and public corruptions; pinned HiGHS/SCIP
differential evidence remains Unavailable here. Report successes, failures,
unsupported paths, phase/total work, logical payload, fill and process memory
separately. This protocol supplies finite evidence to 71–72; it does not grant
adoption or trigger an unchanged operational lifecycle/cost cycle.
