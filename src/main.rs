mod simplex;

use crate::simplex::basis_probe::{BACKWARD_ERROR_LIMIT, Basis, Direction};
use crate::simplex::{SimplexResult, SimplexSolver};
use ndarray::{Array1, Array2, array};
use std::time::Instant;

const KNOWN_SOLUTION_ERROR_LIMIT: f64 = 1e-10;

fn main() {
    if std::env::args().nth(1).as_deref() == Some("--basis-probe") {
        if !run_basis_probe() {
            std::process::exit(1);
        }
        return;
    }

    // Maximize 3x + 2y  => Minimize -3x - 2y
    // Subject to:
    // x + y <= 4
    // x + 2y <= 6
    // x, y >= 0

    let c = array![-3.0, -2.0];
    let a = array![[1.0, 1.0], [1.0, 2.0]];
    let b = array![4.0, 6.0];

    let mut solver = SimplexSolver::new(c, a, b);
    let result = solver.solve();

    match result {
        SimplexResult::Optimal(val, x) => {
            println!("Optimal solution found!");
            println!("Objective value (minimized): {}", val);
            println!("Objective value (maximized): {}", -val);
            println!("Variable values: x = {}, y = {}", x[0], x[1]);
        }
        SimplexResult::Unbounded => println!("Problem is unbounded"),
        SimplexResult::Infeasible => println!("Problem is infeasible"),
    }
}

/// Runs deterministic correctness workloads and initial single-shot timings.
/// A failure is retained in the output and makes the command exit unsuccessfully.
fn run_basis_probe() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!("EXPERIMENTAL sparse basis probe; faer=0.24.4; f64; threads=1");
    println!(
        "target={}-{} debug_assertions={}",
        std::env::consts::ARCH,
        std::env::consts::OS,
        cfg!(debug_assertions)
    );
    match std::process::Command::new("rustc").arg("-Vv").output() {
        Ok(output) if output.status.success() => {
            print!("{}", String::from_utf8_lossy(&output.stdout))
        }
        _ => println!("rustc metadata unavailable; record the build toolchain separately"),
    }
    println!(
        "acceptance: backward_error <= {BACKWARD_ERROR_LIMIT:e}; known_solution_error <= {KNOWN_SOLUTION_ERROR_LIMIT:e}; all diagnostics finite"
    );
    println!(
        "timings are single-shot observations, excluding validation; no performance gate or backend-adoption verdict"
    );

    let mut passed = 0;
    let mut total = 0;
    let hand_checked = [
        (
            "identity-2",
            ndarray::array![[1., 0.], [0., 1.]],
            ndarray::array![1., -2.],
            ndarray::array![1., -2.],
            ndarray::array![1., -2.],
        ),
        (
            "permuted-3",
            ndarray::array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]],
            ndarray::array![-4., 9., 12.],
            ndarray::array![12., 17., 12.],
            ndarray::array![1., -2., 3.],
        ),
    ];
    for (name, matrix, normal_rhs, transpose_rhs, known) in hand_checked {
        total += 1;
        passed += usize::from(run_basis_case(
            name,
            matrix,
            normal_rhs,
            transpose_rhs,
            known,
        ));
    }
    for n in [16, 64, 128] {
        // Strict row diagonal dominance ensures nonsingularity. The cyclic
        // off-diagonals are nonsymmetric and require no random-number generator.
        let matrix = cyclic_basis(n);
        let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 - 3.));
        // These products use the original ndarray matrix, never faer factors.
        let normal_rhs = matrix.dot(&known);
        let transpose_rhs = matrix.t().dot(&known);
        total += 1;
        passed += usize::from(run_basis_case(
            &format!("cyclic-{n}"),
            matrix,
            normal_rhs,
            transpose_rhs,
            known,
        ));
    }
    total += 1;
    passed += usize::from(run_eta_sequence(
        "eta-permuted-3",
        array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]],
        vec![
            (0, array![1., 1., 4.]),
            (2, array![1., -2., 3.]),
            (0, array![2., 0., 1.]),
            (1, array![-1., 3., 2.]),
        ],
    ));
    for n in [16, 64, 128] {
        let initial = cyclic_basis(n);
        let replacements = [0, n - 1, 0, n / 2, n - 1, 1]
            .into_iter()
            .enumerate()
            .map(|(step, position)| {
                let mut column = Array1::zeros(n);
                column[position] = 4.5 + step as f64 / 10.;
                column[(position + 2) % n] = 0.25;
                column[(position + 5) % n] = -0.5;
                (position, column)
            })
            .collect();
        total += 1;
        passed += usize::from(run_eta_sequence(
            &format!("eta-cyclic-{n}"),
            initial,
            replacements,
        ));
    }
    println!("summary: {passed}/{total} cases passed (both solve directions required)");
    passed == total
}

fn cyclic_basis(n: usize) -> Array2<f64> {
    let mut matrix = Array2::zeros((n, n));
    for i in 0..n {
        matrix[[i, i]] = 4. + (i % 5) as f64 / 10.;
        matrix[[i, (i + 1) % n]] = -1.;
        matrix[[i, (i + 3) % n]] = 0.5;
    }
    matrix
}

/// The reference matrix is assembled directly from supplied columns, separately
/// from Basis's current matrix and its eta representation.
fn run_eta_sequence(
    name: &str,
    mut current: Array2<f64>,
    replacements: Vec<(usize, Array1<f64>)>,
) -> bool {
    let mut updated = match Basis::factor(current.clone()) {
        Ok(basis) => basis,
        Err(error) => {
            println!("case={name} status=FAIL initial_factor_error={error}");
            return false;
        }
    };
    let n = current.nrows();
    let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 - 3.));
    let mut passed = true;
    for (position, column) in replacements {
        let sparse_column: Vec<_> = column
            .indexed_iter()
            .filter(|(_, value)| **value != 0.)
            .map(|(row, &value)| (row, value))
            .collect();
        let start = Instant::now();
        if let Err(error) = updated.replace_column(position, &column) {
            println!(
                "case={name} updates={} position={position} column={sparse_column:?} status=FAIL replacement_attempt_ns={} error={error}; remaining sequence aborted",
                updated.update_count(),
                start.elapsed().as_nanos()
            );
            return false;
        }
        let replacement_ns = start.elapsed().as_nanos();
        current.column_mut(position).assign(&column);
        let nnz = current.iter().filter(|&&value| value != 0.).count();
        println!(
            "case={name} rows={n} cols={n} nnz={nnz} updates={} position={position} column={sparse_column:?} initial_factor_ns={} replacement_ns={replacement_ns}",
            updated.update_count(),
            updated.factorization_time.as_nanos()
        );
        let start = Instant::now();
        let fresh = Basis::factor(current.clone());
        if let Err(error) = &fresh {
            passed = false;
            println!(
                "case={name} updates={} path=fresh-lu status=FAIL factor_attempt_ns={} error={error}",
                updated.update_count(),
                start.elapsed().as_nanos()
            );
        }
        for direction in [Direction::Normal, Direction::Transpose] {
            let matrix = match direction {
                Direction::Normal => current.view(),
                Direction::Transpose => current.t(),
            };
            let rhs = matrix.dot(&known);
            let mut solutions = Vec::new();
            for (path, basis) in [("eta", Some(&updated)), ("fresh-lu", fresh.as_ref().ok())] {
                let Some(basis) = basis else { continue };
                let start = Instant::now();
                match basis.solve(&rhs, direction) {
                    Ok(report) => {
                        // Recompute all diagnostics outside the boundary under
                        // test. A fresh LU agreement alone is not the oracle.
                        let residual_inf = (&matrix.dot(&report.values) - &rhs)
                            .iter()
                            .fold(0_f64, |m, v| m.max(v.abs()));
                        let matrix_norm = matrix
                            .rows()
                            .into_iter()
                            .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
                            .fold(0_f64, f64::max);
                        let x_norm = report.values.iter().fold(0_f64, |m, v| m.max(v.abs()));
                        let rhs_norm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
                        let scale = matrix_norm * x_norm + rhs_norm;
                        let backward_error = if scale == 0. {
                            residual_inf
                        } else {
                            residual_inf / scale
                        };
                        let known_norm = known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                        let known_error = (&report.values - &known)
                            .iter()
                            .fold(0_f64, |m, v| m.max(v.abs()))
                            / known_norm;
                        let accurate = [residual_inf, scale, backward_error, known_error]
                            .iter()
                            .all(|v| v.is_finite())
                            && backward_error <= BACKWARD_ERROR_LIMIT
                            && known_error <= KNOWN_SOLUTION_ERROR_LIMIT;
                        passed &= accurate;
                        println!(
                            "case={name} updates={} direction={direction:?} path={path} status={} factor_ns={} solve_ns={} residual_inf={residual_inf:.6e} backward_error={backward_error:.6e} known_solution_error={known_error:.6e}",
                            updated.update_count(),
                            if accurate { "PASS" } else { "FAIL" },
                            basis.factorization_time.as_nanos(),
                            report.solve_time.as_nanos()
                        );
                        solutions.push(report.values);
                    }
                    Err(error) => {
                        passed = false;
                        println!(
                            "case={name} updates={} direction={direction:?} path={path} status=FAIL solve_attempt_ns={} error={error}",
                            updated.update_count(),
                            start.elapsed().as_nanos()
                        );
                    }
                }
            }
            if solutions.len() == 2 {
                let known_norm = known.iter().fold(1_f64, |m, v| m.max(v.abs()));
                let disagreement = (&solutions[0] - &solutions[1])
                    .iter()
                    .fold(0_f64, |m, v| m.max(v.abs()))
                    / known_norm;
                let agree = disagreement.is_finite() && disagreement <= KNOWN_SOLUTION_ERROR_LIMIT;
                passed &= agree;
                println!(
                    "case={name} updates={} direction={direction:?} comparison={} disagreement={disagreement:.6e}",
                    updated.update_count(),
                    if agree { "PASS" } else { "FAIL" }
                );
            } else {
                passed = false;
                println!(
                    "case={name} updates={} direction={direction:?} comparison=FAIL error=both_successful_paths_required",
                    updated.update_count()
                );
            }
        }
    }
    passed
}

fn run_basis_case(
    name: &str,
    matrix: Array2<f64>,
    normal_rhs: Array1<f64>,
    transpose_rhs: Array1<f64>,
    known: Array1<f64>,
) -> bool {
    let n = matrix.nrows();
    let nnz = matrix.iter().filter(|&&v| v != 0.).count();
    let factor_start = Instant::now();
    let basis = match Basis::factor(matrix) {
        Ok(basis) => basis,
        Err(error) => {
            for direction in [Direction::Normal, Direction::Transpose] {
                println!(
                    "case={name} rows={n} cols={n} nnz={nnz} direction={direction:?} status=FAIL factor_attempt_ns={} error={error}",
                    factor_start.elapsed().as_nanos()
                );
            }
            return false;
        }
    };
    let known_norm = known.iter().fold(0_f64, |m, v| m.max(v.abs())).max(1.);
    let mut passed = true;
    for (direction, rhs) in [
        (Direction::Normal, normal_rhs),
        (Direction::Transpose, transpose_rhs),
    ] {
        let solve_start = Instant::now();
        match basis.solve(&rhs, direction) {
            Ok(report) => {
                let known_error = (&report.values - &known)
                    .iter()
                    .fold(0_f64, |m, v| m.max(v.abs()))
                    / known_norm;
                let accurate = known_error.is_finite() && known_error <= KNOWN_SOLUTION_ERROR_LIMIT;
                passed &= accurate;
                println!(
                    "case={name} rows={n} cols={n} nnz={nnz} direction={direction:?} status={} factor_ns={} solve_ns={} residual_inf={:.6e} backward_error={:.6e} known_solution_error={known_error:.6e}",
                    if accurate { "PASS" } else { "FAIL" },
                    basis.factorization_time.as_nanos(),
                    report.solve_time.as_nanos(),
                    report.residual_inf,
                    report.backward_error
                );
            }
            Err(error) => {
                passed = false;
                println!(
                    "case={name} rows={n} cols={n} nnz={nnz} direction={direction:?} status=FAIL factor_ns={} solve_attempt_ns={} error={error}",
                    basis.factorization_time.as_nanos(),
                    solve_start.elapsed().as_nanos()
                );
            }
        }
    }
    passed
}
