# Ticket 75 validation — 2026-11-20

Evidence work closed at 10:30:20 UTC after the twelve-failure allowance was
exhausted. A post-limit worker is retained and excluded from the gate. This
record concerns software validation, immutable-artifact verification and review;
it does not reopen application investigation allowances.

User-confirmed test seam: evidence CLI import rejection and original-coordinate
checking. Red-before-green regressions reproduced unsupported import handling,
unmapped singleton-row/bound duals and the STANDMPS NAME annotation refusal.
The fixed/upper-bound preservation regression exercises the same approved seam.
No reference-solver internals are mocked or unit tested.

- Targeted CLI suite: 4 passed.
- `cargo check --locked`: passed, existing dead-code warning for `Infeasible`.
- Python syntax compilation of authored utilities: passed at implementation
  checkpoints; final syntax/check commands recorded below.
- Independent import audits: both saved inputs passed. STANDMPS needed its
  second import/audit slots; first failures stay in the receipts.
- Candidate evidence: four numerical passes, zero exact witnesses; STANDMPS
  has no independently checked packet or SCIP output. No further checking.

## Review scope

Fixed baseline is implementation-start HEAD
`b7d2ef25b896d269644fc56cd927b76635573d82`, already identified by the implement
task. Review the staged working change against that baseline before the
required commit; this adapts the code-review skill's commit-to-commit command.
Pre-existing staged IDE/ignore files, pending unrelated ticket renames and
other untracked user work are excluded. Tickets 75–76 are included because
their implementation/disposition is the requested work.

Standards and Spec reviews use separate fresh-context agents and read-only
inspection, without acquiring/importing/solving/checking new application data.
Results and final repository checks follow below.

## Standards

No findings. The independent reviewer checked all eight authored utilities,
report/plan/validation and tickets against AGENTS.md, GLOSSARY.md, the agent
guidelines and ADRs 0001/0003/0004/0005/0006/0008. No documented-standard
violations or actionable baseline smells were found. Operational solver scope
and independent auditing are preserved. The reviewer requested restaging the
final publication-only manifest update; that update is included in the commit.

## Spec

No new actionable findings. The permitted precise-negative result is justified:
STANDATA lacks documented GUB rows, and STANDMPS's application equivalence,
SCIP run and checked candidate evidence remain incomplete. Numerical and exact
authority are kept distinct; ticket 76 is correctly inapplicable.

One recorded process violation: the plan says “Stop at any ceiling and preserve
partial results.” The STANDMPS HiGHS worker launched after failure 12. This is
disclosed, fully charged, left unchecked and excluded from the positive gate.
It cannot be repaired retrospectively; the review endorses preserving the
negative disposition and keeping evidence work closed, without another retry.
No wrong implementation or additional scope creep was identified.

Standards: 0 findings. Spec: 0 new actionable findings, 1 disclosed process
violation; the worst issue in that axis is the post-ceiling worker. Neither
reviewer executed any application scripts or regenerated numerical evidence.

## Final verification

- `cargo test --locked`: 113 passed, 0 failed; 13.92 seconds.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 266 discovered,
  188 passed, 78 existing skips, 0 failures; 144.579 seconds. Skipped retained
  evidence tests require explicit environment paths; no capture was regenerated
  or counted as a pass.
- `cargo fmt --check` and `cargo clippy --locked --all-targets`: passed;
  existing dead-code warning for `Infeasible` only.
- Final syntax parsing: all eight authored Python files passed.
- Read-only verification: 92 artifact hashes/sizes and 657 historical authority
  hashes passed. Five saved candidate source/model/settings/runtime/runner
  bindings and four saved checker bindings passed. No numerical reevaluation.
- Scoped `git diff --cached --check`: passed for authored code, prose, inventory
  and tickets. Original MPS CRLF, source and reference output bytes remain
  unchanged; they are evidence, not formatting targets.
- Encoded new evidence directory: 3,007,666 bytes before final publication;
  manifest payload including reused dependency sources: 3,131,260 bytes.
  Two logical application-model layout estimates total 179,752 bytes; largest
  logical checker reservation 10,289,664 bytes. Peak observed reference-worker
  RSS 105,840,640 bytes; hard process-tree memory bound Unavailable.
- Source transport: six records, 957,939 response bytes, 7.183865916 seconds;
  two duplicate attempt ordinals are retained and do not reduce the count.
- Enclosing charged import/audit/worker/check spans: 0.194114501 / 0.304568500 /
  2.020715584 / 0.233960334 seconds. Nested checker arithmetic: 70,224 wrapper
  operations, 47,680,249 ns, peak operands 154 bits. Nested spans are not added
  again to enclosing work. Unwrapped diagnostics and full authoring CPU/RSS
  remain Unavailable. No new reference setup/build occurred; historical charges
  remain in ticket 74.
