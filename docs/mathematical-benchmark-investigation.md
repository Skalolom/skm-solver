# Independently checked mathematical benchmark — ticket 88

**Complete mathematical evidence for one byte-defined AFIRO LP; investigation
control remains partial.** Both new pinned-reference candidates pass independent
original-coordinate checks on the exact source-decimal and nominal-binary64
models. Neither is an exact Optimal witness. A separate-admission deviation
during offline type checking is retained; this attempt is conservatively closed
inconclusive as a controlled investigation, and ticket 89 is inapplicable.
No retry, replacement model or successor investigation is launched.

The packet is [mathematical-benchmark-v1](benchmarks/mathematical-benchmark-v1/).
Its [declaration](benchmarks/mathematical-benchmark-v1/declaration.md) and immutable
[plan](benchmarks/mathematical-benchmark-v1/plan.json) preceded acquisition/setup
and new numerical outcomes. Existing unrelated working-tree changes are excluded.

## Mathematical input and independent audit

Exactly one prospectively selected mathematical benchmark was admitted: the
complete saved COIN-OR Data-Netlib AFIRO MPS, acquired in the earlier investigation
on 2026-11-20. The mathematical version is the archived bytes themselves. Netlib's
documented minimization convention and MPS defaults define the request: minimize
the archived linear objective over all archived continuous rows and variable
bounds. Originating business semantics, cost units and representativeness are
deferred; they are not admission gates. This does not reinterpret any earlier
closed application investigation.

| Input | Identity / scope |
| --- | --- |
| Complete gzip | 573 bytes; SHA-256 `7bf2faf46c75b9feae51b65354d1b86914b4733a2e71e26c1efe9c817df1554e` |
| Complete MPS | 3,327 bytes; SHA-256 `04992b87e57e57c1c417c96b846833bfa12e055eeaa623f043c45fc773b5be41` |
| Structure | 27 rows, 32 columns, 83 constraint-matrix nonzeros; 8 equalities and 19 upper rows |
| Variable bounds | Every variable has the original default lower 0 and upper +infinity |
| Objective | Minimize; one N objective row; absent objective RHS, offset 0 |
| Request digest | `f1723184da8d5dcdb660b36bbc5b17596eeeaae08dc8a405390f74ec8c911f35` |

The [source receipt](benchmarks/mathematical-benchmark-v1/source-reuse.json) pins
the original locator, README, compressed/decoded bytes, reuse justification and
historical acquisition charges. Saved bytes were verified against the
implementation-start commit and retained acquisition digest. Confidence is high
in this saved byte-defined version. Direct byte-equivalence to Netlib's compressed
upstream archive is **Unavailable**; no upstream decoder/comparison was performed.
The COIN-OR mirror locator and retained Netlib contributor/index notes support
archive lineage. No original business-domain equivalence is claimed. The README
describes archive modifications and minimization; no AFIRO-specific coefficient
modification was located in those retained notes. Mutable URLs are locators,
not version identities.

The unchanged narrow importer produced a **fresh** original-coordinate model:
every coefficient and both row/variable sides, objective sense/offset, binary64
hex values, default rules, objective/RHS identity, row order and first-occurrence
column mapping. Gzip decompression and decimal-to-binary64 nearest-even rounding
are the only transformations; no scaling, row deletion, relaxation or restriction
was introduced. The independent fixed-field auditor imports no producer or solver
and verified 182 scalar rounding cells including all default variable lower sides.
The [audit](benchmarks/mathematical-benchmark-v1/afiro-audit.json) additionally retains
all 95 explicit numeric tokens with source lines and exact rational meanings,
the complete exact-decimal model, row kinds/maps and request identity. Every check
re-audits the original bytes and compares the saved audit before reading candidates.
Unsupported sections, extra objectives, markers, bound forms or non-Optimal status
witnesses are refused by this deliberately narrow evidence CLI.

## New reference packets and original-model checks

The [setup receipt](benchmarks/mathematical-benchmark-v1/setup-reuse.json) verifies
the saved Python executable, all pinned native-library hashes and three wheel
hashes. No new installation or build occurred. Python 3.9.6, highspy/HiGHS 1.12.0,
PySCIPOpt 6.0.0 with SCIP 10.0.0 / SoPlex 8.0.0 and NumPy 2.0.2 run on macOS ARM64.
HiGHS prints Git hash `755a8e0`; SCIP prints `NoGitInfo`, so an exact SCIP source
commit/build recipe is Unavailable. Full wheel/native identities and historical
setup/transport failures remain in the original tracked packet and are pinned
by the new reuse receipts; saved solver answers are not reused.

Both existing capture policies were frozen before the new outcomes. Each solver
read the complete source, checked every imported coefficient, row and variable
side, objective sense/offset and name map, then solved exactly once. HiGHS uses
simplex, presolve off, one thread, seed 0, a 10-second solver limit and 10,000
iterations. SCIP uses the existing corrected capture with every original linear
row marked modifiable, presolve/heuristics/separation/propagation and dual
reductions disabled, one thread, seeds 0, 15 seconds and 20,000 LP iterations.
These flags preserve direct original-row dual capture without changing the LP's
coefficients, feasible set or objective. Full parameters and row flags are saved
in `afiro-*-settings.json`; worker output, solutions and candidate bits are retained.
Outer direct-worker waits were bounded at 45 seconds; no timeout occurred.
This is not a demonstrated hard process-tree memory or time containment claim.

Each worker receipt binds source/model/request/audit/candidate identities. The
candidate binds model/source, full settings, interpreter/native identity and both
runner sources. Independent checks evaluate all 27 row and 32 variable bound
pairs, retaining every finite/infinite side, raw multiplier, sign violation,
stationarity component, complementarity residual and objective contribution.
For minimization, `c - Aᵀπ - rc = 0`; positive multipliers select lower sides,
negative multipliers select upper sides, and equality multipliers are unrestricted.
No multiplier, primal coordinate or residual is clipped or repaired.

Frozen **absolute** tolerances: primal and stationarity 1e-7, sign 1e-9, objective
agreement and primal-minus-formal-dual difference 1e-6. Both original-decimal
and nominal-binary64 models must pass. Exact rational arithmetic evaluates the
supplied candidate bits against both models, so near-zero residuals are preserved.

| Reference | Source-decimal primal objective | Maximum primal violation | Maximum sign violation | Maximum stationarity residual | Signed primal − formal dual difference | Approximate packet |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| HiGHS | −464.75314285714285 | 1.14e-13 | 0 | 1.44e-16 | 4.63e-14 | Usable |
| SCIP | −464.7531428571429 | 7.43e-14 | 0 | 3.69e-17 | −5.50e-14 | Usable |

Complete rational results are in the
[HiGHS check](benchmarks/mathematical-benchmark-v1/afiro-highs-check.json) and
[SCIP check](benchmarks/mathematical-benchmark-v1/afiro-scip-check.json).
Both fail exact primal feasibility, exact stationarity and exact zero-gap
obligations. The formal dual expression is therefore not a certified lower
bound, and a certified original-LP gap is **Unavailable**, including when a
numerical difference is negative. Agreement between solvers grants no exact proof.
No infeasible or unbounded status was returned; contradiction, feasible-start/ray
checks were not needed for this Optimal request and remain unsupported elsewhere.

HiGHS's full basis status packet and `.bas` are retained, with no independent
rank/conditioning or basis-solve certificate. SCIP basis capture is Unavailable.
Both x vectors are usable approximate primal candidates, not exact feasible
starts. Rays are Unavailable for this request. These reference candidates are
external inputs, distinct from exact witnesses, bounded owned construction,
supported normal/transpose basis answers and changing-basis lifecycle evidence.

## Costs, deviations and closure

All stages use the new finite shared ledger with reservation-to-completion-v2:
40 admissions, 400 declared accounting units, 6 action-level failures including
pending possible failures, 7,200 shared seconds. Evidence work preserves a reserve
for validation, review and publication. New retained storage is limited
administratively to 256 MiB and temporary/setup storage to 2 GiB. These are
accounting/administrative ceilings, not OS memory/storage enforcement.
Per-action clocks include approval waits, external work and receipt completion.

The mathematical evidence completed successfully, but the control criterion is
**partial**. An offline type-check subprocess could not read uv's existing cache
inside the sandbox. Its first successful escalated continuation ran within the
pending audit's time/unit reservation, but the required **separate** correction
admission was created only afterward. A newly admitted continuation then passed.
[The receipt](benchmarks/mathematical-benchmark-v1/types-escalation.json) retains
this deviation; it is not backdated or repaired retroactively. No mathematical
source/model/settings/reference was changed, and no action/shared deadline or
allowance was exhausted. Conservatively, this is not a fully compliant positive
controlled investigation and does not unlock ticket 89.

Three expected failing TDD runs, an initial inferred-type diagnostic, the sandbox
cache failure, two failed historical file-path reads and two rejected patch
contexts (no files changed) are retained. Expected
red tests verify deliberate absence/refusal behavior; those captures and all
intermediate failures remain charged within their containing administrative
development/history actions, rather than being erased by final success. The
ledger's failure ceiling counts terminal **admitted actions**, not each nested
command. The explicit correction action consumes additional units and an action;
there is no automatic retry, replenishment or successor cycle.

The final scoped accounting is 14 admitted actions and 360 of 400 declared units,
including one failed validation action. No declared deadline/allowance was
exhausted; the separate-admission deviation remains unresolved. The
[manifest](benchmarks/mathematical-benchmark-v1/manifest.json),
[cost record](benchmarks/mathematical-benchmark-v1/costs.json) and
[closed ledger snapshot](benchmarks/mathematical-benchmark-v1/final-ledger.json)
separate numerical evidence, admission charges, command measurements and
publication bookkeeping. The immutable packet snapshot precedes its terminal
Git commit and therefore cannot measure that future operation; end-to-end
publication timing is not certified by the snapshot. Missing Git CPU/RSS/elapsed
measurements remain Unavailable within it, rather than extending the evidence
budget or claiming a fully compliant positive result.

Source snapshots and hashes are in `source/` and `executed-source.json`. Command
receipts separate elapsed subprocess spans, worker-reported solve/import/check
times, observed process RSS and encoded bytes. Nested spans/RSS are not summed
as complete CPU or simultaneous process-tree memory. Logical nominal model
payload is 2,716 bytes; JSON/exact-rational encodings and source tokens occupy
separate file storage. Actual Python heap, complete authoring/review CPU/RSS,
simultaneous peak memory, peak transient fixture storage and universal hard
memory limits are **Unavailable**. Administrative stage intervals capture elapsed
authoring/coordination time; pre-ledger preflight and final Git bookkeeping
measurements are reported separately or Unavailable. Earlier transport, build,
setup, invalid candidate and closure costs are retained unchanged through
`history-reuse.json` and the referenced original records.

Validation: all four new public-CLI tests and focused offline Python type checks
pass. Rust check, formatting and Clippy pass; 113 Rust tests pass, with the
existing unused `Infeasible` warning. The single final full Python run executes
303 tests: 224 pass, 78 existing evidence-dependent skips, one error in unchanged
`test_qualified_pause`. That test invokes a wrapper tied to a closed historical
ledger and parses its empty announcement as JSON. No live admission or numerical
worker was obtained. Its status observation temporarily changed the historical
ledger; the diagnostic copy and receipt of the newly created empty fixture
directory are retained here, and the exact original baseline ledger bytes were restored.
See `python-suite.stderr` and `historical-restoration.json`. The validation action
is recorded **failed**; no full-suite retry or unrelated test fix was made.

Independent Standards/Spec reviews found no additional actionable issues; the
known admission requirement remains partial. Review receipts, final accounting
and closure disposition are retained in the packet. They do not reopen the
evidence scope. Ticket 86's inconclusive result and unresolved closure-control deviation,
all earlier negative attempts/charges/obstructions, parent specification, ADRs,
retained operational policy, provisional faer and eta cap 8 remain unchanged.
LP-engine planning stays blocked; historical tickets 90–96 remain inapplicable.
This small convenience benchmark covers no ranged rows, finite upper/fixed/free
variables, maximization/nonzero offsets, infeasible/unbounded requests, application
representativeness, broad conditioning/fill or whole-solver competitiveness. No
constructor, architectural adoption, production integration, bindings or integer
search is implemented or authorized.

## Reproduce offline

Use a fresh output directory and preserve this closed packet unchanged. Verify
source/reuse hashes and `executed-source.json` first. From the repository root:

```sh
mkdir /private/tmp/afiro-reproduction
cp docs/benchmarks/mathematical-benchmark-v1/afiro.mps /private/tmp/afiro-reproduction/
cp docs/benchmarks/mathematical-benchmark-v1/reference-identity.json /private/tmp/afiro-reproduction/
python3 scripts/documented_application.py import /private/tmp/afiro-reproduction/afiro.mps /private/tmp/afiro-reproduction/afiro-model.json
python3 scripts/check_benchmark_packet.py audit /private/tmp/afiro-reproduction afiro /private/tmp/afiro-reproduction/afiro-audit.json
/private/tmp/skm-ticket74-reference-env/bin/python scripts/run_documented_references.py /private/tmp/afiro-reproduction afiro highs
/private/tmp/skm-ticket74-reference-env/bin/python scripts/run_documented_references.py /private/tmp/afiro-reproduction afiro scip
python3 scripts/check_benchmark_packet.py check /private/tmp/afiro-reproduction afiro /private/tmp/afiro-reproduction/afiro-highs-check.json --reference highs
python3 scripts/check_benchmark_packet.py check /private/tmp/afiro-reproduction afiro /private/tmp/afiro-reproduction/afiro-scip-check.json --reference scip
python3 -m unittest discover -s scripts -p test_benchmark_packet.py -v
```

The pinned environment must still match `reference-identity.json`. If absent,
recreate that path with `/usr/bin/python3 -m venv --without-pip`, then offline
`uv pip install --python ... --no-index --no-deps` using exactly the three wheel
paths/digests in `setup-reuse.json`; verify Python/native digests and runtime
before running. Different platforms/binaries require a distinct explicitly
budgeted investigation and new identities/checks; do not relabel them this run.
The commands describe reproduction, not permission to reopen this closed ledger.
For solver-free rechecking of this packet, use `check` with a fresh output path;
output files are exclusively created, never overwritten. Import timing metadata
changes the model-file hash on reproduction, so audits/request/candidates/checks
must all be regenerated together. Source identity and mathematical data remain
the same; old answers cannot be attached to a changed model-file identity.
