# 90: Isolate validation from closed historical ledgers

**What to build:** Give the maintainer a full validation run whose interruption and admission tests use fresh synthetic state and leave closed historical investigation artifacts byte-for-byte unchanged. Resolve the historical-ledger coupling exposed by ticket 88's full Python run, with reproducible failure-preserving fixtures.

**Blocked by:** None (can start immediately). This synthetic validation-isolation work can proceed in parallel with 89 using the existing ticket-76/79 controls; it does not require 89's new escalation/publication demonstration.

**Status:** ready-for-agent

- [ ] Before changes or fixture execution, declare finite tooling-only development, fixture, checking, validation, review, publication/closure, storage, wall-time and failure allowances. Use the existing admission and reservation-to-completion controls, including distinct prospective escalation admissions when needed. Charge failures and corrections; stop without replenishment or automatic retry.
- [x] Reproduce the interruption-test coupling using a disposable copy or independently created synthetic closed fixture, retaining the failing observation. Do not use a production historical ledger as mutable test state or trigger deadline observations against an original closed investigation to recreate the bug.
- [x] Make the interruption/cancellation path operate on a fresh, uniquely identified synthetic investigation with its own admitted worker. Verify partial output preservation, interruption receipt, child cleanup and retained charges through public boundaries. Keep the workflow's normal cancellation/admission semantics intact; a skip, suppressed error or bypassed admission check is not isolation.
- [x] Demonstrate that missing/closed admission refuses before worker launch, while a valid fresh admission exercises actual interruption. Prevent fixture directory collisions and retained test state from making repeated or concurrent validation depend on another attempt's ledger. Clearly identify owned fixture cleanup and any diagnostic artifacts retained.
- [x] Run focused public-boundary regressions and the appropriate full Python suite within the declared budget. Record every pass, skip and failure honestly, with no clean-suite claim based on excluding the failing test. Compare protected historical artifact identities before and after validation, including closed ledgers; original bytes must remain unchanged without post-test restoration as the normal isolation mechanism.
- [x] Publish reproduction instructions, full successful/failed/corrected checking and closure costs, independent review and the limits of the protection demonstrated. Separate fixture resource costs, encoded storage, observed memory and hard controls; missing measurements remain Unavailable. No application or benchmark solve is admitted by this validation work.
- [x] Preserve ticket 88's original failed-suite capture, retained diagnostic mutation, restored historical bytes and inconclusive disposition. Do not replace earlier logs with a successful new run or rewrite old ledgers/comments. Preserve all prior closed evidence/charges, parent specification, ADRs, operational policy, provisional faer and eta cap 8. Keep LP-engine planning blocked and historical tickets 93–100 inapplicable; authorize no constructor, adoption, integration, bindings, integer search or competitiveness claim.

## Comments

### Approved publication — 2026-11-21

Published as the second approved follow-up. It is independently demoable and
has no blocking edge to 89; both successful results are required by 91.
Publication starts no fixtures, validation run, ledger or evidence investigation.

### Implementation, independent review and bounded publication — 2026-11-21

The capture wrapper now requires an explicit investigation path and directs the
worker invocation journal to that store. Five public-boundary regressions use
fresh unique synthetic directories and normal CLI admission/completion. They
exercise actual SIGTERM, partial captures, direct-child cleanup, investigation
UUID and retained charges, plus missing/closed admission refusals before launch.
Two simultaneous focused runs pass ten cases with six distinct store UUIDs.
The historical failure is reproduced with hash-pinned original admission logic
and an independently created synthetic closed/expired ledger, retaining the
refusal and diagnostic mutation. No original controller is queried.

The full Python run passes: 320 tests, 242 passed, 78 evidence-dependent skips,
no failures/errors. After return, all 2,162 protected original files, including
113 SQLite files, retain their original sizes/SHA-256, without restoration.
Rust's 113 tests, check, fmt and Clippy pass with the existing unused Infeasible
warning; offline typechecking passes. All red, denied-sandbox, cleanup and cache
failures and corrected admissions remain retained. Independent Standards and
Spec reviews found replay and bootstrap-accounting gaps; both were corrected
and follow-up review found no remaining actionable issue.

The first control checkbox remains open: one bootstrap command failed after
store initialization but before the first reservation. Its record cannot be
backdated. Eight external action/unit/failure debits (bootstrap, reconnaissance
and review read failures) now reduce future allowances prospectively. This
charges the work but does not repair the original admission gap. The controlled
session therefore has a disclosed procedural limitation, despite successful
validation isolation. No full prospective-compliance claim is made.

Reproduction, finite allowances, failed/corrected costs, protection limits and
independent review are in `docs/validation-isolation.md` and
`docs/benchmarks/validation-isolation-v1/validation.md`. The committed evidence
is a precommit snapshot; actual Git/completion/closure is recorded afterward in
`.scratch/sparse-milp-solver/ticket90/terminal-receipt.json` without a follow-up
self-certifying commit. Ticket 88's original failed suite, diagnostic mutation,
restoration evidence and inconclusive disposition are unchanged. All prior
closed evidence/charges, policies, ADRs, provisional faer, eta cap 8, planning
block and historical tickets 93–100's inapplicability remain. No application or
benchmark solve, constructor, adoption, integration, bindings, integer search or
competitiveness claim is authorized.
