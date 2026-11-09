//! Ticket-19 declaration/answer recorder; no reference enters solving.
use crate::readiness_probe::equations;
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::Scaling;
use crate::simplex::basis_probe::scaling::safeguards::SafeguardDiagnostics;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use crate::simplex::basis_probe::scaling::safeguards::input_uncertainty::{
    InputConfidence, InputUncertainty, input_trial,
};
use crate::simplex::basis_probe::scaling::safeguards::recovery_study::binary_scaling;
use ndarray::{Array1, Array2, array};
use std::time::Instant;

const MODELS: [&str; 14] = [
    "Unknown",
    "Fixed",
    "ZeroBox",
    "RhsOnly",
    "CoefficientsOnly",
    "Joint",
    "IndependentEntry",
    "LargeBox",
    "NegativeRhs",
    "NonfiniteRhs",
    "WrongRhsSize",
    "NegativeCoefficient",
    "WrongCoefficientSize",
    "InfiniteRhs",
];
struct Case {
    name: String,
    matrix: Array2<f64>,
    known: Array1<f64>,
    scaling: Scaling,
    rhs: Option<Array1<f64>>,
}
impl Case {
    fn rhs(&self, direction: Direction, pattern: &str) -> Array1<f64> {
        self.rhs.clone().unwrap_or_else(|| {
            if pattern == "Known" {
                match direction {
                    Direction::Normal => self.matrix.dot(&self.known),
                    Direction::Transpose => self.matrix.t().dot(&self.known),
                }
            } else {
                Array1::from_iter(
                    (0..self.matrix.nrows()).map(|i| if i % 2 == 0 { 0.1 } else { -0.2 }),
                )
            }
        })
    }
    fn declaration(&self, model: &str, rhs: &Array1<f64>) -> InputUncertainty {
        let n = self.matrix.nrows();
        if model == "Unknown" {
            return InputUncertainty::Unknown;
        }
        if model == "Fixed" {
            return InputUncertainty::Fixed;
        }
        let mut coefficients = Array2::zeros((n, n));
        let mut delta = Array1::zeros(n);
        match model {
            "ZeroBox" => (),
            "RhsOnly" | "CoefficientsOnly" | "Joint" => {
                if model != "RhsOnly" {
                    coefficients = self.matrix.mapv(|v| v.abs() * 2_f64.powi(-30));
                }
                if model != "CoefficientsOnly" {
                    delta = rhs.mapv(|v| v.abs() * 2_f64.powi(-30));
                }
            }
            "IndependentEntry" => coefficients[[0, n - 1]] = 0.01,
            "LargeBox" => coefficients = self.matrix.mapv(|v| 2. * v.abs()),
            "NegativeRhs" => delta[0] = -1.,
            "NonfiniteRhs" => delta[0] = f64::NAN,
            "InfiniteRhs" => delta[0] = f64::INFINITY,
            "WrongRhsSize" => delta = Array1::zeros(n + 1),
            "NegativeCoefficient" => coefficients[[0, 0]] = -0.1,
            "WrongCoefficientSize" => coefficients = Array2::zeros((n + 1, n + 1)),
            _ => unreachable!("fixed study model inventory"),
        }
        InputUncertainty::Box {
            coefficients: equations(&coefficients).input().unwrap(),
            rhs: delta,
        }
    }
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
fn corpus() -> Vec<Case> {
    let mut cases = Vec::new();
    for case in crate::benchmark_workloads().into_iter().filter(|c| {
        c.name == "cyclic-64-width3-steps32-scale-power0" || c.name.ends_with("scale-power2")
    }) {
        let scaling = binary_scaling(&equations(&case.initial).input().unwrap()).unwrap();
        let checkpoints: &[usize] = if case.name.ends_with("scale-power2") {
            &[0, 1, 4, 32]
        } else {
            &[0]
        };
        for &cp in checkpoints {
            let mut matrix = case.initial.clone();
            for (j, col) in case.replacements.iter().take(cp) {
                matrix.column_mut(*j).assign(col);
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
    for (name, matrix, rhs) in [
        ("scalar", array![[2.]], Some(array![4.])),
        ("diagonal", array![[2., 0.], [0., 4.]], Some(array![2., 8.])),
        (
            "healthy",
            array![[3., 0.125, 0.], [-0.5, 7., 0.25], [0., -0.125, 4.]],
            None,
        ),
        (
            "unsupported",
            array![[1., 1.], [-1., 1.]],
            Some(array![0.1, 0.2]),
        ),
        ("singular", array![[1., 1.], [1., 1.]], Some(array![1., 1.])),
        ("unrepresentable", array![[1e-308]], Some(array![10.])),
        (
            "stagnation",
            array![[1., 1.], [1., 1.00001]],
            Some(array![0.1, 0.2]),
        ),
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
            rhs,
            scaling,
            known: Array1::from_iter((0..n).map(|i| if i % 2 == 0 { 1. } else { -2. })),
        });
    }
    cases
}
fn declaration_record(
    case: &Case,
    direction: Direction,
    pattern: &str,
    model: &str,
    declaration: &InputUncertainty,
) {
    let (kind, n, radius, rhs, source) = match declaration {
        InputUncertainty::Unknown => ("Unknown", 0, "none".into(), "none".into(), "None"),
        InputUncertainty::Fixed => (
            "Fixed",
            0,
            "none".into(),
            "none".into(),
            "CallerAssertsExactInputs",
        ),
        InputUncertainty::Box { coefficients, rhs } => {
            use crate::simplex::basis_probe::storage::BasisStorage;
            let n = coefficients.nrows();
            let entries = coefficients
                .entries()
                .map(|(i, j, v)| format!("{i}:{j}:{:016x}", v.to_bits()))
                .collect::<Vec<_>>()
                .join(",");
            (
                "Box",
                n,
                if entries.is_empty() {
                    "empty".into()
                } else {
                    entries
                },
                bits(rhs.iter().copied()),
                "CallerAssumedAbsoluteBox",
            )
        }
    };
    println!(
        "U_DECL case={} direction={direction:?} pattern={pattern} model={model} kind={kind} n={n} coefficients={radius} rhs={rhs} source={source}",
        case.name
    );
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("input uncertainty study requires a release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    let cases = corpus();
    println!(
        "U_STUDY version=input-uncertainty-v1 cases={} models={} rounds=4 warmups=1 precision=f64 threads=1 corrections=3 refactors=1 raw_bound=7 sensitivity_raw=0 backward_limit=1e-12 supplied_limit=1e-10 coefficients=OriginalCoordinates scope=WholeDeclaredBox",
        cases.len(),
        MODELS.len()
    );
    for c in &cases {
        let (rows, columns) = c.scaling.factors();
        println!(
            "U_CASE case={} n={} matrix={} known={} rows={} columns={}",
            c.name,
            c.matrix.nrows(),
            bits(c.matrix.iter().copied()),
            bits(c.known.iter().copied()),
            bits(rows.iter().copied()),
            bits(columns.iter().copied())
        );
        for direction in [Direction::Normal, Direction::Transpose] {
            for pattern in ["Known", "Alternate"] {
                let rhs = c.rhs(direction, pattern);
                println!(
                    "U_SYSTEM case={} direction={direction:?} pattern={pattern} rhs={} known={}",
                    c.name,
                    bits(rhs.iter().copied()),
                    if c.rhs.is_none() && pattern == "Known" {
                        optional(Some(&c.known))
                    } else {
                        "none".into()
                    }
                );
                for model in MODELS {
                    declaration_record(c, direction, pattern, model, &c.declaration(model, &rhs));
                }
            }
        }
    }
    let mut counts = [0usize; 4];
    for round in 0..4 {
        for c in &cases {
            for direction in [Direction::Normal, Direction::Transpose] {
                for pattern in ["Known", "Alternate"] {
                    let rhs = c.rhs(direction, pattern);
                    for budget in [0, 3] {
                        for model in MODELS {
                            let declaration = c.declaration(model, &rhs);
                            let mut policy = BoundedPolicy::default();
                            policy.reliability.max_refinements = budget;
                            let wall = Instant::now();
                            let trial = input_trial(
                                equations(&c.matrix).input().unwrap(),
                                c.scaling.clone(),
                                &rhs,
                                direction,
                                policy,
                                &declaration,
                            );
                            let empty = SafeguardDiagnostics::default();
                            let (numeric, d, answer, error) = match &trial.request {
                                None => ("Unavailable", &empty, None, trial.setup_error.as_deref()),
                                Some(Err(e)) => (
                                    "NumericalFailure",
                                    e.diagnostics.as_ref(),
                                    None,
                                    Some(e.message.as_str()),
                                ),
                                Some(Ok(answer)) => {
                                    ("Accepted", &answer.diagnostics, Some(answer), None)
                                }
                            };
                            let (status, index, envelope, input_error) = match &trial.confidence {
                                InputConfidence::Supported(e) => ("Supported", 0, Some(e), None),
                                InputConfidence::Unavailable(reason) => {
                                    ("Unavailable", 1, None, Some(*reason))
                                }
                                InputConfidence::Invalid(reason) => {
                                    ("Invalid", 2, None, Some(*reason))
                                }
                                InputConfidence::Unsupported(reason) => {
                                    ("Unsupported", 3, None, Some(reason.as_str()))
                                }
                            };
                            counts[index] += 1;
                            let a = answer.map(|a| &a.assessment);
                            println!(
                                "U_RESULT case={} direction={direction:?} pattern={pattern} model={model} budget={budget} round={round} numeric={numeric} confidence={status} visits={} checks={} inverse_bounds={} initial_lu={} initial_raw={} initial_exhaustive={} setup_details={} raw={} exhaustive={} corrections={} refactors={} retry_lu={} steps={} details={} candidate={} witness={} absolute_bounds={} weights={} contraction={:e} relative_upper={:e} backward_upper={:e} beta={:e} variation={} combined={} setup_ns={} solve_ns={} sensitivity_ns={} total_ns={} wall_ns={} error={error:?} input_error={input_error:?}",
                                c.name,
                                trial.work.coefficient_visits,
                                trial.work.comparison_checks,
                                trial.work.inverse_bounds,
                                trial.initial.lu_factorizations,
                                trial.initial.raw_solves,
                                trial.initial.exhaustive_solves,
                                trial.initial.events.len(),
                                d.raw_solves,
                                d.exhaustive_solves,
                                d.refinements,
                                d.refactor_attempts,
                                d.lu_factorizations,
                                d.steps.len(),
                                d.events.len(),
                                optional(answer.map(|a| &a.values)),
                                optional(answer.map(|a| &a.witness)),
                                optional(a.map(|a| &a.absolute_error)),
                                optional(a.map(|a| &a.weights)),
                                a.map_or(f64::NAN, |a| a.contraction),
                                a.map_or(f64::NAN, |a| a.relative_error_upper),
                                a.map_or(f64::NAN, |a| a.backward_upper),
                                envelope.map_or(f64::NAN, |e| e.contraction),
                                optional(envelope.map(|e| &e.variation)),
                                optional(envelope.map(|e| &e.combined_error)),
                                trial.setup_time.as_nanos(),
                                trial.solve_time.as_nanos(),
                                trial.sensitivity_time.as_nanos(),
                                trial.total_time.as_nanos(),
                                wall.elapsed().as_nanos()
                            );
                            for (step, s) in d.steps.iter().enumerate() {
                                println!(
                                    "U_STEP case={} direction={direction:?} pattern={pattern} model={model} budget={budget} round={round} step={step} fresh={} residual={:e} backward={:e} forward={:e}",
                                    c.name,
                                    s.fresh,
                                    s.residual_inf,
                                    s.backward_error,
                                    s.forward_indicator
                                );
                            }
                            for (stage, diag) in [("Setup", &trial.initial), ("Request", d)] {
                                for (detail, message) in diag.events.iter().enumerate() {
                                    println!(
                                        "U_DETAIL case={} direction={direction:?} pattern={pattern} model={model} budget={budget} round={round} stage={stage} detail={detail} error={message:?}",
                                        c.name
                                    );
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    println!(
        "U_SUMMARY version=input-uncertainty-v1 trials={} supported={} unavailable={} invalid={} unsupported={}",
        counts.iter().sum::<usize>(),
        counts[0],
        counts[1],
        counts[2],
        counts[3]
    );
    true
}
