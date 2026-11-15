# Retained contract experiment — ticket 60

**Reject `candidate-original-model-gate-v1` as a general replacement. The
negative result merits independent challenge; LP-engine planning stays blocked.**
The feasible problem `min x; 3*x=1` requires the nondyadic point `1/3`, which
cannot be a finite binary64 witness. This rejects the frozen representation
independently of arithmetic speed, work allowances, basis ordering or residual
size. The experiment introduces no successor, production interface or solver
policy. Keep explicit opt-in `combined-comparison-rounded-v1`, provisional
faer 0.24.4 and experimental eta cap 8.

This is the bounded negative-verification branch specified by
[ticket 59's contract](alternative-certification-contract.md). It is **not a
complete retained-obstruction replay or a successful boundedness demonstration**:
the inherited archive cap prevents 80 requests from being tested, every one of
the other 30 sparse gate probes exhausts its term budget, and hard instantaneous
process-memory enforcement remains unavailable. These are published failures
and unresolved obligations, not evidence of broad availability. No original
refusal is resolved or renamed.

## Frozen identity and reproduction

The [freeze](benchmarks/contract-experiment-frozen-v1.json) precedes the final
run and pins the proposal and contract, original numerical sources/executable,
Cargo lockfile, Python executable/version, Rust version, platform, experiment
sources, arithmetic, mappings, declarations, twelve literal controls and limits.
The numerical executable is identified but never invoked. No external solver
is used; a differential reference is Unavailable. There are zero new numerical
solves, LU attempts, corrections or inverse proofs.

From the repository root, on the frozen platform and Python build:

```sh
python3 scripts/run_contract_experiment.py verify
python3 -m unittest discover -s scripts -p test_contract_experiment.py
```

`verify` independently reconstructs the available supplied bits, checks all
pins and exact inventory coverage, redoes original-system rational elimination
and exact substitution, and checks every reported gate enclosure and status.
It also checks additive inherited costs and recomputes the summary. It does not
trust generating vectors, residual sizes, operational LU factors or historical
accuracy labels. Assertions must be enabled; `-O` is rejected.

For a new capture, review identity changes before running:

```sh
python3 scripts/run_contract_experiment.py freeze
python3 scripts/run_contract_experiment.py run
python3 scripts/run_contract_experiment.py verify
```

`freeze` writes a new freeze file; preserve the published evidence before making
a different experiment. `run` supervises a separate worker. Its memory monitor
needs permission to execute `ps` in environments that restrict process access.
The public evidence-validator seam is implemented in
[scripts/evaluate_contract_experiment.py](../scripts/evaluate_contract_experiment.py).
The [validation record](benchmarks/contract-experiment-validation-v1-2026-11-15.txt)
records checks and both independent reviews. Raw canonical models, supplied
candidate bits, both request identities, packets,
successes, refusals and rational references are in the compressed
[evidence](benchmarks/contract-experiment-v1.json.xz). The
[cost record](benchmarks/contract-experiment-cost-v1.json) and
[attempt trace](benchmarks/contract-experiment-attempts-v1.jsonl) retain run
boundaries and process output. Historical artifacts, parent spec and ADRs are
unchanged. Review base is `bdcf2cac4686686dfa3fc2e995e885e4c10115e7`.

## Exact inventory and availability

All 110 planned request records appear exactly once in `requests`, retaining
cohort, case, operation, direction, matrix/RHS/candidate hashes, full original
input identity and original accuracy limits. All 206 original decline identity
records are retained verbatim in `summary.original_declines`, checked against
the pinned ticket-52 summary and ticket-59 plan; resolved records are empty.
Their full original configuration/declaration associations remain in their
unchanged pinned raw authority. Revalidating those associations is explicitly
Unavailable here, because that authority exceeds the frozen decode limit.

| Actual retained input | Requests | Experiment outcome |
| --- | ---: | --- |
| Natural and independently permuted band n129, ops 25–36 | 12 | Tested supplied bits; 12 gate ResourceLimit |
| Nonnormal n73, ops 37–42 | 6 | Tested supplied bits; 6 gate ResourceLimit |
| Fill grids n81/n144, ops 61–72 | 12 | Tested supplied bits; 12 gate ResourceLimit |
| Star n64, b0/b3 | 16 | Unavailable: raw archive ResourceLimit |
| Nonnormal n96, b0/b3 | 16 | Unavailable: raw archive ResourceLimit |
| Permuted width-3 n128, b0/b3 | 16 | Unavailable: raw archive ResourceLimit |
| Original-coordinate graded n256/n512, b0/b3 | 32 | Unavailable: raw archive ResourceLimit |

The ordering archive has 118,744 physical records. Its bounded reader refuses
at record 20,001 (the single over-limit lookahead), after 14,003,984 decoded
bytes, discarding the entire partial decode. The record cap is 20,000 and byte
cap is 512 MiB; no family filtering, regenerated example, replenished budget or
uncapped decoder supplies the missing requests. This limit conflict in ticket
59's plan is decisive for replay completeness. The independent-input authority
fits: 3,001 records / 7,275,998 decoded bytes. The prior sparse-action evidence
also fits: 3,000 records / 53,404,946 decoded bytes. Each is decoded once per
worker or verification invocation.

The 30 available requests form 15 Normal/Transpose pairs, matched by the same
case, matrix, original caller limits and within-direction order. Each pair
produces both models `min b_T^T x; Bx=b_N` and
`min b_N^T x; B^T x=b_T`, with free variables. The captured normal candidate
is the primal packet; the negated captured transpose candidate is the equality
multiplier. These are constructed **probe LPs**, not reconstructed absent
historical LPs. Sparse transposition, sorted original indices and exact
negation are the only mappings; there is no scaling or new candidate search.

Independent pivoted rational elimination and exact substitution establish 30
unique reference points. Twenty supplied candidates meet their original
forward/backward limits; ten fail the valid zero-backward limit. Approximate
representability is demonstrated by those twenty actual accurate points; it
remains Unresolved for the other ten, without claiming no alternative binary64
point could meet zero backward error. None is an operational supported answer
in this experiment. No singular, outside-binary64 or indeterminate reference
occurs in this available cohort. The exact zero equality and near-singular
controls below exercise different original-model conclusions.

## Candidate-to-decision checks and controls

The gate accepts point binary64 packets only. Exact supplied inputs denote
reals; scalar products and sums produce enclosing intervals using FMA,
TwoSum and `nextafter`. A product near underflow is widened even when its
rounded product/error vanishes. Overflow or a nonfinite enclosure refuses.
Zero equality/stationarity requires `[0,0]`; containing zero, a rounded zero,
or the ADR's `1e-7` diagnostic tolerance is insufficient.

TwoSum supplies an error-free addition with gradual underflow. For products,
FMA's zero error is used as exactness only when the rounded product magnitude
is at least `2^-968`: the product of two 53-bit significands then has no
nonzero error smaller than the minimum subnormal. Products by zero or signed
one are exact. All other small products receive outward neighbors. The exact
offline validator checks every published interval against rational arithmetic;
this finite validation is not a proof of a production interval implementation.

Optimal packets require original primal feasibility, multiplier signs,
transpose stationarity and a zero proved primal/dual gap. Infeasible packets
require the signed Farkas equality and strict negative RHS margin. Unbounded
packets require a feasible start, recession inequalities/equalities and strictly
negative original objective slope. A failed ratio test never establishes a
status. The available equality probe LPs have free variables, so bound ratio
tests are inapplicable; stationarity covers all pricing components. All 30
consume their finite checking allowance before establishing a status, and
remain ResourceLimit. Offline exact packet residuals remain separate evidence.

| Frozen tiny control | Gate outcome | Independent original-model interpretation |
| --- | --- | --- |
| P: `min x; x>=1` | Optimal | `x=lambda=1`, zero gap |
| I: `x>=1; x<=0` | Infeasible | Farkas multipliers `(1,1)` |
| U: `min -x; x>=0` | Unbounded | Feasible start 0, ray 1 |
| N: `min x; 3x=1` | ResourceLimit | Feasible, unique optimum `1/3`; supplied packet not exact |
| F: `0*x<=-2^-40` | Infeasible | Small violation still makes the model infeasible |
| D: `min 2^-40*x`, free x | Unbounded | Small pricing coefficient is strictly positive |
| Duplicate-active-row P | Optimal | Degenerate bound ratios both attain zero |
| P with fixed second variable | Optimal | Explicit fixed-variable equality is checked |
| Inconsistent zero equality | Infeasible | Exact negative Farkas margin |
| Near-singular 2x2 equality | ResourceLimit | Exact supplied primal/dual packet is valid |
| Power-of-two graded/permuted P | ResourceLimit | Exact supplied packet is valid |
| Minimum-subnormal `3*t*x=t` | ResourceLimit | Same nondyadic primal obstruction; no coefficient flushing |

N is not an infeasibility result. Every finite binary64 is a dyadic `p/2^k`,
and `3p=2^k` has no integer solution. The nearest `1/3` has exact residual
`2^-54` although rounded `3*x` equals 1. It meets ordinary approximate basis
accuracy mathematically; this says nothing about an operational support proof.
Its equality multiplier would also need `-1/3`. The subnormal control preserves
this obstruction with the actual minimum-subnormal coefficient bits.

Public validator regressions reject false equality/Optimal claims, changed
objective or omitted bound, stale revision, multiplier/direction sign errors,
missing feasible start, missing/duplicate/changed identities, erased declines,
false totals, undercharged inherited work and changed term/storage budgets.
Published ratio/support/confidence annotations and measured cost records are
validated too: negative/overlapping time, nonzero new numerical work, false
hard-memory claims and mismatched final attempt associations are rejected.
The degeneracy control's exact offline ratio oracle returns **both** zero-step
attaining rows; a positive step or unique-winner assertion is rejected. This
checks evidence, not a pivot implementation or anti-cycling theorem.

## Work, payload and time boundaries

The per-probe limits remain `n<=2048`, `r<=8192`, `z<=262144`,
`S=n+r+z+1`, shared gate terms `<=64*S`, and live logical eight-byte slots
reserved `16*S`. Sparse proof-view construction prepays `8*S` terms, leaving
`56*S` for the gate, including validation, residuals, original transpose pricing,
objectives, margins and failed work. The counter reserves conservative scalar/
index/payload operation blocks **before** executing them; exhaustion does not
consume or execute a block that would cross the limit. This implementation is
intentionally conservative and cannot infer how much a more efficient checker
would need. It is not an independently machine-verified primitive counter.

Gate storage includes the canonical sparse view and O(n+r) vectors. There is
no inverse/matrix-product fill, eta chain or backend factorization in new work.
Source decoding dictionaries and serialization are separate process work;
logical slot ceilings exclude Python allocator metadata and are not RSS bounds.
Every source packet is bounded by 16 MiB and archive decoding has separate byte/
record counts. Backend historical LU fill and bytes remain Unavailable;
supplied nnz, gate stored nnz, logical proof payload and backend fill are not
interchangeable.

Each tested decision probe charges the **sum of both imported complete prior
ledgers plus its new construction/checking ledger**, including prior failed,
discarded, fallback and proof work. Missing historical phase counters retain
their entire recorded allowance rather than being treated as zero. The opposite
direction repeats those complete reservations conservatively; the aggregate
is a reservation for each experiment request, not the historical one-time
execution cost. Every original numerical allowance remains unchanged. The
80 unavailable requests have Unavailable inherited costs, never zero costs or
a successful budget assertion. No complete 110-request cost or full/eta
performance comparison is claimed.

The 42 gate invocations reserve 179,176 construction terms and consume
1,252,304 checking terms, totaling 1,431,480 new terms including failures.
The 30 tested decision requests reserve 1,544,340,462 inherited terms across
both directional producers (with repeated imports charged each time). Their
sum with all new controls/checks is 1,545,771,942 terms; costs for the 80
unavailable requests remain outside this partial total. Maximum gate storage
reservation is 15,376 eight-byte slots (123,008 bytes); maximum supplied/view
nnz is 672. The largest paired inherited logical payload ceiling is 4,168,704
bytes, which is distinct from measured process memory.

The cost record gives integer nanoseconds for sequential decode, basis reference,
gate, exact gate validation and output-write phases, plus unassigned worker
time and the enclosing supervisor time. Unassigned time includes hashing,
canonical construction, pairing, imports and JSON encoding; it is not silently
charged as free gate work. Offline reference work is separate from gate time.
The reused reference implementation bounds dimension at 512, rational updates
at 4,000,000 and fraction size at 262,144 bits; actual rational operation counts
and peak fraction sizes are Unavailable. Its factors are independent of the
numerical factors; every reference point is exactly substituted back.

The supervisor terminates a worker after 600 seconds or an observed resident
set above 1 GiB. RSS is sampled with `ps` every approximately 50 ms, and the
worker reports its OS high-water RSS separately (bytes on macOS; KiB converted
to bytes elsewhere). **Sampling does not enforce an instantaneous 1 GiB memory
cap. That obligation remains Unavailable**, including possible transient
allocations and shared-memory attribution. A changed supervisor or harder
resource guarantee requires a distinct frozen run. Historical numerical RSS
and per-probe historical elapsed times also remain Unavailable.

## Disposition and limits

Zero false conclusions or false published enclosures were found in exercised
packets. Eight tiny packets cross the gate; four tiny and all thirty sparse
packets reach ResourceLimit. Eighty planned inputs are untested. The positive
control rules therefore merit independent mathematical challenge, while v1's
general witness availability is decisively rejected. This is not whole-solver
competitiveness evidence or an architectural adoption recommendation.

Retain supported-basis forward `1e-10`, backward `1e-12`, tighter valid limits,
valid zero backward and invalid zero forward, original-coordinate bounds and
all source-confidence meanings. Unknown remains nominal-only/Unavailable;
Fixed is conditional on the caller assertion; no Box theorem is supplied.
No tiny/scaling/recovery behavior, rollback, continuation, basis revision or
warm-start invariant has changed. Static packet checks establish none of those
lifecycle obligations. General search availability, checked/speculative pivot
integration, transactional candidate state, Box proofs, differential checks,
full retained replay and independently justified complete resource enforcement
remain open. Parent specification, ADRs and all historical evidence are intact.
