# Complete refinery example investigation — ticket 77

**Negative complete-example result; ticket 78 is inapplicable for this attempt.**
Fresh HiGHS and SCIP runs of the unchanged, GUB-complete distributed STANDMPS
input produced usable approximate Optimal candidates. Both passed independent
original-model numerical checks. The missing piece is an established complete
mathematical relationship between the contributor's paper-era formulation,
STANDGUB and these distributed variants. One changed common coefficient remains
unresolved. Administrative declaration discrepancies also prevent a claim of
strict per-action limit compliance. This attempt is closed; no automatic retry.
This does not establish that every future application investigation must fail.

The [frozen plan](benchmarks/refinery-application-v1-plan.md),
[immutable declaration](benchmarks/refinery-application-v1/plan.json),
[final ledger](benchmarks/refinery-application-v1/final-ledger.json),
[publication snapshot](benchmarks/refinery-application-v1/investigation/work/publication.json)
and [validation record](benchmarks/refinery-application-v1-validation.md)
make this new investigation assessable. Ticket 76's controlled workflow was
used; ticket 75 was never reopened. Its post-limit STANDMPS HiGHS packet was
neither copied, checked nor relabelled as new evidence.

## Application and source lineage

Bixby and Fourer's Appendix A describes the refinery-origin production/blending
models as modified versions of models used by an oil-refining company. It says
the STANDATA generalized upper bounds were made explicit. Its Table 1-1 includes
the objective among 468 rows, with 1,075 variables and 3,686 coefficients. The
original retained PDF is the assessable source; the new Flate-stream and literal
text extractions are diagnostics, with imperfect hyphen/escape handling. The
paper's computational request was embedded-network extraction, distinct from
our finite continuous minimization Optimal request. [Rice technical report
86-18, Appendix A and Table 1-1](https://repository.rice.edu/server/api/core/bitstreams/a769d6c0-a73a-4816-bbd8-ff5cf7899e80/content).

Netlib documents a marker-bearing STANDGUB, a marker-deleted STANDATA and an
explicit-row STANDMPS. The archive identifies consulting as their source and
documents subsequent NAME-card changes. These aliases distinguish a paper-era
model name from current distribution identities; they do not prove deployed
coefficient identity. [Netlib archive notes](https://netlib.org/lp/data/readme).

The [source assessment](benchmarks/refinery-application-v1/investigation/work/source-assessment.json)
records the primary locators, anonymous operator, unknown dates, business units,
coordinate semantics, modification history and unavailable original corporate
data. No uncertainty distribution or interval for the coefficients is given.
Selection favors one public historical refinery lineage, modest dimensions and
a nominal finite Optimal request; it establishes no current operational workload
or application-cohort representativeness. Benchmark membership, names, scalar
optima and dimensions are corroboration only.

The raw Netlib STANDGUB archive was acquired unchanged: 27,836 bytes, SHA-256
`24e832a677c47d489cc8ec07fad51ff79cc48331aeea75f7374a9bd66886b528`.
Its marker rows and NAME annotation were inspected, but the compressed numerical
payload was **not decoded or imported**: this path declared no new decoder,
build or import work. A complete independent marker-to-explicit-row audit is
therefore unavailable. Its header is not treated as numerical proof.

## Independent formulation audit

The two independently re-audited imports share all 1,075 variable names/order,
objective coefficients, variable sides, minimization sense and zero offset.
STANDATA has 359 constraint rows; STANDMPS has 467. The
[relationship audit](benchmarks/refinery-application-v1/investigation/work/relationship.json)
and [proposed row mapping](benchmarks/refinery-application-v1/investigation/work/row-mapping.json)
establish the following in original coordinates:

- 358 common rows have identical mathematical fields. Their identity map is
  independently checked using exact rational values of the binary64 inputs.
- 108 new rows are disjoint generalized-bound equalities with coefficients
  `+1`, nonnegative variables and fully retained original right sides. Every
  participating coordinate and side is enumerated in the audit.
- In common equality `BP15..T3`, the coefficient of variable `ZP15T306`
  (zero-based column 839) is `-1` in STANDATA and `+1` in STANDMPS. A separate
  fixed-field exact-decimal cell comparison finds this same single difference
  among common rows/objective, so it is not a decimal-rounding artifact.

Requiring identical named rows is sufficient for the unchanged part, not
necessary for mathematical equivalence. The new CLI can verify equality-row
linear combinations and requires full source equality-row span plus preserved
inequalities before claiming sufficient equivalence. Worked synthetic tests
show a valid nonidentical-row transformation, reject a wrong sign/bound, and
reject a one-way rank-deficient map as an equivalence proof. No justified full
transformation eliminating this application's sign difference was established.
The audit does **not** claim mathematical inequivalence or identify which file
has the intended sign. The saved STANDMPS sign was not changed for solving.

The complete distributed STANDMPS is the selected original formulation here.
STANDATA is a relationship screen and cannot substitute for its GUB constraints.
The missing paper-era coefficient file and unaudited STANDGUB conversion keep
the complete documented-formulation gate unresolved despite useful lineage.

## Original input and reference evidence

[Reuse identities](benchmarks/refinery-application-v1/investigation/work/reuse.json)
compare all reused inputs, compressed/decoded bytes, imports, historical audits,
source documents, identity files, wheel set, setup receipts, import/audit/check
utilities and reference runners against baseline `bd3b2a5`. Historical transport,
installation, failures and post-limit charges remain in tickets 74–75. This
attempt charges reuse itself; no new import, install or build occurred.

The complete original gzip/MPS and frozen model JSON are in the new work
directory. Decimal tokens are nearest-even binary64 values stored as canonical
hex strings; rows follow ROWS order without the objective, columns follow first
COLUMNS occurrence and matrix coordinates follow column order. The original
names, alias, default zero RHS, nonnegative/unbounded variable defaults, UP/FX
sides and nonzero fixed bounds are retained. Both row and variable sides,
minimization and zero objective offset are explicit. Unsupported MPS structure
is refused by the reused narrow importer. No claim of a general MPS parser.

Fresh independent fixed-field audits checked every source coefficient, bound,
objective, default, name/order and decimal rounding cell against each reused
import. They import neither the producer nor a solver. These audits establish
source-to-import mathematics for the saved files, not uncertain-source truth or
equivalence to unavailable corporate inputs.

Both new STANDMPS reference runs used the same admitted original bytes. The
identity and runtime checks pin HiGHS 1.12.0/highspy 1.12.0 and SCIP 10.0.0 /
SoPlex 8.0.0 / PySCIPOpt 6.0.0, NumPy 2.0.2 and Apple Python 3.9.6 on macOS
26.6.2 ARM64. Python/native-library digests and wheel digests were checked before
reuse and native identities checked again by each worker. Full OS dependency
identities and the original SCIP build recipe/source commit remain Unavailable;
release wheels and executed libraries are identified instead.

All settings, candidate vectors, objective reports, stdout/stderr, original input
bindings and worker timings survive. HiGHS supplies `.bas`, basis statuses and
`.sol`; the basis is untrusted and has no independent rank/conditioning audit.
SCIP retains all original linear constraints by marking them modifiable and
disabling propagation, bound tightening and dual reductions, exactly the
ticket-75 capture policy. SCIP's basis is Unavailable. Neither changed LP data.
Primal vectors are approximate feasible-start candidates; no exact start is
claimed. Rays are Unavailable; these were finite Optimal requests with no
auxiliary witness solves.

## Independent numerical obligations

Acceptance was frozen before candidates: primal/stationarity `1e-7` absolute,
absent-side multiplier violation `1e-9`, reported objective error and absolute
gap `1e-6 * max(1, |primal|, |formal dual|)`. Exact-dyadic arithmetic checks every
original row/variable side, multiplier sign, stationarity equation and objective.
For minimization, `c - Aᵀ pi - rc = 0`; a positive multiplier selects an original
lower side, a negative multiplier an upper side. Equalities/fixed variables allow
either sign. Missing-side multipliers are reported without clipping. The formal
dual objective includes original sides and offset. It is an exact lower bound
only when every exact dual obligation holds. Complementarity is also reported.

| Fresh STANDMPS packet | Primal objective | Max primal violation | Max sign violation | Max stationarity residual | Signed primal/formal-dual gap | Numerical gate | Exact Optimal |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| HiGHS | 1406.0175000000002 | 1.203e-13 | 0 | 3.375e-14 | 1.709e-13 | Pass | No |
| SCIP | 1406.0174999999997 | 3.291e-13 | 1.776e-15 | 8.882e-15 | -2.975e-13 | Pass | No |

The exact fractions, reported-objective errors, complementarity and per-obligation
results are retained in the two check packets. Neither candidate is an exactly
valid Optimal witness; SCIP also has a nonzero absent-side sign violation below
the numerical tolerance. Status strings and numerical agreement supplied no
independent authority. These are newly checked numerical packets, not evidence
that the unresolved historical formulations are equivalent.

## Limits, costs and deviations

The controller ledger closed after about 649 seconds with 13 admitted attempts,
38 declared units and one recorded failure; 24 actions, 64 units, six failures
and 3,600 seconds were the shared ceilings. The failure was sandbox DNS. The
permission-escalated acquisition received its own new reservation and charge.
No automatic retry, unadmitted solver launch or failed-dependency continuation
occurred. Successful numerical runs do not erase that failed transfer.

Two declaration issues prevent strict per-action compliance claims. Source review
reserved about 463.476 seconds against a 900-second prose allowance but a
300-second administrative timeout field. The second acquisition reservation
lasted about 309.889 seconds including permission/coordination wait, although
the measured transfer took 0.702 seconds against a 120-second transport allowance.
Ticket 76 does not enforce administrative action timeouts. The stricter fields
would require earlier administrative closure. These discrepancies remain in the
immutable declaration/ledger; no retrospective allowance edit or successful
compliant-gate claim repairs them. No further evidence work is authorized for
this closed attempt. A future declaration must align these values and define
how approval wait is counted before launching work.

Subprocess groups had 45-second worker and 60-second audit/check/publication
limits within the shared deadline. Ordinary child-group control is inherited
from ticket 76; detached/remote containment is not demonstrated. External tools,
storage checks and administrative stopping are not universal OS enforcement.

Two numerical checks consumed 74,150 wrapper arithmetic operations and about
52.34 ms nested arithmetic time, with peak operands 122 bits. The largest
logical checker reservation was 12,031,488 bytes. The two model layout estimates
total 179,752 bytes, excluding JSON, names and Python objects. Observed peak
reference-worker RSS was 107,233,280 bytes; checker RSS 26,935,296 bytes. Neither
is an enforced memory bound or simultaneous process-tree measurement. Those
measurements, full authoring/review CPU/RSS and service CPU/RSS remain Unavailable.
The pre-report store payload excluding the live database was 2,146,538 encoded
bytes, far below the 128 MiB administrative allowance. Final encoded storage
is separately inventoried during validation.

The publication snapshot lists spans before its own completion; the final ledger
supplies that action's full span. Its artifact list accidentally includes its
then-open publication stdout/stderr despite the exclusion text. The zero-byte
stdout identity is a pre-completion observation, not the final stdout hash.
The final validation inventory supersedes that entry without overwriting the
raw publication snapshot. Executed initial and relationship-stage source files
are archived and match their captured source digests exactly.

## Reproduction and retained authority

Read-only verification and synthetic tests require no reference environment:

```sh
python3 -m unittest discover -s scripts -p test_refinery_application.py -v
python3 scripts/investigation_control.py status docs/benchmarks/refinery-application-v1/investigation
python3 scripts/audit_refinery_relationship.py \
  docs/benchmarks/refinery-application-v1/investigation/work/standata-model.json \
  docs/benchmarks/refinery-application-v1/investigation/work/standmps-model.json \
  docs/benchmarks/refinery-application-v1/investigation/work/row-mapping.json
```

The last command is an independently reproducible relationship audit; it does
not turn unresolved rows into an equivalence result. Do not run it as additional
evidence against this closed allowance. Numerical reproduction requires separate
explicit authority for a fresh bounded investigation, the retained pinned wheel
environment and a new output store. `refinery_application.py plan NEW_STORE`
shows the controlled sequence; align administrative limits first. Initialize
through `investigation_control.py init`, run reuse/inspection and the two import
audits, pre-admit/complete source review/acquisition with receipts, then run
relationship, each reference and its dependent check sequentially. Any corrected
path needs predeclared new outputs; do not overwrite historical failed captures.
The saved exact argv/settings/dependencies are in the declaration and ledger.
The publication archive step additionally uses the retained executed-source
snapshots; it is a packaging operation, not a numerical dependency.

Tickets 73–75's negative results, ticket 76's tooling result, the parent
specification, ADRs, historical obstructions and all 868 present tracked baseline
authorities were verified unchanged. Pending user ticket deletions/renames and
other pre-existing work are excluded. Retain `combined-comparison-rounded-v1`,
provisional faer 0.24.4 and experimental eta cap 8. Candidates remain untrusted
offline evidence; later constructor consumption must be explicit and separately
costed. LP-engine planning remains blocked, 79–83 remain inapplicable. This work
authorizes no owned constructor, adoption, production integration, bindings,
integer search or whole-solver performance claim.
