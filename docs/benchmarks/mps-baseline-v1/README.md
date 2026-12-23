# Netlib baseline for full basis refactorization

All five LPs matched their reference objectives in all 20 runs on 23 December 2026. A single pass through the five LPs required **2,989 full LU factorizations** for 2,979 pivots. STANDMPS accounted for 2,176 factorizations and had a median solve time of 16.762 seconds. The timings cover the entire solve and do not isolate the cost of LU.

The [raw measurements](report.json) include input and executable hashes, reference values, validation results, toolchain details and individual samples in nanoseconds. The run used an Apple M4 (Mac16,13, 10 CPU cores, 24 GiB RAM), macOS 26.6.2 arm64, rustc and Cargo 1.99.1, and Python 3.14.6.

## Work and solution quality per solve

Counts were identical across runs of each model. The objective column shows the solver output. The last two columns give the largest absolute violation across original rows and variable bounds, and the absolute difference between the independently recomputed objective and the reference.

| Model | Pivots | Initial LU | Refactorizations | Auxiliary LU | Total LU | Objective | Max violation | Objective error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AFIRO | 36 | 1 | 37 | 0 | 38 | -464.75314285714285 | 1.78e-14 | 7.73e-14 |
| SC50B | 48 | 1 | 49 | 0 | 50 | -70.0 | 5.68e-14 | 0 |
| ADLITTLE | 261 | 1 | 262 | 0 | 263 | 225494.9631623803 | 1.88e-13 | 1.89e-10 |
| STANDATA | 460 | 1 | 461 | 0 | 462 | 1257.6995 | 4.26e-14 | 5.68e-14 |
| STANDMPS | 2174 | 1 | 2175 | 0 | 2176 | 1406.0175 | 1.04e-13 | 2.13e-14 |

## Wall time in milliseconds

Each cell gives the median / minimum / maximum over three measured runs. Stage medians are computed independently.

| Model | Load | Parse and import | Solve | End to end |
| --- | ---: | ---: | ---: | ---: |
| AFIRO | 0.0214 / 0.0189 / 0.0363 | 0.0425 / 0.0408 / 0.0772 | 0.5028 / 0.4980 / 1.0683 | 4.4235 / 3.5141 / 6.9227 |
| SC50B | 0.0187 / 0.0173 / 0.0198 | 0.0512 / 0.0493 / 0.0515 | 1.3039 / 1.2835 / 1.4136 | 4.3972 / 4.3724 / 4.6488 |
| ADLITTLE | 0.0265 / 0.0244 / 0.0274 | 0.1520 / 0.1510 / 0.1651 | 13.7635 / 13.6406 / 13.9750 | 17.3147 / 17.2113 / 17.3795 |
| STANDATA | 0.0365 / 0.0354 / 0.0373 | 3.3718 / 3.3400 / 3.8532 | 1714.3021 / 1708.6672 / 1778.7780 | 1722.7129 / 1717.4016 / 1787.8279 |
| STANDMPS | 0.0451 / 0.0437 / 0.0479 | 4.4664 / 4.3724 / 4.4823 | 16761.6003 / 16698.1160 / 16855.6067 | 16772.3901 / 16708.6408 / 16866.3043 |

## How to reproduce

Use the instrumented source revision `0c57ad87c663b5fa65c7960c9bd4270a169cf28b` in a clean checkout, with native Apple Silicon Rust and Python 3.11 or newer. From the repository root, choose a new output directory and supply the actual machine description. The runner builds once with `cargo build --release --locked --target-dir target`, outside the measurements.

```sh
python3 -B scripts/run_mps_benchmark.py /tmp/skm-netlib-rerun --machine "Apple M4, Mac16,13, 10 CPU cores, 24 GiB RAM"
python3 -B scripts/run_mps_benchmark.py /tmp/skm-netlib-rerun --verify
```

To recheck the archived run from a checkout containing this report, run
`python3 -B scripts/run_mps_benchmark.py docs/benchmarks/mps-baseline-v1 --verify`.
This checks input and solution hashes, independently validates the saved values and recomputes timing summaries. Reproducing the timings and observing LU counts requires a fresh run.

The current runner also reads the executable path from Cargo so an explicit build target selects the correct binary. If a solve or solution check fails, the runner records that model as unsolved, continues with the remaining models and exits unsuccessfully after writing the report. The archived run predates these reporting changes. All its invocations succeeded, and the reported binary hash matched the measured native executable.

## Measurement boundaries

The runner processes the five models in table order, one process at a time. Each model gets one warm-up followed by three measured runs. Every invocation starts a fresh process with `--benchmark-mps`. It prints the usual `--solve-mps` solution to stdout and one JSON metrics record to stderr. All four outputs for each model had to match exactly. The archive retains one copy per model. The first sample in each JSON array is the warm-up.

- **Load** measures reading the MPS file into a string.
- **Parse and import** measures one pass that parses the MPS and constructs the solver-owned model. There is no separate import step.
- **Solve** includes bound transformations, both simplex phases, factorization, numerical checks and recovery inside the solver.
- **End to end** runs from just before launching the built executable through process exit and capture of both streams. It includes the final original-model violation check, formatting and startup. It excludes compilation, the independent Python checks and archiving.

The LU counts record completed sparse factorizations, including those followed by a failed solve. The first main basis counts as initial. Each later main factorization counts as a refactorization, including the transition to Phase II without a pivot. Auxiliary factorizations check alternate starting points for unbounded rays. Pivot and LU counts come from separate measurements.

## Checks and comparison with eta updates

The Python reader imports the pinned original MPS independently. For every run, it checks the model name, dimensions and a unique finite value for each named variable. It computes all original activities, bound violations and the objective with exact fractions of the binary64 inputs and printed values. The reported objective, recomputed objective and reference must agree pairwise within 1e-7 absolute error. All row and variable violations must be at most 1e-7.

AFIRO and ADLITTLE use the archived [HiGHS results](../../application-evidence-investigation.md). SC50B, STANDATA and STANDMPS use the [Netlib reference objectives](../application-evidence-v1/netlib-readme.txt). These comparisons check known optima, without independently proving optimality.

For ticket 127, rerun the full-factorization control and eta mode on the same machine with the same build settings, input hashes, warm-ups, repeat count and validation. Compare per-model medians and ranges, pivot and LU counts, accuracy, eta updates and recovery causes. Include failures and slowdowns. Three timed samples describe this run and set no runtime threshold.
