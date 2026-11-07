//! Experimental sparse basis solves, independent of the tableau solver.

use faer::{
    Mat,
    linalg::solvers::Solve,
    sparse::{SparseColMat, Triplet, linalg::solvers::Lu},
};
use ndarray::{Array1, Array2};
use std::time::{Duration, Instant};

/// Normwise backward-error threshold for this experiment, not LP feasibility.
pub const BACKWARD_ERROR_LIMIT: f64 = 1e-12;
/// Default relative pivot cutoff for the raw eta experiment.
pub const REPLACEMENT_PIVOT_RATIO_LIMIT: f64 = 1e-12;

#[derive(Clone, Copy, Debug)]
pub enum Direction {
    Normal,
    Transpose,
}

pub struct SolveReport {
    pub values: Array1<f64>,
    pub residual_inf: f64,
    pub backward_error: f64,
    pub solve_time: Duration,
}

struct Eta {
    position: usize,
    column: Array1<f64>,
}

/// Owns the current actual columns, the starting sparse LU, and eta updates.
/// The dense reference is a small-prototype validation oracle, not the intended
/// production model representation.
pub struct Basis {
    matrix: Array2<f64>,
    lu: Lu<usize, f64>,
    updates: Vec<Eta>,
    backward_error_limit: f64,
    pivot_ratio_limit: f64,
    pub factorization_time: Duration,
}

impl Basis {
    pub fn update_count(&self) -> usize {
        self.updates.len()
    }

    pub fn factor(matrix: Array2<f64>) -> Result<Self, String> {
        Self::factor_with_checks(matrix, BACKWARD_ERROR_LIMIT, REPLACEMENT_PIVOT_RATIO_LIMIT)
    }

    fn factor_with_checks(
        matrix: Array2<f64>,
        backward_error_limit: f64,
        pivot_ratio_limit: f64,
    ) -> Result<Self, String> {
        if !backward_error_limit.is_finite()
            || !(0. ..1.).contains(&backward_error_limit)
            || !pivot_ratio_limit.is_finite()
            || !(0. ..1.).contains(&pivot_ratio_limit)
            || pivot_ratio_limit == 0.
        {
            return Err(
                "accuracy limits must be finite: backward error in [0, 1), pivot ratio in (0, 1)"
                    .into(),
            );
        }
        if matrix.nrows() == 0 || matrix.nrows() != matrix.ncols() {
            return Err("basis must be nonempty and square".into());
        }
        if matrix.iter().any(|v| !v.is_finite()) {
            return Err("basis contains nonfinite values".into());
        }
        let entries: Vec<_> = matrix
            .indexed_iter()
            .filter(|(_, value)| **value != 0.)
            .map(|((row, col), &value)| Triplet::new(row, col, value))
            .collect();
        let sparse = SparseColMat::<usize, f64>::try_new_from_triplets(
            matrix.nrows(),
            matrix.ncols(),
            &entries,
        )
        .map_err(|error| format!("sparse import failed: {error:?}"))?;
        let start = Instant::now();
        let lu = sparse
            .sp_lu()
            .map_err(|error| format!("sparse LU failed: {error:?}"))?;
        let factorization_time = start.elapsed();
        Ok(Self {
            matrix,
            lu,
            updates: Vec::new(),
            backward_error_limit,
            pivot_ratio_limit,
            factorization_time,
        })
    }

    /// Replace an actual basis column, retaining the starting LU. Failed
    /// replacements leave both the current columns and the update chain intact.
    pub fn replace_column(&mut self, position: usize, column: &Array1<f64>) -> Result<(), String> {
        if position >= self.matrix.ncols() {
            return Err("replacement position is outside the basis".into());
        }
        let transformed = self.solve(column, Direction::Normal)?.values;
        let norm = transformed.iter().fold(0_f64, |m, v| m.max(v.abs()));
        let pivot = transformed[position];
        // A relative cutoff is an experimental rejection criterion, not an LP
        // tolerance or an automatic recovery policy. Never divide by zero.
        if norm == 0. || pivot.abs() / norm <= self.pivot_ratio_limit || !(1. / pivot).is_finite() {
            return Err(format!(
                "unusable replacement pivot: position={position} pivot={pivot:e} transformed_norm={norm:e}"
            ));
        }
        self.updates.push(Eta {
            position,
            column: transformed,
        });
        self.matrix.column_mut(position).assign(column);
        Ok(())
    }

    pub fn solve(&self, rhs: &Array1<f64>, direction: Direction) -> Result<SolveReport, String> {
        if rhs.len() != self.matrix.nrows() || rhs.iter().any(|v| !v.is_finite()) {
            return Err("right-hand side must have the basis dimension and finite values".into());
        }
        let mut rhs_mat = Mat::from_fn(rhs.len(), 1, |i, _| rhs[i]);
        let start = Instant::now();
        if matches!(direction, Direction::Transpose) {
            // B_k^-T = B_0^-T E_1^-T ... E_k^-T: newest eta acts first,
            // before the starting transpose solve (not after it).
            for eta in self.updates.iter().rev() {
                let mut value = rhs_mat[(eta.position, 0)];
                for i in 0..rhs.len() {
                    if i != eta.position {
                        value -= eta.column[i] * rhs_mat[(i, 0)];
                    }
                }
                rhs_mat[(eta.position, 0)] = value / eta.column[eta.position];
                if !rhs_mat[(eta.position, 0)].is_finite() {
                    return Err("transpose eta application returned nonfinite values".into());
                }
            }
        }
        let solution = match direction {
            Direction::Normal => self.lu.solve(&rhs_mat),
            Direction::Transpose => self.lu.solve_transpose(&rhs_mat),
        };
        let mut values = Array1::from_iter((0..rhs.len()).map(|i| solution[(i, 0)]));
        if matches!(direction, Direction::Normal) {
            // B_k = B_0 E_1 ... E_k, hence apply inverse etas oldest first.
            for eta in &self.updates {
                let value = values[eta.position] / eta.column[eta.position];
                for i in 0..values.len() {
                    if i != eta.position {
                        values[i] -= eta.column[i] * value;
                    }
                }
                values[eta.position] = value;
            }
        }
        let solve_time = start.elapsed();
        if values.iter().any(|v| !v.is_finite()) {
            return Err("sparse solve returned nonfinite values".into());
        }
        let matrix = match direction {
            Direction::Normal => self.matrix.view(),
            Direction::Transpose => self.matrix.t(),
        };
        let residual = &matrix.dot(&values) - rhs;
        if residual.iter().any(|v| !v.is_finite()) {
            return Err("residual calculation returned nonfinite values".into());
        }
        let residual_inf = residual.iter().fold(0_f64, |m, value| m.max(value.abs()));
        let matrix_norm = matrix
            .rows()
            .into_iter()
            .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
            .fold(0_f64, f64::max);
        let x_norm = values.iter().fold(0_f64, |m, v| m.max(v.abs()));
        let rhs_norm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
        let scale = matrix_norm * x_norm + rhs_norm;
        if !scale.is_finite() {
            return Err("backward-error scale overflowed".into());
        }
        let backward_error = if scale == 0. {
            residual_inf
        } else {
            residual_inf / scale
        };
        if backward_error > self.backward_error_limit {
            return Err(format!(
                "inaccurate solve: residual_inf={residual_inf:e}, backward_error={backward_error:e}"
            ));
        }
        Ok(SolveReport {
            values,
            residual_inf,
            backward_error,
            solve_time,
        })
    }
}

/// Experimental policy, not a production recommendation.
#[derive(Clone, Copy, Debug)]
pub struct RecoveryPolicy {
    pub max_updates: usize,
    pub backward_error_limit: f64,
    pub pivot_ratio_limit: f64,
}

impl Default for RecoveryPolicy {
    fn default() -> Self {
        Self {
            max_updates: 8,
            backward_error_limit: BACKWARD_ERROR_LIMIT,
            pivot_ratio_limit: REPLACEMENT_PIVOT_RATIO_LIMIT,
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RefactorTrigger {
    UpdateLimit,
    ReplacementCheck,
    SolveCheck,
}

#[derive(Default, Debug)]
pub struct RecoveryDiagnostics {
    pub last_trigger: Option<RefactorTrigger>,
    pub last_check_error: Option<String>,
    pub attempts: usize,
    pub refactorizations: usize,
    pub last_refactor_time: Duration,
}

/// Policy-controlled basis operations. Raw Basis remains the comparison path.
pub struct RecoveringBasis {
    basis: Basis,
    policy: RecoveryPolicy,
    diagnostics: RecoveryDiagnostics,
}

impl RecoveringBasis {
    fn begin_operation(&mut self) {
        self.diagnostics.last_trigger = None;
        self.diagnostics.last_check_error = None;
        self.diagnostics.last_refactor_time = Duration::ZERO;
    }

    pub fn factor(matrix: Array2<f64>, policy: RecoveryPolicy) -> Result<Self, String> {
        if policy.max_updates == 0 {
            return Err("update limit must be positive".into());
        }
        let basis = Basis::factor_with_checks(
            matrix,
            policy.backward_error_limit,
            policy.pivot_ratio_limit,
        )?;
        Self::validate(&basis).map_err(|error| format!("initial numerical failure: {error}"))?;
        Ok(Self {
            basis,
            policy,
            diagnostics: RecoveryDiagnostics::default(),
        })
    }

    pub fn update_count(&self) -> usize {
        self.basis.update_count()
    }

    pub fn diagnostics(&self) -> &RecoveryDiagnostics {
        &self.diagnostics
    }

    // Check every unit RHS in both directions, so a singular basis cannot
    // pass merely because a known-solution RHS lies in its range. This is
    // intentionally expensive prototype validation, not production policy.
    fn validate(basis: &Basis) -> Result<(), String> {
        for i in 0..basis.matrix.nrows() {
            let mut rhs = Array1::zeros(basis.matrix.nrows());
            rhs[i] = 1.;
            for direction in [Direction::Normal, Direction::Transpose] {
                basis.solve(&rhs, direction)?;
            }
        }
        Ok(())
    }

    fn refactor(&mut self, matrix: Array2<f64>, trigger: RefactorTrigger) -> Result<Basis, String> {
        self.diagnostics.last_trigger = Some(trigger);
        self.diagnostics.attempts += 1;
        let start = Instant::now();
        let result = (|| {
            let fresh = Basis::factor_with_checks(
                matrix,
                self.policy.backward_error_limit,
                self.policy.pivot_ratio_limit,
            )?;
            self.diagnostics.refactorizations += 1;
            Self::validate(&fresh)?;
            Ok(fresh)
        })();
        self.diagnostics.last_refactor_time = start.elapsed();
        result.map_err(|error: String| format!("numerical failure: trigger={trigger:?}, one refactorization attempt failed: {error}"))
    }

    pub fn replace_column(&mut self, position: usize, column: &Array1<f64>) -> Result<(), String> {
        self.begin_operation();
        if position >= self.basis.matrix.ncols()
            || column.len() != self.basis.matrix.nrows()
            || column.iter().any(|v| !v.is_finite())
        {
            return Err(
                "replacement must have a valid position, dimension, and finite values".into(),
            );
        }
        if self.update_count() + 1 >= self.policy.max_updates {
            let mut candidate = self.basis.matrix.clone();
            candidate.column_mut(position).assign(column);
            let fresh = self.refactor(candidate, RefactorTrigger::UpdateLimit)?;
            self.basis = fresh;
            return Ok(());
        }
        match self.basis.replace_column(position, column) {
            Ok(()) => Ok(()),
            Err(error) => {
                self.diagnostics.last_check_error = Some(error.clone());
                let mut candidate = self.basis.matrix.clone();
                candidate.column_mut(position).assign(column);
                let fresh = self
                    .refactor(candidate, RefactorTrigger::ReplacementCheck)
                    .map_err(|recovery| format!("{recovery}; original check: {error}"))?;
                self.basis = fresh;
                Ok(())
            }
        }
    }

    pub fn solve(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
    ) -> Result<SolveReport, String> {
        self.begin_operation();
        if rhs.len() != self.basis.matrix.nrows() || rhs.iter().any(|v| !v.is_finite()) {
            return Err("right-hand side must have the basis dimension and finite values".into());
        }
        match self.basis.solve(rhs, direction) {
            Ok(report) => Ok(report),
            Err(error) => {
                self.diagnostics.last_check_error = Some(error.clone());
                let fresh = self
                    .refactor(self.basis.matrix.clone(), RefactorTrigger::SolveCheck)
                    .map_err(|recovery| format!("{recovery}; original check: {error}"))?;
                let report = fresh.solve(rhs, direction)
                    .map_err(|recovery| format!("numerical failure: fresh solve after one refactorization attempt failed: {recovery}; original check: {error}"))?;
                self.basis = fresh;
                Ok(report)
            }
        }
    }
}
