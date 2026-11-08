//! Reproducible ticket-06 experiment, independent of the tableau demonstration.

use crate::simplex::basis_probe::scaling::{
    ReliabilityPolicy, ReliableSolveReport, ScaledBasis, Scaling, ScalingMode,
};
use crate::simplex::basis_probe::{Direction, RecoveryPolicy};
use ndarray::{Array1, Array2, array};

#[derive(Default)]
struct Counts {
    accepted: usize,
    failed: usize,
    expectations: bool,
}

fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

struct ProbeRequest<'a> {
    trial: usize,
    name: &'a str,
    matrix: &'a Array2<f64>,
    rhs: &'a Array1<f64>,
    known: Option<&'a Array1<f64>>,
    direction: Direction,
    policy: ReliabilityPolicy,
    expected_accepted: bool,
    compare_legacy: bool,
}

fn request(counts: &mut Counts, basis: &mut ScaledBasis, request: ProbeRequest<'_>) {
    let ProbeRequest {
        trial,
        name,
        matrix,
        rhs,
        known,
        direction,
        policy,
        expected_accepted,
        compare_legacy,
    } = request;
    let legacy = if compare_legacy {
        basis.solve(rhs, direction).ok().map(|r| r.solve.values)
    } else {
        None
    };
    let answer: Result<ReliableSolveReport, String> =
        if policy.max_refinements == 3 && policy.forward_error_limit == 1e-10 {
            basis.solve_reliable(rhs, direction)
        } else {
            basis.solve_reliable_with_policy(rhs, direction, policy)
        };
    let d = match &answer {
        Ok(report) => &report.diagnostics,
        Err(_) => basis.last_reliability().unwrap(),
    };
    let status = if answer.is_ok() {
        counts.accepted += 1;
        "ACCEPTED"
    } else {
        counts.failed += 1;
        "NUMERICAL_FAILURE"
    };
    counts.expectations &= answer.is_ok() == expected_accepted;
    println!(
        "REQUEST trial={trial} case={name} direction={direction:?} status={status} expected_accepted={expected_accepted} condition={:e} rounding={:e} indicator={:e} refinements={} refactor_attempts={} refactorizations={} solves={} condition_ns={} residual_ns={} numerical_ns={} refactor_ns={} total_ns={} error={:?}",
        d.condition_estimate.unwrap_or(f64::NAN),
        d.rounding_indicator.unwrap_or(f64::NAN),
        d.forward_indicator.unwrap_or(f64::NAN),
        d.refinements,
        d.refactor_attempts,
        d.refactorizations,
        d.numerical_solves,
        d.condition_time.as_nanos(),
        d.residual_time.as_nanos(),
        d.numerical_time.as_nanos(),
        d.refactor_time.as_nanos(),
        d.total_time.as_nanos(),
        answer.as_ref().err()
    );
    for (step, s) in d.steps.iter().enumerate() {
        println!(
            "STEP trial={trial} case={name} direction={direction:?} step={step} fresh={} residual={:e} backward={:e} indicator={:e}",
            s.fresh, s.residual_inf, s.backward_error, s.forward_indicator
        );
    }
    for event in &d.events {
        println!("EVENT trial={trial} case={name} direction={direction:?} event={event:?}");
    }
    if let Ok(report) = &answer {
        println!(
            "ANSWER trial={trial} case={name} direction={direction:?} residual={:e} backward={:e}",
            report.residual_inf, report.backward_error
        );
    }
    // Exact f64 bit patterns let the independent rational evaluator solve the
    // actual supplied equations, including rounded matrix/RHS coefficients.
    if trial == 0 {
        println!(
            "REFERENCE case={name} direction={direction:?} status={status} n={} matrix={} rhs={} known={} legacy={} reliable={}",
            rhs.len(),
            bits(matrix.iter().copied()),
            bits(rhs.iter().copied()),
            known.map_or_else(|| "none".into(), |v| bits(v.iter().copied())),
            legacy
                .as_ref()
                .map_or_else(|| "none".into(), |v| bits(v.iter().copied())),
            answer
                .as_ref()
                .map_or_else(|_| "none".into(), |r| bits(r.values.iter().copied()))
        );
    }
}

pub fn run() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "EXPERIMENTAL basis-reliability-v1 faer=0.24.4 f64 threads=1 repeats=3 target={}-{} debug_assertions={} backward_limit=1e-12 known_solution_limit=1e-10 forward_indicator_limit=1e-10",
        std::env::consts::ARCH,
        std::env::consts::OS,
        cfg!(debug_assertions)
    );
    let mut counts = Counts {
        expectations: true,
        ..Counts::default()
    };
    let default = ReliabilityPolicy::default();
    for trial in 0..3 {
        for (name, matrix, known, scaling, policy, expected) in [
            (
                "hand",
                array![[4., 1.], [2., 3.]],
                array![1., 2.],
                Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                default,
                true,
            ),
            (
                "refinement",
                array![[1., 1.], [1., 1.00001]],
                array![1., 1.],
                Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                default,
                true,
            ),
            (
                "small-residual-poor-forward",
                array![[1., 1.], [1., 1. + 2_f64.powi(-50)]],
                array![1., 1.],
                Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                default,
                false,
            ),
            (
                "accurate-conservative-rejection",
                array![[1., 0.], [0., 1e7]],
                array![1., 2.],
                Scaling::new(array![1., 1e-7], array![1., 1.]).unwrap(),
                default,
                false,
            ),
            (
                "rounded-rhs",
                array![[1., 0.], [1e16, 1.]],
                array![1., 1.],
                Scaling::new(array![1., 1e-16], array![1., 1e16]).unwrap(),
                default,
                false,
            ),
        ] {
            let mut basis =
                ScaledBasis::factor(matrix.clone(), scaling, RecoveryPolicy::default()).unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => matrix.dot(&known),
                    Direction::Transpose => matrix.t().dot(&known),
                };
                request(
                    &mut counts,
                    &mut basis,
                    ProbeRequest {
                        trial,
                        name,
                        matrix: &matrix,
                        rhs: &rhs,
                        known: Some(&known),
                        direction,
                        policy,
                        expected_accepted: expected,
                        compare_legacy: true,
                    },
                );
            }
        }
        let matrix = array![[1., 1.], [1., 1.00001]];
        let mut basis = ScaledBasis::factor(
            matrix.clone(),
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            request(
                &mut counts,
                &mut basis,
                ProbeRequest {
                    trial,
                    name: "stagnation-strict",
                    matrix: &matrix,
                    rhs: &array![0.1, 0.2],
                    known: None,
                    direction,
                    policy: ReliabilityPolicy {
                        forward_error_limit: 8.881874e-11,
                        ..default
                    },
                    expected_accepted: false,
                    compare_legacy: true,
                },
            );
            request(
                &mut counts,
                &mut basis,
                ProbeRequest {
                    trial,
                    name: "budget-zero",
                    matrix: &matrix,
                    rhs: &array![2., 2.00001],
                    known: Some(&array![1., 1.]),
                    direction,
                    policy: ReliabilityPolicy {
                        max_refinements: 0,
                        ..default
                    },
                    expected_accepted: false,
                    compare_legacy: true,
                },
            );
        }
        for (name, initial, current, rhs, known, direction) in [
            (
                "eta-normal-overflow",
                1e-100,
                1e100,
                array![1e250, 1e100],
                array![1e150, 1.],
                Direction::Normal,
            ),
            (
                "eta-transpose-overflow",
                1e100,
                1e-100,
                array![1e150, 1e-100],
                array![1e250, 1.],
                Direction::Transpose,
            ),
        ] {
            let mut basis = ScaledBasis::factor(
                array![[initial, 0.], [0., initial]],
                Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
                RecoveryPolicy::default(),
            )
            .unwrap();
            basis.replace_column(0, &array![current, 0.]).unwrap();
            basis.replace_column(1, &array![0., current]).unwrap();
            request(
                &mut counts,
                &mut basis,
                ProbeRequest {
                    trial,
                    name,
                    matrix: &array![[current, 0.], [0., current]],
                    rhs: &rhs,
                    known: Some(&known),
                    direction,
                    policy: default,
                    expected_accepted: true,
                    compare_legacy: false,
                },
            );
        }
        let matrix = array![[1e-308]];
        let mut basis = ScaledBasis::factor(
            matrix.clone(),
            Scaling::new(array![1.], array![1.]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            request(
                &mut counts,
                &mut basis,
                ProbeRequest {
                    trial,
                    name: "nonfinite-input",
                    matrix: &matrix,
                    rhs: &array![f64::NAN],
                    known: None,
                    direction,
                    policy: default,
                    expected_accepted: false,
                    compare_legacy: false,
                },
            );
            request(
                &mut counts,
                &mut basis,
                ProbeRequest {
                    trial,
                    name: "unrepresentable-answer",
                    matrix: &matrix,
                    rhs: &array![10.],
                    known: None,
                    direction,
                    policy: default,
                    expected_accepted: false,
                    compare_legacy: false,
                },
            );
            request(
                &mut counts,
                &mut basis,
                ProbeRequest {
                    trial,
                    name: "continuation",
                    matrix: &matrix,
                    rhs: &array![1e-308],
                    known: Some(&array![1.]),
                    direction,
                    policy: default,
                    expected_accepted: true,
                    compare_legacy: false,
                },
            );
        }
        let singular = ScaledBasis::factor(
            array![[1., 1.], [1., 1.]],
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
            RecoveryPolicy::default(),
        );
        counts.expectations &= singular.is_err();
        println!(
            "FACTOR trial={trial} case=singular-original expected_failure={} error={:?}",
            singular.is_err(),
            singular.err()
        );
        strong_case(&mut counts, trial);
    }
    println!(
        "SUMMARY study=basis-reliability-v1 accepted={} numerical_failures={} scenario_expectations={} all_requests_solved={}",
        counts.accepted,
        counts.failed,
        counts.expectations,
        counts.failed == 0
    );
    counts.expectations && counts.failed == 0
}

fn strong_case(counts: &mut Counts, trial: usize) {
    let case = crate::benchmark_workloads().pop().unwrap();
    let scaling = Scaling::equilibrate(&case.initial, ScalingMode::RowsAndColumns).unwrap();
    let recovery = RecoveryPolicy {
        max_updates: 4,
        ..RecoveryPolicy::default()
    };
    for step in [0, 1, 4, 32] {
        // Replay separately for each direction/checkpoint: a failed request
        // installs fresh factors and must not clear the other request's etas
        // or shift the scheduled update-limit refactorization checkpoints.
        for direction in [Direction::Normal, Direction::Transpose] {
            let mut matrix = case.initial.clone();
            let mut updated =
                ScaledBasis::factor(matrix.clone(), scaling.clone(), recovery).unwrap();
            for (position, column) in &case.replacements[..step] {
                updated.replace_column(*position, column).unwrap();
                matrix.column_mut(*position).assign(column);
            }
            let mut fresh = ScaledBasis::factor(matrix.clone(), scaling.clone(), recovery).unwrap();
            for (path, basis) in [("updated", &mut updated), ("fresh", &mut fresh)] {
                let rhs = match direction {
                    Direction::Normal => matrix.dot(&case.known),
                    Direction::Transpose => matrix.t().dot(&case.known),
                };
                request(
                    counts,
                    basis,
                    ProbeRequest {
                        trial,
                        name: &format!("strong-{path}-step{step}"),
                        matrix: &matrix,
                        rhs: &rhs,
                        known: Some(&case.known),
                        direction,
                        policy: ReliabilityPolicy::default(),
                        expected_accepted: false,
                        compare_legacy: true,
                    },
                );
            }
        }
    }
}
