//! Sufficient, restricted f64 online bounds for fresh research snapshots.
//! No result here changes SafeguardedBasis acceptance.

use super::recovery_study::{DiagnosticTrial, run_trial};
use super::*;

#[derive(Debug)]
pub(crate) struct OnlineAssessment {
    pub supported: bool,
    pub absolute_error: Array1<f64>,
    pub relative_error_upper: f64,
    pub backward_upper: f64,
    pub contraction: f64,
    pub weights: Array1<f64>,
    /// Absolute solution variation for fixed coefficients and caller-supplied
    /// componentwise absolute RHS perturbations; None means no model supplied.
    pub input_variation: Option<Array1<f64>>,
}

pub(crate) struct OnlineTrial {
    pub refinement: DiagnosticTrial,
    pub assessment: Result<OnlineAssessment, String>,
    pub checking_time: Duration,
    pub total_time: Duration,
}

pub(super) fn finite(value: f64) -> Result<f64, String> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err("online bound overflowed".into())
    }
}

pub(super) fn add_up(a: f64, b: f64) -> f64 {
    if b == 0. {
        a
    } else if a == 0. {
        b
    } else {
        (a + b).next_up()
    }
}

pub(super) fn mul_up(a: f64, b: f64) -> f64 {
    if a == 0. || b == 0. {
        0.
    } else {
        (a * b).next_up()
    }
}

pub(super) fn div_up(a: f64, b: f64) -> f64 {
    if a == 0. { 0. } else { (a / b).next_up() }
}

/// Knuth TwoSum: exact sum of finite inputs as two floats, provided no
/// intermediate overflow. Gradual underflow does not invalidate addition EFT.
fn two_sum(a: f64, b: f64) -> Result<(f64, f64), String> {
    let sum = finite(a + b)?;
    let virtual_b = finite(sum - a)?;
    let virtual_a = finite(sum - virtual_b)?;
    let low = finite((a - virtual_a) + (b - virtual_b))?;
    Ok((sum, low))
}

#[derive(Clone, Default)]
struct DotBound {
    high: f64,
    low: f64,
    lost: f64,
}

impl DotBound {
    fn add(&mut self, high: f64, low: f64) -> Result<(), String> {
        let (s, t) = two_sum(self.high, high)?;
        let (v, w) = two_sum(self.low, low)?;
        let (u, z) = two_sum(t, v)?;
        (self.high, self.low) = two_sum(s, u)?;
        self.lost = finite(add_up(self.lost, add_up(w.abs(), z.abs())))?;
        Ok(())
    }

    fn product(&mut self, a: f64, b: f64) -> Result<(), String> {
        if a == 0. || b == 0. {
            return Ok(());
        }
        let high = finite(a * b)?;
        let low = finite(a.mul_add(b, -high))?;
        self.add(high, low)?;
        // TwoProductFMA is exact absent underflow. One whole minimum
        // subnormal bounds any underflow rounding of its product remainder.
        self.lost = finite(add_up(self.lost, f64::from_bits(1)))?;
        Ok(())
    }

    fn magnitude(&self) -> Result<f64, String> {
        finite(add_up(add_up(self.high.abs(), self.low.abs()), self.lost))
    }
}

fn indices(i: usize, j: usize, direction: Direction) -> (usize, usize) {
    match direction {
        Direction::Normal => (i, j),
        Direction::Transpose => (j, i),
    }
}

/// Bounds exact b-M*x-M*w, retaining cancellation between x and the witness
/// without rounding x+w. Only actual original coefficients enter this dot.
fn residual_bound(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    values: &Array1<f64>,
    witness: &Array1<f64>,
    direction: Direction,
) -> Result<Array1<f64>, String> {
    let mut sums = vec![DotBound::default(); rhs.len()];
    for (sum, &value) in sums.iter_mut().zip(rhs) {
        sum.add(value, 0.)?;
    }
    for (i, j, value) in matrix.entries() {
        let (out, input) = indices(i, j, direction);
        sums[out].product(-value, values[input])?;
        sums[out].product(-value, witness[input])?;
    }
    sums.iter().map(DotBound::magnitude).collect()
}

/// For positive weights w, strict row dominance of M*diag(w) gives
/// ||diag(w)^-1 M^-1 r||inf <= max_i |r_i|/|M_ii*w_i| / (1-q).
/// All nonnegative numerators round up, positive denominators round down.
pub(super) struct Comparison {
    diagonal: Array1<f64>,
    weights: Array1<f64>,
    contraction: f64,
}

impl Comparison {
    pub(super) fn new(
        matrix: &SparseColumns,
        weights: &Array1<f64>,
        direction: Direction,
    ) -> Result<Self, String> {
        let n = matrix.nrows();
        let mut diagonal = Array1::<f64>::zeros(n);
        let mut off = Array1::<f64>::zeros(n);
        for (i, j, value) in matrix.entries() {
            let (out, input) = indices(i, j, direction);
            if out == input {
                diagonal[out] = (value.abs() * weights[input]).next_down().max(0.);
            } else {
                off[out] = add_up(off[out], mul_up(value.abs(), weights[input]));
            }
        }
        if diagonal.iter().any(|&v| v <= 0. || !v.is_finite()) {
            return Err("weighted diagonal is zero, underflowed or overflowed".into());
        }
        let q = off
            .iter()
            .zip(&diagonal)
            .map(|(&v, &d)| div_up(v, d))
            .fold(0_f64, f64::max);
        if !q.is_finite() || q >= 1. {
            return Err("weighted strict diagonal dominance unavailable".into());
        }
        Ok(Self {
            diagonal,
            weights: weights.clone(),
            contraction: q,
        })
    }

    pub(super) fn inverse_bound(&self, rhs: &Array1<f64>) -> Result<Array1<f64>, String> {
        let maximum = rhs
            .iter()
            .zip(&self.diagonal)
            .map(|(&v, &d)| div_up(v, d))
            .fold(0_f64, f64::max);
        let radius = div_up(maximum, (1. - self.contraction).next_down());
        self.weights
            .iter()
            .map(|&w| finite(mul_up(w, radius)))
            .collect()
    }
}

pub(super) fn readiness(matrix: &SparseColumns, scaling: &Scaling) -> Result<(), String> {
    Comparison::new(matrix, &scaling.columns, Direction::Normal)?;
    Comparison::new(matrix, &scaling.rows, Direction::Transpose)?;
    Ok(())
}

/// Reuse the same outward-rounded sufficient check for experimental weights.
pub(super) fn comparison_ready(
    matrix: &SparseColumns,
    weights: &Array1<f64>,
    direction: Direction,
) -> Result<(), String> {
    Comparison::new(matrix, weights, direction).map(|_| ())
}

pub(super) fn assess(
    matrix: &SparseColumns,
    scaling: &Scaling,
    rhs: &Array1<f64>,
    values: &Array1<f64>,
    witness: &Array1<f64>,
    direction: Direction,
    rhs_uncertainty: Option<&Array1<f64>>,
) -> Result<OnlineAssessment, String> {
    if let Some(delta) = rhs_uncertainty
        && (delta.len() != rhs.len() || delta.iter().any(|&v| !v.is_finite() || v < 0.))
    {
        return Err("RHS uncertainty must be finite, nonnegative and matching".into());
    }
    let weights = match direction {
        Direction::Normal => &scaling.columns,
        Direction::Transpose => &scaling.rows,
    };
    let comparison = Comparison::new(matrix, weights, direction)?;
    let remainder = residual_bound(matrix, rhs, values, witness, direction)?;
    let mut absolute_error = comparison.inverse_bound(&remainder)?;
    for (bound, &value) in absolute_error.iter_mut().zip(witness) {
        *bound = finite(add_up(*bound, value.abs()))?;
    }
    let relative_error_upper = finite(div_up(
        inf(&absolute_error),
        (inf(values) - inf(&absolute_error)).next_down().max(1.),
    ))?;
    let residual = residual_bound(matrix, rhs, values, &Array1::zeros(rhs.len()), direction)?;
    let mut row_norms = Array1::<f64>::zeros(rhs.len());
    for (i, j, value) in matrix.entries() {
        let (out, _) = indices(i, j, direction);
        row_norms[out] = (row_norms[out] + value.abs()).next_down().max(0.);
    }
    let denominator = ((inf(&row_norms) * inf(values)).next_down().max(0.) + inf(rhs))
        .next_down()
        .max(0.);
    let backward_upper = if denominator == 0. {
        if inf(&residual) != 0. {
            return Err("positive residual bound has no positive backward scale".into());
        }
        0.
    } else {
        div_up(inf(&residual), denominator)
    };
    finite(backward_upper)?;
    Ok(OnlineAssessment {
        supported: relative_error_upper <= 1e-10 && backward_upper <= 1e-12,
        absolute_error,
        relative_error_upper,
        backward_upper,
        contraction: comparison.contraction,
        weights: comparison.weights.clone(),
        input_variation: rhs_uncertainty
            .map(|delta| comparison.inverse_bound(delta))
            .transpose()?,
    })
}

pub(crate) fn online_trial(
    original: SparseColumns,
    scaling: Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    max_corrections: usize,
    rhs_uncertainty: Option<&Array1<f64>>,
) -> OnlineTrial {
    let start = Instant::now();
    let refinement = run_trial(
        original.clone(),
        scaling.clone(),
        rhs,
        direction,
        max_corrections,
        true,
    );
    let checking_start = Instant::now();
    let assessment = refinement
        .candidate
        .as_ref()
        .ok_or_else(|| "no backward-valid candidate".into())
        .and_then(|candidate| {
            assess(
                &original,
                &scaling,
                rhs,
                candidate,
                refinement
                    .witness
                    .as_ref()
                    .unwrap_or(&Array1::zeros(rhs.len())),
                direction,
                rhs_uncertainty,
            )
        });
    OnlineTrial {
        refinement,
        assessment,
        checking_time: checking_start.elapsed(),
        total_time: start.elapsed(),
    }
}
