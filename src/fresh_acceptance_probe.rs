//! Ticket-18 fresh-checkpoint recorder. References stay outside acceptance.
use crate::readiness_probe::equations;
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::Scaling;
use crate::simplex::basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
use crate::simplex::basis_probe::scaling::safeguards::recovery_study::{
    DiagnosticStop, binary_scaling,
};
use ndarray::{Array1, Array2, array};
use std::time::Instant;

/// The evidence label and generated equations must describe the same request.
#[derive(Clone, Copy)]
pub(crate) enum RhsPattern {
    Known,
    Alternate,
    Cancellation,
    Zero,
}

impl RhsPattern {
    pub(crate) fn label(self) -> &'static str {
        match self {
            Self::Known => "Known",
            Self::Alternate => "Alternate",
            Self::Cancellation => "Cancellation",
            Self::Zero => "Zero",
        }
    }
}

pub(crate) struct Case {
    pub name: String,
    pub matrix: Array2<f64>,
    pub known: Array1<f64>,
    pub scaling: Scaling,
    pub rhs: Option<Array1<f64>>,
}
fn bits(v: impl IntoIterator<Item = f64>) -> String {
    v.into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}
fn optional(v: Option<&Array1<f64>>) -> String {
    v.map_or("none".into(), |v| bits(v.iter().copied()))
}
fn stop(stop: &DiagnosticStop) -> &'static str {
    match stop {
        DiagnosticStop::ComputedZero => "ComputedZero",
        DiagnosticStop::Stagnated => "Stagnated",
        DiagnosticStop::BudgetExhausted => "BudgetExhausted",
        DiagnosticStop::NumericalFailure(_) => "NumericalFailure",
    }
}
impl Case {
    pub(crate) fn generating_vector(&self, pattern: RhsPattern) -> Option<Array1<f64>> {
        if self.rhs.is_some() {
            return None;
        }
        match pattern {
            RhsPattern::Known => Some(self.known.clone()),
            RhsPattern::Cancellation => {
                Some(Array1::from_iter((0..self.matrix.nrows()).map(|i| {
                    if i % 2 == 0 {
                        1.
                    } else {
                        -1. + 2_f64.powi(-40)
                    }
                })))
            }
            RhsPattern::Zero => Some(Array1::zeros(self.matrix.nrows())),
            RhsPattern::Alternate => None,
        }
    }

    pub(crate) fn rhs(&self, direction: Direction, pattern: RhsPattern) -> Array1<f64> {
        self.rhs.clone().unwrap_or_else(|| {
            if let Some(known) = self.generating_vector(pattern) {
                match direction {
                    Direction::Normal => self.matrix.dot(&known),
                    Direction::Transpose => self.matrix.t().dot(&known),
                }
            } else {
                Array1::from_iter(
                    (0..self.matrix.nrows()).map(|i| if i % 2 == 0 { 0.1 } else { -0.2 }),
                )
            }
        })
    }
}
fn stop_error(stop: &DiagnosticStop) -> Option<&str> {
    if let DiagnosticStop::NumericalFailure(error) = stop {
        Some(error)
    } else {
        None
    }
}

pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = Vec::new();
    for case in crate::benchmark_workloads() {
        let scaling = binary_scaling(&equations(&case.initial).input().unwrap()).unwrap();
        let checkpoints: &[usize] = if case.name.ends_with("scale-power2")
            || case.name == "cyclic-64-width3-steps32-scale-power0"
        {
            &[0, 1, 4, 32]
        } else {
            &[0]
        };
        for &cp in checkpoints {
            let mut matrix = case.initial.clone();
            for (position, column) in case.replacements.iter().take(cp) {
                matrix.column_mut(*position).assign(column);
            }
            cases.push(Case {
                name: format!("{}/cp{cp}", case.name),
                matrix,
                known: case.known.clone(),
                scaling: scaling.clone(),
                rhs: None,
            });
        }
    }
    for case in crate::conditioning_challenge::corpus()
        .into_iter()
        .filter(|c| {
            matches!(
                c.name.as_str(),
                "triangular-n8-p0-s0"
                    | "triangular-n16-p0-s0"
                    | "triangular-n20-p0-s0"
                    | "triangular-n8-p-400-s0"
                    | "triangular-n8-p400-s0"
                    | "poisson-n64-p0-s0"
                    | "poisson-n64-p12-s0"
                    | "grcar-n5-p3-s0"
                    | "hilbert-n8-p0-s0"
            )
        })
    {
        let n = case.matrix.nrows();
        cases.push(Case {
            name: case.name,
            matrix: case.matrix,
            known: Array1::from_iter((0..n).map(|i| if i % 2 == 0 { 1. } else { -2. })),
            scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
            rhs: None,
        });
    }
    for (name, matrix, rhs) in [
        (
            "ordered-3",
            array![[0., 4., 1.], [0., 1., 8.], [16., 1., 0.]],
            None,
        ),
        ("off-diagonal-2", array![[1., 2.], [2., 1.]], None),
        ("unsupported-rotation", array![[1., 1.], [-1., 1.]], None),
        (
            "stagnation",
            array![[1., 1.], [1., 1.00001]],
            Some(array![0.1, 0.2]),
        ),
        ("zero-residual", Array2::eye(2), None),
        ("singular", array![[1., 1.], [1., 1.]], Some(array![1., 1.])),
        ("unrepresentable", array![[1e-308]], Some(array![10.])),
    ] {
        let n = matrix.nrows();
        let scaling = if name == "stagnation" {
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap()
        } else {
            Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap()
        };
        cases.push(Case {
            name: name.into(),
            matrix,
            known: Array1::from_iter((0..n).map(|i| if i % 2 == 0 { 1. } else { -2. })),
            scaling,
            rhs,
        });
    }
    cases
}

pub(crate) fn run() -> bool {
    run_cases(
        corpus(),
        "fresh-acceptance-v1",
        &[RhsPattern::Known, RhsPattern::Alternate],
    )
}

pub(crate) fn run_cases(cases: Vec<Case>, version: &str, patterns: &[RhsPattern]) -> bool {
    run_cases_observed(cases, version, patterns, |_, _, _, _, _, _| {})
}

/// Observe the same trial without spending another correction/refactor budget.
pub(crate) fn run_cases_observed(
    cases: Vec<Case>,
    version: &str,
    patterns: &[RhsPattern],
    observe: impl Fn(
        &Case,
        Direction,
        RhsPattern,
        usize,
        usize,
        &crate::simplex::basis_probe::scaling::safeguards::fresh_acceptance::FreshTrial,
    ),
) -> bool {
    if cfg!(debug_assertions) {
        eprintln!("fresh acceptance study requires a release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "F_STUDY version={version} threads=1 precision=f64 passes_per_direction=32 orderings=2 checks=132 raw_bound=6 corrections=3 refactors=1 backward_limit=1e-12 supplied_limit=1e-10 rounds=4 warmups=1 cases={} operational=false",
        cases.len()
    );
    for c in &cases {
        let (rows, columns) = c.scaling.factors();
        println!(
            "F_CASE case={} n={} matrix={} known={} rows={} columns={}",
            c.name,
            c.matrix.nrows(),
            bits(c.matrix.iter().copied()),
            bits(c.known.iter().copied()),
            bits(rows.iter().copied()),
            bits(columns.iter().copied())
        );
        for direction in [Direction::Normal, Direction::Transpose] {
            for &rhs_pattern in patterns {
                let pattern = rhs_pattern.label();
                let rhs = c.rhs(direction, rhs_pattern);
                println!(
                    "F_SYSTEM case={} direction={direction:?} pattern={pattern} rhs={} known={}",
                    c.name,
                    bits(rhs.iter().copied()),
                    optional(c.generating_vector(rhs_pattern).as_ref())
                );
            }
        }
    }
    let mut counts = [0usize; 4];
    for round in 0..4 {
        for c in &cases {
            for direction in [Direction::Normal, Direction::Transpose] {
                for &rhs_pattern in patterns {
                    let pattern = rhs_pattern.label();
                    let rhs = c.rhs(direction, rhs_pattern);
                    for budget in [0, 3] {
                        let total = Instant::now();
                        let trial = fresh_trial(
                            equations(&c.matrix).input().unwrap(),
                            c.scaling.clone(),
                            &rhs,
                            direction,
                            budget,
                            None,
                        );
                        observe(c, direction, rhs_pattern, budget, round, &trial);
                        let r = &trial.refinement;
                        let d = &r.diagnostics;
                        let a = trial.assessment.as_ref().ok();
                        let (index, outcome) = if r.candidate.is_none() {
                            (3, "Unavailable")
                        } else {
                            match a {
                                Some(a) if a.supported => (0, "Supported"),
                                Some(_) => (1, "Rejected"),
                                None => (2, "Unsupported"),
                            }
                        };
                        counts[index] += 1;
                        let proof = trial.proof.as_ref().ok();
                        let order = proof.map_or("none".into(), |p| {
                            p.row_order
                                .iter()
                                .map(usize::to_string)
                                .collect::<Vec<_>>()
                                .join(",")
                        });
                        let weight_rows = proof.map(|p| p.scaling.factors().0);
                        let weight_columns = proof.map(|p| p.scaling.factors().1);
                        println!(
                            "F_RESULT case={} round={round} direction={direction:?} pattern={pattern} budget={budget} outcome={outcome} baseline={} proof={} order={order} proof_rows={} proof_columns={} orderings={} checks={} passes={} raw={} exhaustive={} corrections={} refactors={} initial_lu={} retry_lu={} stop={} steps={} attempts={} candidate={} witness={} bounds={} weights={} contraction={:e} relative={:e} backward={:e} proof_ns={} checking_ns={} initial_ns={} request_ns={} witness_ns={} total_ns={} wall_ns={} error={:?} baseline_error={:?} witness_error={:?} stop_error={:?}",
                            c.name,
                            trial.baseline.is_ok(),
                            proof.is_some(),
                            optional(weight_rows),
                            optional(weight_columns),
                            trial.work.orderings,
                            trial.work.checks,
                            trial.work.passes,
                            d.raw_solves,
                            d.exhaustive_solves,
                            d.refinements,
                            d.refactor_attempts,
                            r.initial.lu_factorizations,
                            d.lu_factorizations,
                            stop(&r.stop),
                            r.steps.len(),
                            r.attempt_stops.len(),
                            optional(r.candidate.as_ref()),
                            optional(r.witness.as_ref()),
                            optional(a.map(|a| &a.absolute_error)),
                            optional(a.map(|a| &a.weights)),
                            a.map_or(f64::NAN, |a| a.contraction),
                            a.map_or(f64::NAN, |a| a.relative_error_upper),
                            a.map_or(f64::NAN, |a| a.backward_upper),
                            trial.proof_time.as_nanos(),
                            trial.checking_time.as_nanos(),
                            r.initial.total_time.as_nanos(),
                            d.total_time.as_nanos(),
                            r.witness_time.as_nanos(),
                            trial.total_time.as_nanos(),
                            total.elapsed().as_nanos(),
                            trial.assessment.as_ref().err(),
                            trial.baseline.as_ref().err(),
                            r.witness_error,
                            stop_error(&r.stop)
                        );
                        for (step, s) in r.steps.iter().enumerate() {
                            println!(
                                "F_STEP case={} round={round} direction={direction:?} pattern={pattern} budget={budget} step={step} fresh={} corrections={} residual={:e} backward={:e} values={}",
                                c.name,
                                s.fresh,
                                s.corrections,
                                s.residual_inf,
                                s.backward_error,
                                bits(s.values.iter().copied())
                            );
                        }
                        for (attempt, s) in r.attempt_stops.iter().enumerate() {
                            println!(
                                "F_ATTEMPT case={} round={round} direction={direction:?} pattern={pattern} budget={budget} attempt={attempt} fresh={} stop={} error={:?}",
                                c.name,
                                attempt == 1,
                                stop(s),
                                stop_error(s)
                            );
                        }
                    }
                }
            }
        }
    }
    println!(
        "F_SUMMARY version={version} trials={} supported={} rejected={} unsupported={} unavailable={} operational=false",
        counts.iter().sum::<usize>(),
        counts[0],
        counts[1],
        counts[2],
        counts[3]
    );
    true
}
