# Ticket 77 validation

Implementation baseline: `bd3b2a5`. Only ticket-77 files are in scope; pre-existing
staged IDE/ignore files, user ticket renames/deletions and other untracked work
are excluded. Evidence identity closed after 13 attempts, including one failed
transfer. No validation or review acquires/imports/solves/checks new application
candidates. Saved-receipt verification and synthetic controls remain distinct.

User-confirmed evidence CLI seam: independent formulation row mappings and
incorrect-map rejection. The TDD tracer first failed because the new audit CLI
was absent, then passed after implementing exact equality combinations. Three
focused tests now verify algebraic row equivalence, wrong-sign/bound rejection
and a one-way map that fails the mutual row-span requirement. Targeted suite:
3 passed. Existing import/candidate CLI regressions are included in the full suite.

`cargo check --locked` passed during implementation. `cargo fmt --check` and
`cargo clippy --locked --all-targets` passed, with only the existing dead-code
warning for `Infeasible`. Full-suite results and independent reviews follow.

Two process/declaration discrepancies are preserved in the report: administrative
source-review timeout versus prose allowance, and acquisition reservation time
versus actual transfer time. The raw publication snapshot also includes its
then-open capture hashes; the final file inventory records completed bytes.
These are disclosed limitations, not retrospective corrections to evidence.

## Final checks

- `cargo test --locked`: 113 passed, no failures; 14.32 seconds.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 284 discovered,
  206 passed, 78 existing skips, no failures; 154.480 seconds. Raw logs are in
  the evidence directory. Skipped retained-capture tests were not reclassified.
- Final targeted mapping CLI suite after review refactoring: 3 passed.
  All three authored Python files parse successfully. Rust checking passed
  again; no operational Rust code changed.
- Read-only verification: 868 baseline authorities unchanged; 52 pre-completion
  publication artifact identities inspected, with only the disclosed pending
  stdout entry differing. Reused identities, four executed source bindings
  (including both uses of the initial version) and two new candidate identity
  chains passed. No numerical candidate was checked again.
- [Final inventory](refinery-application-v1/final-inventory.json) records
  completed capture bytes, the final publication-stage source and current code.
  Encoded evidence before that inventory: 2,418,770 bytes. Read-only identity
  verification/packaging took 449,922,458 ns before serialization, outside the
  closed evidence identity; this is metadata publication, not a new solver or
  mathematical checking attempt. Full authoring/review CPU/RSS is Unavailable.
- Scoped source/prose `git diff --cached --check`: passed. Original MPS CRLF,
  compressed inputs and external output bytes remain unchanged.

## Standards

The independent Standards review found no documented-standard violation or
blocking issue. Two low-priority judgement findings were resolved: ambiguous
formulation row/cell names now name STANDATA/STANDMPS, and the first synthetic
test uses the existing CLI invocation helper. Follow-up inspection confirmed
no outstanding Standards findings. Executed evidence sources remain archived
exactly as run; refactoring did not regenerate their outputs.

## Spec

The independent Spec review accepted the precise negative result, scope limits,
fresh reference evidence and unresolved formulation relationship. It found a
reproduction defect: publication assumed fixed capture ordinals despite optional
acquisition attempts. Current publication code now resolves successful captures
by action identity and verifies their source digests. It also excludes pending
captures from future manifests. Follow-up read-only review confirmed resolution.

One historical requirement remains partial: “Stop before the next launch when
an allowance is exhausted” was not satisfied under the stricter administrative
timeout fields. Ticket 77 now leaves that acceptance checkbox explicitly unmet.
The frozen evidence and negative disposition are preserved; a later code change
cannot repair that history. No new actionable Spec finding remains.

Standards: 2 low-priority findings resolved, 0 outstanding. Spec: 1 reproduction
finding resolved, 1 disclosed historical stop-control deviation remains; it is
the worst issue within that axis. No reviewer performed application evidence work.
