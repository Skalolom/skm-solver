//! Diagnostic alternatives for ticket 12. Candidate values from this module
//! never bypass SafeguardedBasis acceptance or count as operational answers.

use super::*;

/// Reciprocal of the power of two at the leading bit, clamped so that the
/// factor and its reciprocal remain finite. No logarithm rounding is involved.
fn binary_inverse(norm: f64) -> f64 {
    let bits = norm.to_bits();
    let encoded = ((bits >> 52) & 0x7ff) as i32;
    let exponent = if encoded == 0 {
        -1074 + (63 - bits.leading_zeros() as i32)
    } else {
        encoded - 1023
    };
    2_f64.powi((-exponent).clamp(-1023, 1023))
}

/// One rows-then-columns pass with binary factors. Fixed for each new instance;
/// strict coefficient transformations still reject overflow/information loss.
pub(crate) fn binary_scaling(original: &SparseColumns) -> Result<Scaling, String> {
    let n = original.nrows();
    let mut row_max = Array1::<f64>::zeros(n);
    for (i, _, value) in original.entries() {
        row_max[i] = row_max[i].max(value.abs());
    }
    if row_max.iter().any(|&v| v == 0. || !v.is_finite()) {
        return Err("binary equilibration requires finite nonzero row norms".into());
    }
    let rows = row_max.mapv(binary_inverse);
    let mut column_max = Array1::<f64>::zeros(n);
    for (i, j, value) in original.entries() {
        column_max[j] = column_max[j].max(product(value, rows[i])?.abs());
    }
    if column_max.iter().any(|&v| v == 0. || !v.is_finite()) {
        return Err("binary equilibration requires finite nonzero column norms".into());
    }
    Scaling::new(rows, column_max.mapv(binary_inverse))
}

#[derive(Clone, Debug)]
pub(crate) enum DiagnosticStop {
    ComputedZero,
    Stagnated,
    BudgetExhausted,
    NumericalFailure(String),
}

pub(crate) struct DiagnosticStep {
    pub fresh: bool,
    pub corrections: usize,
    pub residual_inf: f64,
    pub backward_error: f64,
    pub values: Array1<f64>,
}

pub(crate) struct DiagnosticTrial {
    pub initial: SafeguardDiagnostics,
    pub diagnostics: SafeguardDiagnostics,
    pub steps: Vec<DiagnosticStep>,
    /// Best original residual among backward-valid iterates; still unverified.
    pub candidate: Option<Array1<f64>>,
    pub stop: DiagnosticStop,
    pub attempt_stops: Vec<DiagnosticStop>,
    /// Optional ticket-14 verification solve, never added to the candidate.
    pub witness: Option<Array1<f64>>,
    pub witness_error: Option<String>,
    pub witness_time: Duration,
}

/// Research-only snapshot experiment: no conditioning acceptance is performed.
/// Retains all iterates and never sets the operational accepted flag. Three
/// shared corrections plus two requested attempts bound raw solves by five.
pub(crate) fn refinement_trial(
    original: SparseColumns,
    scaling: Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    max_corrections: usize,
) -> DiagnosticTrial {
    run_trial(original, scaling, rhs, direction, max_corrections, false)
}

pub(super) fn run_trial(
    original: SparseColumns,
    scaling: Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    max_corrections: usize,
    check_witness: bool,
) -> DiagnosticTrial {
    let mut report = DiagnosticTrial {
        initial: SafeguardDiagnostics::default(),
        diagnostics: SafeguardDiagnostics::default(),
        steps: Vec::new(),
        candidate: None,
        stop: DiagnosticStop::BudgetExhausted,
        attempt_stops: Vec::new(),
        witness: None,
        witness_error: None,
        witness_time: Duration::ZERO,
    };
    if max_corrections > 3 || rhs.len() != original.nrows() || rhs.iter().any(|v| !v.is_finite()) {
        report.stop = DiagnosticStop::NumericalFailure(
            "diagnostic controls require finite matching RHS and at most three shared corrections"
                .into(),
        );
        return report;
    }
    let policy = SafeguardPolicy::default();
    let start = Instant::now();
    let setup = transformed(&original, &scaling, &mut report.initial)
        .and_then(|scaled| factor_raw(scaled, policy, &mut report.initial));
    report.initial.total_time = start.elapsed();
    let mut basis = match setup {
        Ok(basis) => basis,
        Err(error) => {
            report.stop = DiagnosticStop::NumericalFailure(error);
            return report;
        }
    };
    let start = Instant::now();
    let mut best = f64::INFINITY;
    for fresh in [false, true] {
        let attempt_start = Instant::now();
        let d = &mut report.diagnostics;
        if fresh {
            d.refactor_attempts = 1;
            d.trigger = Some(RefactorTrigger::SolveCheck);
            let result = factor_raw(basis.matrix.clone(), policy, d);
            match result {
                Ok(new) => basis = new,
                Err(error) => {
                    report.stop = DiagnosticStop::NumericalFailure(error);
                    report.attempt_stops.push(report.stop.clone());
                    d.recovery_time += attempt_start.elapsed();
                    break;
                }
            }
        }
        let attempt = (|| {
            let mut values = raw_solve(&basis, &original, &scaling, rhs, direction, d)?;
            let mut previous = None;
            loop {
                let m = metrics(&original, rhs, &values, direction, d)?;
                report.steps.push(DiagnosticStep {
                    fresh,
                    corrections: d.refinements,
                    residual_inf: m.residual_inf,
                    backward_error: m.backward,
                    values: values.clone(),
                });
                if m.backward <= policy.recovery.backward_error_limit && m.residual_inf < best {
                    best = m.residual_inf;
                    report.candidate = Some(values.clone());
                }
                if m.residual_inf == 0. {
                    return Ok(DiagnosticStop::ComputedZero);
                }
                if previous.is_some_and(|old| m.residual_inf >= old * 0.5) {
                    return Ok(DiagnosticStop::Stagnated);
                }
                if d.refinements >= max_corrections {
                    return Ok(DiagnosticStop::BudgetExhausted);
                }
                previous = Some(m.residual_inf);
                d.refinements += 1;
                let correction_start = Instant::now();
                let result = raw_solve(&basis, &original, &scaling, &m.residual, direction, d)
                    .and_then(|correction| {
                        values += &correction;
                        if values.iter().any(|v| !v.is_finite()) {
                            Err("diagnostic correction overflowed".into())
                        } else {
                            Ok(())
                        }
                    });
                d.refinement_time += correction_start.elapsed();
                result?;
            }
        })();
        if fresh {
            d.recovery_time += attempt_start.elapsed();
        }
        report.stop = attempt.unwrap_or_else(DiagnosticStop::NumericalFailure);
        report.attempt_stops.push(report.stop.clone());
        if matches!(report.stop, DiagnosticStop::ComputedZero) {
            break;
        }
    }
    if check_witness && let Some(candidate) = &report.candidate {
        let witness_start = Instant::now();
        // One extra raw solve proposes a witness for the error equation.
        // Its own accuracy is established by the independent online bound,
        // not assumed from this solve. No extra refactor or correction occurs.
        let d = &mut report.diagnostics;
        let result = metrics(&original, rhs, candidate, direction, d)
            .and_then(|m| raw_solve(&basis, &original, &scaling, &m.residual, direction, d));
        match result {
            Ok(witness) => report.witness = Some(witness),
            Err(error) => report.witness_error = Some(error),
        }
        report.witness_time = witness_start.elapsed();
    }
    report.diagnostics.total_time = start.elapsed();
    report
}
