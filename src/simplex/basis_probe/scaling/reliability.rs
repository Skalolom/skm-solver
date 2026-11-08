//! Dense experimental reliability checks, separate from backward-only solves.
//! All estimates concern the supplied f64 original system, not the vector used
//! to generate a rounded RHS. They are heuristic estimates, never certificates.

use super::{ScaledBasis, scale_vector};
use crate::simplex::basis_probe::{Direction, RefactorTrigger};
use ndarray::{Array1, Array2};
use std::time::{Duration, Instant};

/// Preserve the existing external known-solution accuracy limit.
pub const FORWARD_ERROR_LIMIT: f64 = 1e-10;

#[derive(Clone, Copy, Debug)]
pub struct ReliabilityPolicy {
    /// Total correction budget across both the updated and fresh attempts.
    pub max_refinements: usize,
    /// May tighten, but never loosen, the experimental accuracy limit.
    pub forward_error_limit: f64,
}

impl Default for ReliabilityPolicy {
    fn default() -> Self {
        Self {
            max_refinements: 3,
            forward_error_limit: FORWARD_ERROR_LIMIT,
        }
    }
}

#[derive(Clone, Debug)]
pub struct ReliabilityStep {
    pub fresh: bool,
    pub residual_inf: f64,
    pub backward_error: f64,
    pub forward_indicator: f64,
}

#[derive(Clone, Debug, Default)]
pub struct ReliabilityDiagnostics {
    /// ||A||inf * estimated ||A^-1||inf for A = B or B^T.
    pub condition_estimate: Option<f64>,
    /// cond_est * EPSILON: a conservative normwise rounding sensitivity gate.
    pub rounding_indicator: Option<f64>,
    /// Rounding indicator plus ||A^-1||inf * ||r||inf / max(1, ||x||inf).
    pub forward_indicator: Option<f64>,
    pub refinements: usize,
    pub refactor_attempts: usize,
    /// Completed LU factorizations, including one whose validation then fails.
    pub refactorizations: usize,
    pub numerical_solves: usize,
    pub steps: Vec<ReliabilityStep>,
    pub events: Vec<String>,
    pub failure: Option<String>,
    pub condition_time: Duration,
    pub residual_time: Duration,
    pub numerical_time: Duration,
    pub refactor_time: Duration,
    pub total_time: Duration,
}

pub struct ReliableSolveReport {
    pub values: Array1<f64>,
    pub residual_inf: f64,
    pub backward_error: f64,
    pub diagnostics: ReliabilityDiagnostics,
}

impl ScaledBasis {
    pub fn last_reliability(&self) -> Option<&ReliabilityDiagnostics> {
        self.last_reliability.as_ref()
    }

    pub fn solve_reliable(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
    ) -> Result<ReliableSolveReport, String> {
        self.solve_reliable_with_policy(rhs, direction, ReliabilityPolicy::default())
    }

    /// At most one fresh factorization and a total of at most five corrections.
    /// Correction and diagnostic solves use the raw basis; they cannot invoke
    /// nested recovery or reset the request's shared retry budget.
    pub fn solve_reliable_with_policy(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
        policy: ReliabilityPolicy,
    ) -> Result<ReliableSolveReport, String> {
        self.inner.begin_operation();
        let start = Instant::now();
        let mut diagnostics = ReliabilityDiagnostics::default();
        let result = (|| {
            if rhs.len() != self.original.nrows() || rhs.iter().any(|v| !v.is_finite()) {
                return Err(
                    "right-hand side must have the basis dimension and finite values".into(),
                );
            }
            if policy.max_refinements > 5
                || !policy.forward_error_limit.is_finite()
                || policy.forward_error_limit <= 0.
                || policy.forward_error_limit > FORWARD_ERROR_LIMIT
            {
                return Err("reliability policy requires at most five refinements and forward limit in (0, 1e-10]".into());
            }
            match self.reliable_attempt(rhs, direction, policy, false, &mut diagnostics) {
                Ok(answer) => Ok(answer),
                Err(first) => {
                    diagnostics.events.push(format!("initial attempt: {first}"));
                    self.inner.diagnostics.last_check_error = Some(first);
                    diagnostics.refactor_attempts = 1;
                    let completed_before = self.inner.diagnostics.refactorizations;
                    let refactor_start = Instant::now();
                    let fresh = self
                        .inner
                        .refactor(self.inner.basis.matrix.clone(), RefactorTrigger::SolveCheck);
                    diagnostics.refactor_time = refactor_start.elapsed();
                    diagnostics.refactorizations =
                        self.inner.diagnostics.refactorizations - completed_before;
                    self.inner.basis = fresh?;
                    self.reliable_attempt(rhs, direction, policy, true, &mut diagnostics)
                }
            }
        })();
        diagnostics.total_time = start.elapsed();
        match result {
            Ok((values, residual_inf, backward_error)) => {
                self.last_reliability = Some(diagnostics.clone());
                Ok(ReliableSolveReport {
                    values,
                    residual_inf,
                    backward_error,
                    diagnostics,
                })
            }
            Err(error) => {
                let error = format!("reliable original-system numerical failure: {error}");
                diagnostics.failure = Some(error.clone());
                self.last_reliability = Some(diagnostics);
                Err(error)
            }
        }
    }

    fn raw_original_solve(
        &self,
        rhs: &Array1<f64>,
        direction: Direction,
        diagnostics: &mut ReliabilityDiagnostics,
    ) -> Result<Array1<f64>, String> {
        let start = Instant::now();
        diagnostics.numerical_solves += 1;
        let result = (|| {
            let (r, c) = match direction {
                Direction::Normal => (&self.scaling.rows, &self.scaling.columns),
                Direction::Transpose => (&self.scaling.columns, &self.scaling.rows),
            };
            let rhs = scale_vector(rhs, r)?;
            let report = self.inner.basis.solve(&rhs, direction)?;
            scale_vector(&report.values, c)
        })();
        diagnostics.numerical_time += start.elapsed();
        result
    }

    fn reliable_attempt(
        &self,
        rhs: &Array1<f64>,
        direction: Direction,
        policy: ReliabilityPolicy,
        fresh: bool,
        diagnostics: &mut ReliabilityDiagnostics,
    ) -> Result<(Array1<f64>, f64, f64), String> {
        let mut values = self.raw_original_solve(rhs, direction, diagnostics)?;
        let condition_start = Instant::now();
        // Exhaustive unit solves give an approximate inverse norm, not a bound.
        // No extra LU is created, and no known solution enters operational code.
        let condition_result: Result<(f64, f64), String> = (|| {
            let n = rhs.len();
            let mut sums = Array1::<f64>::zeros(n);
            for j in 0..n {
                let mut unit = Array1::zeros(n);
                unit[j] = 1.;
                let column = self.raw_original_solve(&unit, direction, diagnostics)?;
                for i in 0..n {
                    sums[i] += column[i].abs();
                }
            }
            let inverse_norm = sums.iter().copied().fold(0_f64, f64::max);
            let norm = matrix_norm(&self.original, direction);
            let condition = inverse_norm * norm;
            if sums.iter().any(|v| !v.is_finite())
                || !condition.is_finite()
                || condition < 1. - 1e-12
            {
                return Err(
                    "conditioning calculation overflowed or returned an unusable estimate".into(),
                );
            }
            Ok((inverse_norm, condition.max(1.)))
        })();
        diagnostics.condition_time += condition_start.elapsed();
        let (inverse_norm, condition) = condition_result?;
        let rounding = condition * f64::EPSILON;
        diagnostics.condition_estimate = Some(condition);
        diagnostics.rounding_indicator = Some(rounding);
        let mut previous_residual = None;
        loop {
            let residual_start = Instant::now();
            let metrics = original_residual(&self.original, rhs, &values, direction);
            diagnostics.residual_time += residual_start.elapsed();
            let (residual, residual_inf, backward_error) = metrics?;
            let xnorm = values.iter().fold(1_f64, |m, v| m.max(v.abs()));
            let indicator = rounding + inverse_norm * residual_inf / xnorm;
            diagnostics.forward_indicator = Some(indicator);
            diagnostics.steps.push(ReliabilityStep {
                fresh,
                residual_inf,
                backward_error,
                forward_indicator: indicator,
            });
            if !indicator.is_finite() {
                return Err("forward indicator overflowed".into());
            }
            if backward_error <= self.backward_error_limit
                && indicator <= policy.forward_error_limit
            {
                return Ok((values, residual_inf, backward_error));
            }
            if rounding > policy.forward_error_limit {
                return Err(format!(
                    "rounding sensitivity {rounding:e} exceeds forward limit {:e}; refinement cannot repair conditioning",
                    policy.forward_error_limit
                ));
            }
            if previous_residual.is_some_and(|old| residual_inf >= 0.5 * old) {
                return Err("refinement stagnated or worsened (residual did not halve)".into());
            }
            if diagnostics.refinements >= policy.max_refinements {
                return Err("total refinement budget exhausted".into());
            }
            previous_residual = Some(residual_inf);
            diagnostics.refinements += 1;
            // r = b - A*x in original coordinates. Apply exactly the same
            // mapping as a request: normal R*r -> C*dy, transpose C*r -> R*dy.
            let correction = self.raw_original_solve(&residual, direction, diagnostics)?;
            values += &correction;
            if values.iter().any(|v| !v.is_finite()) {
                return Err("refinement correction overflowed".into());
            }
        }
    }
}

fn matrix_norm(matrix: &Array2<f64>, direction: Direction) -> f64 {
    let matrix = match direction {
        Direction::Normal => matrix.view(),
        Direction::Transpose => matrix.t(),
    };
    matrix
        .rows()
        .into_iter()
        .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
        .fold(0_f64, f64::max)
}

/// Compensated accumulation includes each f64 product's FMA error. This is
/// more accurate residual arithmetic, still f64 and not exact certification.
fn original_residual(
    matrix: &Array2<f64>,
    rhs: &Array1<f64>,
    values: &Array1<f64>,
    direction: Direction,
) -> Result<(Array1<f64>, f64, f64), String> {
    let view = match direction {
        Direction::Normal => matrix.view(),
        Direction::Transpose => matrix.t(),
    };
    let mut residual = rhs.clone();
    for i in 0..rhs.len() {
        let mut sum = rhs[i];
        let mut compensation = 0.;
        for j in 0..rhs.len() {
            let product = -view[[i, j]] * values[j];
            let low = (-view[[i, j]]).mul_add(values[j], -product);
            let next = sum + product;
            compensation += if sum.abs() >= product.abs() {
                (sum - next) + product
            } else {
                (product - next) + sum
            };
            compensation += low;
            sum = next;
        }
        residual[i] = sum + compensation;
    }
    let norm = residual.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let xnorm = values.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let bnorm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
    let denominator = matrix_norm(matrix, direction) * xnorm + bnorm;
    if residual.iter().any(|v| !v.is_finite()) || !denominator.is_finite() {
        return Err("original residual or backward-error scale overflowed".into());
    }
    Ok((
        residual,
        norm,
        if denominator == 0. {
            norm
        } else {
            norm / denominator
        },
    ))
}
