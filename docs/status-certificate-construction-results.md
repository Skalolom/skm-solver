# Ticket 69: bounded status construction result

The [frozen proposal](status-certificate-construction.md) constructs and
independently verifies original-model LP infeasibility and unboundedness
certificates on a small domain. It does not establish bounded availability for
general sparse LPs. LP-engine planning remains blocked; ticket 66's retained
architecture, provisional faer and experimental eta cap 8 remain unchanged.

The distinct [v1 freeze](benchmarks/status-certificate-construction-v1-frozen.json)
has SHA-256 `77bdac1fa4069e85ac4a3f0d23b216a35fe947162880011a7cc93fae576bb701`.
It pins eight source/proposal files, 52 operational/specification/ADR files,
two authority tickets, 259 historical evidence files, the Python executable,
stdlib/native dependencies and macOS platform. Construction imports neither
ticket 68's constructor nor its results. Both status predicates come from
ticket 67's unchanged corrected checker; verification imports its independent
original-side checker, not producer arithmetic.

## Frozen outcomes and independent references

The [capture](benchmarks/status-certificate-construction-v1.json) and
[durable journal](benchmarks/status-certificate-construction-v1-journal.jsonl)
contain every actual input, public CLI output, error, allowance and association.

| Outcome | Cases | Meaning |
| --- | ---: | --- |
| Infeasible | 12 | Exact Farkas contradiction on original rows/bounds |
| Unbounded | 9 | Constructed exact feasible start and improving recession ray |
| Inconclusive | 5 | No claimed status, including one known unbounded LP beyond search prefix |
| Invalid | 4 | Three unsupported adapters and one malformed Box declaration |
| ResourceLimit | 3 | Work, zero-work and beyond-64 dimension refusals |

For the nontrivial mixed Farkas case, the original row is
`1 <= 3x+z+f <= 6`, with `x<=-1`, `z<=0`, `f=2` and free `w`.
The upper bounds and fixed variable imply row activity <=-1, contradicting its
lower side. The constructed original-side multipliers, ordered as row upper,
row lower, x upper, z upper, f equality, are `(0,1/2,3/2,1/2,1/2)`.
They cancel all coefficients exactly and combine to `0<=-1`. This is not
merely an isolated crossed-bound contradiction. Separate inconsistent
equalities `x=1,x=2` construct free multipliers `(1,-1)`. Crossed row/variable
bounds and an empty contradictory row are additional controls.

For the mixed unbounded case, keep the row, set `z>=0`, leave `x` free, fix
`f=2`, bound `-1<=w<=4`, and minimize `5-z`. The constructed start is
`(4/3,0,2,4)`, giving row activity 6. The constructed ray is
`(-1/3,1,0,0)`: row movement is zero, both finitely bounded coordinates have
zero movement, and objective slope is -1. The fixture's independent reference
uses a different feasible start `(0,0,2,0)`. No start or ray is an operational
input. Exact original max normalization is checked separately.

For `t=2^-1074`, a row `t<=3t*x<=2t` forces `x>0`, contradicting `x<=0`
in the infeasibility case. With another free coordinate `z` and objective
`-t*z`, the ray case constructs start `(1/3,0)` and direction `(0,2^1074)`.
These are exact rational witnesses, including a non-binary64 direction. Decimal
input bits construct `x=3602879701896397/10808639105689190` for the supplied
`0.1/0.3`, rather than substituting mathematical decimal one third. Duplicate
rows, original column reversal, a near-singular equality pair and one-sided,
free, fixed and two-sided finite variable bounds receive independent checks.

Five Inconclusive records remain visible: fixed and finitely bounded variables
with no improving ray; a descent direction without a feasible start; an
attempted Farkas claim for an explicitly feasible LP; and a fifth fixed
coordinate appended to the mixed unbounded model. The latter still has an
explicit start/ray, but exhausts 1,024 shared basic-column attempts. Existence
and bounded operational availability are different claims. Singular or
inconsistent auxiliary systems establish no original LP status. None of these
LP results establishes a MILP status.

All 21 public corruption probes reject. They include stale revision, offset,
sense, confidence and mapping; false scope/status/gap; wrong inequality and
free-equality multiplier signs; a rebound subnormal nonzero Farkas coefficient;
missing/infeasible starts; fixed and finite-bound ray movement; descent that
violates a row; non-improving slope; rebound tiny objective and finite bounds;
an unsupported adapter with rebound hashes; and whole-box authority inflation.
Rebound controls update hashes, forcing mathematical validation rather than
relying solely on stale-identity rejection.

Unknown is nominal/source Unavailable, Fixed is FixedConditional, and Box
success is nominal/source Unsupported. No whole-box theorem or uncertified
objective difference/gap is published. Zero-work refusal is explicitly an
unbound resource diagnostic with no mathematical authority.

## Costs and limitations

The run used 33 constructor and 54 independent-verifier calls, including the
21 rejected corruptions: 87 public calls total. It consumed 11,098,248 charged
constructor steps, 2,112 separately reserved control steps, 4,004 basic-column
attempts (3,728 singular), and 21 final exact checks. Input/hash/formatting
reservations are included in constructor steps and can exceed actual encoding
work. Every failed/singular/discarded candidate shares the same per-request
allowance; start and ray searches never receive separate allowances.

Independent operational verification reserves 54M steps. The enclosing
demonstration took 3.114141916 s, with 1.241455083 s in construction CLIs and
1.808774958 s in independent CLIs. These include startup, control and failed
verification work. The observed child process-lifetime high-water RSS was
25,100,288 bytes; it includes identity/setup child processes, not only solver
work. Peak logical payload reservation was 7,117,872 bytes and peak rational
operand length 1,076 bits. Dense workspace slots are reported separately.
Backend fill, hard instantaneous/process-tree memory and internal phase wall
times are Unavailable; phase logical steps are recorded cumulatively. Logical
payload is not heap, RSS, serialized size or sparse LU fill.

The [setup log](benchmarks/status-certificate-construction-v1-setup-cost.json)
records freeze (0.987514375 s), the enclosing run command (4.107116083 s,
including identity setup), and independent post-run replay (1.002274750 s).
Replay's 54 independent calls reserve another 108M steps, separate from the
54M operational reservation. Tests, reviews and development are separate work;
see [validation](benchmarks/status-certificate-construction-v1-validation-2026-11-19.md).
Aggregate development/historical costs remain Unavailable, not zero. Before
the freeze, source review corrected serialization reservation and failed-launch
accounting. No frozen target correction or failed frozen operational capture
occurred. Failed pre-freeze tests and source limitations remain documented in
validation; inherited failed/unavailable captures remain pinned unchanged.

## Compatibility, reconciliation and next work

This uses ticket 67's corrected publication boundary and makes no changes to
its historical negative rounded-third evidence. All 110 original and 30
additional requests, 206 declines, partners, configuration/declaration/limit
identities and decision controls remain pinned in ticket 66's inventory and
historical files. No new supported basis answers or original decline
resolutions occur. No Rust/Cargo/operational policy changed, so the affected
operational readiness/lifecycle/whole-box replay set is empty. Both directional
forward (0,1e-10], backward [0,1e-12], tighter/zero-limit rules and
original/intermediate enclosures are unchanged. The parent specification and
ADRs are unchanged. Operational use of exact construction would reopen ADR
0003's exact-certification deferral through a separate maintainer decision.

Ticket 70 must reconcile these distinct frozen slices before combining them:

| Boundary | Ticket 68 | Ticket 69 |
| --- | --- | --- |
| Constructed claims | Optimal/Gap | Infeasible/Unbounded |
| Candidate search | Binary64 active sides, then exact reconstruction | Exact auxiliary conic basic columns |
| Domain caps | n=12, rows=24, sides=64 | n=6, rows=12, sides=24 |
| Search caps | 256 active sets, 16 reconstructions | 1,024 attempts shared by all systems |
| Mathematical work | <=2M shared steps | <=2M shared steps plus 64 separate control blocks |
| Mapping/sense | Original only; exact max restoration | Original only; exact max normalization |
| Confidence/gap | Corrected ticket-67 semantics | Same; no gap output for status claims |

The [bounded ticket-70 protocol](status-certificate-construction.md#bounded-ticket-70-reconciliation)
reserves one cohort allowance across both slices, including failures,
feasible-start search, reconstruction and verification. Add <=8,192 control
blocks for its <=128 constructor calls; these cannot replenish mathematical
work. Reconcile serialization, result/packet caps, checking/storage reservations
and original identities before evaluation. Do not silently use a fresh 2M
allowance when trying the second constructor on the same LP.

General signed/nonnormal/indefinite/saddle/orthogonal/rotation, graded, ordered,
fill-producing and beyond-64 construction breadth remains unresolved or
unsupported. Pinned external HiGHS/SCIP differential evidence is Unavailable.
Transactional integration and equivalent full-refactorization/eta lifecycle
costs remain separate unresolved gates. Successor lifecycle/cost work is
inapplicable now. No architecture is adopted and no production engine,
bindings, integer search, whole-LP benchmark or competitiveness claim follows.

Reproduce with `python3 scripts/demonstrate_status_certificate.py verify`.
`freeze` and `run` use exclusive artifact creation: a failed attempt cannot be
overwritten or retried under the same identity. Recapture requires a separate
copy with the same frozen inputs/source/executable/platform, absent capture
and journal, and preservation of all original evidence. A changed platform or
target requires a distinct freeze and affected-case replay.
