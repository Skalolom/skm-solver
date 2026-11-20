# Ticket 75: one documented operational LP — frozen investigation

Declared 2026-11-20 10:18:34 UTC, before new source discovery, acquisition,
environment inspection or candidate work. Stop evidence work by 11:18:34 UTC
(3,600 elapsed seconds, including authoring, permission latency and failures).
Publication, existing regression checks and review may follow but cannot reopen
acquisition or solve/check slots. This is separate from ticket 74's closed attempt.

## Selection and success gate

Use application documentation first. Bounded source shortlist: (1) Netlib's
originator descriptions of petroleum/refinery planning; (2) Netlib/originator
descriptions of electric utility planning; (3) Netlib/originator descriptions
of forestry planning. At most these three application families; not restricted
to AFIRO/ADLITTLE/SC50B. Admit at most two complete LP inputs, in source order
within these families, selecting the first documented operational instance
that fits the limits. Retain rejected sources and explicit reasons. No new
synthetic or teaching instance substitutes for an application.

Success requires one documented operational application, complete original
inputs, independently audited nominal import, pinned HiGHS and SCIP runs, and
usable independently checked original-coordinate primal/dual candidates from
both. Intended request: approximate numerical Optimal evidence for the supplied
continuous LP, preserving its original sense/offset/bounds. Source confidence,
selection bias and uncovered workload structures must be explicit. A precise
negative result stops this attempt and makes ticket 76 inapplicable; no retry.

## Shared finite allowances

All failed, corrected, discarded and permission-escalated actions consume the
same allowances; no refunds. Stop at any ceiling and preserve partial results.

- Discovery: 12 web calls, at most 4 queries each. Preserve call arguments and
  relevant excerpts/URLs. Service CPU/RSS/bytes are Unavailable.
- Direct acquisition: 16 URL attempts, 60 seconds each, 128 MiB aggregate
  response bytes. Preserve failures and escalated continuations. Saved ticket
  74 wheels and environment may be reused after explicit digest/runtime checks;
  historical setup costs stay in ticket 74, not zeroed or claimed newly measured.
- Environment inspection: 6 subprocesses, at most 30 seconds each.
- Setup/build: one isolated environment, at most 4 subprocess attempts,
  180 seconds each and 600 shared seconds. Pin highspy 1.12.0, PySCIPOpt 6.0.0
  (SCIP 10.0.0 / SoPlex 8.0.0) and NumPy 2.0.2; reuse hash-checked wheels.
- Import: at most 2 application models plus historical AFIRO/ADLITTLE only for
  capture diagnosis; at most 2 imports/audits per application including fixes.
  Each input at most 4 MiB decoded, 2,048 rows, 2,048 columns, 32,768 nonzeros.
  Freeze decimal-to-nearest-even binary64 bits, defaults, names, ordering and
  coordinate maps. Independent audit must cover mathematics, not only hashes.
  Explicitly reject unsupported syntax; no silent omission or model alteration.
- Reference workers: 8 total (application and historical diagnostic/corrected
  captures share slots); 45 enclosing seconds/worker, 15 solver seconds,
  20,000 LP iterations where supported, one thread, seed 0, presolve off.
  Complete settings, source/input identities, outputs and available basis/start/
  ray data must be captured. Capture corrections consume remaining slots.
- Checking: at most 8 candidate packets/passes; exact dyadic original-coordinate
  arithmetic, at most 10,000,000 charged rational operations, operand ceiling
  65,536 bits. Import/audit/check work shares 240 observed seconds, with 60-second
  subprocess timeout for each invocation. A rejected packet consumes a pass.
  Before any candidates: primal and stationarity absolute tolerance 1e-7,
  sign tolerance 1e-9, primal/formal-dual/reported objective discrepancy tolerance
  1e-6 * max(1, abs(primal), abs(formal dual)); complementarity is reported.
  Check every bound, row, multiplier, stationarity equation, objective sense/
  offset and status obligation without clipping. Exact validity requires zero
  violations/residual/gap, never inferred from numerical acceptance or status.
  Infeasible/unbounded responses without original-model witnesses are missing
  evidence, not successful Optimal requests.
- Encoding/storage: at most 128 MiB new encoded evidence; at most 16 MiB logical
  numerical payload admitted. Encoding attempts at most 8 and 120 observed
  seconds shared. Separate logical layout estimates, file bytes, observed RSS
  and enforced hard bounds. No demonstrated process-tree memory cap; Unavailable.
- Failures: 12 total unsuccessful discovery/transport/setup/import/solve/check
  actions; preserve all. An irrelevant but successful source fetch is discarded
  work charged to discovery/acquisition, not a failed numerical computation.

The wall allowance is administrative. Specific subprocess/transport limits
must be reported as actually enforced or merely observed. Interactive authoring,
service work, full process-tree/OS dependency costs and CPU/RSS may be Unavailable.
Validation/test fixtures after closure are separate from application evidence.

## Preserved boundaries

All candidates remain untrusted offline evidence; later constructor use must
be explicit and separately costed. No owned constructor, operational solver
change, adoption, bindings, integer search or whole-solver performance claim.
Preserve ticket 73–74 results, parent specification, ADRs, historical files,
combined-comparison-rounded-v1, provisional faer and experimental eta cap 8.
LP-engine planning remains blocked. A positive example only permits ticket 76
to investigate cohort coverage; it does not reactivate tickets 77–80.

Implementation baseline: b7d2ef25b896d269644fc56cd927b76635573d82. Pre-existing
staged/untracked changes are excluded from the implementation commit. The user
confirmed the evidence-pipeline CLI seam for import rejection and candidate
mapping/checking tests; reference-solver internals are outside that seam.
