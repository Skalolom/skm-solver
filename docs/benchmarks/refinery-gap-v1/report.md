# Ticket 80 — bounded refinery formulation investigation

Reviewed disposition: **negative complete-example result**.
The decoder/GUB conversion is now fully enumerated. The complete relationship
between the distributed variants and the documented formulation remains
unestablished because of one preserved coefficient sign. This is a bounded
failure to establish the required relationship, not a proof of mathematical
inequivalence or an assertion that no future evidence could resolve it.

Identity: `ticket-80-refinery-gap-v1-2026-11-20`; baseline
`06de6de8ee1574265c382daa0c7d6dd1c5a3a88d`. See [declaration](declaration.md),
[immutable plan](plan.json), [inventory](inventory.json),
[source assessment](source-review.md), [sign assessment](sign-assessment.md),
[full mapping audit](mapping-audit.json) and [reference reuse](reference-reuse.json).

## Mathematical evidence

Unmodified Netlib C and Fortran decoders independently expand the retained
compressed STANDGUB bytes. Both validate the archive's checksums. The full
exact-decimal audit matches all 362 row records, 1,184 column coordinates,
3,147 coefficient cells, RHS and bound records, including the objective.
Fortran's documented extra carriage-control blank is the only normalization;
all original output bytes remain retained. The programs share an author, so
this is independent implementation checking, not independent author provenance.

There are 108 group declarations and one ENDX declaration. The other 1,075
columns are ordinary variables; the audit maps every coordinate explicitly.
Each group maps to an explicit equality row with identical RHS and unit
coefficients on exactly its members: 648 memberships in total. Stripping the
marker declarations matches every mathematical field of STANDATA. That screen
is not admitted as the complete refinery formulation.

The complete explicit conversion still has one ordinary coefficient mismatch:
`BP15..T3` / `ZP15T306` is exactly `-1` in STANDGUB and STANDATA and `+1` in
STANDMPS. The original sources and nominal binary64 bits preserve that sign.
Both variants have RHS zero there, so a point satisfying both rows must have
the disputed variable zero. No proof that both feasible sets force this
condition, alternate complete transformation, or authoritative explanation
was found. The failed identity test alone does not establish inequivalence.
See the [primary distribution notes](https://netlib.org/lp/data/readme) and the
retained paper locators in the source assessment.

The originating use is historical refinery production/blending planning.
Paper-era coefficient identity, corporate data, operator identity, dates,
coordinate business units and modification history remain **Unavailable**.
The explicit-conversion lineage is supported; numerical agreement cannot
replace the required complete documented-formulation relationship. No claim
of current workload or application-cohort representativeness is supported.

## Admitted LP and candidates

The admitted nominal LP is the **unchanged STANDMPS** source and original
coordinate import retained under `../refinery-application-v1/investigation/work/`.
Its source SHA-256 is
`93bd6bc6251b7fee0f943e1c69a7b7e836b4b34e4c011c1a871be66a1cb7e00d`;
model SHA-256 is
`7432c43256be25beb2e6f095ccc473118bf9399f88f4bffa1abe4b5222163fa9`.
The complete 467 constraint rows, 1,075 variables, both sides, objective,
minimization/zero offset, defaults, decimal interpretation, binary64 hex,
ordering and name maps are retained. Fresh fixed-field audits independently
check each original value against its nearest-even binary64 rounding cell.
These audits preserve exact decimal source interpretation separately from
nominal binary64 arithmetic. No new operational importer or solver was built.

Pinned HiGHS 1.12.0 and SCIP 10.0.0 / SoPlex 8.0.0 / PySCIPOpt 6.0.0 packets
from ticket 77 are reused after identity checks against frozen records,
including inputs, imports, mappings, settings, runner/checker, raw captures,
executable and native libraries. There are zero new reference runs or solver
installations. Reuse consumes a new admission and retains all historical setup,
failed/late work and reference charges. Changing any input, mapping, settings
or reference would invalidate this reuse. Neither packet is transferred to a
sign-corrected or marker-derived formulation.

The same minimization Optimal request and original coordinates apply to both.
Full settings remain available: one thread, presolve off, HiGHS limits
10 seconds/10,000 iterations; SCIP limits 15 seconds/20,000 iterations with
row-preserving capture settings. All output vectors and successful and failed
historical captures remain in the dependency inventory. HiGHS includes basis
statuses and a `.bas`; SCIP has no independently checked basis capture. No
ray is supplied for this Optimal request, no auxiliary ray solve occurred,
and no normal/transpose basis answer is established. Returned primal starts
are approximate candidates only.

Fresh independent dyadic checks evaluate every original row and variable side,
multiplier signs, stationarity, objective sense/offset, primal and formal-dual
objectives, reported objective, gap, complementarity and Optimal obligations.
There is no clipping or repair. Retained acceptance is absolute primal and
stationarity `1e-7`, absent-side sign `1e-9`, and objective/gap
`1e-6 * max(1, |primal|, |formal dual|)`. The declaration's phrase “scaled as
in retained checkers” refers to the objective/gap scaling, not row feasibility.

| Reference | Primal objective | Max primal violation | Max stationarity | Approximate | Exact |
| --- | ---: | ---: | ---: | --- | --- |
| HiGHS | 1406.0175000000002 | 1.203e-13 | 3.375e-14 | Usable | No |
| SCIP | 1406.0174999999997 | 3.291e-13 | 8.882e-15 | Usable | No |

Both nominal candidates assign zero to the disputed variable. That agreement
cannot prove equivalence. They remain untrusted external offline numerical
evidence, not exact witnesses, valid exact lower bounds or owned construction.

## Reproduction

Keep historical inputs read only. To reproduce only the mathematical audit,
choose a fresh output file and run from the repository root:

```sh
cc -std=gnu89 -O0 docs/benchmarks/refinery-gap-v1/emps.c -o /private/tmp/emps-c-80
gfortran -std=legacy -O0 docs/benchmarks/refinery-gap-v1/emps.f -o /private/tmp/emps-f-80
/private/tmp/emps-c-80 docs/benchmarks/refinery-application-v1/investigation/work/standgub.netlib > /private/tmp/standgub-c-80.mps
/private/tmp/emps-f-80 < docs/benchmarks/refinery-application-v1/investigation/work/standgub.netlib > /private/tmp/standgub-f-80.mps
python3 scripts/audit_standgub_mapping.py /private/tmp/standgub-c-80.mps /private/tmp/standgub-f-80.mps docs/benchmarks/refinery-application-v1/investigation/work/standata.mps docs/benchmarks/refinery-application-v1/investigation/work/standmps.mps /private/tmp/mapping-80.json
python3 -m unittest discover -s scripts -p test_standgub_mapping.py -v
```

The independent source-to-import and candidate checks can also be reproduced
with fresh output paths:

```sh
python3 scripts/audit_documented_application.py docs/benchmarks/refinery-application-v1/investigation/work/standmps.mps docs/benchmarks/refinery-application-v1/investigation/work/standmps-model.json /private/tmp/standmps-import-80.json
python3 scripts/check_documented_application.py docs/benchmarks/refinery-application-v1/investigation/work standmps highs /private/tmp/standmps-highs-80.json
python3 scripts/check_documented_application.py docs/benchmarks/refinery-application-v1/investigation/work standmps scip /private/tmp/standmps-scip-80.json
```

This recipe is not permission to reopen this closed attempt. Future evidence
runs need separate explicit authorization and admission. The live SQLite ledger
and final snapshot record this attempt's v2 reservation-to-completion timings,
including approval waits. Current auditor differs from its archived executed
version only in group typing and equivalent dictionary construction; both source identities are
retained. The evidence output is never silently regenerated after a code edit.

## Costs and stopping

Shared immutable ceilings: 24 actions, 6 failed admissions, 384 units,
7,200 seconds. Each administrative action's single timeout includes reservation,
approval/coordination, work and completion. No timeout was replenished. Commands,
probes, setup, failures and corrected/escalated continuations remain charged.
The inventory records 345 frozen dependencies totaling 32,465,607 logical
referenced bytes, with prior setup/failed/late history retained. These dependency
bytes are not a measured new CPU cost or free owned construction.

Two new decoder builds and two setup decodes have command timings, executable
hashes, source identities, raw output/error and observed child RSS receipts.
Two fresh import audits and two fresh candidate checks retain their own times
and process RSS. New candidate checks consume 74,150 arithmetic operations;
maximum operand 122 bits, each logical workspace reservation 12,031,488 bytes.
The inherited limits are 5 million wrapper operations, 512-bit operands,
128 MiB logical workspace; parsing/gcd internals are not included in wrapper
operation counters. Nested times are included within enclosing action spans,
not added again. Only two source objects were downloaded; DNS failure and
separately admitted escalation are retained.

The original red tracer failure, an offline cache-access failure, a type-check
failure, optional tooling probes, inaccessible Rice web URL, and the macOS
measurement wrapper failure all remain disclosed in captures/notes. The first
Rust full suite passed 113 tests, but `/usr/bin/time -l` subsequently exited 1
because sandboxed `sysctl kern.clockrate` was unavailable. Captures distinguish
child test success from wrapper failure. No result is reclassified as a clean
command pass, and corrected attempts use new output names and admissions.

Final action totals, elapsed spans, encoded bytes, repository validation and
independent reviews are appended below before closure. Encoded new-file bytes
are separate from referenced dependency bytes and logical model layout.
The administrative new-evidence ceiling is 256 MiB. Observed RSS is not a hard
memory limit; simultaneous process-tree peak, authoring/review CPU and RSS,
universal external-tool stopping and hard storage/memory containment remain
**Unavailable**. Administrative stopping is not an external watchdog.

## Disposition and retained boundaries

On final acceptance of the negative assessment, close this attempt on the
unresolved required relationship with no subsequent evidence launches. Ticket
81 is inapplicable for this attempt; older tickets 82–86 remain inapplicable.
There is no automatic retry or successor cycle. Historical tickets 73–75,
ticket 77's frozen negative result and timing deviation, ticket 78's disposition,
parent specification, ADRs and obstructions remain unchanged. Retain
`combined-comparison-rounded-v1`, provisional faer 0.24.4 and eta cap 8.
LP-engine planning remains blocked. No constructor, adoption, production,
bindings, integer search or whole-solver competitiveness claim is authorized.
Later constructor admission, if ever requested, must be separately authorized
and costed; saved external answers provide no constructor authority.

## Repository validation and independent review

Final command wrappers returned zero. Python: 290 tests, 212 passed and
78 pre-existing evidence-dependent skips; Rust: 113 passed. Formatting,
Clippy, offline Python type checking and scoped authored whitespace checks
passed. Clippy retains the existing unused `Infeasible` warning. Initial
wrapper failures and their successful child results remain preserved.

Standards: zero actionable findings. Spec: zero actionable findings. Both
reviews were independent fresh-context saved-artifact reviews, with no
evidence or test runs; see [review receipts](reviews.json). No post-review
production source changes were needed.

Scoped observed maximum RSS from successful validation wrappers: Rust tests
42,385,408 bytes; formatting 53,592,064; Clippy 42,319,872; Python full suite
2,520,612,864. These OS observations do not establish a hard bound or a
simultaneous aggregate process-tree peak. Compiler/Python executable identities
were observed after builds (3,192,520 logical referenced bytes), in addition
to the frozen 32,465,607 dependency bytes; transitive historical compiler
identity and total authoring/review CPU/memory remain Unavailable.

Git staging initially failed on sandbox index-lock access, then succeeded
with existing commit authorization; this packaging metadata attempt launched
no application evidence work. Its receipts are retained separately from
mathematical stage outcomes.

## Final closed record

The identity is closed negatively; see [final ledger](final-ledger.json) and
[complete scoped cost record](costs.json). Sixteen admissions consumed 304/384
units, including five failed admissions, within 24-action/6-failure ceilings.
Reservation to closure observation: 1370.937 seconds
of 7,200. Every completed action preceded its persisted action wall deadline;
there were zero administrative timeout observations. Approval and coordination
waits remain included in those spans. No allowance was replenished.

No application evidence launched after the negative assessment: subsequent
work was repository validation, saved-artifact review, publication and commit
packaging only. No new evidence work is authorized. Final metadata export and
metadata-only amend retain closure without reopening the store; their precise
CPU/RSS and final amend duration are Unavailable. The inventory explicitly
excludes itself and Git's changing metadata. Its encoded byte count excludes
its own encoding; this is distinct from a hard byte limit.

Ticket 81 is inapplicable for this attempt. No successor or retry is started.
