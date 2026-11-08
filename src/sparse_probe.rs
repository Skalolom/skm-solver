//! Ticket-07 harness. All dense matrices below are independent test equations;
//! the larger cases construct sparse input and reference equations directly.

use crate::simplex::basis_probe::storage::SparseColumns;
use crate::simplex::basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};
use ndarray::{Array1, Array2};

fn csc(matrix: &Array2<f64>) -> Result<SparseColumns, String> {
    let mut offsets = vec![0];
    let mut rows = Vec::new();
    let mut values = Vec::new();
    for column in matrix.columns() {
        for (i, &value) in column.iter().enumerate() {
            if value != 0. {
                rows.push(i);
                values.push(value);
            }
        }
        offsets.push(rows.len());
    }
    SparseColumns::from_csc(matrix.nrows(), &offsets, &rows, &values)
}

#[derive(Default)]
struct Counts {
    accepted: usize,
    failed: usize,
    comparisons_match: bool,
}

fn sequences() -> Result<Counts, String> {
    let mut counts = Counts {
        comparisons_match: true,
        ..Counts::default()
    };
    let policy = RecoveryPolicy {
        max_updates: 4,
        ..RecoveryPolicy::default()
    };
    for case in crate::benchmark_workloads() {
        let mut original = case.initial;
        let mut sparse = RecoveringBasis::factor(csc(&original)?, policy)?;
        let mut dense = RecoveringBasis::factor(original.clone(), policy)?;
        for step in 0..=case.replacements.len() {
            if step > 0 {
                let (position, column) = &case.replacements[step - 1];
                let (rows, values): (Vec<_>, Vec<_>) = column
                    .iter()
                    .enumerate()
                    .filter(|(_, v)| **v != 0.)
                    .map(|(i, &v)| (i, v))
                    .unzip();
                sparse.replace_sparse_column(*position, &rows, &values)?;
                dense.replace_column(*position, column)?;
                original.column_mut(*position).assign(column);
                counts.comparisons_match &= sparse.update_count() == dense.update_count()
                    && sparse.diagnostics().last_trigger == dense.diagnostics().last_trigger;
            }
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => original.dot(&case.known),
                    Direction::Transpose => original.t().dot(&case.known),
                };
                let left = sparse.solve(&rhs, direction)?;
                let right = dense.solve(&rhs, direction)?;
                let scale = case.known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                let disagreement = (&left.values - &right.values)
                    .iter()
                    .fold(0_f64, |m, v| m.max(v.abs()))
                    / scale;
                let mut statuses = Vec::new();
                for (path, report) in [("sparse", &left), ("dense-reference", &right)] {
                    let accuracy = crate::independent_accuracy(
                        &original,
                        direction,
                        &rhs,
                        &case.known,
                        &report.values,
                        1e-12,
                    );
                    let accepted = accuracy.is_ok();
                    if accepted {
                        counts.accepted += 1;
                    } else {
                        counts.failed += 1;
                    }
                    statuses.push(accepted);
                    println!(
                        "SEQUENCE case={} step={step} direction={direction:?} path={path} outcome={} residual={:e} backward={:e} disagreement={disagreement:e} external_error={:?}",
                        case.name,
                        if accepted {
                            "ACCEPTED"
                        } else {
                            "ORACLE_ACCURACY_FAILURE"
                        },
                        report.residual_inf,
                        report.backward_error,
                        accuracy.err()
                    );
                }
                let retained_failure = case.name.ends_with("scale-power2")
                    && matches!(direction, Direction::Transpose);
                counts.comparisons_match &= statuses[0] == statuses[1]
                    && statuses[0] != retained_failure
                    && disagreement <= 1e-10
                    && (left.backward_error - right.backward_error).abs() <= 1e-12;
            }
        }
    }
    Ok(counts)
}

/// Flat coordinate equations, assembled outside the sparse storage module.
#[derive(Clone)]
pub(crate) struct Equations {
    pub(crate) n: usize,
    pub(crate) entries: Vec<(usize, usize, f64)>,
}

impl Equations {
    pub(crate) fn input(&self) -> Result<SparseColumns, String> {
        let mut columns = vec![Vec::new(); self.n];
        for &(i, j, value) in &self.entries {
            columns[j].push((i, value));
        }
        let mut offsets = vec![0];
        let mut rows = Vec::new();
        let mut values = Vec::new();
        for column in &mut columns {
            column.sort_by_key(|&(i, _)| i);
            for &(i, v) in column.iter() {
                rows.push(i);
                values.push(v);
            }
            offsets.push(rows.len());
        }
        SparseColumns::from_csc(self.n, &offsets, &rows, &values)
    }

    pub(crate) fn multiply(&self, x: &Array1<f64>, direction: Direction) -> Array1<f64> {
        let mut result = Array1::zeros(self.n);
        for &(i, j, v) in &self.entries {
            match direction {
                Direction::Normal => result[i] += v * x[j],
                Direction::Transpose => result[j] += v * x[i],
            }
        }
        result
    }
}

fn larger(n: usize) -> Result<(), String> {
    let mut equations = Equations {
        n,
        entries: Vec::new(),
    };
    for j in 0..n {
        equations
            .entries
            .extend([(j, j, 4.), ((j + 1) % n, j, -0.25)]);
    }
    let start = std::time::Instant::now();
    let mut basis = RecoveringBasis::factor(
        equations.input()?,
        RecoveryPolicy {
            max_updates: 4,
            ..RecoveryPolicy::default()
        },
    )?;
    let factor_ns = start.elapsed().as_nanos();
    let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.5));
    for step in 0..=12 {
        if step > 0 {
            let k = step - 1;
            let p = 7 * k % n;
            let mut column = vec![(p, 5. + k as f64 / 16.), ((p + 3) % n, 0.5)];
            if k % 2 == 1 {
                column.push(((p + 7) % n, -0.125));
            }
            column.sort_by_key(|&(i, _)| i);
            let (rows, values): (Vec<_>, Vec<_>) = column.iter().copied().unzip();
            basis.replace_sparse_column(p, &rows, &values)?;
            equations.entries.retain(|&(_, j, _)| j != p);
            equations
                .entries
                .extend(column.iter().map(|&(i, v)| (i, p, v)));
        }
        let stats = basis.storage_stats();
        println!(
            "STORAGE n={} step={step} nnz={} basis_reserved_bytes={} eta_entries={} factor_wall_ns={factor_ns} refactor_attempts={}",
            stats.dimension,
            stats.nonzeros,
            stats.reserved_basis_bytes,
            stats.eta_entries,
            basis.diagnostics().attempts
        );
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = equations.multiply(&known, direction);
            let result = basis.solve(&rhs, direction)?;
            let residual = equations.multiply(&result.values, direction) - &rhs;
            let residual_inf = residual.iter().fold(0_f64, |m, v| m.max(v.abs()));
            let known_error = (&result.values - &known)
                .iter()
                .fold(0_f64, |m, v| m.max(v.abs()));
            if !known_error.is_finite()
                || known_error > 1e-10
                || !residual_inf.is_finite()
                || residual_inf > 1e-12
            {
                return Err(format!(
                    "larger case original equations failed: n={n} step={step} {direction:?} residual={residual_inf:e} known={known_error:e}"
                ));
            }
            println!(
                "LARGER n={n} step={step} direction={direction:?} outcome=ACCEPTED residual={residual_inf:e} known_error={known_error:e} backward={:e}",
                result.backward_error
            );
        }
    }
    Ok(())
}

pub fn run() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "EXPERIMENTAL basis-storage-v1 faer=0.24.4 f64 threads=1 target={}-{} backward_limit=1e-12 known_limit=1e-10",
        std::env::consts::ARCH,
        std::env::consts::OS
    );
    let sequences = sequences();
    let mut expectations = true;
    for n in [256, 1024, 2048] {
        if let Err(error) = larger(n) {
            expectations = false;
            println!("LARGER outcome=NUMERICAL_FAILURE error={error:?}");
        }
    }
    for case in crate::recovery_cases() {
        match csc(&case.initial) {
            Ok(input) => {
                expectations &= crate::run_recovery_case_with_storage(
                    case.name,
                    input,
                    case.initial,
                    case.policy,
                    case.steps,
                )
            }
            Err(error) => {
                expectations = false;
                println!("RECOVERY outcome=NUMERICAL_FAILURE error={error:?}");
            }
        }
    }
    match sequences {
        Ok(counts) => {
            expectations &= counts.comparisons_match;
            println!(
                "SUMMARY study=basis-storage-v1 sequence_requests={} oracle_accepted={} oracle_failures={} comparison_expectations={} larger_recovery_expectations={expectations} all_requests_accurate={}",
                counts.accepted + counts.failed,
                counts.accepted,
                counts.failed,
                counts.comparisons_match,
                counts.failed == 0
            );
            expectations && counts.failed == 0
        }
        Err(error) => {
            println!("SUMMARY outcome=NUMERICAL_FAILURE sequence_error={error:?}");
            false
        }
    }
}
