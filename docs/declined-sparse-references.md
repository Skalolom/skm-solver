# Declined sparse request references — declined-references-v1

**All selected retained reference gaps are closed; operational availability is
unchanged.** Exact supplied-system references classify 200 declined diagnostic
candidates as accurate and 80 as inaccurate. The 3,242 records without a
candidate remain unavailable answers. This is offline evidence for ticket 26,
not an acceptance policy, general exact solver, or LP-engine gate decision.

## Inventory and conclusions

The [versioned corpus](benchmarks/declined-references-v1.json.gz) retains 3,524
records, 41 actual matrices and 196 system identities. It contains every
declined request above 20 rows from the ticket-18 and ticket-22 fresh captures,
every declined request above 20 rows from the complete ticket-23 planning
capture, and explicit retained singular/outside-f64/nonfinite controls. Warm-ups,
measurement repeats, cap variants, directions and correction budgets remain
separate records. Repetition does not imply additional distinct equations.

| Retained cohort | Accurate candidate | Inaccurate candidate | No candidate |
| --- | ---: | ---: | ---: |
| Ticket-22 signed-cycle/permuted, 37 rows | 200 | 56 | 0 |
| Ticket-18/22 accuracy-bound-rejected strong-scale, 64 rows | 0 | 24 | 0 |
| Planning signed-cycle operational requests, 37 rows | 0 | 0 | 320 |
| Planning strong-scale operational requests, 64 rows | 0 | 0 | 2,730 |
| Singular controls | 0 | 0 | 96 |
| Outside-f64 controls | 0 | 0 | 96 |

Two additional nonfinite matrix imports have no RHS request and perform no
solve/probe work. They are `NonfiniteInput`, not singular, outside-f64, or
unavailable-reference records. The table counts retained observations across
all repetitions, rather than unique candidates.

The signed-cycle candidates include 96 accurate and 32 inaccurate normal
candidates, and 104 accurate and 24 inaccurate transpose candidates. All 24
strong-scale diagnostic candidates are transpose requests. Their maximum
supplied-system relative error is `3.174993558e-5`; the signed-cycle maximum is
`1.953123412e-4`. Maximum exact backward error among all available candidates is
only `1.392766810e-16`. Small backward error therefore does not establish the
required forward accuracy on these supplied systems.

There are 180 ordinary exact point references, four outside-f64 references,
ten singularity certificates and two nonfinite import identities. These cover
3,330 ordinary-reference observations, 96 outside-f64 observations, 96 singular
observations and two imports. No selected system has an unavailable reference
or an indeterminate candidate classification. In particular, all 320 planning
requests previously labeled `UnavailableGeneralSparse` now have ordinary point
references. None has a returned operational answer.

The additional 2,730 planning strong-scale requests had sufficient basis
proofs but lacked returned-answer point results. They now also have exact
points. Their retained `S_STEP` records contain scalar diagnostics, without
candidate vector bits; those scalars cannot establish the accuracy of an
unavailable vector. The corpus preserves them as evidence, without inventing
candidate values.

## Original-bit identity and provenance

[`collect_declined_requests.py`](../scripts/collect_declined_requests.py)
re-extracts actual observations from SHA-256-pinned historical captures. For
the chunked planning capture, it verifies every compressed chunk and the
complete decoded stream against the pinned manifest. It matches every
previously unavailable planning-reference report entry and inventories all
other large declined requests as well. It never calls a matrix/RHS generator.

Fresh inputs retain complete dense f64 bit strings, including signed zero.
Planning inputs retain actual `S_MATRIX` sparse entries at the event's actual
basis revision; absent structural entries are represented as positive zero in
the shared dense table. Actual row/column positions are preserved. Retained
RHS bits are used directly, including rounded generated RHSs and direct RHSs.

Each reference key includes dimension, complete actual matrix and RHS bits,
direction, scaling-factor bits, recorded proof ordering, basis label and basis
revision. Even mathematically equivalent signed-zero, scaling, ordering or
revision changes invalidate a cached reference. Candidate bits, generating
vectors and configured limits are additionally included in the metric cache
identity. Every original outcome and emitted work counter is retained in the
request evidence and compared with a fresh extraction during verification.

The JSON corpus has `matrices` (SHA-256 of complete matrix-bit strings),
`references` (system-keyed proofs), and ordered `requests` with complete input
context, matrix-table references, original evidence and exact metrics. Its
version, finite resource limits, history hashes and summary are mandatory.
There are no timestamps or performance observations inside the corpus. JSON
keys and request order are canonical; gzip uses level 9 and modification time
zero. Rebuilding from the pinned history produces identical bytes.

## Reference reliability and metrics

[`evaluate_declined_references.py`](../scripts/evaluate_declined_references.py)
uses Python standard-library `Fraction` arithmetic. IEEE binary64 values are
converted to exact rational values. Sparse rational Gaussian elimination uses
the first nonzero pivot; it does not reuse faer factors, eta updates, comparison
proofs, f64 differential solves, or known generating vectors.

For each point, the verifier independently substitutes every rational component
into every original equation and requires exact equality. A separate modular
elimination verifies full rank modulo the fixed prime `2147483647`. All input
denominators are powers of two and invertible modulo this prime. Full modular
rank implies a nonzero rational determinant and therefore uniqueness. A modular
rank failure would be an unavailable uniqueness certificate, not proof of
singularity. Singular systems instead carry a verified nonzero rational null
vector. These certificates establish singularity even if a particular RHS is
consistent; no unique point is claimed.

An exact reference is also represented as an infinity-norm ball centered on
the rational point with rational radius zero. Positive, negative, nonfinite,
missing or incompatible enclosures are rejected. Version 1 does not claim
support for positive-width reference enclosures. `OutsideF64` means the exact
point's infinity norm exceeds maximum finite f64; it does not by itself prove
that every finite approximate candidate would violate the accuracy limits.

Metrics are rational strings, or explicit JSON `null` when unavailable:

- Supplied-system forward error: `||candidate - point||∞ / max(1, ||point||∞)`.
- Backward error: `||A candidate - rhs||∞ / (||A||∞ ||candidate||∞ + ||rhs||∞)`,
  using the residual itself when the denominator is zero.
- Generating-vector error: candidate relative to the retained generating
  vector; RHS-generation error: exact supplied-system point relative to that
  vector. The generating-vector norm is the normalization for both metrics.
- RHS-generation residual: exact `||A known - rhs||∞`.

The direction selects the original matrix or its transpose for every metric.
Both forward and backward limits must pass for `Accurate`; limits are exact
rational values of the original emitted f64 policy limits (`1e-10`, `1e-12`).
An available candidate with a proved violation is `Inaccurate`. Without a point
reference, passing backward error would leave `Indeterminate`, with unavailable
forward error. A missing candidate is always `UnavailableAnswer`. Nonfinite
candidates have their own category. Reference kind and original outcome remain
separate from candidate accuracy.

Across the corpus, maximum candidate/generating-vector error is
`1.955034213e-4`, maximum RHS-generation point error is `7.314801704e-6`, and
maximum RHS-generation residual is `2.384185791e-6`. These maxima concern
different quantities and need not occur on the same request. Direct-RHS records
retain `known=none`; missing generating-vector metrics remain `null`, never zero.

## Costs, limits and reproduction

Exact arithmetic, modular rank checks, corpus construction, verification and
all historical/exhaustive evidence are outside operational timing and work.
No Rust source or numerical default changes. Experimental eta cap 8, both
accuracy limits, correction/refactor budgets and every historical decision are
preserved. Accurate declined candidates stay declined.

Reference limits are dimension 128, two million elimination updates per system,
and 262,144 bits per stored elimination numerator/denominator. Arithmetic uses
arbitrary precision within those limits. There is no hard memory or wall-time
cap. A dimension/update/fraction limit or inconclusive modular certificate
produces `UnavailableReference` with a concrete reason; it cannot yield a zero
error or a fabricated point. These limits are tested but not reached by the
selected corpus. This method makes no general large-sparse performance claim.

[Build costs](benchmarks/declined-references-build-cost-v1-2026-11-12.json) and
[verification costs](benchmarks/declined-references-verify-cost-v1-2026-11-12.json)
record extraction, reference/corpus time, total offline elapsed time, exact
arithmetic limits, Python/platform and source hashes, and whole-process peak
RSS. The reference/corpus interval includes exact work, parsing/encoding,
compression or decoding, and proof/metric checks. It is not a pure arithmetic
benchmark. Peak RSS includes all extraction/corpus caches and IO; it is not
solver-owned storage. Operational work added is zero.

On the recorded macOS ARM64/Python 3.14.6 run, building takes 12.714 seconds
(7.717 extraction, 4.997 reference/corpus) with peak RSS 630,751,232 bytes.
Verification takes 11.187 seconds (7.815 extraction, 3.371 reference/corpus)
with peak RSS 753,860,608 bytes. These are whole offline process observations.

```sh
python3 scripts/evaluate_declined_references.py build /tmp/declined-references-v1.json.gz --cost /tmp/declined-build-cost.json
python3 scripts/evaluate_declined_references.py verify docs/benchmarks/declined-references-v1.json.gz --cost /tmp/declined-verify-cost.json
DECLINED_REFERENCE_CORPUS=docs/benchmarks/declined-references-v1.json.gz python3 -m unittest discover -s scripts -p test_declined_references.py
```

Verification re-extracts history and rejects missing/duplicate records, changed
matrix/RHS/direction/scaling/ordering/revision evidence, altered results or
metrics, invalid exact enclosures, invalid uniqueness/null-vector certificates,
or modified outcomes/work. Running with Python optimization is rejected because
the evidence verifier requires assertions. Focused tests exercise the public
offline evaluator and corpus CLI boundaries agreed for this ticket.

[Validation results](benchmarks/declined-references-validation-v1-2026-11-12.txt)
record the deterministic corpus SHA-256, complete verification, 13 focused
tests, the full Rust/Python suites and independent Standards/Spec reviews.
All 100 Rust and 25 enabled Python tests pass, including the full-corpus CLI
test. Forty-five pre-existing opt-in historical evidence tests are skipped
without their separate capture environment variables. Typechecking, rustfmt
and Clippy pass, with only the existing unused `Infeasible` warning.

The reference-availability limitation is closed for these retained families.
General wider operational acceptance, new-policy lifecycle integration and
LP-engine readiness remain questions for tickets 27–29. Historical reports and
the parent specification retain their original observations and conclusions.
