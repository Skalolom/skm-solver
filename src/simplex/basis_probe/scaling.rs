//! Fixed diagonal scaling around the experimental recovering basis.
//!
//! With S = R B C, normal solves use S y = R b and x = C y;
//! transpose solves use S^T y = C b and x = R y. Factors stay fixed
//! across replacements and refactorizations, including numerical recovery.

use super::{
    Direction, RecoveringBasis, RecoveryDiagnostics, RecoveryPolicy, SolveReport, check_accuracy,
};
use ndarray::{Array1, Array2};
use std::time::{Duration, Instant};

mod reliability;
pub mod safeguards;
pub use reliability::{ReliabilityDiagnostics, ReliabilityPolicy, ReliableSolveReport};

#[derive(Clone)]
pub struct Scaling {
    rows: Array1<f64>,
    columns: Array1<f64>,
}

#[derive(Clone, Copy, Debug)]
pub enum ScalingMode {
    None,
    Rows,
    Columns,
    RowsAndColumns,
}

impl Scaling {
    pub(crate) fn factors(&self) -> (&Array1<f64>, &Array1<f64>) {
        (&self.rows, &self.columns)
    }

    /// One deterministic max-norm pass: rows first, then columns of R B.
    /// This is equilibration, not a conditioning or forward-accuracy guarantee.
    pub fn equilibrate(matrix: &Array2<f64>, mode: ScalingMode) -> Result<Self, String> {
        let n = matrix.nrows();
        if n == 0 || matrix.ncols() != n || matrix.iter().any(|v| !v.is_finite()) {
            return Err("basis must be nonempty, square, and finite".into());
        }
        let mut rows = Array1::ones(n);
        let mut columns = Array1::ones(n);
        // Reject structural singularity even in the identity control.
        for i in 0..n {
            let norm = matrix.row(i).iter().fold(0_f64, |m, v| m.max(v.abs()));
            if norm == 0. {
                return Err("basis has a zero row".into());
            }
            if matches!(mode, ScalingMode::Rows | ScalingMode::RowsAndColumns) {
                rows[i] = 1. / norm;
            }
        }
        for j in 0..n {
            let mut norm = 0_f64;
            for i in 0..n {
                norm = norm.max(product(matrix[[i, j]], rows[i])?.abs());
            }
            if norm == 0. {
                return Err("basis has a zero column".into());
            }
            if matches!(mode, ScalingMode::Columns | ScalingMode::RowsAndColumns) {
                columns[j] = 1. / norm;
            }
        }
        Self::new(rows, columns)
    }

    pub fn new(rows: Array1<f64>, columns: Array1<f64>) -> Result<Self, String> {
        if rows.is_empty() || rows.len() != columns.len() {
            return Err("scaling factors must have the same nonzero dimension".into());
        }
        if rows
            .iter()
            .chain(columns.iter())
            .any(|&v| !v.is_finite() || v <= 0. || !(1. / v).is_finite())
        {
            return Err(
                "scaling factors must be finite, positive, and have finite reciprocals".into(),
            );
        }
        Ok(Self { rows, columns })
    }

    fn matrix(&self, matrix: &Array2<f64>) -> Result<Array2<f64>, String> {
        if matrix.nrows() != self.rows.len() || matrix.ncols() != self.columns.len() {
            return Err("basis must be square and match the scaling dimension".into());
        }
        let mut scaled = matrix.clone();
        for ((i, j), v) in scaled.indexed_iter_mut() {
            *v = product(product(*v, self.rows[i])?, self.columns[j])?;
        }
        Ok(scaled)
    }
}

/// Normal rounding is permitted. A subnormal product must round-trip exactly:
/// otherwise underflow has lost information beyond normal relative precision.
fn product(value: f64, factor: f64) -> Result<f64, String> {
    let result = value * factor;
    if !value.is_finite()
        || !result.is_finite()
        || (value != 0. && result == 0.)
        || (result.is_subnormal() && result / factor != value)
    {
        return Err("scaling transformation overflowed, lost information through underflow, or received nonfinite input".into());
    }
    Ok(result)
}

fn scale_vector(values: &Array1<f64>, factors: &Array1<f64>) -> Result<Array1<f64>, String> {
    if values.len() != factors.len() {
        return Err("vector must match the scaling dimension".into());
    }
    values
        .iter()
        .zip(factors)
        .map(|(&v, &f)| product(v, f))
        .collect()
}

pub struct ScaledSolveReport {
    /// Values and residual diagnostics in original coordinates. Inner phase
    /// times and solve_time exclude the three separately reported costs below.
    pub solve: SolveReport,
    pub scaled_backward_error: f64,
    pub rhs_scaling_time: Duration,
    pub unscaling_time: Duration,
    pub original_validation_time: Duration,
}

pub struct ScaledReplacementReport {
    pub column_scaling_time: Duration,
    pub original_preflight_time: Duration,
}

/// Retain the unscaled prototype's factorization and unit-RHS checks before
/// rounding the basis can introduce spurious rank. This additional guard uses
/// the standard prototype limit; configured solve gates remain unchanged.
/// It is a conservative preflight, not an exact nonsingularity certificate.
fn original_preflight(matrix: Array2<f64>) -> Result<Duration, String> {
    let start = Instant::now();
    RecoveringBasis::factor(matrix, RecoveryPolicy::default())
        .map(|_| ())
        .map_err(|e| format!("original-basis preflight numerical failure: {e}"))?;
    Ok(start.elapsed())
}

/// Dense original equations remain a prototype oracle; no LP classifications
/// or forward-accuracy guarantees follow from a successful backward check.
pub struct ScaledBasis {
    original: Array2<f64>,
    scaling: Scaling,
    inner: RecoveringBasis,
    backward_error_limit: f64,
    last_reliability: Option<ReliabilityDiagnostics>,
    pub initial_scaling_time: Duration,
    pub initial_original_preflight_time: Duration,
}

impl ScaledBasis {
    pub fn diagnostics(&self) -> &RecoveryDiagnostics {
        self.inner.diagnostics()
    }

    /// Return transformation and original preflight costs separately from
    /// scaled numerical work. A preflight rejection never mutates inner state.
    pub fn replace_column(
        &mut self,
        position: usize,
        column: &Array1<f64>,
    ) -> Result<ScaledReplacementReport, String> {
        self.inner.begin_operation();
        if position >= self.original.ncols() {
            return Err("replacement position is outside the basis".into());
        }
        let start = Instant::now();
        let mut scaled = scale_vector(column, &self.scaling.rows)?;
        for v in &mut scaled {
            *v = product(*v, self.scaling.columns[position])?;
        }
        let column_scaling_time = start.elapsed();
        let mut candidate = self.original.clone();
        candidate.column_mut(position).assign(column);
        let original_preflight_time = original_preflight(candidate)?;
        self.inner.replace_column(position, &scaled)?;
        self.original.column_mut(position).assign(column);
        Ok(ScaledReplacementReport {
            column_scaling_time,
            original_preflight_time,
        })
    }

    pub fn factor(
        original: Array2<f64>,
        scaling: Scaling,
        policy: RecoveryPolicy,
    ) -> Result<Self, String> {
        let start = Instant::now();
        let scaled = scaling.matrix(&original)?;
        let initial_scaling_time = start.elapsed();
        let initial_original_preflight_time = original_preflight(original.clone())?;
        let inner = RecoveringBasis::factor(scaled, policy)?;
        Ok(Self {
            original,
            scaling,
            inner,
            backward_error_limit: policy.backward_error_limit,
            last_reliability: None,
            initial_scaling_time,
            initial_original_preflight_time,
        })
    }

    /// Historical backward-error-only request used by the ticket-05 probe.
    /// Use `solve_reliable` to apply the ticket-06 experimental forward gate.
    pub fn solve(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
    ) -> Result<ScaledSolveReport, String> {
        self.inner.begin_operation();
        let (rhs_factors, answer_factors) = match direction {
            Direction::Normal => (&self.scaling.rows, &self.scaling.columns),
            Direction::Transpose => (&self.scaling.columns, &self.scaling.rows),
        };
        let start = Instant::now();
        let scaled_rhs = scale_vector(rhs, rhs_factors)?;
        let rhs_scaling_time = start.elapsed();
        let mut solve = self.inner.solve(&scaled_rhs, direction)?;
        let scaled_backward_error = solve.backward_error;
        let start = Instant::now();
        solve.values = scale_vector(&solve.values, answer_factors)?;
        let unscaling_time = start.elapsed();
        let start = Instant::now();
        (solve.residual_inf, solve.backward_error) = check_accuracy(
            &self.original,
            rhs,
            &solve.values,
            direction,
            self.backward_error_limit,
        )
        .map_err(|e| format!("original-system numerical failure: {e}"))?;
        Ok(ScaledSolveReport {
            solve,
            scaled_backward_error,
            rhs_scaling_time,
            unscaling_time,
            original_validation_time: start.elapsed(),
        })
    }
}
