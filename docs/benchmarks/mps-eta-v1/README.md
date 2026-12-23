# Eta basis updates on five Netlib LPs

Eta mode used **308 full LU factorizations instead of 2,989** across the five solves, a reduction of 89.7%. The sum of per-model median solve times fell from 19.010 s in the current full control to 12.658 s with eta (33.4% less). The corresponding baseline from ticket 126 was 18.491 s (31.5% less with eta).

STANDMPS accounted for most of the time difference. Its pivot count also fell from 2,174 to 1,562. Different rounding in basis solves can change pivot choices, so these timings reflect both the cost per pivot and the number of pivots. On AFIRO, ADLITTLE and STANDATA the eta runs took more pivots. All five eta solve medians were below the new control. AFIRO alone was slower than the historical solve baseline (+11.6%, or 0.0585 ms). Its three eta samples ranged from 0.5610 to 1.0038 ms, so the small-model differences warrant caution. All five end-to-end medians improved against both comparisons.

AFIRO and STANDMPS each triggered one numerical retry per eta solve. Fresh LU recovered both. No run ended in numerical failure.

## Basis work per solve

The baseline and the new full control produced byte-identical solution files for each LP, including pivot counts. Each full run used an initial LU, one LU per pivot and a Phase II restart. Each eta run used one initial LU. Auxiliary LU counts were zero throughout. The four rightmost columns account for every subsequent LU in eta mode.

| Model | Full pivots | Full LU | Eta pivots | Eta Phase I updates | Eta Phase II updates | Eta total LU | Limit | Rejected replacement | Failed check | Verification |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 36 | 38 | 40 | 29 | 7 | 7 | 4 | 0 | 1 | 1 |
| SC50B | 48 | 50 | 48 | 32 | 11 | 8 | 5 | 0 | 0 | 2 |
| ADLITTLE | 261 | 263 | 266 | 139 | 95 | 35 | 32 | 0 | 0 | 2 |
| STANDATA | 460 | 462 | 470 | 232 | 180 | 61 | 58 | 0 | 0 | 2 |
| STANDMPS | 2174 | 2176 | 1562 | 724 | 644 | 197 | 194 | 0 | 1 | 1 |
| Total | 2979 | 2989 | 2386 | 1156 | 937 | 308 | 293 | 0 | 2 | 8 |

## Independent solution checks

Each of the 40 invocations passed the absolute tolerance of 1e-7. The validator uses exact rational products of the imported binary64 data and printed variable values. It checks every name, original row and variable bound, then compares the recomputed objective with both the printed objective and the reference. Violation is the largest absolute row or bound violation. Error is the absolute difference between the recomputed objective and the reference.

| Model | Reference | Full violation | Full error | Eta violation | Eta error |
| --- | ---: | ---: | ---: | ---: | ---: |
| AFIRO | -464.7531428571428 | 1.78e-14 | 7.73e-14 | 1.42e-14 | 7.73e-14 |
| SC50B | -70.0 | 5.68e-14 | 0 | 5.68e-14 | 0 |
| ADLITTLE | 225494.9631623805 | 1.88e-13 | 1.89e-10 | 1.84e-13 | 1.44e-10 |
| STANDATA | 1257.6995 | 4.26e-14 | 5.68e-14 | 4.26e-14 | 5.68e-14 |
| STANDMPS | 1406.0175 | 1.04e-13 | 2.13e-14 | 1.04e-13 | 2.13e-14 |

## Solve time in milliseconds

| Model | #126 median | Full median | Eta median | Eta vs #126 | Eta vs full |
| --- | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 0.5028 | 0.9602 | 0.5613 | +11.6% | -41.5% |
| SC50B | 1.3039 | 1.3182 | 0.7432 | -43.0% | -43.6% |
| ADLITTLE | 13.7635 | 13.7011 | 9.8795 | -28.2% | -27.9% |
| STANDATA | 1714.3021 | 1740.0610 | 1594.9873 | -7.0% | -8.3% |
| STANDMPS | 16761.6003 | 17254.2307 | 11051.7267 | -34.1% | -35.9% |

## End to end time in milliseconds

| Model | #126 median | Full median | Eta median | Eta vs #126 | Eta vs full |
| --- | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 4.4235 | 6.7010 | 4.0218 | -9.1% | -40.0% |
| SC50B | 4.3972 | 5.4087 | 4.1487 | -5.7% | -23.3% |
| ADLITTLE | 17.3147 | 18.0061 | 13.8397 | -20.1% | -23.1% |
| STANDATA | 1722.7129 | 1748.7288 | 1605.0560 | -6.8% | -8.2% |
| STANDMPS | 16772.3901 | 17266.8757 | 11062.6809 | -34.0% | -35.9% |

## How the solver maintains the basis

Both modes use the same two-phase primal revised simplex pivot search and 10,000-pivot limit. An exchange updates the numerical basis and the basic column indices together. Eta mode retains the sparse LU and applies the inverse updates in order for normal solves and in reverse order before the LU solve for transposed systems.

- **Limit** counts fresh candidate factorizations on every eighth consecutive exchange. This caps the stored chain at seven updates, following the prototype recovery policy.
- **Rejected replacement** counts fresh candidate factorizations after a rejected eta, including a relative pivot of 1e-12 or smaller. A fresh candidate must pass a transposed solve for the replaced position before publication. If recovery fails, the previous basis stays intact.
- **Failed check** counts retries of the current basis after a solve or numerical decision failed. The solver checks backward error against the actual columns at 1e-12. It retries the decision once with a fresh LU, without counting another pivot.
- **Verification** counts fresh checks before leaving Phase I or reporting a final result when updates remain. The solver repeats the decision with fresh factors, so the next decision may still be a pivot.

## Reproduction

The [baseline](../mps-baseline-v1/README.md), [full control](full/report.json) and [eta run](eta/report.json) use the same five input hashes, reference objectives, machine, lockfile and toolchain. Both new runs used one release executable built from `f74aaca101f66498988604b4ad16f451ca3b27b7` on an Apple M4 (Mac16,13, 10 CPU cores, 24 GiB), macOS 26.6.2 arm64, Rust 1.99.1 and Python 3.14.6.

After review, revision `d4ecc3ce9481ea3dfa55729a7f5c8ad21b8d46d6` separated basis mode from counters and classified errors after a failed retry. A release rerun of all ten model and mode combinations reproduced the archived solution files byte for byte, including pivot counts. All validation metrics, LU counts, update counts and trigger counts also matched. The timings above remain those of the original measured revision.

The runner completed the full cohort first, then the eta cohort. For each model it started one warm-up process and three timed processes in sequence. Solve time includes bound transformations, both phases, all basis work and internal numerical checks. End-to-end time includes process startup, file loading, parsing, final checks and output capture. Independent validation and archiving occur outside both timers. The JSON reports include all individual samples and the minimum, median and maximum of each timed stage. Each model has one saved solution per mode because all four outputs within a mode matched exactly.

Run from the repository root with fresh output directories and the actual hardware description.

```sh
python3 -B scripts/run_mps_benchmark.py /tmp/skm-full --basis full --machine "Apple M4, Mac16,13, 10 CPU cores, 24 GiB RAM"
python3 -B scripts/run_mps_benchmark.py /tmp/skm-eta --basis eta --machine "Apple M4, Mac16,13, 10 CPU cores, 24 GiB RAM"
```

Recheck the archived solutions, counts and timing summaries with the following commands. Reproducing the timings requires a new measurement.

```sh
python3 -B scripts/run_mps_benchmark.py docs/benchmarks/mps-baseline-v1 --verify
python3 -B scripts/run_mps_benchmark.py docs/benchmarks/mps-eta-v1/full --verify
python3 -B scripts/run_mps_benchmark.py docs/benchmarks/mps-eta-v1/eta --verify
```

For individual solves use `skm-solver --solve-mps [--basis=eta|full] file.mps`. The solver defaults to eta. The `--benchmark-mps` command defaults to full for compatibility with the earlier baseline. Pass an explicit mode when comparing commands. To run the regression suite in each mode use the following commands.

```sh
SKM_MPS_BASIS=full CARGO_PROFILE_DEV_OPT_LEVEL=3 python3 -B scripts/test_solve_mps.py
SKM_MPS_BASIS=eta CARGO_PROFILE_DEV_OPT_LEVEL=3 python3 -B scripts/test_solve_mps.py
```
