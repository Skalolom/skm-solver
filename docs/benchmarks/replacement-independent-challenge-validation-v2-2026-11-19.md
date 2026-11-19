# Ticket 65 validation and independent review

User-confirmed review base: `e4f16402bd739dae6fe2fc868d2525d3023dd57d` on
`integrate/ticket-06-reliability`. Review used the staged ticket-65 files against
that base, before committing; unrelated pre-existing staged files were excluded.
The implementation and frozen evidence were already present in the workspace
when this completion/validation pass began.

Target freeze SHA-256:
`6fb8b9d298e017a6dcb2f54929e2055d25340838f4b4aea335c8f2c412b69eb1`.
The [independent freeze](replacement-independent-challenge-v2-frozen.json)
pins the existing audit sources, target evidence and earlier failed/successful
captures. No frozen source or mathematical evidence changed during review.

## Validation

- `cargo check --locked --all-targets`: pass.
- `python3 -m unittest discover -s scripts -p test_replacement_challenge.py`:
  five passed in 5.372 seconds, including public checker corruptions and exact,
  short and zero checking allowances.
- `python3 scripts/challenge_replacement.py audit /private/tmp/ticket65-verification-20261119.json`:
  pass under the existing freeze. Reconstructs all 140 actual request/partner
  associations and 206 declines; independently checks 134 Optimal packets,
  six reservation refusals, 21 controls, two singular-construction refusals
  and 52 public checker invocations. The original numerical candidates classify
  as 114 Accurate and 26 Inaccurate; 114 supported packets have nonzero objective.
  Zero new supported binary64 basis answers or resolved original declines.
- Fresh replay records, mathematical controls, inventory, inherited/new cost
  audit, singular controls, accuracy/coverage counts and verdict exactly match
  the published independent evidence. The evidence digest matches its cost
  sidecar and frozen association. The audit verifies the frozen source hashes.
- `cargo test --locked`: 113 passed, zero failed, in 13.92 seconds.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 217 discovered,
  139 passed, 78 skipped, zero failures, in 141.465 seconds. Existing
  fixture/environment skips are not successful historical corpus replays;
  the ticket-65 actual-input audit ran separately as stated above.
- Both new Python files parse successfully with `ast.parse`.
- `cargo fmt --check`: pass.
- `cargo clippy --all-targets --locked`: pass with the pre-existing unused
  `SimplexResult::Infeasible` warning. No Rust source changed.
- Scoped staged `git diff --check`: pass.

The fresh audit is an additional offline verification, without supervisor RSS
sampling. Its enclosing time, peak RSS and all completion/review work are
Unavailable as aggregate costs; they are outside the frozen experiment's
performance sample. It neither enlarges operational budgets nor repairs the
earlier sandbox attempt's unavailable measurements. The preserved successful
audit runs and failed setup remain separate in the [report](../replacement-independent-challenge.md).

## Standards

Documented standards: no breaches found in the scoped staged files. The report
explicitly surfaces ADR 0003's exact-certification conflict and preserves
ADR 0008, satisfying `docs/agents/domain.md`'s “Surface ADR conflicts” rule.
Solver changes are absent, so Rust-specific implementation/test rules do not apply.

One nonblocking judgement-call smell:

- **Duplicated Code — `scripts/challenge_replacement.py:219–225, 275, 329–333`.**
  Enforcement repeats freeze metadata: `self.products <= 8_000_000` versus
  `reference_products=8_000_000`, and `n <= 512 ... <= 262144` versus
  `reference_dimension=512` / `reference_entries=262144`. A future allowance
  change could update the declaration without updating enforcement. A subsequent
  separately frozen revision could derive both from named constants. This is a
  maintainability heuristic, not a standards violation or reason to retune the
  current frozen audit.

No additional actionable smells identified in the tests, report, ticket or
evidence artifacts. Tooling-enforced issues were excluded.

## Spec

One P2 finding from the independent reviewer:

> Distinguish an infeasible candidate's objective difference from a verified
> gap. Ticket 65 requires independently verifying “every claimed original-model
> primal/dual/gap/infeasibility/unboundedness result.” The audit accepts
> `result["gap"]` with valid signs and stationarity but without primal
> feasibility. Its published `rounded-third` probe therefore passes with
> `upper=null`, `primal_feasible=false`, and negative
> `gap=-1/54043195528445952`. The contract defines an optimality gap using a
> feasible upper bound and valid lower bound; this value is only an infeasible
> candidate's objective difference. Flag the frozen producer's field as a
> defect, or explicitly classify it as an uncertified diagnostic excluded from
> verified gap claims. Preserve the frozen target and update the assessment
> accordingly.

Resolution: the report and ticket now explicitly disclose this frozen-output
defect, classify the value as an uncertified objective difference and exclude
it from verified gap claims and irreversible decisions. Future output-contract
corrections require their own freeze and affected-case replay. No target/audit
acceptance, confidence, arithmetic, representation, transformation, mapping,
configuration, source/build, domain or budget changed; the original negative
capture is preserved. Supported Optimal/Gap conclusions still require both
feasible primal and valid dual witnesses. The 134 supported Optimal conclusions
and recommendation to retain the architecture remain unchanged.

The independent Spec reviewer rechecked the disclosure and confirmed the
finding resolved for this assessment, with no remaining Spec findings.

Standards: zero violations, one nonblocking duplication heuristic. Spec: one
finding addressed through explicit assessment disclosure; no frozen-source
retuning or replacement performance experiment.
