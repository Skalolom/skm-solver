# Ticket 74 validation — 2026-11-20

Evidence acquisition/import/solving/checking closed at 09:03:16 UTC. Validation
does not reopen any of its shared allowances. The negative cohort result and
all failed raw candidates remain immutable.

- `cargo check --locked`: passed; existing dead-code warning for `Infeasible`.
- `cargo fmt --check`: passed.
- `cargo clippy --locked --all-targets`: passed; same existing warning.
- Syntax parsing of all seven new Python utilities: passed.
- `python3 -m unittest discover -s scripts -p test_rational_witness.py`:
  8 passed (existing independent nominal witness checks).
- All three new fixed-field import audits passed. Both reference MPS readers
  separately matched complete models before each of six solves.
- Six exact-dyadic candidate checks completed: four numerical passes, two
  original-model dual rejections; zero exact Optimal witnesses.
- All 62 ticket-73 direct authority hashes unchanged, including parent spec,
  ADRs, Rust source and retained evidence. No production solver file changed.

No new unit-test seam was agreed or needed: this change records a bounded
evidence investigation, with direct source audits and candidate checking as
its required independent mathematical validation. It introduces no operational
solver behavior. Existing regression suites are used for repository validation.

The exact executed checker source is archived beside the results and matches
their checker hash. The maintained checker only removes an overwritten
assignment; it did not generate a second checking attempt. Measurement fields
are scoped observations; see the investigation for enforcement limitations.

## Review scope

Use implementation-start HEAD `e191424` as the fixed baseline, with the staged
diff limited to this ticket's report, plan, inventory, artifacts, seven utility
scripts, validation and ticket update. This adapts the code-review skill's
commit-to-commit command to a staged implementation review before the required
commit. User changes that predated implementation are excluded.

Standards and Spec are reviewed independently by two fresh-context agents.
Full-suite and final manifest verification results are appended after review.

## Standards

No actionable Standards findings. Reviewed report, utilities, plan, ticket and
inventory against repository/domain/tracker/triage guidance, glossary and
relevant ADRs. No CONTRIBUTING or CODING_STANDARDS file was found. External
solvers remain comparison references; the broader mathematical domain and
retained implementation direction are preserved. Independent producer and
auditor/checker logic appropriately remain separate.

## Spec

No actionable Spec findings. The positive application-representativeness gate
and two SCIP dual packets remain unmet and are explicitly reported under the
ticket's permitted precise negative outcome. No scope creep or incorrect
mathematics was found for admitted models. Recorded receipts support four
approximate passes, two rejected dual captures and zero exact Optimal
witnesses, with administrative limits distinguished from hard guarantees.

Standards: 0 findings; Spec: 0 findings; no worst issue in either axis. Both
reviewers inspected files/receipts only, without new acquisition, imports,
solves or candidate checking. Review did not change the evidence conclusion.

## Final verification

- `cargo test --locked`: 113 passed, 0 failed, 18.81 seconds.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 262 discovered,
  184 passed, 78 skipped, 0 failures, 195.800 seconds. Skips are the existing
  tests gated on explicitly supplied retained-evidence environment paths;
  those captures were not regenerated or silently counted as passes.
- Read-only manifest verification: all 71 artifact hashes/sizes, six
  candidate/model/checker bindings and 62 retained authority hashes passed.
- The maintained checker differs from its archived executed source by exactly
  one removed overwritten assignment; no mathematical pass was repeated.
- Scoped `git diff --cached --check` for authored scripts/report/plan/inventory/
  ticket/validation passed. The full evidence check flags preserved CRLF MPS
  inputs and whitespace in original external source/logs. Those bytes are
  intentionally unmodified so their source/executable bindings remain valid.
