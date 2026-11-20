# Ticket 80 — fresh refinery gap investigation

Identity: `ticket-80-refinery-gap-v1-2026-11-20`. This authorization is
separate from closed tickets 75 and 77. Ticket 79 is implemented and its
public CLI demonstration is recorded; no earlier attempt is reopened.

Immutable shared limits: 24 admitted actions, 6 failures, 384 weighted
accounting units, 7,200 seconds from store creation. Each stage has the
single reservation-to-completion timeout in plan.json, including approval
waits, corrections, external commands and receipt completion. All work is
administratively admitted before execution; the controller does not enforce
external process termination. Stop before any further launch on expiry,
failure exhaustion, action/unit ceiling, or required unresolved evidence.
No replenishment or automatic successor. Repeated/corrected/escalated stages
consume new admissions and full charges, and retain earlier outputs.

The 24-action ceiling permits eleven planned stages plus finite corrections;
384 units allow their declared 188 units and bounded corrections. Stage
weights charge setup/validation/review more than reads; they are not time or
mathematical operation measurements. No new solver build or installation is
planned; acquisition/decoder setup, if needed, consumes source/development
admissions before launch. New reference runs require explicit admission to
reference-reuse and remaining allowance, with settings frozen beforehand.

Administrative encoded storage ceiling: 256 MiB of new evidence and captures,
checked before each stage admission. Existing referenced inputs are hashed
and charged as logical dependency bytes rather than copied for free. New
source downloads are limited to 8 objects / 32 MiB combined; no corporate
input reconstruction. Complete repository/build cache memory is Unavailable;
no hard memory or output-byte containment is claimed.

Inventory will freeze reused sources, documents, imports, scripts, settings,
executables and candidate packets and their historical charge records.
An unchanged checked packet may be reused only under verified identity,
input, request, settings and coordinate mapping; new transformed models
require fresh independent audits and new candidates. Saved external answers
are untrusted offline evidence, never free owned construction.

Acceptance frozen before candidates: complete primary-source formulation
relationship, complete original-coordinate LP with explicit decimal/binary64
semantics and mappings, pinned HiGHS/SCIP packets for the same formulation
and request, independent original-row/bound and primal/dual checks without
clipping. Approximate tolerance 1e-7 scaled as in retained checkers; no exact
witness/basis-solve claim follows from numerical agreement. Unsupported
structure or unresolved required relationship closes negative/inconclusive.
The negative branch may retain useful decoding/audit and reuse evidence;
it cannot unlock ticket 81. Tickets 82–86 remain inapplicable.

Preserve historical evidence, deviations, costs, parent spec and ADRs,
operational policy, provisional faer and eta cap 8. LP-engine planning
remains blocked. No constructor/adoption/production/bindings/integer-search
or whole-solver claim is authorized. Authoring and tool work before store
creation is limited to prerequisite/control reading and this declaration;
its precise CPU/memory cost is Unavailable and not hidden in later timings.
