# Sign and formulation assessment

The separate mapping audit compares **all exact decimal source cells** from
both complete independent decoder outputs, not just headings or dimensions.
It also verifies every ordinary coefficient, explicit bound record/default,
objective, RHS, marker start/end, group member and equality RHS. The only
common coefficient difference is `BP15..T3` / `ZP15T306`: `-1` in STANDGUB
and STANDATA; `+1` in STANDMPS. Both are exactly representable binary64
values, so rounding cannot explain this difference. No saved sign changed.

The 108 marker columns and one ENDX column are metadata, not 109 missing
decision variables. The retained marker formulation has 1,184 columns;
removing those declarations gives the same 1,075 ordinary variables as both
distributed ordinary MPS files. The mapping records every removed metadata
coordinate, ordinary variable coordinate and row name. The complete marker
bytes and both decoder outputs remain available for inspection.

Under the distributed explicit-equality interpretation, every group membership
and RHS matches STANDMPS exactly. This gives an assessable mathematical
marker-to-explicit-row conversion **except for the preserved common sign**;
it is not an unqualified equivalence certificate. The marker-stripped screen
is checked only as a diagnostic, never substituted for the complete LP.

Let `z = ZP15T306`, and let `r(x)` be the sum of all other terms in
`BP15..T3`. The two equalities are `r(x)-z=0` and `r(x)+z=0`, with RHS zero.
Their difference is exactly `2z`. Every point satisfying both must have
`z=0`. Thus identity-coordinate feasible-set equivalence would require that
each feasible set force `z=0`; proving that implication in only one model
would not suffice. More general variable or row transformations would need
to preserve *all* rows, bounds, objective and intended request. No such
transformation is established by this audit.

The two saved optimal candidates have nominal `z=0`, consistent with either
row at those points. They are approximate, not exact feasible witnesses.
Even exact agreement at an optimum would not establish equality of feasible
sets or identify the paper-era formulation. Likewise, the failed identical-row
test does not prove inequivalence. This investigation supplies neither an exact
separating feasible point nor a proof that the sign is immaterial.

Netlib's notes assert a conversion relationship but do not explain this cell.
The paper documents refinery lineage and explicit GUB conversion; its table
does not identify every coefficient. Company inputs, modification history and
paper-era source remain Unavailable. Pattern symmetry is not authority to
correct `+1` to `-1`. No unsupported source story is inferred.

Assessment for final review: the decoder/GUB uncertainty is narrowed to a
complete enumerated conversion and a single retained sign discrepancy, but
the complete documented-formulation relationship required for a positive
example remains unestablished. Proposed disposition: **negative complete-example
result for this bounded attempt**, with no global inequivalence claim.
Final publication closes this attempt without a retry or successor.
