mod acceptance_challenge;
mod adopted_lifecycle_probe;
mod conditioning_challenge;
mod connected_signed_probe;
mod dependency_controlled_probe;
mod foundation_benchmark;
mod fresh_acceptance_probe;
mod input_uncertainty_probe;
mod lifecycle_probe;
mod planning_gate_probe;
mod planning_readiness_probe;
mod readiness_probe;
mod reliability_probe;
mod revised_lifecycle_probe;
mod safeguards_probe;
mod signed_accuracy_probe;
mod simplex;
mod sparse_probe;
mod sparse_signed_probe;
mod strong_scale_probe;
mod tiny_rhs_probe;
mod wider_acceptance_challenge;
mod witness_probe;

use crate::simplex::basis_probe::scaling::{ScaledBasis, Scaling, ScalingMode};
use crate::simplex::basis_probe::{
    BACKWARD_ERROR_LIMIT, Basis, Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger,
};
use crate::simplex::{SimplexResult, SimplexSolver};
use ndarray::{Array1, Array2, array};
use std::collections::BTreeMap;
use std::time::{Duration, Instant};

const KNOWN_SOLUTION_ERROR_LIMIT: f64 = 1e-10;

const BENCHMARK_VERSION: &str = "basis-v1";
const BENCHMARK_WARMUPS: usize = 2;
const BENCHMARK_REPEATS: usize = 7;
const BENCHMARK_PHASES: [&str; 15] = [
    "initial_wall",
    "initial_lu",
    "normal_lu",
    "normal_eta",
    "transpose_lu",
    "transpose_eta",
    "update_transform",
    "update_build",
    "refactor_lu",
    "refactor_wall",
    "recovery_wall",
    "internal_validation",
    "independent_validation",
    "operations_wall",
    "total",
];

struct BasisWorkload {
    name: String,
    initial: Array2<f64>,
    replacements: Vec<(usize, Array1<f64>)>,
    known: Array1<f64>,
}

fn benchmark_workloads() -> Vec<BasisWorkload> {
    let mut cases = vec![BasisWorkload {
        name: "permuted-3".into(),
        initial: array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]],
        replacements: vec![
            (0, array![1., 1., 4.]),
            (2, array![1., -2., 3.]),
            (0, array![2., 0., 1.]),
            (1, array![-1., 3., 2.]),
        ],
        known: array![1., -2., 3.],
    }];
    for (n, width, length, scale_power) in [
        (16, 3, 8, 0),
        (64, 3, 32, 0),
        (128, 3, 64, 0),
        (64, 9, 32, 0),
        (64, 3, 32, 1),
        (64, 3, 32, 2),
    ] {
        let row_scale = |i: usize| {
            if scale_power != 0 {
                10_f64.powi(scale_power * ((i % 7) as i32 - 3))
            } else {
                1.
            }
        };
        let diagonal = |i: usize| 2. * width as f64 + 1. + (i % 5) as f64 / 10.;
        let mut initial = Array2::zeros((n, n));
        for i in 0..n {
            initial[[i, i]] = row_scale(i) * diagonal(i);
            for k in 1..width {
                initial[[i, (i + k) % n]] =
                    row_scale(i) * if k % 2 == 0 { 1. } else { -1. } / (k + 1) as f64;
            }
        }
        let replacements = (0..length)
            .map(|step| {
                let p = (7 * step + step / 3) % n;
                let mut column = Array1::zeros(n);
                column[p] = row_scale(p) * (diagonal(p) + (step % 7 + 1) as f64 / 20.);
                for k in 1..width {
                    let row = (p + k) % n;
                    column[row] = row_scale(row) * if k % 2 == 0 { 0.25 } else { -0.25 } / k as f64;
                }
                (p, column)
            })
            .collect();
        cases.push(BasisWorkload {
            name: format!("cyclic-{n}-width{width}-steps{length}-scale-power{scale_power}"),
            initial,
            replacements,
            known: Array1::from_iter((0..n).map(|i| ((3 * i + 1) % 11) as f64 / 2. - 2.5)),
        });
    }
    cases
}

#[derive(Default)]
struct AccuracyMaxima {
    residual: f64,
    backward: f64,
    known: f64,
    disagreement: f64,
}

/// Independent equations use actual supplied columns, never factors or etas.
fn independent_accuracy(
    current: &Array2<f64>,
    direction: Direction,
    rhs: &Array1<f64>,
    known: &Array1<f64>,
    values: &Array1<f64>,
    limit: f64,
) -> Result<AccuracyMaxima, String> {
    let matrix = match direction {
        Direction::Normal => current.view(),
        Direction::Transpose => current.t(),
    };
    let residual = &matrix.dot(values) - rhs;
    if values.iter().chain(residual.iter()).any(|v| !v.is_finite()) {
        return Err("independent equations contain nonfinite values".into());
    }
    let residual_inf = residual.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let matrix_norm = matrix
        .rows()
        .into_iter()
        .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
        .fold(0_f64, f64::max);
    let x_norm = values.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let rhs_norm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let scale = matrix_norm * x_norm + rhs_norm;
    let backward = if scale == 0. {
        residual_inf
    } else {
        residual_inf / scale
    };
    let known_norm = known.iter().fold(1_f64, |m, v| m.max(v.abs()));
    let known_error = (values - known).iter().fold(0_f64, |m, v| m.max(v.abs())) / known_norm;
    if !scale.is_finite()
        || !backward.is_finite()
        || !known_error.is_finite()
        || backward > limit
        || known_error > KNOWN_SOLUTION_ERROR_LIMIT
    {
        return Err(format!(
            "independent accuracy failed: residual={residual_inf:e} backward={backward:e} known={known_error:e} limit={limit:e}"
        ));
    }
    Ok(AccuracyMaxima {
        residual: residual_inf,
        backward,
        known: known_error,
        disagreement: 0.,
    })
}

struct BenchmarkSample {
    times: BTreeMap<&'static str, Duration>,
    accuracy: AccuracyMaxima,
    solves: usize,
    expected_failures: usize,
    attempts: usize,
    refactors: usize,
    errors: Vec<String>,
    events: Vec<String>,
    answers: Vec<Array1<f64>>,
}

impl BenchmarkSample {
    fn new() -> Self {
        Self {
            times: BENCHMARK_PHASES
                .into_iter()
                .map(|phase| (phase, Duration::ZERO))
                .collect(),
            accuracy: AccuracyMaxima::default(),
            solves: 0,
            expected_failures: 0,
            attempts: 0,
            refactors: 0,
            errors: Vec::new(),
            events: Vec::new(),
            answers: Vec::new(),
        }
    }

    fn initialize(
        &mut self,
        matrix: &Array2<f64>,
        policy: RecoveryPolicy,
    ) -> Result<RecoveringBasis, String> {
        let start = Instant::now();
        let result = RecoveringBasis::factor(matrix.clone(), policy);
        self.times.insert("initial_wall", start.elapsed());
        if let Ok(basis) = &result {
            self.times
                .insert("initial_lu", basis.initial_phases.factorization);
            *self.times.get_mut("internal_validation").unwrap() += basis.initial_phases.validation;
        }
        result
    }

    fn record_operation(
        &mut self,
        basis: &RecoveringBasis,
        elapsed: Duration,
        direction: Option<Direction>,
    ) {
        let d = basis.diagnostics();
        let p = d.phases;
        *self.times.get_mut("operations_wall").unwrap() += elapsed;
        *self.times.get_mut("refactor_lu").unwrap() += p.factorization;
        *self.times.get_mut("internal_validation").unwrap() += p.validation;
        let (lu, eta) = match direction {
            Some(Direction::Normal) => ("normal_lu", "normal_eta"),
            Some(Direction::Transpose) => ("transpose_lu", "transpose_eta"),
            None => ("update_transform", "update_transform"),
        };
        *self.times.get_mut(lu).unwrap() += p.lu_solve;
        *self.times.get_mut(eta).unwrap() += p.eta_apply;
        *self.times.get_mut("update_build").unwrap() += p.update_build;
        match d.last_trigger {
            Some(RefactorTrigger::UpdateLimit) => {
                *self.times.get_mut("refactor_wall").unwrap() += d.last_refactor_time
            }
            Some(trigger) => {
                *self.times.get_mut("recovery_wall").unwrap() += elapsed;
                self.events.push(format!(
                    "trigger={trigger:?} original_check={:?}",
                    d.last_check_error
                ));
            }
            None => {}
        }
        self.attempts = d.attempts;
        self.refactors = d.refactorizations;
    }

    fn solve(
        &mut self,
        basis: &mut RecoveringBasis,
        current: &Array2<f64>,
        direction: Direction,
        rhs: &Array1<f64>,
        known: &Array1<f64>,
        limit: f64,
    ) -> Result<(), String> {
        let start = Instant::now();
        let report = basis.solve(rhs, direction);
        self.record_operation(basis, start.elapsed(), Some(direction));
        let report = report?;
        let start = Instant::now();
        let accuracy = independent_accuracy(current, direction, rhs, known, &report.values, limit);
        *self.times.get_mut("independent_validation").unwrap() += start.elapsed();
        let accuracy = accuracy?;
        self.accuracy.residual = self.accuracy.residual.max(accuracy.residual);
        self.accuracy.backward = self.accuracy.backward.max(accuracy.backward);
        self.accuracy.known = self.accuracy.known.max(accuracy.known);
        self.solves += 1;
        self.answers.push(report.values);
        Ok(())
    }
}

fn benchmark_sequence(
    case: &BasisWorkload,
    limit: usize,
    reference: Option<&[Array1<f64>]>,
) -> BenchmarkSample {
    let start = Instant::now();
    let mut sample = BenchmarkSample::new();
    let result = (|| {
        let mut current = case.initial.clone();
        let mut basis = sample.initialize(
            &current,
            RecoveryPolicy {
                max_updates: limit,
                ..RecoveryPolicy::default()
            },
        )?;
        for step in 0..=case.replacements.len() {
            if step > 0 {
                let (p, column) = &case.replacements[step - 1];
                let start = Instant::now();
                let replacement = basis.replace_column(*p, column);
                sample.record_operation(&basis, start.elapsed(), None);
                replacement?;
                current.column_mut(*p).assign(column);
            }
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => current.dot(&case.known),
                    Direction::Transpose => current.t().dot(&case.known),
                };
                sample.solve(
                    &mut basis,
                    &current,
                    direction,
                    &rhs,
                    &case.known,
                    BACKWARD_ERROR_LIMIT,
                )?;
                if let Some(reference) = reference {
                    let validation_start = Instant::now();
                    let index = sample.answers.len() - 1;
                    let expected = reference
                        .get(index)
                        .ok_or("missing full-refactorization comparison")?;
                    let scale = case.known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                    let difference = (&sample.answers[index] - expected)
                        .iter()
                        .fold(0_f64, |m, v| m.max(v.abs()))
                        / scale;
                    sample.accuracy.disagreement = sample.accuracy.disagreement.max(difference);
                    *sample.times.get_mut("independent_validation").unwrap() +=
                        validation_start.elapsed();
                    if !difference.is_finite() || difference > KNOWN_SOLUTION_ERROR_LIMIT {
                        return Err(format!("full-refactorization disagreement={difference:e}"));
                    }
                }
            }
        }
        Ok(())
    })();
    if let Err(error) = result {
        sample.errors.push(error);
    }
    sample.times.insert("total", start.elapsed());
    sample
}

fn benchmark_recovery(case: &RecoveryCase) -> BenchmarkSample {
    let start = Instant::now();
    let mut sample = BenchmarkSample::new();
    let result = (|| {
        let mut current = case.initial.clone();
        let mut basis = sample.initialize(&current, case.policy)?;
        for (action, expectation) in &case.steps {
            let result = match action {
                RecoveryAction::Replace(p, column) => {
                    let start = Instant::now();
                    let result = basis.replace_column(*p, column);
                    sample.record_operation(&basis, start.elapsed(), None);
                    if result.is_ok() {
                        current.column_mut(*p).assign(column);
                    }
                    result
                }
                RecoveryAction::Solve(direction, rhs, known) => sample.solve(
                    &mut basis,
                    &current,
                    *direction,
                    rhs,
                    known,
                    case.policy.backward_error_limit,
                ),
            };
            if !expectation.matches(&result, basis.diagnostics().last_trigger) {
                sample.errors.push(format!(
                    "unexpected outcome: trigger={:?} result={result:?}",
                    basis.diagnostics().last_trigger
                ));
            }
            if let Err(error) = result {
                if matches!(expectation, RecoveryExpectation::Failure(_)) {
                    sample.expected_failures += 1;
                }
                sample
                    .events
                    .push(format!("outcome=NUMERICAL_FAILURE error={error}"));
            }
            if matches!(action, RecoveryAction::Replace(..)) {
                let known = Array1::from_iter(
                    (0..current.nrows()).map(|i| if i % 2 == 0 { 1. } else { -2. }),
                );
                for direction in [Direction::Normal, Direction::Transpose] {
                    let rhs = match direction {
                        Direction::Normal => current.dot(&known),
                        Direction::Transpose => current.t().dot(&known),
                    };
                    if let Err(error) = sample.solve(
                        &mut basis,
                        &current,
                        direction,
                        &rhs,
                        &known,
                        case.policy.backward_error_limit,
                    ) {
                        sample.errors.push(error);
                    }
                }
            }
        }
        Ok(())
    })();
    if let Err(error) = result {
        sample.errors.push(error);
    }
    sample.times.insert("total", start.elapsed());
    sample
}

fn print_benchmark_sample(case: &str, path: &str, repeat: usize, sample: &BenchmarkSample) {
    let times = sample
        .times
        .iter()
        .map(|(phase, time)| format!("{phase}:{}", time.as_nanos()))
        .collect::<Vec<_>>()
        .join(",");
    println!(
        "sample case={case} path={path} repeat={repeat} status={} solves={} expected_numerical_failures={} attempts={} refactors={} max_residual={:e} max_backward={:e} max_known={:e} max_disagreement={:e} times_ns={times} errors={:?} events={:?}",
        if sample.errors.is_empty() {
            "PASS"
        } else {
            "FAIL"
        },
        sample.solves,
        sample.expected_failures,
        sample.attempts,
        sample.refactors,
        sample.accuracy.residual,
        sample.accuracy.backward,
        sample.accuracy.known,
        sample.accuracy.disagreement,
        sample.errors,
        sample.events
    );
}

fn print_benchmark_summary(case: &str, path: &str, samples: &[BenchmarkSample]) {
    let failed = samples.iter().filter(|s| !s.errors.is_empty()).count();
    println!(
        "summary case={case} path={path} trials={} failed_trials={failed} expected_numerical_failures={}",
        samples.len(),
        samples.iter().map(|s| s.expected_failures).sum::<usize>()
    );
    for phase in BENCHMARK_PHASES {
        let mut times: Vec<_> = samples.iter().map(|s| s.times[phase].as_nanos()).collect();
        times.sort_unstable();
        println!(
            "timing case={case} path={path} phase={phase} min_ns={} median_ns={} max_ns={}",
            times[0],
            times[times.len() / 2],
            times[times.len() - 1]
        );
    }
}

fn run_basis_benchmark() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("basis benchmark requires cargo run --locked --release -- --basis-benchmark");
        return false;
    }
    let experiment_start = Instant::now();
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "benchmark version={BENCHMARK_VERSION} faer=0.24.4 f64 threads=1 warmups={BENCHMARK_WARMUPS} measured_repeats={BENCHMARK_REPEATS} target={}-{} debug_assertions={}",
        std::env::consts::ARCH,
        std::env::consts::OS,
        cfg!(debug_assertions)
    );
    println!(
        "settings backward_error_limit={BACKWARD_ERROR_LIMIT:e} known_solution_error_limit={KNOWN_SOLUTION_ERROR_LIMIT:e} policy={:?}; build: default Cargo release profile; runtime metadata cannot identify a prebuilt binary's compiler or flags",
        RecoveryPolicy::default()
    );
    for (command, args) in [
        ("rustc", vec!["-Vv"]),
        ("cargo", vec!["-V"]),
        ("sw_vers", vec![]),
        (
            "sysctl",
            vec!["-n", "machdep.cpu.brand_string", "hw.memsize", "hw.ncpu"],
        ),
    ] {
        match std::process::Command::new(command).args(args).output() {
            Ok(output) if output.status.success() => println!(
                "metadata {command}:\n{}",
                String::from_utf8_lossy(&output.stdout)
            ),
            _ => println!("metadata {command}: unavailable; record separately"),
        }
    }
    for key in [
        "RUSTFLAGS",
        "CARGO_ENCODED_RUSTFLAGS",
        "CARGO_PROFILE_RELEASE_OPT_LEVEL",
        "CARGO_PROFILE_RELEASE_LTO",
    ] {
        println!(
            "runtime_build_environment {key}={:?}",
            std::env::var(key).ok()
        );
    }
    let limits = [1, 4, 16, usize::MAX];
    let labels = ["full", "limit4", "limit16", "unlimited"];
    let mut passed = true;
    for case in benchmark_workloads() {
        println!(
            "workload case={} n={} initial_nnz={} replacements={} known={:?}",
            case.name,
            case.initial.nrows(),
            case.initial.iter().filter(|&&v| v != 0.).count(),
            case.replacements.len(),
            case.known.to_vec()
        );
        let reference = benchmark_sequence(&case, 1, None);
        print_benchmark_sample(&case.name, "reference-preflight", 0, &reference);
        passed &= reference.errors.is_empty();
        let reference_answers = if reference.errors.is_empty() {
            Some(reference.answers.as_slice())
        } else {
            println!(
                "case={} comparisons=FAIL missing_reliable_full_reference; all paths still measured",
                case.name
            );
            None
        };
        let mut samples: Vec<Vec<BenchmarkSample>> =
            (0..limits.len()).map(|_| Vec::new()).collect();
        for repeat in 0..BENCHMARK_WARMUPS + BENCHMARK_REPEATS {
            // Rotate path order across trials to reduce consistent order bias.
            for order in 0..limits.len() {
                let index = (order + repeat) % limits.len();
                let mut sample = benchmark_sequence(&case, limits[index], reference_answers);
                if reference_answers.is_none() {
                    sample
                        .errors
                        .push("missing reliable full-refactorization comparison".into());
                }
                passed &= sample.errors.is_empty();
                if repeat < BENCHMARK_WARMUPS {
                    println!(
                        "warmup case={} path={} iteration={repeat} status={} errors={:?}",
                        case.name,
                        labels[index],
                        if sample.errors.is_empty() {
                            "PASS"
                        } else {
                            "FAIL"
                        },
                        sample.errors
                    );
                } else {
                    print_benchmark_sample(
                        &case.name,
                        labels[index],
                        repeat - BENCHMARK_WARMUPS,
                        &sample,
                    );
                    samples[index].push(sample);
                }
            }
        }
        for (index, samples) in samples.iter().enumerate() {
            print_benchmark_summary(&case.name, labels[index], samples);
        }
    }
    for case in recovery_cases() {
        println!(
            "recovery_workload case={} policy={:?}",
            case.name, case.policy
        );
        let mut samples = Vec::new();
        for repeat in 0..BENCHMARK_WARMUPS + BENCHMARK_REPEATS {
            let sample = benchmark_recovery(&case);
            passed &= sample.errors.is_empty();
            if repeat < BENCHMARK_WARMUPS {
                println!(
                    "warmup case={} path=recovery iteration={repeat} status={} expected_numerical_failures={} errors={:?}",
                    case.name,
                    if sample.errors.is_empty() {
                        "PASS"
                    } else {
                        "FAIL"
                    },
                    sample.expected_failures,
                    sample.errors
                );
            } else {
                print_benchmark_sample(case.name, "recovery", repeat - BENCHMARK_WARMUPS, &sample);
                samples.push(sample);
            }
        }
        print_benchmark_summary(case.name, "recovery", &samples);
    }
    println!(
        "experiment version={BENCHMARK_VERSION} status={} total_ns={} (includes metadata, workload generation, preflight, warmups, measurement, validation, and reporting)",
        if passed { "PASS" } else { "FAIL" },
        experiment_start.elapsed().as_nanos()
    );
    passed
}

fn main() {
    let mut args = std::env::args_os().skip(1);
    let command = args.next();
    if let Some(mode @ ("--solve-mps" | "--benchmark-mps" | "--reoptimize-mps")) =
        command.as_deref().and_then(|s| s.to_str())
    {
        use simplex::afiro_prototype::{Algorithm, BasisMode};
        let mut args = args.peekable();
        let benchmark = mode == "--benchmark-mps";
        let mut basis = None;
        let mut algorithm = None;
        while let Some(option) = args.peek().and_then(|s| s.to_str()) {
            match option {
                "--basis=full" if basis.is_none() => basis = Some(BasisMode::Full),
                "--basis=eta" if basis.is_none() => basis = Some(BasisMode::Eta),
                "--algorithm=dual" if algorithm.is_none() => algorithm = Some(Algorithm::Dual),
                "--algorithm=primal" if algorithm.is_none() => algorithm = Some(Algorithm::Primal),
                _ if option.starts_with("--basis=") || option.starts_with("--algorithm=") => {
                    eprintln!(
                        "Unknown or repeated option {option}. Use --basis=eta|full and --algorithm=primal|dual."
                    );
                    std::process::exit(2);
                }
                _ => break,
            }
            args.next();
        }
        let algorithm = algorithm.unwrap_or(Algorithm::Primal);
        let basis = basis.unwrap_or(if benchmark {
            BasisMode::Full
        } else {
            BasisMode::Eta
        });
        let paths: Vec<_> = args.map(std::path::PathBuf::from).collect();
        let start = Instant::now();
        let read = |path: &std::path::Path| {
            std::fs::read_to_string(path).map_err(|error| error.to_string())
        };
        let (path, result) = match (mode, paths.as_slice()) {
            ("--reoptimize-mps", [original, changed]) => (
                changed,
                read(original)
                    .map_err(|e| format!("initial model {}: {e}", original.display()))
                    .and_then(|input| {
                        simplex::afiro_prototype::reoptimize_mps(
                            &input,
                            &read(changed)?,
                            basis,
                            algorithm,
                        )
                    }),
            ),
            ("--solve-mps" | "--benchmark-mps", [path]) => (
                path,
                read(path).and_then(|input| {
                    simplex::afiro_prototype::execute_mps(
                        &input,
                        basis,
                        algorithm,
                        benchmark.then(|| start.elapsed()),
                    )
                }),
            ),
            _ => {
                let files = if mode == "--reoptimize-mps" {
                    "<original.mps> <changed.mps>"
                } else {
                    "<file.mps>"
                };
                eprintln!(
                    "Usage: skm-solver {mode} [--basis=full|eta] [--algorithm=primal|dual] {files}"
                );
                std::process::exit(2);
            }
        };
        if let Err(error) = result {
            eprintln!("{}: {error}", path.display());
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--afiro-prototype") {
        if let Err(error) = simplex::afiro_prototype::run() {
            eprintln!("AFIRO prototype: {error}");
            std::process::exit(1);
        }
        return;
    }
    if matches!(
        std::env::args().nth(1).as_deref(),
        Some("--basis-dependency-controlled-probe" | "--basis-ordering-equilibration-probe")
    ) {
        std::process::exit(if dependency_controlled_probe::run() {
            0
        } else {
            1
        });
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-connected-signed-probe") {
        std::process::exit(if connected_signed_probe::run() { 0 } else { 1 });
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-sparse-signed-probe") {
        std::process::exit(if sparse_signed_probe::run() { 0 } else { 1 });
    }
    if std::env::args().any(|arg| arg == "--planning-gate-study") {
        std::process::exit(if planning_gate_probe::run() { 0 } else { 1 });
    }

    if std::env::args().nth(1).as_deref() == Some("--basis-adopted-lifecycle-probe") {
        if !adopted_lifecycle_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-signed-accuracy-probe") {
        if !signed_accuracy_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--planning-readiness-study") {
        if !planning_readiness_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-acceptance-challenge") {
        if !acceptance_challenge::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-revised-lifecycle-probe") {
        if !revised_lifecycle_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-tiny-rhs-probe") {
        std::process::exit(if tiny_rhs_probe::run() { 0 } else { 1 });
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-witness-probe") {
        if !witness_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-input-uncertainty-probe") {
        if !input_uncertainty_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-fresh-acceptance-probe") {
        if !fresh_acceptance_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--numerical-readiness-study") {
        if !readiness_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-conditioning-challenge") {
        if !conditioning_challenge::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-lifecycle-probe") {
        if !lifecycle_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-online-accuracy-probe") {
        if !strong_scale_probe::run_online() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-strong-recovery-probe") {
        if !strong_scale_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-subnormal-probe") {
        if !safeguards_probe::subnormal() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-conditioning-probe") {
        if !safeguards_probe::conditioning() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-foundation-check") {
        faer::set_global_parallelism(faer::Par::Seq);
        let cap = std::env::args()
            .nth(2)
            .map_or(4, |v| v.parse().expect("preflight cap must be an integer"));
        assert!(
            [1, 4, 8, 16].contains(&cap),
            "preflight cap must be 1, 4, 8, or 16"
        );
        println!("PREFLIGHT version=foundation-v3 cap={cap}");
        if !safeguards_probe::benchmark_trial(safeguards_probe::BenchmarkTrial {
            cap,
            reverse_modes: false,
        }) {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-foundation-benchmark") {
        if !foundation_benchmark::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-safeguards-probe") {
        if !safeguards_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-sparse-probe") {
        if !sparse_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-reliability-probe") {
        if !reliability_probe::run() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-scaling-probe") {
        if !run_scaling_probe() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-benchmark") {
        if !run_basis_benchmark() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-recovery-probe") {
        if !run_recovery_probe() {
            std::process::exit(1);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--basis-probe") {
        if !run_basis_probe() {
            std::process::exit(1);
        }
        return;
    }

    // Maximize 3x + 2y  => Minimize -3x - 2y
    // Subject to:
    // x + y <= 4
    // x + 2y <= 6
    // x, y >= 0

    let c = array![-3.0, -2.0];
    let a = array![[1.0, 1.0], [1.0, 2.0]];
    let b = array![4.0, 6.0];

    let mut solver = SimplexSolver::new(c, a, b);
    let result = solver.solve();

    match result {
        SimplexResult::Optimal(val, x) => {
            println!("Optimal solution found!");
            println!("Objective value (minimized): {}", val);
            println!("Objective value (maximized): {}", -val);
            println!("Variable values: x = {}, y = {}", x[0], x[1]);
        }
        SimplexResult::Unbounded => println!("Problem is unbounded"),
        SimplexResult::Infeasible => println!("Problem is infeasible"),
    }
}

/// Independent validation uses original columns and the supplied rounded RHS.
/// A failed known-vector check is retained even when backward error is small.
fn check_scaled_request(
    context: &str,
    basis: &mut ScaledBasis,
    current: &Array2<f64>,
    rhs: &Array1<f64>,
    known: &Array1<f64>,
    direction: Direction,
) -> Result<Array1<f64>, String> {
    let start = Instant::now();
    let result = basis.solve(rhs, direction);
    let wall = start.elapsed();
    let report = match result {
        Ok(report) => report,
        Err(error) => {
            println!(
                "{context} direction={direction:?} status=FAIL operation_wall_ns={} error={error}",
                wall.as_nanos()
            );
            return Err(error);
        }
    };
    let accuracy = independent_accuracy(
        current,
        direction,
        rhs,
        known,
        &report.solve.values,
        BACKWARD_ERROR_LIMIT,
    );
    println!(
        "{context} direction={direction:?} status={} operation_wall_ns={} rhs_scaling_ns={} numerical_solve_ns={} unscaling_ns={} original_validation_ns={} scaled_backward_error={:e} original_backward_error={:e} original_residual_inf={:e} accuracy={}",
        if accuracy.is_ok() { "PASS" } else { "FAIL" },
        wall.as_nanos(),
        report.rhs_scaling_time.as_nanos(),
        report.solve.solve_time.as_nanos(),
        report.unscaling_time.as_nanos(),
        report.original_validation_time.as_nanos(),
        report.scaled_backward_error,
        report.solve.backward_error,
        report.solve.residual_inf,
        match &accuracy {
            Ok(a) => format!("known_solution_error={:e}", a.known),
            Err(e) => e.clone(),
        }
    );
    accuracy.map(|_| report.solve.values)
}

fn run_scaling_probe() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "EXPERIMENTAL basis-scaling-v1; faer=0.24.4; f64; threads=1; target={}-{}; debug_assertions={}",
        std::env::consts::ARCH,
        std::env::consts::OS,
        cfg!(debug_assertions)
    );
    println!(
        "factors=fixed max_norm_pass=rows_then_columns max_updates=4 backward_error_limit={BACKWARD_ERROR_LIMIT:e} original_preflight_backward_error_limit={BACKWARD_ERROR_LIMIT:e} known_solution_error_limit={KNOWN_SOLUTION_ERROR_LIMIT:e}"
    );
    println!(
        "RHS=original_f64_matrix_dot_generating_vector; known_error_measures_generating_vector_recovery_not_certified_error_for_rounded_system; timings=single_shot_not_benchmark"
    );
    let mut passed = true;
    for case in benchmark_workloads() {
        for mode in [
            ScalingMode::None,
            ScalingMode::Rows,
            ScalingMode::Columns,
            ScalingMode::RowsAndColumns,
        ] {
            // Keep running subsequent cases/modes after any accuracy failure.
            passed &= run_scaling_sequence(&case, mode);
        }
    }
    for case in recovery_cases() {
        passed &= run_scaled_recovery_case(case);
    }
    passed &= run_scaling_rounding_control();
    println!(
        "study=basis-scaling-v1 status={} (failed_accuracy_requests_remain_unresolved)",
        if passed { "PASS" } else { "FAIL" }
    );
    passed
}

fn run_scaling_rounding_control() -> bool {
    let current = array![[1., 0.], [1e16, 1.]];
    let mut basis = match Scaling::equilibrate(&current, ScalingMode::RowsAndColumns)
        .and_then(|s| ScaledBasis::factor(current.clone(), s, RecoveryPolicy::default()))
    {
        Ok(basis) => basis,
        Err(error) => {
            println!("case=rhs-rounding-control status=FAIL error={error}");
            return false;
        }
    };
    let mut passed = true;
    for (direction, rhs, rounded_answer) in [
        (Direction::Normal, array![1., 1e16], array![1., 0.]),
        (Direction::Transpose, array![1e16, 1.], array![0., 1.]),
    ] {
        passed &= check_scaled_request(
            "case=rhs-rounding-control reference=exact_supplied_system",
            &mut basis,
            &current,
            &rhs,
            &rounded_answer,
            direction,
        )
        .is_ok();
        passed &= check_scaled_request(
            "case=rhs-rounding-control reference=generating_vector",
            &mut basis,
            &current,
            &rhs,
            &array![1., 1.],
            direction,
        )
        .is_err();
    }
    println!(
        "case=rhs-rounding-control scenario_expectations={}",
        if passed { "PASS" } else { "FAIL" }
    );
    passed
}

fn run_scaling_sequence(case: &BasisWorkload, mode: ScalingMode) -> bool {
    let context = format!("case={} mode={mode:?}", case.name);
    let mut current = case.initial.clone();
    let start = Instant::now();
    let scaling = match Scaling::equilibrate(&current, mode) {
        Ok(scaling) => scaling,
        Err(error) => {
            println!("{context} status=FAIL stage=factors error={error}");
            return false;
        }
    };
    let factor_selection = start.elapsed();
    let start = Instant::now();
    let mut updated = match ScaledBasis::factor(
        current.clone(),
        scaling.clone(),
        RecoveryPolicy {
            max_updates: 4,
            ..RecoveryPolicy::default()
        },
    ) {
        Ok(basis) => basis,
        Err(error) => {
            println!(
                "{context} status=FAIL stage=initial operation_wall_ns={} error={error}",
                start.elapsed().as_nanos()
            );
            return false;
        }
    };
    println!(
        "{context} stage=initial status=PASS factor_selection_ns={} matrix_scaling_ns={} original_preflight_ns={} factor_wall_ns={}",
        factor_selection.as_nanos(),
        updated.initial_scaling_time.as_nanos(),
        updated.initial_original_preflight_time.as_nanos(),
        start.elapsed().as_nanos()
    );
    let mut passed = true;
    for step in 0..=case.replacements.len() {
        if step > 0 {
            let (position, column) = &case.replacements[step - 1];
            let start = Instant::now();
            let result = updated.replace_column(*position, column);
            let d = updated.diagnostics();
            println!(
                "{context} step={step} stage=replacement status={} operation_wall_ns={} trigger={:?} attempts={} refactorizations={} column_scaling_ns={} original_preflight_ns={} error={:?}",
                if result.is_ok() { "PASS" } else { "FAIL" },
                start.elapsed().as_nanos(),
                d.last_trigger,
                d.attempts,
                d.refactorizations,
                result
                    .as_ref()
                    .map_or(0, |r| r.column_scaling_time.as_nanos()),
                result
                    .as_ref()
                    .map_or(0, |r| r.original_preflight_time.as_nanos()),
                result.as_ref().err()
            );
            if result.is_ok() {
                current.column_mut(*position).assign(column);
            } else {
                passed = false;
            }
        }
        let start = Instant::now();
        let mut fresh =
            ScaledBasis::factor(current.clone(), scaling.clone(), RecoveryPolicy::default());
        println!(
            "{context} step={step} stage=fresh status={} factor_wall_ns={} matrix_scaling_ns={} original_preflight_ns={} error={:?}",
            if fresh.is_ok() { "PASS" } else { "FAIL" },
            start.elapsed().as_nanos(),
            fresh
                .as_ref()
                .map_or(0, |b| b.initial_scaling_time.as_nanos()),
            fresh
                .as_ref()
                .map_or(0, |b| b.initial_original_preflight_time.as_nanos()),
            fresh.as_ref().err()
        );
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = match direction {
                Direction::Normal => current.dot(&case.known),
                Direction::Transpose => current.t().dot(&case.known),
            };
            let updated_answer = check_scaled_request(
                &format!("{context} step={step} path=eta"),
                &mut updated,
                &current,
                &rhs,
                &case.known,
                direction,
            );
            let fresh_answer = match &mut fresh {
                Ok(basis) => check_scaled_request(
                    &format!("{context} step={step} path=fresh"),
                    basis,
                    &current,
                    &rhs,
                    &case.known,
                    direction,
                ),
                Err(error) => Err(error.clone()),
            };
            match (updated_answer, fresh_answer) {
                (Ok(a), Ok(b)) => {
                    let norm = case.known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                    let disagreement = (&a - &b).iter().fold(0_f64, |m, v| m.max(v.abs())) / norm;
                    let agree =
                        disagreement.is_finite() && disagreement <= KNOWN_SOLUTION_ERROR_LIMIT;
                    println!(
                        "{context} step={step} direction={direction:?} comparison={} disagreement={disagreement:e}",
                        if agree { "PASS" } else { "FAIL" }
                    );
                    passed &= agree;
                }
                _ => {
                    passed = false;
                    println!(
                        "{context} step={step} direction={direction:?} comparison=FAIL reason=two_independently_validated_answers_required"
                    );
                }
            }
        }
    }
    println!(
        "{context} sequence_status={}",
        if passed { "PASS" } else { "FAIL" }
    );
    passed
}

fn run_scaled_recovery_case(case: RecoveryCase) -> bool {
    let context = format!("case=scaled-{} mode=FixedNonidentity", case.name);
    let n = case.initial.nrows();
    let scaling = if n == 1 {
        Scaling::new(array![0.5], array![2.])
    } else {
        Scaling::new(array![0.5, 2.], array![2., 0.25])
    }
    .unwrap();
    let mut current = case.initial;
    let mut basis = match ScaledBasis::factor(current.clone(), scaling, case.policy) {
        Ok(basis) => basis,
        Err(error) => {
            println!("{context} status=FAIL stage=initial error={error}");
            return false;
        }
    };
    let mut passed = true;
    for (step, (action, expected)) in case.steps.into_iter().enumerate() {
        let result = match action {
            RecoveryAction::Replace(position, column) => {
                let result = basis.replace_column(position, &column).map(|_| ());
                if result.is_ok() {
                    current.column_mut(position).assign(&column);
                }
                result
            }
            RecoveryAction::Solve(direction, rhs, known) => {
                check_scaled_request(&context, &mut basis, &current, &rhs, &known, direction)
                    .map(|_| ())
            }
        };
        let d = basis.diagnostics();
        // Singular original candidates can fail before scaled recovery starts.
        let matches = expected.matches(&result, d.last_trigger)
            || (matches!(
                expected,
                RecoveryExpectation::Failure(RefactorTrigger::ReplacementCheck)
            ) && result
                .as_ref()
                .is_err_and(|e| e.contains("original-basis preflight numerical failure")));
        println!(
            "{context} step={step} request_status={} expectation={} trigger={:?} attempts={} refactorizations={} error={:?}",
            if result.is_ok() { "PASS" } else { "FAIL" },
            if matches { "PASS" } else { "FAIL" },
            d.last_trigger,
            d.attempts,
            d.refactorizations,
            result.as_ref().err()
        );
        passed &= matches;
        for direction in [Direction::Normal, Direction::Transpose] {
            let known = if n == 1 { array![1.] } else { array![1., -2.] };
            let rhs = match direction {
                Direction::Normal => current.dot(&known),
                Direction::Transpose => current.t().dot(&known),
            };
            passed &= check_scaled_request(
                &format!("{context} step={step} check=accepted_basis"),
                &mut basis,
                &current,
                &rhs,
                &known,
                direction,
            )
            .is_ok();
        }
    }
    println!(
        "{context} scenario_expectations={}",
        if passed { "PASS" } else { "FAIL" }
    );
    passed
}

#[derive(Clone)]
enum RecoveryAction {
    Replace(usize, Array1<f64>),
    Solve(Direction, Array1<f64>, Array1<f64>),
}

#[derive(Clone, Copy)]
enum RecoveryExpectation {
    Normal,
    Refactor(RefactorTrigger),
    Failure(RefactorTrigger),
}

impl RecoveryExpectation {
    fn matches(self, result: &Result<(), String>, trigger: Option<RefactorTrigger>) -> bool {
        match self {
            Self::Normal => result.is_ok() && trigger.is_none(),
            Self::Refactor(expected) => result.is_ok() && trigger == Some(expected),
            Self::Failure(expected) => {
                result
                    .as_ref()
                    .is_err_and(|e| e.contains("numerical failure"))
                    && trigger == Some(expected)
            }
        }
    }
}

struct RecoveryCase {
    name: &'static str,
    initial: Array2<f64>,
    policy: RecoveryPolicy,
    steps: Vec<(RecoveryAction, RecoveryExpectation)>,
}

fn recovery_cases() -> Vec<RecoveryCase> {
    use RecoveryAction::{Replace, Solve};
    use RecoveryExpectation::{Failure, Normal, Refactor};
    use RefactorTrigger::{ReplacementCheck, SolveCheck, UpdateLimit};

    let policy = RecoveryPolicy::default();
    let mut cases = Vec::new();
    for (name, config, steps) in [
        (
            "recovery-normal",
            policy,
            vec![
                (Replace(0, array![4., 2.]), Normal),
                (Replace(1, array![1., 4.]), Normal),
            ],
        ),
        (
            "recovery-update-limit",
            RecoveryPolicy {
                max_updates: 2,
                ..policy
            },
            vec![
                (Replace(0, array![4., 2.]), Normal),
                (Replace(1, array![1., 4.]), Refactor(UpdateLimit)),
                (Replace(0, array![3., -1.]), Normal),
            ],
        ),
        (
            "recovery-singular",
            policy,
            vec![(Replace(0, array![1., 3.]), Failure(ReplacementCheck))],
        ),
    ] {
        cases.push(RecoveryCase {
            name,
            initial: array![[2., 1.], [0., 3.]],
            policy: config,
            steps,
        });
    }
    cases.push(RecoveryCase {
        name: "recovery-pivot",
        initial: array![[1e14, 0.], [0., 1.]],
        policy,
        steps: vec![
            (Replace(0, array![1., 1.]), Refactor(ReplacementCheck)),
            (Replace(1, array![1., 2.]), Normal),
        ],
    });
    cases.push(RecoveryCase {
        name: "recovery-normal-overflow",
        initial: array![[1e-150, 0.], [0., 1e-150]],
        policy,
        steps: vec![
            (Replace(0, array![1e150, 0.]), Normal),
            (
                Solve(Direction::Normal, array![1e200, 1e-150], array![1e50, 1.]),
                Refactor(SolveCheck),
            ),
            (Replace(1, array![0., 2e-150]), Normal),
        ],
    });
    cases.push(RecoveryCase {
        name: "recovery-transpose-overflow",
        initial: array![[1e150, 0.], [0., 1e150]],
        policy,
        steps: vec![
            (Replace(0, array![1e-150, 0.]), Normal),
            (Replace(1, array![0., 1e-150]), Normal),
            (
                Solve(
                    Direction::Transpose,
                    array![1e150, 1e-150],
                    array![1e300, 1.],
                ),
                Refactor(SolveCheck),
            ),
            (Replace(1, array![0., 2e-150]), Normal),
        ],
    });
    cases.push(RecoveryCase {
        name: "recovery-accuracy-failure",
        initial: array![[1.]],
        policy: RecoveryPolicy {
            backward_error_limit: 0.,
            ..policy
        },
        steps: vec![
            (Replace(0, array![49.]), Normal),
            (
                Solve(Direction::Normal, array![1.], array![1. / 49.]),
                Failure(SolveCheck),
            ),
        ],
    });
    cases.push(RecoveryCase {
        name: "recovery-nonfinite-failure",
        initial: array![[1e-100]],
        policy,
        steps: vec![(
            Solve(Direction::Normal, array![1e300], array![0.]),
            Failure(SolveCheck),
        )],
    });
    cases
}

fn run_recovery_probe() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!("EXPERIMENTAL basis recovery probe; faer=0.24.4; f64; threads=1");
    println!(
        "one fresh-factorization attempt per operation; expected numerical failures remain in output"
    );
    let cases = recovery_cases();
    let total = cases.len();
    let mut passed = 0;
    for case in cases {
        passed += usize::from(run_recovery_case(
            case.name,
            case.initial,
            case.policy,
            case.steps,
        ));
    }
    println!(
        "recovery summary: {passed}/{total} case expectations passed; three requested operations must report NUMERICAL_FAILURE, never solved"
    );
    passed == total
}

/// Executes requested operations while assembling the accepted basis from actual
/// columns. Expected failures are verified outcomes, never counted as solves.
fn run_recovery_case(
    name: &str,
    current: Array2<f64>,
    policy: RecoveryPolicy,
    steps: Vec<(RecoveryAction, RecoveryExpectation)>,
) -> bool {
    run_recovery_case_with_storage(name, current.clone(), current, policy, steps)
}

fn run_recovery_case_with_storage<M: simplex::basis_probe::storage::BasisStorage>(
    name: &str,
    storage: M,
    mut current: Array2<f64>,
    policy: RecoveryPolicy,
    steps: Vec<(RecoveryAction, RecoveryExpectation)>,
) -> bool {
    println!("case={name} policy={policy:?}");
    let mut basis = match RecoveringBasis::factor(storage, policy) {
        Ok(basis) => basis,
        Err(error) => {
            println!(
                "case={name} outcome=NUMERICAL_FAILURE verification=FAIL initial_error={error}"
            );
            return false;
        }
    };
    let mut passed = true;
    for (step, (action, expected)) in steps.into_iter().enumerate() {
        let result = match &action {
            RecoveryAction::Replace(position, column) => {
                println!(
                    "case={name} step={step} requested_position={position} requested_column={column:?}"
                );
                let result = basis.replace_column(*position, column);
                if result.is_ok() {
                    current.column_mut(*position).assign(column);
                }
                result
            }
            RecoveryAction::Solve(direction, rhs, known) => check_recovery_solve(
                name,
                &mut basis,
                &current,
                rhs,
                known,
                *direction,
                policy.backward_error_limit,
            ),
        };
        let diagnostics = basis.diagnostics();
        let expected_matches = expected.matches(&result, diagnostics.last_trigger);
        passed &= expected_matches;
        println!(
            "case={name} step={step} outcome={} verification={} updates={} diagnostics={diagnostics:?} error={:?}",
            if result.is_ok() {
                "SUCCESS"
            } else {
                "NUMERICAL_FAILURE"
            },
            if expected_matches { "PASS" } else { "FAIL" },
            basis.update_count(),
            result.err()
        );
        // Verify both directions after every replacement, including a rejected
        // candidate. On failure current still denotes the prior accepted basis.
        if matches!(action, RecoveryAction::Replace(..)) {
            let known =
                Array1::from_iter((0..current.nrows()).map(|i| if i % 2 == 0 { 1. } else { -2. }));
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => current.dot(&known),
                    Direction::Transpose => current.t().dot(&known),
                };
                if let Err(error) = check_recovery_solve(
                    name,
                    &mut basis,
                    &current,
                    &rhs,
                    &known,
                    direction,
                    policy.backward_error_limit,
                ) {
                    passed = false;
                    println!(
                        "case={name} direction={direction:?} verification=FAIL post_replacement_error={error}"
                    );
                }
            }
        }
    }
    println!(
        "case={name} final_verification={} attempts={} refactorizations={}",
        if passed { "PASS" } else { "FAIL" },
        basis.diagnostics().attempts,
        basis.diagnostics().refactorizations
    );
    passed
}

fn check_recovery_solve<M: simplex::basis_probe::storage::BasisStorage>(
    name: &str,
    basis: &mut RecoveringBasis<M>,
    current: &Array2<f64>,
    rhs: &Array1<f64>,
    known: &Array1<f64>,
    direction: Direction,
    limit: f64,
) -> Result<(), String> {
    let report = basis.solve(rhs, direction)?;
    let accuracy = independent_accuracy(current, direction, rhs, known, &report.values, limit)?;
    println!(
        "case={name} direction={direction:?} independent_accuracy=PASS solve_ns={} residual_inf={:e} backward_error={:e} known_solution_error={:e}",
        report.solve_time.as_nanos(),
        accuracy.residual,
        accuracy.backward,
        accuracy.known
    );
    Ok(())
}

/// Runs deterministic correctness workloads and initial single-shot timings.
/// A failure is retained in the output and makes the command exit unsuccessfully.
fn run_basis_probe() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!("EXPERIMENTAL sparse basis probe; faer=0.24.4; f64; threads=1");
    println!(
        "target={}-{} debug_assertions={}",
        std::env::consts::ARCH,
        std::env::consts::OS,
        cfg!(debug_assertions)
    );
    match std::process::Command::new("rustc").arg("-Vv").output() {
        Ok(output) if output.status.success() => {
            print!("{}", String::from_utf8_lossy(&output.stdout))
        }
        _ => println!("rustc metadata unavailable; record the build toolchain separately"),
    }
    println!(
        "acceptance: backward_error <= {BACKWARD_ERROR_LIMIT:e}; known_solution_error <= {KNOWN_SOLUTION_ERROR_LIMIT:e}; all diagnostics finite"
    );
    println!(
        "timings are single-shot observations, excluding validation; no performance gate or backend-adoption verdict"
    );

    let mut passed = 0;
    let mut total = 0;
    let hand_checked = [
        (
            "identity-2",
            ndarray::array![[1., 0.], [0., 1.]],
            ndarray::array![1., -2.],
            ndarray::array![1., -2.],
            ndarray::array![1., -2.],
        ),
        (
            "permuted-3",
            ndarray::array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]],
            ndarray::array![-4., 9., 12.],
            ndarray::array![12., 17., 12.],
            ndarray::array![1., -2., 3.],
        ),
    ];
    for (name, matrix, normal_rhs, transpose_rhs, known) in hand_checked {
        total += 1;
        passed += usize::from(run_basis_case(
            name,
            matrix,
            normal_rhs,
            transpose_rhs,
            known,
        ));
    }
    for n in [16, 64, 128] {
        // Strict row diagonal dominance ensures nonsingularity. The cyclic
        // off-diagonals are nonsymmetric and require no random-number generator.
        let matrix = cyclic_basis(n);
        let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 - 3.));
        // These products use the original ndarray matrix, never faer factors.
        let normal_rhs = matrix.dot(&known);
        let transpose_rhs = matrix.t().dot(&known);
        total += 1;
        passed += usize::from(run_basis_case(
            &format!("cyclic-{n}"),
            matrix,
            normal_rhs,
            transpose_rhs,
            known,
        ));
    }
    total += 1;
    passed += usize::from(run_eta_sequence(
        "eta-permuted-3",
        array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]],
        vec![
            (0, array![1., 1., 4.]),
            (2, array![1., -2., 3.]),
            (0, array![2., 0., 1.]),
            (1, array![-1., 3., 2.]),
        ],
    ));
    for n in [16, 64, 128] {
        let initial = cyclic_basis(n);
        let replacements = [0, n - 1, 0, n / 2, n - 1, 1]
            .into_iter()
            .enumerate()
            .map(|(step, position)| {
                let mut column = Array1::zeros(n);
                column[position] = 4.5 + step as f64 / 10.;
                column[(position + 2) % n] = 0.25;
                column[(position + 5) % n] = -0.5;
                (position, column)
            })
            .collect();
        total += 1;
        passed += usize::from(run_eta_sequence(
            &format!("eta-cyclic-{n}"),
            initial,
            replacements,
        ));
    }
    println!("summary: {passed}/{total} cases passed (both solve directions required)");
    passed == total
}

fn cyclic_basis(n: usize) -> Array2<f64> {
    let mut matrix = Array2::zeros((n, n));
    for i in 0..n {
        matrix[[i, i]] = 4. + (i % 5) as f64 / 10.;
        matrix[[i, (i + 1) % n]] = -1.;
        matrix[[i, (i + 3) % n]] = 0.5;
    }
    matrix
}

/// The reference matrix is assembled directly from supplied columns, separately
/// from Basis's current matrix and its eta representation.
fn run_eta_sequence(
    name: &str,
    mut current: Array2<f64>,
    replacements: Vec<(usize, Array1<f64>)>,
) -> bool {
    let mut updated = match Basis::factor(current.clone()) {
        Ok(basis) => basis,
        Err(error) => {
            println!("case={name} status=FAIL initial_factor_error={error}");
            return false;
        }
    };
    let n = current.nrows();
    let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 - 3.));
    let mut passed = true;
    for (position, column) in replacements {
        let sparse_column: Vec<_> = column
            .indexed_iter()
            .filter(|(_, value)| **value != 0.)
            .map(|(row, &value)| (row, value))
            .collect();
        let start = Instant::now();
        if let Err(error) = updated.replace_column(position, &column) {
            println!(
                "case={name} updates={} position={position} column={sparse_column:?} status=FAIL replacement_attempt_ns={} error={error}; remaining sequence aborted",
                updated.update_count(),
                start.elapsed().as_nanos()
            );
            return false;
        }
        let replacement_ns = start.elapsed().as_nanos();
        current.column_mut(position).assign(&column);
        let nnz = current.iter().filter(|&&value| value != 0.).count();
        println!(
            "case={name} rows={n} cols={n} nnz={nnz} updates={} position={position} column={sparse_column:?} initial_factor_ns={} replacement_ns={replacement_ns}",
            updated.update_count(),
            updated.factorization_time.as_nanos()
        );
        let start = Instant::now();
        let fresh = Basis::factor(current.clone());
        if let Err(error) = &fresh {
            passed = false;
            println!(
                "case={name} updates={} path=fresh-lu status=FAIL factor_attempt_ns={} error={error}",
                updated.update_count(),
                start.elapsed().as_nanos()
            );
        }
        for direction in [Direction::Normal, Direction::Transpose] {
            let matrix = match direction {
                Direction::Normal => current.view(),
                Direction::Transpose => current.t(),
            };
            let rhs = matrix.dot(&known);
            let mut solutions = Vec::new();
            for (path, basis) in [("eta", Some(&updated)), ("fresh-lu", fresh.as_ref().ok())] {
                let Some(basis) = basis else { continue };
                let start = Instant::now();
                match basis.solve(&rhs, direction) {
                    Ok(report) => {
                        // Recompute all diagnostics outside the boundary under
                        // test. A fresh LU agreement alone is not the oracle.
                        let residual_inf = (&matrix.dot(&report.values) - &rhs)
                            .iter()
                            .fold(0_f64, |m, v| m.max(v.abs()));
                        let matrix_norm = matrix
                            .rows()
                            .into_iter()
                            .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
                            .fold(0_f64, f64::max);
                        let x_norm = report.values.iter().fold(0_f64, |m, v| m.max(v.abs()));
                        let rhs_norm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
                        let scale = matrix_norm * x_norm + rhs_norm;
                        let backward_error = if scale == 0. {
                            residual_inf
                        } else {
                            residual_inf / scale
                        };
                        let known_norm = known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                        let known_error = (&report.values - &known)
                            .iter()
                            .fold(0_f64, |m, v| m.max(v.abs()))
                            / known_norm;
                        let accurate = [residual_inf, scale, backward_error, known_error]
                            .iter()
                            .all(|v| v.is_finite())
                            && backward_error <= BACKWARD_ERROR_LIMIT
                            && known_error <= KNOWN_SOLUTION_ERROR_LIMIT;
                        passed &= accurate;
                        println!(
                            "case={name} updates={} direction={direction:?} path={path} status={} factor_ns={} solve_ns={} residual_inf={residual_inf:.6e} backward_error={backward_error:.6e} known_solution_error={known_error:.6e}",
                            updated.update_count(),
                            if accurate { "PASS" } else { "FAIL" },
                            basis.factorization_time.as_nanos(),
                            report.solve_time.as_nanos()
                        );
                        solutions.push(report.values);
                    }
                    Err(error) => {
                        passed = false;
                        println!(
                            "case={name} updates={} direction={direction:?} path={path} status=FAIL solve_attempt_ns={} error={error}",
                            updated.update_count(),
                            start.elapsed().as_nanos()
                        );
                    }
                }
            }
            if solutions.len() == 2 {
                let known_norm = known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                let disagreement = (&solutions[0] - &solutions[1])
                    .iter()
                    .fold(0_f64, |m, v| m.max(v.abs()))
                    / known_norm;
                let agree = disagreement.is_finite() && disagreement <= KNOWN_SOLUTION_ERROR_LIMIT;
                passed &= agree;
                println!(
                    "case={name} updates={} direction={direction:?} comparison={} disagreement={disagreement:.6e}",
                    updated.update_count(),
                    if agree { "PASS" } else { "FAIL" }
                );
            } else {
                passed = false;
                println!(
                    "case={name} updates={} direction={direction:?} comparison=FAIL error=both_successful_paths_required",
                    updated.update_count()
                );
            }
        }
    }
    passed
}

fn run_basis_case(
    name: &str,
    matrix: Array2<f64>,
    normal_rhs: Array1<f64>,
    transpose_rhs: Array1<f64>,
    known: Array1<f64>,
) -> bool {
    let n = matrix.nrows();
    let nnz = matrix.iter().filter(|&&v| v != 0.).count();
    let factor_start = Instant::now();
    let basis = match Basis::factor(matrix) {
        Ok(basis) => basis,
        Err(error) => {
            for direction in [Direction::Normal, Direction::Transpose] {
                println!(
                    "case={name} rows={n} cols={n} nnz={nnz} direction={direction:?} status=FAIL factor_attempt_ns={} error={error}",
                    factor_start.elapsed().as_nanos()
                );
            }
            return false;
        }
    };
    let known_norm = known.iter().fold(0_f64, |m, v| m.max(v.abs())).max(1.);
    let mut passed = true;
    for (direction, rhs) in [
        (Direction::Normal, normal_rhs),
        (Direction::Transpose, transpose_rhs),
    ] {
        let solve_start = Instant::now();
        match basis.solve(&rhs, direction) {
            Ok(report) => {
                let known_error = (&report.values - &known)
                    .iter()
                    .fold(0_f64, |m, v| m.max(v.abs()))
                    / known_norm;
                let accurate = known_error.is_finite() && known_error <= KNOWN_SOLUTION_ERROR_LIMIT;
                passed &= accurate;
                println!(
                    "case={name} rows={n} cols={n} nnz={nnz} direction={direction:?} status={} factor_ns={} solve_ns={} residual_inf={:.6e} backward_error={:.6e} known_solution_error={known_error:.6e}",
                    if accurate { "PASS" } else { "FAIL" },
                    basis.factorization_time.as_nanos(),
                    report.solve_time.as_nanos(),
                    report.residual_inf,
                    report.backward_error
                );
            }
            Err(error) => {
                passed = false;
                println!(
                    "case={name} rows={n} cols={n} nnz={nnz} direction={direction:?} status=FAIL factor_ns={} solve_attempt_ns={} error={error}",
                    basis.factorization_time.as_nanos(),
                    solve_start.elapsed().as_nanos()
                );
            }
        }
    }
    passed
}
