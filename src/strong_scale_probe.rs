//! Ticket-12 evidence. Original input bits and offline references stay outside
//! the numerical seam; diagnostic candidates never count as operational solves.

use crate::simplex::basis_probe::scaling::safeguards::online_study::online_trial;
use crate::simplex::basis_probe::scaling::safeguards::recovery_study::{
    DiagnosticStop, binary_scaling, refinement_trial,
};
use crate::simplex::basis_probe::scaling::safeguards::{
    CheckMode, SafeguardPolicy, SafeguardedBasis,
};
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use crate::simplex::basis_probe::{Direction, storage::SparseColumns};
use crate::sparse_probe::Equations;
use ndarray::{Array1, Array2, array};
use std::time::Instant;

fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

fn stop_fields(stop: &DiagnosticStop) -> (&'static str, Option<&str>) {
    match stop {
        DiagnosticStop::ComputedZero => ("ComputedZero", None),
        DiagnosticStop::Stagnated => ("Stagnated", None),
        DiagnosticStop::BudgetExhausted => ("BudgetExhausted", None),
        DiagnosticStop::NumericalFailure(error) => ("NumericalFailure", Some(error.as_str())),
    }
}

fn input(matrix: &Array2<f64>) -> SparseColumns {
    Equations {
        n: matrix.nrows(),
        entries: matrix
            .indexed_iter()
            .filter(|(_, v)| **v != 0.)
            .map(|((i, j), &v)| (i, j, v))
            .collect(),
    }
    .input()
    .unwrap()
}

#[derive(Debug)]
enum OnlineOutcome {
    Supported,
    Rejected,
    Unsupported,
    Unavailable,
}

#[derive(Default)]
struct Counts {
    readiness: bool,
    systems: usize,
    gates: usize,
    gate_failures: usize,
    operational_answers: usize,
    unavailable_requests: usize,
    trials: usize,
    candidates: usize,
    expectations: bool,
    online_trials: usize,
    online_supported: usize,
    online_rejected: usize,
    online_unsupported: usize,
    online_missing: usize,
}

struct System<'a> {
    case: &'a str,
    checkpoint: usize,
    matrix: &'a Array2<f64>,
    rhs: Array1<f64>,
    known: Option<&'a Array1<f64>>,
    direction: Direction,
}

impl System<'_> {
    fn online(&self, scaling_name: &str, scaling: Scaling, budget: usize, counts: &mut Counts) {
        for model in ["Unknown", "Fixed", "RhsBox"] {
            let delta = match model {
                "Unknown" => None,
                "Fixed" => Some(Array1::zeros(self.rhs.len())),
                _ => Some(self.rhs.mapv(|v| (f64::EPSILON * v.abs()).next_up())),
            };
            if counts.readiness {
                let name = format!(
                    "online/{}/cp{}/{}-{:?}-b{budget}-{model}",
                    self.case, self.checkpoint, scaling_name, self.direction
                );
                let mut policy = SafeguardPolicy::default();
                policy.reliability.max_refinements = budget;
                let mut session = crate::readiness_probe::Session::new(
                    name,
                    crate::readiness_probe::equations(self.matrix),
                    Ok(scaling.clone()),
                    policy,
                    crate::readiness_probe::Policy::Supported,
                );
                session.solve(
                    &self.rhs,
                    self.known,
                    self.direction,
                    None,
                    delta.as_ref(),
                    model,
                );
            }
            let trial = online_trial(
                input(self.matrix),
                scaling.clone(),
                &self.rhs,
                self.direction,
                budget,
                delta.as_ref(),
            );
            let r = &trial.refinement;
            let a = r.initial.clone();
            let d = &r.diagnostics;
            let (stop, _) = stop_fields(&r.stop);
            let status = if r.candidate.is_none() {
                OnlineOutcome::Unavailable
            } else {
                match &trial.assessment {
                    Ok(check) if check.supported => OnlineOutcome::Supported,
                    Ok(_) => OnlineOutcome::Rejected,
                    Err(_) => OnlineOutcome::Unsupported,
                }
            };
            counts.online_trials += 1;
            match status {
                OnlineOutcome::Supported => counts.online_supported += 1,
                OnlineOutcome::Rejected => counts.online_rejected += 1,
                OnlineOutcome::Unsupported => counts.online_unsupported += 1,
                OnlineOutcome::Unavailable => counts.online_missing += 1,
            }
            let check = trial.assessment.as_ref().ok();
            let optional_bits = |v: Option<&Array1<f64>>| {
                v.map_or_else(|| "none".into(), |x| bits(x.iter().copied()))
            };
            println!(
                "ONLINE_RESULT case={} checkpoint={} scaling={scaling_name} direction={:?} budget={budget} model={model} operational=false outcome={status:?} stop={stop} steps={} attempts={} initial_lu_count={} refactors={} lu_count={} raw_solves={} corrections={} exhaustive_solves={} initial_ns={} request_ns={} witness_ns={} checking_ns={} total_ns={} contraction={:e} relative_upper={:e} backward_upper={:e} delta={} candidate={} witness={} absolute_bounds={} variation={} weights={} error={:?} witness_error={:?}",
                self.case,
                self.checkpoint,
                self.direction,
                r.steps.len(),
                r.attempt_stops.len(),
                a.lu_factorizations,
                d.refactor_attempts,
                d.lu_factorizations,
                d.raw_solves,
                d.refinements,
                d.exhaustive_solves,
                a.total_time.as_nanos(),
                d.total_time.as_nanos(),
                r.witness_time.as_nanos(),
                trial.checking_time.as_nanos(),
                trial.total_time.as_nanos(),
                check.map_or(f64::NAN, |c| c.contraction),
                check.map_or(f64::NAN, |c| c.relative_error_upper),
                check.map_or(f64::NAN, |c| c.backward_upper),
                optional_bits(delta.as_ref()),
                optional_bits(r.candidate.as_ref()),
                optional_bits(r.witness.as_ref()),
                optional_bits(check.map(|c| &c.absolute_error)),
                optional_bits(check.and_then(|c| c.input_variation.as_ref())),
                optional_bits(check.map(|c| &c.weights)),
                trial.assessment.as_ref().err(),
                r.witness_error
            );
            for (step, values) in r.steps.iter().enumerate() {
                println!(
                    "ONLINE_STEP case={} checkpoint={} scaling={scaling_name} direction={:?} budget={budget} model={model} step={step} fresh={} corrections={} residual={:e} backward={:e} values={}",
                    self.case,
                    self.checkpoint,
                    self.direction,
                    values.fresh,
                    values.corrections,
                    values.residual_inf,
                    values.backward_error,
                    bits(values.values.iter().copied())
                );
            }
            for (attempt, stop) in r.attempt_stops.iter().enumerate() {
                let (label, error) = stop_fields(stop);
                println!(
                    "ONLINE_ATTEMPT case={} checkpoint={} scaling={scaling_name} direction={:?} budget={budget} model={model} attempt={attempt} fresh={} stop={label} error={error:?}",
                    self.case,
                    self.checkpoint,
                    self.direction,
                    attempt == 1
                );
            }
        }
    }

    fn record(&self, counts: &mut Counts) {
        println!(
            "SYSTEM case={} checkpoint={} direction={:?} n={} matrix={} rhs={} known={}",
            self.case,
            self.checkpoint,
            self.direction,
            self.matrix.nrows(),
            bits(self.matrix.iter().copied()),
            bits(self.rhs.iter().copied()),
            self.known
                .map_or_else(|| "none".into(), |x| bits(x.iter().copied()))
        );
        counts.systems += 1;
    }

    fn gate(
        &self,
        scaling_name: &str,
        scaling: Scaling,
        mode: CheckMode,
        expected: bool,
        counts: &mut Counts,
    ) {
        let initial = SafeguardedBasis::factor(
            input(self.matrix),
            scaling,
            SafeguardPolicy {
                mode,
                ..SafeguardPolicy::default()
            },
        );
        let (factor_outcome, d, reason) = match &initial {
            Ok(b) => ("Accepted", b.last_diagnostics(), None),
            Err(e) => (
                "NumericalFailure",
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
        };
        counts.gates += 1;
        counts.expectations &= initial.is_ok() == expected;
        if initial.is_err() {
            counts.gate_failures += 1;
        }
        println!(
            "GATE case={} checkpoint={} scaling={scaling_name} direction={:?} mode={mode:?} outcome={factor_outcome} raw_solves={} exhaustive_solves={} refactors={} condition0={:e} condition1={:e} lu_ns={} basis_check_ns={} total_ns={} error={reason:?}",
            self.case,
            self.checkpoint,
            self.direction,
            d.raw_solves,
            d.exhaustive_solves,
            d.refactor_attempts,
            d.conditions[0].unwrap_or(f64::NAN),
            d.conditions[1].unwrap_or(f64::NAN),
            d.kernel.factorization.as_nanos(),
            d.basis_check_time.as_nanos(),
            d.total_time.as_nanos()
        );
        match initial {
            Ok(mut basis) => {
                let result = basis.solve(&self.rhs, self.direction);
                let (status, values, d, error) = match &result {
                    Ok(r) => ("Accepted", Some(&r.values), &r.diagnostics, None),
                    Err(e) => (
                        "NumericalFailure",
                        None,
                        e.diagnostics.as_ref(),
                        Some(e.message.as_str()),
                    ),
                };
                if let (Some(values), Some(known)) = (values, self.known) {
                    counts.expectations &= crate::independent_accuracy(
                        self.matrix,
                        self.direction,
                        &self.rhs,
                        known,
                        values,
                        1e-12,
                    )
                    .is_ok();
                }
                counts.expectations &= result.is_ok();
                counts.operational_answers += usize::from(result.is_ok());
                println!(
                    "OPERATIONAL case={} checkpoint={} scaling={scaling_name} direction={:?} mode={mode:?} outcome={status} raw_solves={} corrections={} refactors={} forward={:e} total_ns={} values={} error={error:?}",
                    self.case,
                    self.checkpoint,
                    self.direction,
                    d.raw_solves,
                    d.refinements,
                    d.refactor_attempts,
                    d.forward_indicator.unwrap_or(f64::NAN),
                    d.total_time.as_nanos(),
                    values.map_or_else(|| "none".into(), |v| bits(v.iter().copied()))
                );
            }
            Err(_) => {
                counts.unavailable_requests += 1;
                println!(
                    "OPERATIONAL case={} checkpoint={} scaling={scaling_name} direction={:?} mode={mode:?} outcome=Unavailable raw_solves=0 corrections=0 refactors=0 forward=NaN total_ns=0 values=none error=no_accepted_basis",
                    self.case, self.checkpoint, self.direction
                );
            }
        }
    }

    fn trial(&self, scaling_name: &str, scaling: Scaling, budget: usize, counts: &mut Counts) {
        let trial = refinement_trial(
            input(self.matrix),
            scaling,
            &self.rhs,
            self.direction,
            budget,
        );
        let (stop, error) = stop_fields(&trial.stop);
        counts.trials += 1;
        counts.candidates += usize::from(trial.candidate.is_some());
        let a = &trial.initial;
        let d = &trial.diagnostics;
        println!(
            "DIAGNOSTIC case={} checkpoint={} scaling={scaling_name} direction={:?} budget={budget} operational=false stop={stop} steps={} initial_lu_count={} refactors={} lu_count={} raw_solves={} corrections={} exhaustive_solves={} initial_total_ns={} initial_lu_ns={} initial_import_ns={} initial_scaling_ns={} total_ns={} lu_ns={} lu_solve_ns={} original_check_ns={} scaling_ns={} refinement_ns={} recovery_ns={} mapping_ns={} candidate={} error={error:?}",
            self.case,
            self.checkpoint,
            self.direction,
            trial.steps.len(),
            a.lu_factorizations,
            d.refactor_attempts,
            d.lu_factorizations,
            d.raw_solves,
            d.refinements,
            d.exhaustive_solves,
            a.total_time.as_nanos(),
            a.kernel.factorization.as_nanos(),
            a.import_time.as_nanos(),
            a.scaling_time.as_nanos(),
            d.total_time.as_nanos(),
            d.kernel.factorization.as_nanos(),
            d.kernel.lu_solve.as_nanos(),
            d.original_check_time.as_nanos(),
            d.scaling_time.as_nanos(),
            d.refinement_time.as_nanos(),
            d.recovery_time.as_nanos(),
            d.mapping_check_time.as_nanos(),
            trial
                .candidate
                .as_ref()
                .map_or_else(|| "none".into(), |v| bits(v.iter().copied()))
        );
        for (attempt, stop) in trial.attempt_stops.iter().enumerate() {
            let (label, error) = stop_fields(stop);
            println!(
                "ATTEMPT case={} checkpoint={} scaling={scaling_name} direction={:?} budget={budget} attempt={attempt} fresh={} stop={label} error={error:?}",
                self.case,
                self.checkpoint,
                self.direction,
                attempt == 1
            );
        }
        for (step, s) in trial.steps.iter().enumerate() {
            println!(
                "ITERATE case={} checkpoint={} scaling={scaling_name} direction={:?} budget={budget} step={step} fresh={} corrections={} residual={:e} backward={:e} values={}",
                self.case,
                self.checkpoint,
                self.direction,
                s.fresh,
                s.corrections,
                s.residual_inf,
                s.backward_error,
                bits(s.values.iter().copied())
            );
        }
    }
}

pub fn run() -> bool {
    run_suite(false, false)
}

pub fn run_online() -> bool {
    run_suite(true, false)
}

pub(crate) fn run_readiness() -> bool {
    run_suite(true, true)
}

fn run_suite(online: bool, readiness: bool) -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    let study_start = Instant::now();
    if online {
        println!(
            "ONLINE_STUDY version=online-accuracy-v1 precision=f64 threads=1 backward_limit=1e-12 supplied_limit=1e-10 corrections=3 raw_solve_bound=6 refactor_limit=1 coefficients=Fixed rhs_models=Unknown,Fixed,RhsBox"
        );
    }
    println!(
        "STUDY version=strong-recovery-v1 faer=0.24.4 precision=f64 threads=1 corrections=3 refactor_limit=1 backward_limit=1e-12 external_limit=1e-10 target={}-{}",
        std::env::consts::ARCH,
        std::env::consts::OS
    );
    let legacy_accurate = crate::foundation_benchmark::strong_controls();
    let mut counts = Counts {
        readiness,
        expectations: true,
        ..Counts::default()
    };
    for case in crate::benchmark_workloads().into_iter().filter(|c| {
        c.name == "cyclic-64-width3-steps32-scale-power0" || c.name.ends_with("scale-power2")
    }) {
        let import_start = Instant::now();
        let original = input(&case.initial);
        println!(
            "IMPORT case={} elapsed_ns={}",
            case.name,
            import_start.elapsed().as_nanos()
        );
        let scales = ["None", "MaxNorm", "Binary"].map(|name| {
            let start = Instant::now();
            let scaling = match name {
                "None" => Scaling::equilibrate_sparse(&original, ScalingMode::None).unwrap(),
                "MaxNorm" => {
                    Scaling::equilibrate_sparse(&original, ScalingMode::RowsAndColumns).unwrap()
                }
                _ => binary_scaling(&original).unwrap(),
            };
            println!(
                "SELECTION case={} scaling={name} elapsed_ns={}",
                case.name,
                start.elapsed().as_nanos()
            );
            (name, scaling)
        });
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
                let system = System {
                    case: &case.name,
                    checkpoint,
                    matrix: &actual,
                    rhs,
                    known: Some(&case.known),
                    direction,
                };
                system.record(&mut counts);
                for (name, scaling) in &scales {
                    for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
                        system.gate(
                            name,
                            scaling.clone(),
                            mode,
                            !case.name.ends_with("scale-power2"),
                            &mut counts,
                        );
                    }
                    for budget in [0, 3] {
                        system.trial(name, scaling.clone(), budget, &mut counts);
                        if online {
                            system.online(name, scaling.clone(), budget, &mut counts);
                        }
                    }
                }
            }
        }
    }
    for (case, matrix, rhs, scaling) in [
        (
            "stagnation",
            array![[1., 1.], [1., 1.00001]],
            array![0.1, 0.2],
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
        ),
        (
            "zero-residual",
            Array2::eye(2),
            array![1., -2.],
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
        ),
        (
            "unrepresentable",
            array![[1e-308]],
            array![10.],
            Scaling::new(array![1.], array![1.]).unwrap(),
        ),
        (
            "singular",
            array![[1., 1.], [1., 1.]],
            array![1., 1.],
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
        ),
    ] {
        for direction in [Direction::Normal, Direction::Transpose] {
            let system = System {
                case,
                checkpoint: 0,
                matrix: &matrix,
                rhs: rhs.clone(),
                known: None,
                direction,
            };
            system.record(&mut counts);
            for budget in [0, 3] {
                system.trial("Manual", scaling.clone(), budget, &mut counts);
                if online {
                    system.online("Manual", scaling.clone(), budget, &mut counts);
                }
            }
        }
    }
    println!(
        "SUMMARY study=strong-recovery-v1 systems={} gates={} gate_failures={} operational_answers={} unavailable_requests={} diagnostic_trials={} diagnostic_candidates={} diagnostic_missing={} scenario_expectations={} legacy_accurate={legacy_accurate} elapsed_ns={}",
        counts.systems,
        counts.gates,
        counts.gate_failures,
        counts.operational_answers,
        counts.unavailable_requests,
        counts.trials,
        counts.candidates,
        counts.trials - counts.candidates,
        counts.expectations,
        study_start.elapsed().as_nanos()
    );
    if online {
        println!(
            "ONLINE_SUMMARY study=online-accuracy-v1 trials={} supported={} rejected={} unsupported={} unavailable={} operational_promoted=false elapsed_ns={}",
            counts.online_trials,
            counts.online_supported,
            counts.online_rejected,
            counts.online_unsupported,
            counts.online_missing,
            study_start.elapsed().as_nanos()
        );
    }
    counts.expectations && legacy_accurate && counts.gate_failures == 0
}
