# 20: Resolve subnormal witness availability

**What to build:** Evaluate a bounded treatment for the retained cyclic basis sequence whose primary solves succeed but whose witness requests fail subnormal RHS transformation. Demonstrate accurate original-coordinate answers where justified and reliable continuation after explicit failures, or publish a deliberate supported-domain restriction with the remaining availability cost.

**Blocked by:** None (can start immediately; 17 — Reassess operational numerical readiness is complete).

**Status:** ready-for-agent

- [x] Reproduce the retained 1,024-row cyclic sequence, including the normal witness failure after two accepted replacements, from identical actual columns and RHS bits. Record primary, witness and recovery outcomes separately in both solve directions.
- [x] Evaluate a bounded transformation or request policy that addresses the failure. Explain how rounding, subnormal loss, witness defects and original-coordinate error enclosures are accounted for. Silent coefficient/RHS loss or a successful primary solve alone must not justify acceptance.
- [x] Independently validate every returned answer against the actual original system using point references or sufficient error bounds. Preserve backward limit 1e-12, supplied-system forward limit 1e-10, f64 operational arithmetic and explicit failure for genuinely unrepresentable answers.
- [x] Keep the maximum of three shared corrections and one numerical fresh-factorization attempt per operation. State and verify a finite raw-solve budget, including witness and failed work; operational acceptance must not use exact references or exhaustive unit probing.
- [x] Exercise the treatment before and after accepted updates and fresh refactorization. Verify that failed requests preserve the accepted basis and permit a subsequent supported request on that same basis.
- [x] Retain nearby subnormal controls, unsafe coefficient transformations, zero/tight budgets and unrepresentable mappings. Add focused regressions and a deterministic versioned demonstration with complete accepted, failed and unavailable outcomes and separate operational/reference costs.
- [x] Publish an adoption recommendation comparing availability and accuracy with the previous policy. If a safe general treatment is not established, document the precise supported-domain restriction and its consequences; do not describe conservative failure as resolved availability.

## Context and scope

Earlier subnormal work did not cover all additional witness requests introduced
by the supported lifecycle policy. The completed integrated reassessment shows
that those checks can reduce availability despite accurate primary answers.

Use the current supported policy as the baseline so this investigation can
start independently of ticket 18. Ticket 21 performs combined lifecycle
integration. Preserve historical evidence, the parent specification and
experimental eta cap 8. No evidence currently requires replacing faer.


## Comments

### Implementation completed — 2026-11-10

Evaluated an opt-in zero-witness fallback in the existing restricted supported
basis policy. A failed witness is retained as a failed raw attempt. The primary
answer is returned only when the unchanged original-coordinate enclosure proves
both limits with an explicit zero witness. Failed primary transforms remain
strict, no failed witness becomes a correction, and one fresh retry and three
shared corrections remain the limits (at most seven attempted raw solves).

The versioned replay reproduces identical historical actual columns and RHS
bits at caps 1 and 8, including the cap-1 normal failure after two accepted
replacements. Both policies retain before/after-update, fresh-snapshot, nearby
subnormal, tight/zero-budget, unsafe-coefficient, unrepresentable and
continuation cases. The baseline and fallback retain primary/witness/recovery
outcomes separately. All 882 returned answers across 1,554 operations pass an
independent exact original-system audit; 198 failures and 12 unavailable
operations remain explicit. Measured accepted requests improve from 266 to 322,
with remaining failures and the restricted supported domain documented.

See [the recommendation and reproduction report](../../../docs/subnormal-witness-availability.md)
and its linked complete raw capture, exact audit, actual-input fixtures and
validation record. Default acceptance, historical evidence, the parent spec,
faer and experimental eta cap 8 remain unchanged. Ticket 21 controls combined
lifecycle integration; this targeted result does not establish LP readiness.

Validation: all 90 Rust tests, typechecking, formatting, Clippy and all five
capture/evaluator tests pass. Separate Standards and Spec reviews have no
remaining findings. The duplicated recorder checkpoint replay suggested during
Standards review was removed; all 12,986 non-timing evidence records remain
unchanged, with a refreshed source-hashed capture and independent replay.
