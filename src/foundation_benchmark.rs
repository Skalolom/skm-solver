//! Repeated integrated study. Operational and exhaustive costs remain separate;
//! every failure and warm-up observation is retained in the output.

use crate::safeguards_probe::{BenchmarkTrial, benchmark_trial};
use crate::simplex::basis_probe::scaling::{ScaledBasis, Scaling, ScalingMode};
use crate::simplex::basis_probe::{Direction, RecoveryPolicy};
use ndarray::Array1;
use std::time::Instant;

const CAPS: [usize; 4] = [1, 4, 8, 16];
const WARMUPS: usize = 2;
const REPEATS: usize = 5;

fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

/// Diagnostic backward-only control, outside all measured trial samples.
/// Each checkpoint/direction is replayed independently so a request cannot
/// clear another request's eta chain through recovery.
pub(crate) fn strong_controls() -> bool {
    let start = Instant::now();
    let case = crate::benchmark_workloads().pop().unwrap();
    let mut all_accurate = true;
    for mode in [ScalingMode::None, ScalingMode::RowsAndColumns] {
        for checkpoint in [0, 1, 4, 32] {
            let mut actual = case.initial.clone();
            for (position, column) in case.replacements.iter().take(checkpoint) {
                actual.column_mut(*position).assign(column);
            }
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => actual.dot(&case.known),
                    Direction::Transpose => actual.t().dot(&case.known),
                };
                let result = (|| {
                    let scaling = Scaling::equilibrate(&case.initial, mode)?;
                    let mut basis = ScaledBasis::factor(
                        case.initial.clone(),
                        scaling,
                        RecoveryPolicy::default(),
                    )?;
                    for (position, column) in case.replacements.iter().take(checkpoint) {
                        basis.replace_column(*position, column)?;
                    }
                    basis.solve(&rhs, direction)
                })();
                let (outcome, values, backward, error) = match &result {
                    Ok(report) => {
                        let validation = crate::independent_accuracy(
                            &actual,
                            direction,
                            &rhs,
                            &case.known,
                            &report.solve.values,
                            1e-12,
                        );
                        (
                            if validation.is_ok() {
                                "Accepted"
                            } else {
                                "AccuracyFailure"
                            },
                            Some(&report.solve.values),
                            report.solve.backward_error,
                            validation.err(),
                        )
                    }
                    Err(error) => ("NumericalFailure", None, f64::NAN, Some(error.clone())),
                };
                all_accurate &= outcome == "Accepted";
                println!(
                    "STRONG_CONTROL scaling={mode:?} checkpoint={checkpoint} direction={direction:?} outcome={outcome} n={} backward={backward:e} matrix={} rhs={} known={} values={} error={error:?}",
                    actual.nrows(),
                    bits(actual.iter().copied()),
                    bits(rhs.iter().copied()),
                    bits(case.known.iter().copied()),
                    values.map_or_else(|| "none".into(), |v: &Array1<f64>| bits(v.iter().copied()))
                );
            }
        }
    }
    println!(
        "STRONG_END requests=16 all_accurate={all_accurate} elapsed_ns={}",
        start.elapsed().as_nanos()
    );
    all_accurate
}

pub fn run() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    let study_start = Instant::now();
    println!(
        "STUDY version=foundation-v3 warmups={WARMUPS} repeats={REPEATS} caps=1,4,8,16 faer=0.24.4 precision=f64 threads=1 target={}-{} backward_limit=1e-12 forward_limit=1e-10 corrections=3 estimator_pairs=4 estimator_starts=4 recovery_warmups={WARMUPS} recovery_repeats={REPEATS}",
        std::env::consts::ARCH,
        std::env::consts::OS
    );
    let mut all_reliable = true;
    let mut id = 0;
    for round in 0..WARMUPS + REPEATS {
        for order in 0..CAPS.len() {
            let cap = CAPS[(round + order) % CAPS.len()];
            let reverse_modes = round % 2 == 1;
            let phase = if round < WARMUPS {
                "warmup"
            } else {
                "measured"
            };
            let repeat = if round < WARMUPS {
                round
            } else {
                round - WARMUPS
            };
            println!(
                "TRIAL_BEGIN id={id} phase={phase} repeat={repeat} cap={cap} reverse_modes={reverse_modes}"
            );
            let start = Instant::now();
            let reliable = benchmark_trial(BenchmarkTrial { cap, reverse_modes });
            println!(
                "TRIAL_END id={id} elapsed_ns={} all_reliable={reliable}",
                start.elapsed().as_nanos()
            );
            eprintln!("foundation-v3 {phase} {repeat} cap={cap} finished (failures retained)");
            all_reliable &= reliable;
            id += 1;
        }
    }
    for round in 0..WARMUPS + REPEATS {
        let (phase, repeat) = if round < WARMUPS {
            ("warmup", round)
        } else {
            ("measured", round - WARMUPS)
        };
        println!("RECOVERY_BEGIN phase={phase} repeat={repeat}");
        let start = Instant::now();
        let reliable = crate::strong_scale_probe::run();
        println!(
            "RECOVERY_END phase={phase} repeat={repeat} elapsed_ns={} all_reliable={reliable}",
            start.elapsed().as_nanos()
        );
        eprintln!("foundation-v3 recovery {phase} {repeat} finished (failures retained)");
        all_reliable &= reliable;
    }
    all_reliable &= strong_controls();
    println!(
        "STUDY_END version=foundation-v3 trials={id} recovery_trials=7 all_reliable={all_reliable} elapsed_ns={}",
        study_start.elapsed().as_nanos()
    );
    all_reliable
}
