//! Experimental input confidence, independent of supplied-system acceptance.
use super::bounded_basis::{BoundedBasis, BoundedPolicy, BoundedSolveReport};
use super::fresh_acceptance::{FreshProof, OriginalComparison};
use super::online_study::{add_up, div_up, finite, mul_up};
use super::*;

/// Caller assertions about real inputs around the supplied coefficient/RHS bits.
/// No variant infers import error, RHS-generation error or probabilities.
pub(crate) enum InputUncertainty {
    Unknown,
    Fixed,
    /// |Delta A| <= coefficients in original A coordinates, including zeros;
    /// |Delta b| <= rhs in the requested system's RHS coordinates. Transpose
    /// requests transpose the coefficient radii, never the RHS declaration.
    Box {
        coefficients: SparseColumns,
        rhs: Array1<f64>,
    },
}

pub(crate) struct InputEnvelope {
    pub contraction: f64,
    pub variation: Array1<f64>,
    pub combined_error: Array1<f64>,
}

pub(crate) enum InputConfidence {
    Supported(InputEnvelope),
    Unavailable(&'static str),
    Invalid(&'static str),
    Unsupported(String),
}

#[derive(Default)]
pub(crate) struct InputWork {
    pub coefficient_visits: usize,
    pub comparison_checks: usize,
    pub inverse_bounds: usize,
}

pub(crate) struct InputTrial {
    pub work: InputWork,
    pub initial: SafeguardDiagnostics,
    pub setup_error: Option<String>,
    pub request: Option<Result<BoundedSolveReport, SafeguardFailure>>,
    pub confidence: InputConfidence,
    pub setup_time: Duration,
    pub solve_time: Duration,
    pub sensitivity_time: Duration,
    pub total_time: Duration,
}

pub(crate) struct InputRequest {
    pub answer: Result<BoundedSolveReport, SafeguardFailure>,
    pub confidence: InputConfidence,
    pub work: InputWork,
    pub sensitivity_time: Duration,
}

fn box_envelope(
    original: &SparseColumns,
    direction: Direction,
    answer: &BoundedSolveReport,
    coefficients: &SparseColumns,
    rhs: &Array1<f64>,
    proof: Option<&FreshProof>,
    work: &mut InputWork,
) -> Result<InputEnvelope, String> {
    // For M=A or A^T, let x* be the exact supplied-system answer. Its
    // componentwise bound is |x*| <= |x_hat| + nominal_error. The comparison
    // theorem bounds M^-1 applied to any vector, without trusting another LU.
    let weights = &answer.assessment.weights;
    work.comparison_checks += 1;
    let comparison = OriginalComparison::new(original, weights, direction, proof)?;
    let center: Array1<f64> = answer
        .values
        .iter()
        .zip(&answer.assessment.absolute_error)
        .map(|(&x, &error)| finite(add_up(x.abs(), error)))
        .collect::<Result<_, _>>()?;
    let mut weighted_rows = Array1::<f64>::zeros(rhs.len());
    let mut forcing = rhs.clone();
    for (i, j, radius) in coefficients.entries() {
        work.coefficient_visits += 1;
        let (out, input) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        weighted_rows[out] = finite(add_up(weighted_rows[out], mul_up(radius, weights[input])))?;
        forcing[out] = finite(add_up(forcing[out], mul_up(radius, center[input])))?;
    }
    // With |v| <= weights, |Delta M v| <= radius * weights. Therefore the
    // weighted infinity norm of M^-1 Delta M is at most contraction below.
    work.inverse_bounds += 1;
    let coupling = comparison.inverse_bound(&weighted_rows)?;
    let contraction = coupling
        .iter()
        .zip(weights)
        .map(|(&c, &w)| div_up(c, w))
        .fold(0_f64, f64::max);
    if !contraction.is_finite() || contraction >= 1. {
        return Err("input box has no sufficient nonsingularity bound (contraction >= 1)".into());
    }
    // For every declared perturbation, d=x_perturbed-x* satisfies
    // d=M^-1(Delta b-Delta M x*)-M^-1 Delta M d. Contraction < 1 proves
    // nonsingularity for the entire box and ||d||_w <= forcing_bound/(1-beta).
    work.inverse_bounds += 1;
    let forced = comparison.inverse_bound(&forcing)?;
    let gap = (1. - contraction).next_down();
    let variation: Array1<f64> = forced
        .iter()
        .map(|&v| finite(div_up(v, gap)))
        .collect::<Result<_, _>>()?;
    let combined_error = variation
        .iter()
        .zip(&answer.assessment.absolute_error)
        .map(|(&v, &e)| finite(add_up(v, e)))
        .collect::<Result<_, _>>()?;
    Ok(InputEnvelope {
        contraction,
        variation,
        combined_error,
    })
}

pub(crate) fn confidence(
    original: &SparseColumns,
    direction: Direction,
    answer: Option<&BoundedSolveReport>,
    declaration: &InputUncertainty,
    proof: Option<&FreshProof>,
    work: &mut InputWork,
) -> InputConfidence {
    match declaration {
        InputUncertainty::Unknown => InputConfidence::Unavailable("no input model"),
        InputUncertainty::Fixed => match answer {
            Some(answer) => InputConfidence::Supported(InputEnvelope {
                contraction: 0.,
                variation: Array1::zeros(original.nrows()),
                combined_error: answer.assessment.absolute_error.clone(),
            }),
            None => InputConfidence::Unavailable("no accepted supplied-system answer"),
        },
        InputUncertainty::Box { coefficients, rhs } => {
            if coefficients.nrows() != original.nrows() || rhs.len() != original.nrows() {
                return InputConfidence::Invalid(
                    "uncertainty dimensions must match the supplied basis",
                );
            }
            if rhs.iter().any(|&v| !v.is_finite() || v < 0.) {
                return InputConfidence::Invalid(
                    "uncertainty radii must be finite and nonnegative",
                );
            }
            for (_, _, radius) in coefficients.entries() {
                work.coefficient_visits += 1;
                if !radius.is_finite() || radius < 0. {
                    return InputConfidence::Invalid(
                        "uncertainty radii must be finite and nonnegative",
                    );
                }
            }
            let Some(answer) = answer else {
                return InputConfidence::Unavailable("no accepted supplied-system answer");
            };
            match box_envelope(original, direction, answer, coefficients, rhs, proof, work) {
                Ok(envelope) => InputConfidence::Supported(envelope),
                Err(error) => InputConfidence::Unsupported(error),
            }
        }
    }
}

pub(crate) fn input_trial(
    original: SparseColumns,
    scaling: Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    policy: BoundedPolicy,
    declaration: &InputUncertainty,
) -> InputTrial {
    let start = Instant::now();
    let setup_start = Instant::now();
    let setup = BoundedBasis::factor(original.clone(), scaling, policy);
    let setup_time = setup_start.elapsed();
    let (initial, setup_error, mut basis) = match setup {
        Ok(basis) => (basis.last_diagnostics().clone(), None, Some(basis)),
        Err(error) => (*error.diagnostics, Some(error.message), None),
    };
    let solve_start = Instant::now();
    let request = basis
        .as_mut()
        .map(|basis| basis.solve(rhs, direction, None));
    let solve_time = solve_start.elapsed();
    let sensitivity_start = Instant::now();
    let mut work = InputWork::default();
    let confidence = confidence(
        &original,
        direction,
        request.as_ref().and_then(|r| r.as_ref().ok()),
        declaration,
        basis.as_ref().and_then(BoundedBasis::proof),
        &mut work,
    );
    InputTrial {
        work,
        initial,
        setup_error,
        request,
        confidence,
        setup_time,
        solve_time,
        sensitivity_time: sensitivity_start.elapsed(),
        total_time: start.elapsed(),
    }
}
