# Bounded-row certificate construction — ticket 68

This is a distinct research proposal, `bounded-active-set-v1`, based on ticket
67's corrected gap boundary and ticket 66's retained architecture. It adopts no
architecture. The parent specification, ADRs, provisional faer, experimental eta
cap 8 and blocked LP-engine planning remain unchanged.

## Proposal and finite algorithm

The intended domain remains general sparse LPs. This experiment supports small
original binary64 LPs with two-sided rows, equality rows, free/fixed/one-sided
variables and either objective sense. It needs a full-rank active vertex and a
sign-valid basic dual in the finite search prefix. No finite variable box is
required. LPs with lineality/no vertex, numerical rank loss, search exhaustion,
large dimensions and transformed candidates can refuse. Refusal proves no LP
status. Infeasibility and recession certificates belong to ticket 69.

Expand each original upper side as a*x<=u and lower side as -a*x<=-l;
equalities have free multipliers. Negate the objective and offset for max.
Enumerate combinations of n active sides in original deterministic order, at
most 256 per request. Solve each numerically using partial pivoting, reject
small pivots relative to the largest matrix entry, and test numerical primal
and dual feasibility. Retain candidate active sets ordered by numerical
objective. Reconstruct at most 16 candidates with exact elimination from the
original bits, solving A_I*x=b_I and A_I^T*y=-c. Set other multipliers to zero.
There is no imported rational solution, generating optimum, reference factor
or witness packet in the constructor input. Numerical search is itself the
candidate producer; every unsuccessful combination and reconstruction is
charged. A Gap request additionally supplies a binary64 primal candidate;
its exact supplied bits, not a repaired point, become x. Optimal uses the exact
reconstructed vertex. A wrong hint may leave only a dual bound.

Exact primal feasibility and nonnegative inequality multipliers with
c+G^T*y=0 give U=offset+c*x and L=offset-h*y by weak duality. Equality U=L
proves Optimal; feasible bounds with 0<=U-L<=declared limit prove Gap.
A positive gap is meaningful even when the dual construction happens to be
optimal. Free variables require exact zero stationarity: small residuals
cannot bound their contribution. Max reports [-U,-L] in original objective
coordinates; gap remains U-L. This is a proof of any accepted answer, not a
guarantee the bounded search finds a certificate.

Witness existence for rational vertex LPs, the hand-worked offline references,
and this finite operational procedure are different claims. Candidate rank,
active-set location and binary64 feasibility influence availability, never
accuracy. No numeric residual alone authorizes a bound.

## Predeclared limits and accounting

Per request: 1 MiB complete JSON input, n<=12, <=24 original rows, <=288
supplied row nonzeros, <=64 expanded sides, <=256 numerical combinations,
<=16 exact reconstructions. One shared <=2,000,000 logical-operation allowance
covers input/hash reservations, expansion, numerical search, exact work,
serialization and ticket-67 final checking. Failed/singular/discarded candidates
share it; no fallback/retry replenishes it. Exact values use <=16,384-bit
numerators/denominators; pre-reduction arithmetic temporaries <=32,770 bits.
Two dense n*(n+1) workspaces plus sides/vectors, Box coefficients are conservatively reserved
at 4,112 bytes/scalar, capped at 32 MiB. Dense reconstruction fill is reported
as a reservation; no sparse-backend fill is measured. Logical payload is not
Python heap/process RSS or serialized/compressed size. Finite candidate storage
is 256*(3*n+1) scalar slots for active indices and both numerical vectors. Process high-water RSS is measured by the runner;
hard instantaneous/process-tree memory and backend fill remain Unavailable.

The frozen demonstration permits <=64 construction calls, <=128M combined
construction steps, <=64M independent verification reserved steps, <=120 s
wall time and <=512 MiB observed process high-water RSS. No automatic retry or
overwrite. Development/testing/review work has separate validation accounting;
prior unavailable costs remain unavailable. Offline worked expectations and
independent checks are outside construction budgets, separately timed/charged.

## Bindings, confidence and retained obligations

Bind the complete original model (including objective, sense, offset, all
bounds and revision), full request/declaration, active mapping and normalized
packet. Only Original mapping is supported. Permuting original rows/columns is
supported by supplying that complete original model; no hidden permutation,
scaling or preprocessing adapter is accepted. Max negation is exact binary64
sign negation and independently restored. The verifier traverses original
sides independently of construction and uses IEEE bit decoding.

Unknown is nominal with source confidence Unavailable. Fixed is conditional on
the supplied bits. Box declares radii in ticket-67's format: nominal success
remains source Unsupported even for zero radii. No whole-box authority is
created. Invalid/missing declarations refuse. Inconclusive/Invalid/ResourceLimit
permit no irreversible decision. No basis-answer interface changes: both
directional forward 1e-10/backward 1e-12, tighter valid limits, valid zero
backward/invalid zero forward and original/intermediate-coordinate enclosures
remain required. Zero supported basis answers and zero original declines are
resolved. Exact LP witnesses do not remove the inverse-bound obstruction.

Operational use would reconsider ADR 0003's deferred exact certification and
f64 scope through a separate explicit architectural decision. Sparse revised
simplex and eta-update decisions remain unadopted by this experiment. There
is no production engine, binding, integer search or whole-solver claim.

## Bounded successor evaluation protocol (ticket 70)

Freeze tickets 68 and 69 separately before combining them. Reserve one shared
cohort allowance across numerical generation, search, reconstruction, checking,
failed attempts and fallbacks; do not assign fresh per-phase budgets. Preserve
all 110 original +30 additional requests, 206 declines, 21 controls, two
singular refusals and historical captures by pinned inventory, with their
original direction/configuration/declaration IDs. This experiment changes none.

Add genuine bounded-row cohorts spanning signed bands/paths, nonnormal,
indefinite/saddle/rotation/orthogonal structures, grading, independent ordering,
fill and dimensions beyond 64. Current size/search refusals must remain visible;
do not relabel them as basis answers or certificate successes. Compare each
accepted witness against original-side exact substitution and independently
worked or pinned external references. Preserve misleading residual, nondyadic,
subnormal, degeneracy, near-singular, mapping, confidence and objective-sense
controls. Unsupported adapters refuse. Incorrect claims fail accuracy.

Use source/executable/dependency/platform pins and sequential captures; separate
payload, dense construction fill, backend fill and process memory. Report every
successful/failed/unavailable outcome and full search costs. Negative breadth
is useful evidence for 71–72, not a trigger for another unchanged readiness or
cost cycle. External differential evidence and integrated lifecycle costs remain
unresolved; ticket 70 must not claim those from these small demonstrations.
