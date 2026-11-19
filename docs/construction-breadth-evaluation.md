# Construction breadth evaluation — ticket 70

This is a bounded research evaluation of separately frozen ticket-68
`bounded-active-set-v1` and ticket-69 `bounded-status-construction-v1`, using
ticket 67's corrected producer/independent checking boundary. Neither
constructor, predecessor freeze nor historical capture is changed. Intended
general sparse LP support is unchanged; small-domain success is not adoption
or permission to narrow that intended domain.

## Reconciled target and budgets

Ticket 68 supports Optimal/Gap, n<=12, rows<=24, sides<=64, 256 numerical active
sets and 16 exact reconstructions; ticket 69 supports Infeasible/Unbounded,
n<=6, rows<=12, sides<=24, 1,024 exact column attempts shared by start/ray
search. Both use original binary64 bits, 16,384-bit rational operands,
32 MiB logical rational payload reservations, Original mapping only and exact
max objective sign restoration. Unknown remains nominal/source Unavailable,
Fixed conditional, Box nominal/source Unsupported. No whole-box theorem follows.

The new `construction-evaluation-v1` boundary accepts a complete model and
one to three predeclared requests, never offline answers or final packets.
It tries those requests in order, stopping at a certified requested status.
Each LP has one <=2M mathematical-work allowance across attempts. Reserve
327,680 logical steps before any input/hash/format work, covering twenty MiB
of aggregate encoding in 64-byte blocks, including ticket 68's encodings
before its own potentially failing charges. This is a conservative reservation,
not actual CPU instructions. Every delegated attempt receives only the
remaining allowance; debit its actual steps without replenishment. Prepay
ticket 69's 64 control blocks from that same allowance. The envelope has a
separate fixed 64-block reporting allowance, which cannot fund construction.
Failing, singular, discarded and classification-fallback work remains charged.

Input <=1 MiB; at most three attempts; final result <=4 MiB. Exact arithmetic
and candidate/fill storage retain each predecessor's limits. Attempts run
sequentially, so live rational payload is bounded by the maximum of the
admitted predecessor reservations, not their sum. Report oversized refused
reservations separately from within-limit reservations. Retained input/results additionally
have bounded serialized envelopes; Python heap/process memory is measured
separately and no hard heap bound is claimed. Zero/tiny allowances can return
an explicitly unbound ResourceLimit diagnostic with no model authority.

An independent evaluator verifier imports no constructor. It binds full
model/request-plan/revision/objective/bounds/confidence/mapping identity,
checks attempt order, allowances, debit conservation, stopping and publication
rules, and delegates original-model mathematics to the independent 68/69
verifiers. Reserve one million checking steps per public verification, shared
across all attempts, including a 262,144-step envelope reservation before
encoding. Input <=8 MiB. Unbound predecessor resource diagnostics carry no
mathematical authority. Unsupported adapters and integer-model fields refuse.
The final status/bounds come only from the selected final attempt, never a
mixture of candidate results. Inconclusive diagnostics authorize no LP/node
decision. Status certificates prove no MILP status.

## Frozen operational cohort

Predeclare <=64 new LP records, <=128 delegated constructor attempts,
<=256 public independent calls, <=256M combined construction/checker steps,
<=256M independent reserved steps, <=16,384 envelope control blocks,
<=300 seconds wall time and <=512 MiB observed worker/child high-water RSS.
One exclusive journal acquires the attempt allowance; record input/script/
allowance before launching, raw stdout/stderr and terminal errors after.
No automatic retry or overwrite. A failure preserves its consumed/reserved
work and requires a distinct future capture identity, not replenishment.

Include representative predecessor LP controls, shared-budget classification
plans and new signed paths/bands, nonnormal, indefinite/saddle, orthogonal/
rotation, graded, independently ordered and fill-producing families. All new
family optimality LPs have genuine two-sided inequality rows and nonzero
objectives; a directly worked feasible point and original-row lower bound
justify their optima offline. Fixed-zero contradictions and rays using an extra
free column equal to minus original column0 have independent existence arguments.
Report the fixed-zero simplification separately from general Farkas breadth.
These offline references are never
operational constructor inputs. Report zero/equality-only/trivial packets
separately from meaningful inequality/variable-bound construction. Include
free/fixed/one-sided variables, positive Gap, degeneracy, nondyadic/subnormal,
near-singular, misleading-residual, max, confidence and mapping controls.
Dimensions 13 and 65 are explicit availability challenges, not promised support.

Any wrong certified original-model claim fails accuracy, independent of
availability. Correct refusals count as unsolved/unsupported, not successes.
Known witness existence outside a finite search prefix is a negative
availability result. No minimum success quota changes after preflight.
Public corruptions challenge both original mathematics and outer budget/
identity associations, including rebound hashes and certificate splicing.

## Archive, retained evidence and correction replay

Before freezing the run, preflight all historical file sizes (<=128 MiB per
file, <=1 GiB total), selected reference JSON decoding (<=96 MiB per archive),
dependency/executable identity, process/time limits and external solver
availability. Record actual encoded/decoded sizes, setup time and RSS. Pin the
preflight and original authority files in the final freeze. Reproduce all four
affected ticket-67 corrected cases through public producer/verifier CLIs;
reject reinjected uncertified gaps. These are separately charged checking
replays, never new construction successes or new LPs.

Retain ticket 66's full request-association and replay-authority inventories:
110 original requests, 30 additional, both directions/partners, all 206
declines, limits/configuration/declaration and archive identities, 21 decision
controls, two singular refusals, 52 public probes and historical failures.
The retained requests contain no general bounded-row LPs to invent; new LPs
remain distinct. Pin every historical artifact without rewriting it.
If operational semantics do not change, affected readiness/lifecycle/whole-box
replay is empty; otherwise enumerate and replay every affected direction and
case before relying on evidence. Preserve each initial freeze and any
changed-target correction with exact affected identities.

Publish total and per-attempt/phase logical work, startup-inclusive elapsed
time, unsuccessful work, numerical solves, exact attempts/reconstructions,
rational bits, logical proof/payload and dense workspace reservations.
Backend LU fill, sparse/eta work (none invoked), process RSS and hard memory
bounds are distinct. Internal phase wall times and complete historical/
development aggregates may be Unavailable, never zero. Offline references,
preflight/freezing/replay/tests/reviews are separate measured or explicitly
unavailable work. Pin external HiGHS/SCIP model/adapter/configuration evidence
if available; otherwise mark it Unavailable, without an unpinned replacement.

## Verdict boundary for ticket 71

Provide ticket 71 with frozen inputs/results, independent original-model
checks, refusals, corruption controls and complete scoped costs. General sparse
breadth, operational basis accuracy and original declines remain unresolved
unless independently demonstrated; exact LP packets are not supported basis
answers. Preserve both directional forward (0,1e-10], backward [0,1e-12],
tighter limits, valid zero backward/invalid zero forward and original/intermediate
enclosures. Preserve Unknown/Fixed/Box authority distinctions.

Exact operational construction would reopen ADR 0003's deferral only through
a separate explicit maintainer decision. Parent specification, ADRs, ticket 66,
provisional faer and experimental eta cap 8 remain unchanged. Planning remains
blocked, successor lifecycle/cost work inapplicable. This is not the later
equivalent full-refactorization/eta-cap study, production integration, bindings,
integer search, whole-LP benchmark or backend/whole-solver competitiveness claim.

## Preserved v1 failure and v2 checking continuation

The initial v1 freeze and its complete source snapshot, preflight, setup log
and failed journal are retained. It completed all 61 LP evaluations and their
independent checks (69 constructor attempts), then one ticket-67 producer call.
The harness failed while adding `result` to a saved replay input that already
contained that field. No producer/checker mathematics failed.

V2 changes only this harness and protocol: project the four correction inputs
to their original model/packet, retaining original saved-input evidence. The
evaluator, independent verifier, cohort, constructors, arithmetic, acceptance,
confidence and all 61 LP inputs/results are byte-for-byte unchanged. V2 imports
those 61 completed results with source-record hashes and independently rechecks
them, then completes the correction and corruption checking. It performs zero
new construction attempts and does not replenish any per-LP/search allowance.

The same combined run limits above cover both freezes. Carry forward all 123
prior invocations, 122,500,000 held mathematical/checker steps, 61M independent
reservations and 5.100302709 s failed enclosing time before new calls. Original
constructor work is counted once, not discarded or repeated. Four added
ticket-67 producer calls reserve 8M steps; all new verification calls share the
remaining independent allowance. Setup/development intervals remain separate.
Prior failed-run worker/child high-water RSS is Unavailable; prior preflight
RSS and new observed RSS remain separate measurements. No retrospective
measurement or complete failed-memory claim is invented.

The four correction inputs are the only changed replay inputs. All61 LP
results receive affected-result rechecking, but zero operational readiness/
lifecycle/whole-box cases are affected. A changed evaluator/cohort/constructor
would require a new affected-search evaluation; this continuation explicitly
verifies their unchanged hashes. This source correction is not architecture
adoption or a new lifecycle/cost cycle.
