//! Experimental sparse basis solves, independent of the tableau solver.

pub mod scaling;
pub mod storage;

use storage::BasisStorage;

use super::products::{compensated_dot, scale_for_retry};
use faer::{Mat, linalg::solvers::Solve, sparse::linalg::solvers::Lu};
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

/// Successful numerical work and validation, excluding import and glue costs.
/// Full unit-RHS validation is counted wholly as validation, including its solves.
#[derive(Clone, Copy, Debug, Default)]
pub struct PhaseTimes {
    pub factorization: Duration,
    pub lu_solve: Duration,
    pub eta_apply: Duration,
    pub update_build: Duration,
    pub validation: Duration,
}

impl std::ops::AddAssign for PhaseTimes {
    fn add_assign(&mut self, rhs: Self) {
        self.factorization += rhs.factorization;
        self.lu_solve += rhs.lu_solve;
        self.eta_apply += rhs.eta_apply;
        self.update_build += rhs.update_build;
        self.validation += rhs.validation;
    }
}

pub struct SolveReport {
    pub values: Array1<f64>,
    pub residual_inf: f64,
    pub backward_error: f64,
    pub solve_time: Duration,
    pub phases: PhaseTimes,
}

struct Eta {
    position: usize,
    column: Array1<f64>,
}

/// Owns the current actual columns, the starting sparse LU, and eta updates.
/// Dense storage remains the historical reference adapter; SparseColumns is
/// the operational sparse adapter. Neither representation changes eta algebra.
pub struct Basis<M = Array2<f64>> {
    matrix: M,
    lu: Lu<usize, f64>,
    updates: Vec<Eta>,
    backward_error_limit: f64,
    pivot_ratio_limit: f64,
    pub factorization_time: Duration,
    pub import_time: Duration,
}

impl<M: BasisStorage> Basis<M> {
    pub fn update_count(&self) -> usize {
        self.updates.len()
    }

    pub fn factor(matrix: M) -> Result<Self, String> {
        Self::factor_with_checks(matrix, BACKWARD_ERROR_LIMIT, REPLACEMENT_PIVOT_RATIO_LIMIT)
    }

    fn factor_with_checks(
        matrix: M,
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
        let import_start = Instant::now();
        matrix.validate()?;
        let sparse = matrix.factor_input()?;
        let import_time = import_start.elapsed();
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
            import_time,
        })
    }

    /// Replace an actual basis column, retaining the starting LU. Failed
    /// replacements leave both the current columns and the update chain intact.
    pub fn replace_column(&mut self, position: usize, column: &Array1<f64>) -> Result<(), String> {
        self.replace_column_timed(position, column).map(|_| ())
    }

    fn replace_column_timed(
        &mut self,
        position: usize,
        column: &Array1<f64>,
    ) -> Result<PhaseTimes, String> {
        if position >= self.matrix.ncols() {
            return Err("replacement position is outside the basis".into());
        }
        let report = self.solve(column, Direction::Normal)?;
        let mut phases = report.phases;
        let transformed = report.values;
        let start = Instant::now();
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
        self.matrix.set_column(position, column);
        phases.update_build = start.elapsed();
        Ok(phases)
    }

    /// Stage an eta and actual column, rolling both back if additional
    /// candidate checks reject it. The LU is retained rather than cloned.
    fn replace_column_checked(
        &mut self,
        position: usize,
        column: &Array1<f64>,
        check: impl FnOnce(&Self) -> Result<(), String>,
    ) -> Result<PhaseTimes, String> {
        let previous = self.matrix.clone();
        let count = self.updates.len();
        let phases = self.replace_column_timed(position, column)?;
        if let Err(error) = check(self) {
            self.matrix = previous;
            self.updates.truncate(count);
            return Err(error);
        }
        Ok(phases)
    }

    pub fn solve(&self, rhs: &Array1<f64>, direction: Direction) -> Result<SolveReport, String> {
        if rhs.len() != self.matrix.nrows() || rhs.iter().any(|v| !v.is_finite()) {
            return Err("right-hand side must have the basis dimension and finite values".into());
        }
        let start = Instant::now();
        let mut phases = PhaseTimes::default();
        let values = match self.solve_values(rhs, direction, &mut phases) {
            Ok(values) => values,
            // A failed eta chain must still trigger the caller's normal
            // refactorization and diagnostics before a fresh LU can retry.
            Err(error) if !self.updates.is_empty() => return Err(error),
            Err(error) => {
                // A triangular substitution may overflow before cancellation.
                // Retry once with a power-of-two RHS scale, then check the
                // restored values against the original equations below.
                let Some((scaled, scale)) = scale_for_retry(rhs) else {
                    return Err(error);
                };
                let restored = self.solve_values(&scaled, direction, &mut phases)? * scale;
                if restored.iter().any(|v| !v.is_finite()) {
                    return Err(error);
                }
                restored
            }
        };
        let solve_time = start.elapsed();
        let validation_start = Instant::now();
        let (residual_inf, backward_error) = check_accuracy(
            &self.matrix,
            rhs,
            &values,
            direction,
            self.backward_error_limit,
        )?;
        phases.validation = validation_start.elapsed();
        Ok(SolveReport {
            values,
            residual_inf,
            backward_error,
            solve_time,
            phases,
        })
    }

    fn solve_values(
        &self,
        rhs: &Array1<f64>,
        direction: Direction,
        phases: &mut PhaseTimes,
    ) -> Result<Array1<f64>, String> {
        let mut rhs_mat = Mat::from_fn(rhs.len(), 1, |i, _| rhs[i]);
        if matches!(direction, Direction::Transpose) && !self.updates.is_empty() {
            let eta_start = Instant::now();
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
                    phases.eta_apply += eta_start.elapsed();
                    return Err("transpose eta application returned nonfinite values".into());
                }
            }
            phases.eta_apply += eta_start.elapsed();
        }
        let lu_start = Instant::now();
        let solution = match direction {
            Direction::Normal => self.lu.solve(&rhs_mat),
            Direction::Transpose => self.lu.solve_transpose(&rhs_mat),
        };
        phases.lu_solve += lu_start.elapsed();
        let mut values = Array1::from_iter((0..rhs.len()).map(|i| solution[(i, 0)]));
        if matches!(direction, Direction::Normal) && !self.updates.is_empty() {
            let eta_start = Instant::now();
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
            phases.eta_apply += eta_start.elapsed();
        }
        if values.iter().any(|v| !v.is_finite()) {
            return Err("sparse solve returned nonfinite values".into());
        }
        Ok(values)
    }
}

/// Check actual equations, independently of factorization and eta storage.
fn check_accuracy<M: BasisStorage>(
    matrix: &M,
    rhs: &Array1<f64>,
    values: &Array1<f64>,
    direction: Direction,
    backward_error_limit: f64,
) -> Result<(f64, f64), String> {
    let (residual, mut matrix_norm) = matrix.residual_and_norm(rhs, values, direction, 1.);
    let mut residual_inf = 0_f64;
    for (i, &error) in residual.iter().enumerate() {
        let error = if error.is_finite() {
            error
        } else {
            // Recompute only affected equations. Oversized products must
            // cancel exactly before any finite terms can be trusted.
            let terms = values.iter().enumerate().map(|(j, &x)| {
                let a = match direction {
                    Direction::Normal => matrix.entry(i, j),
                    Direction::Transpose => matrix.entry(j, i),
                };
                (a, x)
            });
            compensated_dot(-rhs[i], terms)
        };
        if !error.is_finite() {
            return Err("residual calculation returned nonfinite values".into());
        }
        residual_inf = residual_inf.max(error.abs());
    }
    let x_norm = values.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let rhs_norm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let mut norm_scale = 1.;
    if !matrix_norm.is_finite() && x_norm != 0. {
        // Leave a factor of two for rounding even for n maximal entries.
        // Apply the same power-of-two scale to the RHS norm below.
        norm_scale = 0.5 / matrix.ncols().next_power_of_two() as f64;
        matrix_norm = matrix
            .residual_and_norm(rhs, values, direction, norm_scale)
            .1;
    }
    let rhs_norm = rhs_norm * norm_scale;
    let scale = if x_norm == 0. {
        rhs_norm
    } else {
        matrix_norm * x_norm + rhs_norm
    };
    let backward_error = if scale == 0. {
        residual_inf
    } else if scale.is_finite() {
        residual_inf / scale
    } else if matrix_norm.is_finite() {
        // Divide numerator and denominator by the larger factor. On
        // overflow it is at least one, so neither division can overflow.
        let large = matrix_norm.max(x_norm);
        let small = matrix_norm.min(x_norm);
        (residual_inf / large) / (small + rhs_norm / large)
    } else {
        return Err("nonfinite basis norm".into());
    };
    // Scale the ratio last so a tiny residual survives a tiny denominator.
    // Even a zero tolerance must distinguish exact solves from underflow.
    let backward_error = if residual_inf > 0. {
        (backward_error * norm_scale).max(f64::from_bits(1))
    } else {
        backward_error
    };
    if backward_error > backward_error_limit {
        return Err(format!(
            "inaccurate solve: residual_inf={residual_inf:e}, backward_error={backward_error:e}"
        ));
    }
    Ok((residual_inf, backward_error))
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
    pub phases: PhaseTimes,
}

/// Policy-controlled basis operations. Raw Basis remains the comparison path.
pub struct RecoveringBasis<M = Array2<f64>> {
    basis: Basis<M>,
    policy: RecoveryPolicy,
    diagnostics: RecoveryDiagnostics,
    pub initial_phases: PhaseTimes,
}

impl<M: BasisStorage> RecoveringBasis<M> {
    fn begin_operation(&mut self) {
        self.diagnostics.last_trigger = None;
        self.diagnostics.last_check_error = None;
        self.diagnostics.last_refactor_time = Duration::ZERO;
        self.diagnostics.phases = PhaseTimes::default();
    }

    pub fn factor(matrix: M, policy: RecoveryPolicy) -> Result<Self, String> {
        if policy.max_updates == 0 {
            return Err("update limit must be positive".into());
        }
        let basis = Basis::factor_with_checks(
            matrix,
            policy.backward_error_limit,
            policy.pivot_ratio_limit,
        )?;
        let start = Instant::now();
        Self::validate(&basis).map_err(|error| format!("initial numerical failure: {error}"))?;
        let initial_phases = PhaseTimes {
            factorization: basis.factorization_time,
            validation: start.elapsed(),
            ..PhaseTimes::default()
        };
        Ok(Self {
            basis,
            policy,
            diagnostics: RecoveryDiagnostics::default(),
            initial_phases,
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
    fn validate(basis: &Basis<M>) -> Result<(), String> {
        for i in 0..basis.matrix.nrows() {
            let mut rhs = Array1::zeros(basis.matrix.nrows());
            rhs[i] = 1.;
            for direction in [Direction::Normal, Direction::Transpose] {
                basis.solve(&rhs, direction)?;
            }
        }
        Ok(())
    }

    fn refactor(&mut self, matrix: M, trigger: RefactorTrigger) -> Result<Basis<M>, String> {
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
            self.diagnostics.phases.factorization += fresh.factorization_time;
            let start = Instant::now();
            let validation = Self::validate(&fresh);
            self.diagnostics.phases.validation += start.elapsed();
            validation?;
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
            candidate.set_column(position, column);
            let fresh = self.refactor(candidate, RefactorTrigger::UpdateLimit)?;
            self.basis = fresh;
            return Ok(());
        }
        match self.basis.replace_column_timed(position, column) {
            Ok(phases) => {
                self.diagnostics.phases += phases;
                Ok(())
            }
            Err(error) => {
                self.diagnostics.last_check_error = Some(error.clone());
                let mut candidate = self.basis.matrix.clone();
                candidate.set_column(position, column);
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
            Ok(report) => {
                self.diagnostics.phases += report.phases;
                Ok(report)
            }
            Err(error) => {
                self.diagnostics.last_check_error = Some(error.clone());
                let fresh = self
                    .refactor(self.basis.matrix.clone(), RefactorTrigger::SolveCheck)
                    .map_err(|recovery| format!("{recovery}; original check: {error}"))?;
                let report = fresh.solve(rhs, direction)
                    .map_err(|recovery| format!("numerical failure: fresh solve after one refactorization attempt failed: {recovery}; original check: {error}"))?;
                self.diagnostics.phases += report.phases;
                self.basis = fresh;
                Ok(report)
            }
        }
    }
}
