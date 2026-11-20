# Ticket 74: distinct application evidence investigation — frozen plan

Declared before any new source search, transport, environment inspection,
reference installation or solving for this attempt, on 2026-11-20. Repository
orientation and reading ticket 73 preceded this declaration. This is a new
evidence investigation, not continuation of ticket 73's rejected design.

## Scope and stop conditions

Screen exactly the three complete previously acquired Netlib models AFIRO,
ADLITTLE and SC50B. Seek primary documentation of their originating use and
justify (or reject) their relevance to general bounded-row LP construction.
No additional models or synthetic substitutes. Target requests are nominal
binary64 continuous minimization, approximate primal/dual Optimal candidates
and available basis information. No claimed exact certificate construction.
An application cohort is established only if originating use, complete
independently checked import, useful independently checked candidates and
pinned HiGHS/SCIP evidence are obtained, with explicit coverage limitations.
If any necessary gate remains missing, return a precise negative result and
make ticket 75 inapplicable for this attempt. No automatic new attempt.

## Shared finite allowances (all failed/discarded work included)

- Investigation: 3,600 seconds from the recorded clock immediately before
  this declaration; stop external research/setup/solves/import/check work at
  that deadline. Documentation, existing tests and independent review follow
  separately and cannot reopen evidence acquisition. Include actual elapsed
  spans; aggregate interactive authoring/review CPU and memory may be Unavailable.
- Source discovery: at most 12 web tool invocations (search/open/find combined,
  at most 4 queries per invocation). Preserve requests, failed results and
  source excerpts/locators; no delegated searches.
- Transport: at most 16 direct URL requests, including failed and escalated
  continuations; 60 seconds/request, 128 MiB total received payload across all
  attempts. Reuse the three saved inputs without charging historical costs as
  new transport. Preserve original ticket 73 logs; do not zero their costs.
- Environment inspection: at most 4 subprocesses, 30 seconds each.
- Reference setup: one isolated environment; highspy==1.12.0 and
  pyscipopt==6.0.0, immutable downloaded artifact hashes and installed dependency
  inventory. At most 4 install/build subprocess attempts total (including
  sandbox failures/escalations), 180 seconds each, shared 600 seconds. Permit
  binary wheel installation or source build within this same allowance;
  absence of preinstalled executables alone is not a stop reason.
- Reference solves: exactly one invocation per admitted model per reference,
  at most 6, 30 enclosing seconds each, 10 solver seconds each, 10,000 LP
  iterations where the API supports it; presolve off, one thread and seed 0
  where supported. A failed invocation consumes its slot. No tuning or reruns
  to improve candidates. Return original-coordinate vectors, status, objective,
  available basis/start/ray, complete settings and generating library identity.
- Import: at most 3 models, one frozen import each, plus one independent
  source-to-model audit each. At most 4 MiB decoded per input, 1,024 rows,
  512 columns, 8,192 matrix entries. Decimal text becomes correctly rounded
  nearest-even binary64; retain bit strings, names/orders, objective/defaults
  and all bounds. Reject unsupported syntax rather than guessing.
- Checking: at most 6 candidate packets; one full original-model arithmetic
  pass each (both exact dyadic residuals and declared numerical tolerances).
  At most 5,000,000 rational arithmetic operations in aggregate; operands
  limited to 65,536 bits. Import/audit/check subprocesses share 180 seconds;
  failed packets and discarded outputs remain charged. Freeze primal and
  stationarity absolute tolerances 1e-7, sign tolerance 1e-9, objective gap
  tolerance 1e-6 * max(1, abs(primal), abs(dual)). These are numerical gates,
  not exact witness authority or claims about source uncertainty.
- Stored new evidence: at most 256 MiB encoded on disk, 128 MiB logical
  model/vector payload admitted before processing. Report raw/encoded and
  logical sizes separately; process RSS observations do not enforce either.
  Hard process-tree memory limit is Unavailable unless actually demonstrated.
- Failure allowance: at most 12 failed external/setup/solve/check actions in
  total, no restoration of budgets after failure. Stop at any shared ceiling.
  Preserve partial results, stdout/stderr, timing, commands/settings, and
  explain deviations; corrective work consumes the same remaining allowance.

## Retained boundaries

All outputs are offline, untrusted candidate information bound to original
inputs and executables. Any later constructor use requires explicit declaration
and separate costing. Published objectives, hashes and solver status strings
are insufficient for validity. Report infeasible/unbounded without requisite
original-coordinate witnesses as unsupported. General ranged rows, free/fixed
or upper-bounded variables, lineality, conditioning/fill, scale and status gaps
cannot be silently excluded from the domain by this screening cohort.

Preserve ticket 73, parent specification, ADRs and historical evidence;
retained policy, provisional faer and eta cap 8 are unchanged. LP-engine
planning stays blocked; no adoption, integration, bindings, integer search or
whole-solver performance claim. Original-chain successors 76–78 stay inapplicable.
