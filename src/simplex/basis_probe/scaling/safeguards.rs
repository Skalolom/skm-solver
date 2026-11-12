//! Integrated sparse checks. Operational estimation has a fixed solve budget;
//! exhaustive unit requests are confined to the explicit validation mode.

use super::{ReliabilityPolicy, Scaling, ScalingMode, product, scale_vector};
use crate::simplex::basis_probe::storage::{BasisStorage, SparseColumns, SparseStorageStats};
use crate::simplex::basis_probe::{Basis, Direction, PhaseTimes, RecoveryPolicy, RefactorTrigger};
use ndarray::Array1;
use std::time::{Duration, Instant};

pub(crate) mod bounded_basis;
pub(crate) mod connected_signed;
pub(crate) mod fresh_acceptance;
pub(crate) mod input_uncertainty;
pub(crate) mod online_study;
pub(crate) mod recovery_study;
pub(crate) mod signed_accuracy;
pub(crate) mod sparse_signed;

/// Fixed multi-start search budget, independent of basis dimension.
pub const ESTIMATOR_STARTS: usize = 4;
pub const ESTIMATOR_PAIRS: usize = 4;
pub const OPERATIONAL_FACTOR_SOLVES: usize = 4 + 2 * (2 * ESTIMATOR_STARTS * ESTIMATOR_PAIRS + 1);
pub const OPERATIONAL_REPLACEMENT_SOLVES: usize = 2 * OPERATIONAL_FACTOR_SOLVES + 1;
/// Two request attempts and five shared corrections, plus fresh basis checks.
pub const OPERATIONAL_REQUEST_SOLVES: usize = OPERATIONAL_FACTOR_SOLVES + 7;

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum CheckMode {
    #[default]
    Operational,
    Exhaustive,
}

#[derive(Clone, Copy, Debug, Default)]
pub struct SafeguardPolicy {
    pub recovery: RecoveryPolicy,
    pub reliability: ReliabilityPolicy,
    pub mode: CheckMode,
}

#[derive(Clone, Debug, Default)]
pub struct SafeguardDiagnostics {
    pub accepted: bool,
    pub trigger: Option<RefactorTrigger>,
    pub refactor_attempts: usize,
    pub lu_factorizations: usize,
    pub raw_solves: usize,
    pub exhaustive_solves: usize,
    pub refinements: usize,
    pub proof_orderings: usize,
    pub proof_checks: usize,
    pub proof_passes: usize,
    /// Answer-only rounding that failed the historical exact round trip.
    pub rounded_answer_components: usize,
    pub rounded_answer_zeros: usize,
    pub mapping_checks: usize,
    pub first_rounded_answer: Option<RoundedAnswer>,
    pub mapping_residual_bound: f64,
    pub mapping_backward_bound: f64,
    /// Original residual checks plus sparse propagation of mapping uncertainty.
    pub mapping_check_time: Duration,
    /// Direction-specific heuristic condition estimates, not certified bounds.
    pub conditions: [Option<f64>; 2],
    /// Completed search results in direction order; repeated groups are retries.
    /// These are heuristic lower estimates, never certified upper bounds.
    pub inverse_norm_searches: [Vec<f64>; 2],
    pub forward_indicator: Option<f64>,
    pub events: Vec<String>,
    pub steps: Vec<SafeguardStep>,
    pub kernel: PhaseTimes,
    pub scaling_time: Duration,
    pub unscaling_time: Duration,
    pub import_time: Duration,
    pub raw_wall_time: Duration,
    pub original_check_time: Duration,
    pub condition_time: Duration,
    pub basis_check_time: Duration,
    pub exhaustive_time: Duration,
    pub factor_wall_time: Duration,
    pub refinement_time: Duration,
    pub recovery_time: Duration,
    pub total_time: Duration,
}

/// First lossy answer product in an operation, retained for independent audit.
#[derive(Clone, Debug)]
pub struct RoundedAnswer {
    pub direction: Direction,
    pub component: usize,
    pub scaled: f64,
    pub factor: f64,
    pub mapped: f64,
}

#[derive(Clone, Debug)]
pub struct SafeguardStep {
    pub fresh: bool,
    pub residual_inf: f64,
    pub backward_error: f64,
    pub condition_estimate: f64,
    pub forward_indicator: f64,
}

#[derive(Clone, Debug)]
pub struct SafeguardFailure {
    pub message: String,
    pub diagnostics: Box<SafeguardDiagnostics>,
}

impl std::fmt::Display for SafeguardFailure {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        self.message.fmt(f)
    }
}

pub struct SafeguardSolveReport {
    pub values: Array1<f64>,
    pub residual_inf: f64,
    pub backward_error: f64,
    /// Heuristic screening indicator; passing it is not an accuracy certificate.
    pub forward_indicator: f64,
    pub diagnostics: SafeguardDiagnostics,
}

#[derive(Clone, Copy)]
struct Quality {
    inverse_norms: [f64; 2],
    conditions: [f64; 2],
}

pub struct SafeguardedBasis {
    original: SparseColumns,
    scaling: Scaling,
    basis: Basis<SparseColumns>,
    quality: Quality,
    policy: SafeguardPolicy,
    last: SafeguardDiagnostics,
}

#[derive(Debug)]
pub struct SafeguardStorageStats {
    pub original: SparseStorageStats,
    pub scaled: SparseStorageStats,
}

fn index(direction: Direction) -> usize {
    match direction {
        Direction::Normal => 0,
        Direction::Transpose => 1,
    }
}
fn transpose(direction: Direction) -> Direction {
    match direction {
        Direction::Normal => Direction::Transpose,
        Direction::Transpose => Direction::Normal,
    }
}
fn inf(values: &Array1<f64>) -> f64 {
    values.iter().fold(0_f64, |m, v| m.max(v.abs()))
}

impl Scaling {
    pub fn equilibrate_sparse(matrix: &SparseColumns, mode: ScalingMode) -> Result<Self, String> {
        let n = matrix.nrows();
        let mut row_max = Array1::<f64>::zeros(n);
        for (i, _, v) in matrix.entries() {
            row_max[i] = row_max[i].max(v.abs());
        }
        if row_max.iter().any(|&v| v == 0.) {
            return Err("basis has a zero row".into());
        }
        let rows = if matches!(mode, ScalingMode::Rows | ScalingMode::RowsAndColumns) {
            row_max.mapv(|v| 1. / v)
        } else {
            Array1::ones(n)
        };
        let mut column_max = Array1::<f64>::zeros(n);
        for (i, j, v) in matrix.entries() {
            column_max[j] = column_max[j].max(product(v, rows[i])?.abs());
        }
        if column_max.iter().any(|&v| v == 0.) {
            return Err("basis has a zero column".into());
        }
        let columns = if matches!(mode, ScalingMode::Columns | ScalingMode::RowsAndColumns) {
            column_max.mapv(|v| 1. / v)
        } else {
            Array1::ones(n)
        };
        Self::new(rows, columns)
    }
}

fn validate_policy(policy: SafeguardPolicy) -> Result<(), String> {
    if policy.recovery.max_updates == 0
        || !policy.recovery.backward_error_limit.is_finite()
        || !(0. ..=1e-12).contains(&policy.recovery.backward_error_limit)
        || policy.reliability.max_refinements > 5
        || !policy.reliability.forward_error_limit.is_finite()
        || policy.reliability.forward_error_limit <= 0.
        || policy.reliability.forward_error_limit > 1e-10
    {
        return Err("safeguards require positive update cap, backward limit in [0,1e-12], forward limit in (0,1e-10], and at most five corrections".into());
    }
    Ok(())
}

fn transformed(
    original: &SparseColumns,
    scaling: &Scaling,
    d: &mut SafeguardDiagnostics,
) -> Result<SparseColumns, String> {
    let start = Instant::now();
    let result = if original.nrows() != scaling.rows.len() {
        Err("scaling dimension does not match basis".into())
    } else {
        original.try_map_values(|i, j, v| product(product(v, scaling.rows[i])?, scaling.columns[j]))
    };
    d.scaling_time += start.elapsed();
    result
}

fn factor_raw(
    matrix: SparseColumns,
    policy: SafeguardPolicy,
    d: &mut SafeguardDiagnostics,
) -> Result<Basis<SparseColumns>, String> {
    let start = Instant::now();
    let result = Basis::factor_with_checks(
        matrix,
        policy.recovery.backward_error_limit,
        policy.recovery.pivot_ratio_limit,
    );
    d.factor_wall_time += start.elapsed();
    if let Ok(basis) = &result {
        d.lu_factorizations += 1;
        d.import_time += basis.import_time;
        d.kernel.factorization += basis.factorization_time;
    }
    result
}

fn raw_solve(
    basis: &Basis<SparseColumns>,
    original: &SparseColumns,
    scaling: &Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    d: &mut SafeguardDiagnostics,
) -> Result<Array1<f64>, String> {
    raw_solve_with_rhs_rounding(basis, original, scaling, rhs, direction, false, d)
}

/// Rounding here changes only the computational RHS. Callers permitting it
/// must enclose the complete defect against the original supplied equations.
/// Coefficients and witness RHSs retain the historical strict transformations.
fn raw_solve_with_rhs_rounding(
    basis: &Basis<SparseColumns>,
    original: &SparseColumns,
    scaling: &Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    permit_rounding: bool,
    d: &mut SafeguardDiagnostics,
) -> Result<Array1<f64>, String> {
    d.raw_solves += 1;
    let (r, c) = match direction {
        Direction::Normal => (&scaling.rows, &scaling.columns),
        Direction::Transpose => (&scaling.columns, &scaling.rows),
    };
    let start = Instant::now();
    let scaled_rhs = if permit_rounding {
        rhs.iter().zip(r).enumerate().map(|(i, (&value, &factor))| {
            product(value, factor).or_else(|error| {
                let mapped = value * factor;
                if value.is_finite() && mapped.is_finite()
                    && (mapped.is_subnormal() || (value != 0. && mapped == 0.))
                {
                    d.events.push(format!(
                        "primary RHS rounded attempt={} component={i} input={:016x} factor={:016x} mapped={:016x}",
                        d.raw_solves, value.to_bits(), factor.to_bits(), mapped.to_bits()
                    ));
                    Ok(mapped)
                } else { Err(error) }
            })
        }).collect()
    } else {
        scale_vector(rhs, r)
    };
    d.scaling_time += start.elapsed();
    let scaled_rhs = scaled_rhs.map_err(|e| format!("RHS transformation: {e}"))?;
    let start = Instant::now();
    let result = basis.solve(&scaled_rhs, direction);
    d.raw_wall_time += start.elapsed();
    let report = result.map_err(|e| format!("numerical solve: {e}"))?;
    d.kernel += report.phases;
    let start = Instant::now();
    let mut rounded = Vec::new();
    let mut zeros = 0;
    let result: Result<Array1<f64>, String> = report
        .values
        .iter()
        .zip(c)
        .enumerate()
        .map(|(i, (&v, &factor))| {
            match product(v, factor) {
                Ok(value) => Ok(value),
                Err(_)
                    if v.is_finite()
                        && (v * factor).is_finite()
                        && ((v * factor).is_subnormal() || (v != 0. && v * factor == 0.)) =>
                {
                    // The answer allowance is separate from the optional
                    // primary RHS rounding. Witness RHSs remain strict.
                    rounded.push(i);
                    let value = v * factor;
                    d.events.push(format!(
                        "answer rounded attempt={} component={i} input={:016x} factor={:016x} mapped={:016x}",
                        d.raw_solves, v.to_bits(), factor.to_bits(), value.to_bits()
                    ));
                    zeros += usize::from(value == 0.);
                    if d.first_rounded_answer.is_none() {
                        d.first_rounded_answer = Some(RoundedAnswer {
                            direction,
                            component: i,
                            scaled: v,
                            factor,
                            mapped: value,
                        });
                    }
                    Ok(value)
                }
                Err(error) => Err(error),
            }
        })
        .collect();
    let elapsed = start.elapsed();
    d.unscaling_time += elapsed;
    d.scaling_time += elapsed;
    d.rounded_answer_components += rounded.len();
    d.rounded_answer_zeros += zeros;
    let values = result.map_err(|e| format!("answer mapping: {e}"))?;
    if !rounded.is_empty() {
        d.mapping_checks += 1;
        let start = Instant::now();
        let check = check_answer_mapping(
            original,
            rhs,
            &values,
            &rounded,
            direction,
            basis.backward_error_limit,
            d,
        );
        d.mapping_check_time += start.elapsed();
        check.map_err(|e| format!("answer mapping: {e}"))?;
    }
    Ok(values)
}

struct Metrics {
    residual: Array1<f64>,
    residual_inf: f64,
    backward: f64,
    matrix_norm: f64,
}

fn metrics(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    values: &Array1<f64>,
    direction: Direction,
    d: &mut SafeguardDiagnostics,
) -> Result<Metrics, String> {
    let start = Instant::now();
    let result = (|| {
        let mut residual = rhs.clone();
        let mut compensation = Array1::<f64>::zeros(rhs.len());
        let mut sums = Array1::<f64>::zeros(rhs.len());
        for (i, j, value) in matrix.entries() {
            let (out, input) = match direction {
                Direction::Normal => (i, j),
                Direction::Transpose => (j, i),
            };
            let product = -value * values[input];
            let low = (-value).mul_add(values[input], -product);
            let old = residual[out];
            let next = old + product;
            compensation[out] += if old.abs() >= product.abs() {
                (old - next) + product
            } else {
                (product - next) + old
            };
            compensation[out] += low;
            residual[out] = next;
            sums[out] += value.abs();
        }
        residual += &compensation;
        let matrix_norm = inf(&sums);
        let denominator = matrix_norm * inf(values) + inf(rhs);
        if residual.iter().any(|v| !v.is_finite())
            || !denominator.is_finite()
            || !matrix_norm.is_finite()
        {
            return Err("original residual or backward-error scale overflowed".into());
        }
        let residual_inf = inf(&residual);
        Ok(Metrics {
            residual,
            residual_inf,
            backward: if denominator == 0. {
                residual_inf
            } else {
                residual_inf / denominator
            },
            matrix_norm,
        })
    })();
    d.original_check_time += start.elapsed();
    result
}

/// Bound only the additional subnormal mapping error, not all solve roundoff.
/// A rounded tiny product loses at most half a minimum subnormal under IEEE
/// nearest rounding. One whole minimum subnormal is a representable allowance.
/// Positive error propagation rounds upward; the backward scale rounds down.
fn check_answer_mapping(
    original: &SparseColumns,
    rhs: &Array1<f64>,
    values: &Array1<f64>,
    rounded: &[usize],
    direction: Direction,
    limit: f64,
    d: &mut SafeguardDiagnostics,
) -> Result<(), String> {
    let m = metrics(original, rhs, values, direction, d)?;
    let mut errors = vec![false; values.len()];
    for &i in rounded {
        errors[i] = true;
    }
    let mut residual_bounds = Array1::<f64>::zeros(values.len());
    let mut norm_lower = Array1::<f64>::zeros(values.len());
    for (i, j, value) in original.entries() {
        let (out, input) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        norm_lower[out] = (norm_lower[out] + value.abs()).next_down().max(0.);
        if errors[input] {
            let contribution = (value.abs() * f64::from_bits(1)).next_up();
            residual_bounds[out] = (residual_bounds[out] + contribution).next_up();
        }
    }
    let uncertainty = inf(&residual_bounds);
    let lower_product = (inf(&norm_lower) * inf(values)).next_down().max(0.);
    let lower_scale = (lower_product + inf(rhs)).next_down().max(0.);
    let upper_residual = (m.residual_inf + uncertainty).next_up();
    let backward = if lower_scale > 0. {
        (upper_residual / lower_scale).next_up()
    } else {
        f64::INFINITY
    };
    d.mapping_residual_bound = d.mapping_residual_bound.max(uncertainty);
    d.mapping_backward_bound = d.mapping_backward_bound.max(backward);
    if !backward.is_finite() || backward > limit || m.backward > limit {
        return Err(format!(
            "rounded answer mapping cannot meet original backward limit: allowance={backward:e} limit={limit:e}"
        ));
    }
    Ok(())
}

/// SplitMix64 supplies reproducible sign starts, independent of matrix values.
/// A constant seed is independent of matrix values; no runtime randomness or
/// fixture-specific reseeding is used.
fn sign_start(n: usize, start: usize) -> Array1<f64> {
    let mut state = 0x243f_6a88_85a3_08d3_u64 ^ start as u64;
    Array1::from_iter((0..n).map(|_| {
        state = state.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut bits = state;
        bits = (bits ^ (bits >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        bits = (bits ^ (bits >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        bits ^= bits >> 31;
        (if bits >> 63 == 0 { 1. } else { -1. }) / n as f64
    }))
}

/// Four scalar Hager-style searches on A^-T, each at most four paired
/// iterations, followed by the historical ramp. This is not the block
/// Higham-Tisseur algorithm: starts are independent, and solves are scalar.
/// The maximum remains a lower estimate in exact arithmetic, not a bound on
/// forward error. Multiple starts reduce one-start blind spots, not all misses.
fn estimate_inverse(
    basis: &Basis<SparseColumns>,
    original: &SparseColumns,
    scaling: &Scaling,
    direction: Direction,
    d: &mut SafeguardDiagnostics,
) -> Result<f64, String> {
    let n = basis.matrix.nrows();
    let mut estimate = 0_f64;
    for start in 0..ESTIMATOR_STARTS {
        let mut x = if start == 0 {
            Array1::from_elem(n, 1. / n as f64)
        } else {
            sign_start(n, start)
        };
        let mut best = 0_f64;
        let mut previous = None;
        for _ in 0..ESTIMATOR_PAIRS {
            let y = raw_solve(basis, original, scaling, &x, transpose(direction), d)?;
            best = best.max(y.iter().map(|v| v.abs()).sum::<f64>());
            let signs = y.mapv(|v| if v < 0. { -1. } else { 1. });
            let z = raw_solve(basis, original, scaling, &signs, direction, d)?;
            let j = (0..n)
                .max_by(|&i, &j| z[i].abs().total_cmp(&z[j].abs()))
                .unwrap();
            if previous == Some(j) || z[j].abs() <= z.dot(&x) {
                break;
            }
            previous = Some(j);
            x.fill(0.);
            x[j] = 1.;
        }
        if !best.is_finite() || best <= 0. {
            return Err("inverse-norm search is nonfinite or unusable".into());
        }
        d.inverse_norm_searches[index(direction)].push(best);
        estimate = estimate.max(best);
    }
    let ramp =
        Array1::from_iter((0..n).map(|i| {
            (if i % 2 == 0 { 1. } else { -1. }) * (1. + i as f64 / (n - 1).max(1) as f64)
        }));
    let y = raw_solve(basis, original, scaling, &ramp, transpose(direction), d)?;
    estimate = estimate
        .max(y.iter().map(|v| v.abs()).sum::<f64>() / ramp.iter().map(|v| v.abs()).sum::<f64>());
    if !estimate.is_finite() || estimate <= 0. {
        return Err("inverse-norm estimate is nonfinite or unusable".into());
    }
    Ok(estimate)
}

fn validate_basis(
    basis: &Basis<SparseColumns>,
    original: &SparseColumns,
    scaling: &Scaling,
    policy: SafeguardPolicy,
    d: &mut SafeguardDiagnostics,
) -> Result<Quality, String> {
    let start = Instant::now();
    let result = (|| {
        let n = original.nrows();
        let mut norms = [0.; 2];
        for direction in [Direction::Normal, Direction::Transpose] {
            for alternating in [false, true] {
                let rhs = Array1::from_iter(
                    (0..n).map(|i| if alternating && i % 2 == 1 { -1. } else { 1. }),
                );
                let answer = raw_solve(basis, original, scaling, &rhs, direction, d)?;
                let m = metrics(original, &rhs, &answer, direction, d)?;
                norms[index(direction)] = m.matrix_norm;
                if m.backward > policy.recovery.backward_error_limit {
                    return Err(format!(
                        "original probe backward error {:e} exceeds limit",
                        m.backward
                    ));
                }
            }
        }
        let mut inverse_norms = [0.; 2];
        let start = Instant::now();
        let estimates = (|| {
            for direction in [Direction::Normal, Direction::Transpose] {
                inverse_norms[index(direction)] = match policy.mode {
                    CheckMode::Operational => {
                        estimate_inverse(basis, original, scaling, direction, d)?
                    }
                    CheckMode::Exhaustive => {
                        let validation_start = Instant::now();
                        let result: Result<f64, String> = (|| {
                            let mut row_sums = Array1::<f64>::zeros(n);
                            for j in 0..n {
                                let mut rhs = Array1::zeros(n);
                                rhs[j] = 1.;
                                d.exhaustive_solves += 1;
                                let answer =
                                    raw_solve(basis, original, scaling, &rhs, direction, d)?;
                                let m = metrics(original, &rhs, &answer, direction, d)?;
                                if m.backward > policy.recovery.backward_error_limit {
                                    return Err("exhaustive original equation check failed".into());
                                }
                                row_sums += &answer.mapv(f64::abs);
                            }
                            let norm = inf(&row_sums);
                            if row_sums.iter().any(|v| !v.is_finite()) || norm == 0. {
                                return Err(
                                    "exhaustive inverse-norm calculation overflowed or vanished"
                                        .into(),
                                );
                            }
                            Ok(norm)
                        })();
                        d.exhaustive_time += validation_start.elapsed();
                        result?
                    }
                };
            }
            Ok::<(), String>(())
        })();
        d.condition_time += start.elapsed();
        estimates?;
        let mut conditions = [0.; 2];
        for i in 0..2 {
            let condition = norms[i] * inverse_norms[i];
            if !condition.is_finite() || condition <= 0. {
                return Err("condition estimate overflowed or vanished".into());
            }
            conditions[i] = condition.max(1.);
            d.conditions[i] = Some(conditions[i]);
            if conditions[i] * f64::EPSILON > policy.reliability.forward_error_limit {
                return Err(format!(
                    "basis rounding sensitivity {:e} exceeds forward limit",
                    conditions[i] * f64::EPSILON
                ));
            }
        }
        Ok(Quality {
            inverse_norms,
            conditions,
        })
    })();
    d.basis_check_time += start.elapsed();
    result
}

fn refactor_candidate(
    matrix: SparseColumns,
    original: &SparseColumns,
    scaling: &Scaling,
    policy: SafeguardPolicy,
    d: &mut SafeguardDiagnostics,
) -> Result<(Basis<SparseColumns>, Quality), String> {
    if d.refactor_attempts != 0 {
        return Err("shared refactorization budget exhausted".into());
    }
    d.refactor_attempts += 1;
    let start = Instant::now();
    let result = (|| {
        let basis = factor_raw(matrix, policy, d)?;
        let quality = validate_basis(&basis, original, scaling, policy, d)?;
        Ok((basis, quality))
    })();
    d.recovery_time += start.elapsed();
    result
}

impl SafeguardedBasis {
    pub fn storage_stats(&self) -> SafeguardStorageStats {
        SafeguardStorageStats {
            original: self.original.storage_stats(0),
            scaled: self
                .basis
                .matrix
                .storage_stats(self.basis.updates.iter().map(|eta| eta.column.len()).sum()),
        }
    }
    pub fn last_diagnostics(&self) -> &SafeguardDiagnostics {
        &self.last
    }
    pub fn update_count(&self) -> usize {
        self.basis.update_count()
    }

    pub fn factor(
        original: SparseColumns,
        scaling: Scaling,
        policy: SafeguardPolicy,
    ) -> Result<Self, SafeguardFailure> {
        let start = Instant::now();
        let mut d = SafeguardDiagnostics::default();
        let result = (|| {
            validate_policy(policy)?;
            let scaled = transformed(&original, &scaling, &mut d)?;
            let basis = factor_raw(scaled, policy, &mut d)?;
            let quality = validate_basis(&basis, &original, &scaling, policy, &mut d)?;
            Ok::<_, String>((basis, quality))
        })();
        d.total_time = start.elapsed();
        match result {
            Ok((basis, quality)) => {
                d.accepted = true;
                Ok(Self {
                    original,
                    scaling,
                    basis,
                    quality,
                    policy,
                    last: d,
                })
            }
            Err(message) => {
                d.events.push(message.clone());
                Err(SafeguardFailure {
                    message,
                    diagnostics: Box::new(d),
                })
            }
        }
    }

    pub fn replace_sparse_column(
        &mut self,
        position: usize,
        rows: &[usize],
        values: &[f64],
    ) -> Result<SafeguardDiagnostics, SafeguardFailure> {
        let start = Instant::now();
        let mut d = SafeguardDiagnostics::default();
        let result = (|| {
            let column = self.original.replacement(position, rows, values)?;
            let mut candidate = self.original.clone();
            candidate.set_column(position, &column);
            let scale_start = Instant::now();
            let scaled_column = (|| {
                let mut scaled = scale_vector(&column, &self.scaling.rows)?;
                for value in &mut scaled {
                    *value = product(*value, self.scaling.columns[position])?;
                }
                Ok::<_, String>(scaled)
            })();
            d.scaling_time += scale_start.elapsed();
            let scaled_column = scaled_column?;
            let mut scaled_candidate = self.basis.matrix.clone();
            scaled_candidate.set_column(position, &scaled_column);
            if self.basis.update_count() + 1 < self.policy.recovery.max_updates {
                let mut checked_quality = None;
                d.raw_solves += 1; // The transformed entering-column request.
                let attempt =
                    self.basis
                        .replace_column_checked(position, &scaled_column, |staged| {
                            checked_quality = Some(validate_basis(
                                staged,
                                &candidate,
                                &self.scaling,
                                self.policy,
                                &mut d,
                            )?);
                            Ok(())
                        });
                match attempt {
                    Ok(phases) => {
                        d.kernel += phases;
                        self.original = candidate;
                        self.quality = checked_quality.unwrap();
                        return Ok(());
                    }
                    Err(error) => {
                        d.events.push(format!("eta/candidate check: {error}"));
                        d.trigger = Some(RefactorTrigger::ReplacementCheck);
                    }
                }
            } else {
                d.trigger = Some(RefactorTrigger::UpdateLimit);
            }
            let (basis, quality) = refactor_candidate(
                scaled_candidate,
                &candidate,
                &self.scaling,
                self.policy,
                &mut d,
            )?;
            self.basis = basis;
            self.quality = quality;
            self.original = candidate;
            Ok::<(), String>(())
        })();
        d.total_time = start.elapsed();
        d.accepted = result.is_ok();
        if let Err(message) = result {
            d.events.push(message.clone());
            self.last = d.clone();
            return Err(SafeguardFailure {
                message,
                diagnostics: Box::new(d),
            });
        }
        self.last = d.clone();
        Ok(d)
    }

    fn attempt(
        &self,
        rhs: &Array1<f64>,
        direction: Direction,
        policy: ReliabilityPolicy,
        d: &mut SafeguardDiagnostics,
    ) -> Result<(Array1<f64>, Metrics, f64), String> {
        let mut values = raw_solve(
            &self.basis,
            &self.original,
            &self.scaling,
            rhs,
            direction,
            d,
        )?;
        let mut previous_residual = None;
        let i = index(direction);
        let rounding = self.quality.conditions[i] * f64::EPSILON;
        d.conditions = self.quality.conditions.map(Some);
        loop {
            let m = metrics(&self.original, rhs, &values, direction, d)?;
            let forward =
                rounding + self.quality.inverse_norms[i] * m.residual_inf / inf(&values).max(1.);
            d.forward_indicator = Some(forward);
            d.steps.push(SafeguardStep {
                fresh: d.refactor_attempts != 0,
                residual_inf: m.residual_inf,
                backward_error: m.backward,
                condition_estimate: self.quality.conditions[i],
                forward_indicator: forward,
            });
            if !forward.is_finite() {
                return Err("original forward indicator overflowed".into());
            }
            if m.backward <= self.policy.recovery.backward_error_limit
                && forward <= policy.forward_error_limit
            {
                return Ok((values, m, forward));
            }
            if rounding > policy.forward_error_limit {
                return Err("rounding sensitivity exceeds requested forward limit".into());
            }
            if previous_residual.is_some_and(|old| m.residual_inf >= old * 0.5) {
                return Err("refinement stagnated or worsened (residual did not halve)".into());
            }
            if d.refinements >= policy.max_refinements {
                return Err("shared refinement budget exhausted".into());
            }
            previous_residual = Some(m.residual_inf);
            d.refinements += 1;
            let start = Instant::now();
            let correction: Result<(), String> = (|| {
                let correction = raw_solve(
                    &self.basis,
                    &self.original,
                    &self.scaling,
                    &m.residual,
                    direction,
                    d,
                )?;
                values += &correction;
                if values.iter().any(|v| !v.is_finite()) {
                    return Err("refinement correction overflowed".into());
                }
                Ok(())
            })();
            d.refinement_time += start.elapsed();
            correction?;
        }
    }

    pub fn solve(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
    ) -> Result<SafeguardSolveReport, SafeguardFailure> {
        self.solve_with_policy(rhs, direction, self.policy.reliability)
    }

    pub fn solve_with_policy(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
        policy: ReliabilityPolicy,
    ) -> Result<SafeguardSolveReport, SafeguardFailure> {
        let start = Instant::now();
        let mut d = SafeguardDiagnostics::default();
        let result = (|| {
            if rhs.len() != self.original.nrows() || rhs.iter().any(|v| !v.is_finite()) {
                return Err("right-hand side must match the basis and be finite".into());
            }
            validate_policy(SafeguardPolicy {
                reliability: policy,
                ..self.policy
            })?;
            if policy.forward_error_limit > self.policy.reliability.forward_error_limit {
                return Err("request cannot loosen the configured forward limit".into());
            }
            match self.attempt(rhs, direction, policy, &mut d) {
                Ok(answer) => Ok(answer),
                Err(first) => {
                    d.events.push(format!("initial request: {first}"));
                    d.trigger = Some(RefactorTrigger::SolveCheck);
                    let (basis, quality) = refactor_candidate(
                        self.basis.matrix.clone(),
                        &self.original,
                        &self.scaling,
                        self.policy,
                        &mut d,
                    )?;
                    self.basis = basis;
                    self.quality = quality;
                    self.attempt(rhs, direction, policy, &mut d)
                }
            }
        })();
        d.total_time = start.elapsed();
        d.accepted = result.is_ok();
        self.last = d.clone();
        match result {
            Ok((values, m, forward_indicator)) => Ok(SafeguardSolveReport {
                values,
                residual_inf: m.residual_inf,
                backward_error: m.backward,
                forward_indicator,
                diagnostics: d,
            }),
            Err(message) => {
                d.events.push(message.clone());
                self.last = d.clone();
                Err(SafeguardFailure {
                    message,
                    diagnostics: Box::new(d),
                })
            }
        }
    }
}
