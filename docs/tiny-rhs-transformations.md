# Tiny RHS transformations — rounded-primary-v1

Recommend the **opt-in `rounded_primary_rhs` treatment for ticket 27's combined lifecycle evaluation**. It recovers certified normal and transpose answers lost by strict primary RHS underflow checks. Keep `BoundedPolicy::revised()` unchanged until that integration. This does not establish universal subnormal availability, broader basis readiness, or LP-engine readiness; faer, the parent specification and experimental eta cap 8 remain unchanged.

## Frozen policies and original equations

The selected baseline is `BoundedPolicy::revised()` at starting commit `875de41b3dc46de0e6408ce33bdc7305b132fff5`: broader comparison readiness and zero-witness fallback enabled, strict primary RHS transformations, and the existing guarded answer mapping. `rounded-primary-v1` differs only by enabling `BoundedPolicy::rounded_primary_rhs`. Default and revised constructors leave this switch false. The extracted raw-solve helper follows the same strict path when false; added stage names and mapping records change diagnostics, not baseline arithmetic.

For supplied bits B and b, fixed positive factors R,C form computational S=fl(fl(R B) C). Normal requests compute d=fl(R b), solve S y=d, and map x=fl(C y). Transpose requests compute d=fl(C b), solve S^T y=d, and map x=fl(R y). These are computational representations; the accuracy contract always concerns **B x=b or B^T x=b using the original supplied bits**. Neither the rounded coefficient representation nor d becomes replacement input data.

Coefficient transformations remain strict: overflow, a nonzero product becoming zero, or a subnormal product that fails the historical reverse division check is refused. Normal rounding is already permitted. Primary RHSs previously used that same rule. The experiment additionally permits a finite subnormal or zero primary product after that strict check fails, records the input/factor/result bits and attempted solve number, and uses that rounded computational RHS. It does not allow overflow or nonfinite operands, change factors, normalize the request, or spend extra solves. Incoming witness/correction RHSs remain strict.

The existing answer mapping still permits finite tiny quantization only with its separate original-coordinate backward allowance. It records each rounded product and retains the prior mapping guard. No answer mapping or coefficient rule is weakened by this investigation. Overflow and insufficient mapping allowances remain explicit failures.

## Why permitted loss is enclosed

The primary LU/eta answer is an untrusted candidate. The final comparison proof uses the original B and b, arbitrary witness z, positive original-coordinate weights w, and a verified contraction q<1. In the appropriately ordered requested equations, it bounds

```
rho >= max_i |b - B*x - B*z|_i / |B_ii*w_i| / (1-q)
|x_exact - x|_i <= |z_i| + w_i*rho.
```

The full original-equation defect includes primary transformation loss, coefficient roundoff, numerical solve error and answer quantization. No term is replaced by a bound on the rounded RHS alone or silently treated as caller input uncertainty. Existing FMA product remainders, compensated accumulation, outward positive operations and minimum-subnormal allowances remain unchanged. The proof does not assume that either LU answer or witness is accurate.

If a witness fails, retain its failed raw attempt and test an explicit zero witness with the complete original defect. A failed witness is never applied as a correction. Missing primary answers, insufficient enclosures, overflow, stagnation and exhausted corrections still refuse the request. Witness fallback success cannot repair an unavailable primary transform.

Acceptance requires supplied-system relative forward error <=1e-10 and normwise backward error <=1e-12, or both configured tighter limits. Relative error uses `||error||inf/max(1,||exact||inf)`. The operational enclosure uses its existing outward bound and denominator lower bound. Requirements are finite IEEE binary64 round-to-nearest arithmetic, gradual underflow, correct FMA/adjacent-float operations and no fast-math reassociation. Operational decisions contain no reference solve, generating vector, exact arithmetic, exhaustive unit requests or fixture identity.

## Representability and refusal classifications

The offline audit reports the operational refusal stage separately from exact-reference range and f64-candidate feasibility. For small nonsingular systems it computes exact point references from actual bits. It rounds each exact component to its nearest finite f64 lattice value (saturating at MAX outside range), checks that candidate with exact original equations, and can prove impossibility from a minimal forward lattice distance. For diagonal cases it can also prove a backward barrier: if requested backward tolerance e satisfies amin>e*amax, any feasible x must satisfy

```
||x||inf <= ||b||inf / (amin-e*amax).
```

The resulting upper bound on every feasible backward denominator, combined with the independently minimal diagonal lattice residual, can prove no f64 candidate meets the backward limit. Other unsuccessful candidate checks remain **Unresolved**, not impossibility claims.

For `diag(3,1)` and isolated b=(minimum-subnormal,0), the audit proves a backward barrier. For b=(minimum-subnormal,1), x=(0,1) meets both limits and the full original enclosure can certify it. Nearby b=(3*minimum-subnormal,0) has an exactly representable point answer, yet retained operational subnormal allowances can still make its enclosure unavailable. These are different causes.

The `outside-f64` case has an exact answer around 1e400, with a forward-distance proof excluding every finite f64 answer. In contrast, `near-range` uses B_00=nextDown(1), b_0=MAX: its exact answer exceeds MAX, but the finite MAX candidate meets the requested limits. That request still fails numerically in this experiment. It is explicitly **OutsideF64 / FiniteCandidateMeetsLimits**, never labelled impossible or repaired by this policy. Stages retain coefficient transformation, primary RHS transformation, numerical solve, answer mapping, accuracy enclosure and unavailable basis; unclassified causes remain explicit.

## Work, checking and storage bounds

For configured shared corrections 0<=R<=3, at most two primary attempts and R+2 witness attempts give **R+4<=7 attempted raw solves**. Failed RHS transformations and failed witnesses count, even before LU. Each correction consumes a successful witness already counted. At most one numerical fresh-factorization attempt is made per operation; recovery commits only on success, preserving original columns and prior eta state on failure.

A request makes at most R+2<=5 original enclosure attempts and five ordinary original residual passes. Each of the seven raw attempts has at most one guarded answer-mapping check and its additional residual/uncertainty passes: at most seven mapping checks and twelve original residual computations in total. There are at most seven underlying scaled numerical solves/checks. Vector RHS/answer transformations visit at most seven n-component vectors each; at most two n-component primary transforms can take the new rounding path. Early errors spend a prefix of these limits. The existing cached comparison proof search is confined to factor/replacement operations (two orderings, 132 checks, 128 weight passes maximum); a numerical fresh retry does not repeat it. Initialization performs zero raw solves; replacement at most one.

The recorder retains attempted-solve numbers, all primary/witness failures, each quantized mapping, correction/refactor counters, enclosure candidates and residual RHS bits for the experiment, every completed enclosure and failed checking outcome. Experimental trace storage is O((R+2)n) text on top of existing sparse basis/proof storage, with at most five candidate/witness/residual/bound vector groups, 2n primary rounding records and 7n answer rounding records. Input declarations add at most one comparison, two inverse bounds and twice the number of declared coefficient-radius visits. They add no raw solve. Bounds and counts include failed work; they are finite operation bounds, not wall-time guarantees.

Observed maxima are **0 / 1 / 4 raw attempts** for initialization/replacement/request, one numerical fresh attempt, two original enclosure results and two mapping checks. No correction was needed on this corpus. Existing refinement regressions cover the remaining shared-correction path; the experiment does not claim to have saturated seven attempts. Timing includes diagnostic serialization and allocations, which are more extensive for experimental enclosure traces; it is not a clean speed comparison between policies.

## Evidence, outcomes and costs

The [actual-bit fixture](benchmarks/tiny-rhs-fixtures-v1.json) pins identical primary inputs across modes and repeats, outcomes, and the historical witness fixture's hash. Every cyclic scaling, actual matrix snapshot, replacement and request is compared directly against ticket 20's retained actual-bit digests. Historical inputs, artifacts and parent spec are untouched. The [complete capture](benchmarks/tiny-rhs-v1-2026-11-12.txt.gz) retains source/executable digests, locked build, toolchain, host, environment, exact child resources, and all accepted/failed/unavailable operations. The [independent reference report](benchmarks/tiny-rhs-reference-v1-2026-11-12.txt.gz) classifies every request and gives costs by case, policy, phase and outcome. The [validation record](benchmarks/tiny-rhs-validation-v1-2026-11-12.txt) records checks and review.

There are **96 sessions and 7,602 operations**, with one warm-up and two measured rounds; policy order reverses in the middle round. Twelve small/strong controls and four retained 1,024-row cyclic sessions per mode/round retain isolated and mixed magnitudes, zero/minimum-normal/nearby subnormals, nonbinary factors, both directions, budgets 0/3, backward limit zero, forward limit 1e-320, strong scaling, unsafe entering coefficients, singular bases, out-of-range references and same-basis continuation. All 16 cyclic replacements are retained at caps 1 and 8 with budgets 0 and 3.

| Measured requests | Supported | Numerical failure | Unavailable |
| --- | ---: | ---: | ---: |
| Selected baseline | 1,282 | 870 | 220 |
| Rounded primary | 1,492 | 660 | 220 |

The 210 additional measured answers (105 per round) include both directions, zero correction budgets, nonbinary scaling and five strongly scaled requests per round. Counts include repeated caller-declaration variants. No supported baseline answer is lost. Of 410 measured primary RHS transformation refusals, 210 become supported; the other 200 reach explicit enclosure/mapping refusals. All cyclic requests remain supported under both policies. Coefficient rejection, singular initialization, tight backward limits, representability barriers and accurate but declined cases remain visible.

Across all rounds and policies **4,161 returned answers** pass independent exact supplied-bit checks. Maximum small-system point error is 1.110224e-16, maximum large supplied-error bound 1.366429e-16, and maximum backward error 2.220447e-16. The audit additionally verifies **3,138 intermediate experimental enclosures**, including declined candidates, and **2,106 exact input-box corners**. These are evidence counts including repeated trials. Known-vector error (maximum 1.110224e-16) and RHS-generation error are kept separate; the retained binary cyclic requests have zero exact RHS-generation residual. Large systems use original-equation sufficient bounds, not a second f64 LU or assumed generating answers.

Unknown input declarations remain confidence-unavailable even when nominal solving succeeds. Fixed means the caller asserted exact supplied inputs. Boxes retain caller radii at the original coefficient positions and requested RHS coordinates, including structural zeros; transpose only transposes coefficient uncertainty. Nonfinite/negative declarations remain invalid, and unsupported boxes remain separate from nominal success. Computational rounding does not manufacture imported-input confidence or inflate caller radii to hide numerical error.

Source/provenance, inventory, deterministic repeats, actual-bit mappings, work bounds, state preservation, complete original-equation enclosures and all returned answers are audited. Trace schemas are mandatory, and an independent compensated/FMA reconstruction checks the actual witness RHS bits. Tests reject missing, duplicated, truncated and altered records, false answers/bounds, deleted or altered witness RHSs, invalid mappings and invalid work counts. Operational child costs exclude build/metadata and offline references. Reference checking time is reported separately; phase timers overlap and must not be summed. Short repeated timings do not establish a speedup.

## Reproduction and adoption boundary

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/tiny-rhs-v1.txt --tiny-rhs
python3 -B scripts/evaluate_tiny_rhs.py /tmp/tiny-rhs-v1.txt > /tmp/tiny-rhs-reference.txt
TINY_RHS_EVIDENCE=/tmp/tiny-rhs-v1.txt python3 -B -m unittest discover -s scripts -p test_tiny_rhs.py
```

A release capture exiting zero means recording completed, not universal solve success. The evaluator requires the source checkout matching its capture hashes; debug builds decline the study. Python uses only its standard library. Fixture creation is an explicit offline `--freeze` operation, not an evaluator side effect or operational oracle.

Adopt only as an opt-in candidate for lifecycle evaluation: strict coefficients, the selected sufficient comparison domain, finite primary products, existing answer mapping, and complete original-coordinate enclosures remain prerequisites. No normalization rescue is attempted for intermediate overflow or poor isolated representability, and the near-MAX accurate candidate remains numerically unavailable. These limitations are deliberate, evidence-backed refusals. Ticket 27 still owns combined lifecycle adoption and subsequent readiness work still owns the LP-engine planning gate.
