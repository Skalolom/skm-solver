use ndarray::{Array1, Array2};

pub mod basis_probe;

#[derive(Debug, PartialEq)]
pub enum SimplexResult {
    Optimal(f64, Array1<f64>),
    Unbounded,
    Infeasible,
}

/// A simple implementation of the Simplex algorithm.
///
/// Minimizes c^T * x
/// subject to A * x <= b, x >= 0
///
/// This implementation uses a standard tableau approach.
/// Note: this solver assumes b >= 0 to ensure that slack variables
/// provide an initial basic feasible solution.
pub struct SimplexSolver {
    tableau: Array2<f64>,
    num_vars: usize,
    num_constraints: usize,
    basis: Vec<usize>,
}

impl SimplexSolver {
    pub fn new(c: Array1<f64>, a: Array2<f64>, b: Array1<f64>) -> Self {
        let num_vars = c.len();
        let num_constraints = b.len();

        // Tableau layout:
        // [ A | I | b ]  <- constraints (num_constraints rows)
        // [ c | 0 | 0 ]  <- objective (1 row)
        // Size: (num_constraints + 1) x (num_vars + num_constraints + 1)

        let mut tableau = Array2::zeros((num_constraints + 1, num_vars + num_constraints + 1));

        // Fill A
        for i in 0..num_constraints {
            for j in 0..num_vars {
                tableau[[i, j]] = a[[i, j]];
            }
        }

        // Fill slack variables (I)
        for i in 0..num_constraints {
            tableau[[i, num_vars + i]] = 1.0;
        }

        // Fill b
        for i in 0..num_constraints {
            tableau[[i, num_vars + num_constraints]] = b[i];
        }

        // Fill objective (minimization: c^T * x)
        for j in 0..num_vars {
            tableau[[num_constraints, j]] = c[j];
        }

        let basis = (num_vars..num_vars + num_constraints).collect();

        SimplexSolver {
            tableau,
            num_vars,
            num_constraints,
            basis,
        }
    }

    pub fn solve(&mut self) -> SimplexResult {
        loop {
            // Find pivot column (most negative value in the objective row)
            let obj_row = self.num_constraints;
            let mut pivot_col = None;
            let mut min_val = -1e-9; // Small epsilon for numerical stability

            for j in 0..(self.num_vars + self.num_constraints) {
                if self.tableau[[obj_row, j]] < min_val {
                    min_val = self.tableau[[obj_row, j]];
                    pivot_col = Some(j);
                }
            }

            let Some(j_pivot) = pivot_col else {
                // No more negative values, optimal solution found
                let optimal_value = -self.tableau[[obj_row, self.num_vars + self.num_constraints]];
                let mut x = Array1::zeros(self.num_vars);
                for (i, &var_idx) in self.basis.iter().enumerate() {
                    if var_idx < self.num_vars {
                        x[var_idx] = self.tableau[[i, self.num_vars + self.num_constraints]];
                    }
                }
                return SimplexResult::Optimal(optimal_value, x);
            };

            // Find pivot row (minimum positive ratio)
            let mut pivot_row = None;
            let mut min_ratio = f64::INFINITY;

            for i in 0..self.num_constraints {
                let a_ij = self.tableau[[i, j_pivot]];
                if a_ij > 1e-9 {
                    let ratio = self.tableau[[i, self.num_vars + self.num_constraints]] / a_ij;
                    if ratio < min_ratio {
                        min_ratio = ratio;
                        pivot_row = Some(i);
                    }
                }
            }

            let Some(i_pivot) = pivot_row else {
                return SimplexResult::Unbounded;
            };

            // Pivot
            self.pivot(i_pivot, j_pivot);
            self.basis[i_pivot] = j_pivot;
        }
    }

    fn pivot(&mut self, row: usize, col: usize) {
        let pivot_val = self.tableau[[row, col]];

        // Normalize pivot row
        for j in 0..self.tableau.ncols() {
            self.tableau[[row, j]] /= pivot_val;
        }

        // Eliminate other rows
        for i in 0..self.tableau.nrows() {
            if i != row {
                let factor = self.tableau[[i, col]];
                for j in 0..self.tableau.ncols() {
                    let val = self.tableau[[row, j]];
                    self.tableau[[i, j]] -= factor * val;
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use ndarray::array;

    #[test]
    fn test_basis_single_column_replacement_normal_solve() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        basis.replace_column(0, &array![4., 2.]).unwrap();
        // The actual current basis is [[4, 1], [2, 3]].
        let report = basis.solve(&array![2., -4.], Direction::Normal).unwrap();
        assert!(
            (&report.values - &array![1., -2.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_column_replacement_transpose_solve() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        basis.replace_column(0, &array![4., 2.]).unwrap();
        let report = basis.solve(&array![0., -5.], Direction::Transpose).unwrap();
        assert!(
            (&report.values - &array![1., -2.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_multiple_replacements_match_actual_columns_and_fresh_lu() {
        use super::basis_probe::{Basis, Direction};

        let mut current = array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]];
        let mut updated = Basis::factor(current.clone()).unwrap();
        // Determinants after each replacement: -3, -7, 16, 25.
        // The first two etas do not commute; position 0 is changed twice.
        for (step, (position, column)) in [
            (0, array![1., 1., 4.]),
            (2, array![1., -2., 3.]),
            (0, array![2., 0., 1.]),
            (1, array![-1., 3., 2.]),
        ]
        .into_iter()
        .enumerate()
        {
            updated.replace_column(position, &column).unwrap();
            current.column_mut(position).assign(&column);
            assert_eq!(updated.update_count(), step + 1);
            let fresh = Basis::factor(current.clone()).unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                let matrix = match direction {
                    Direction::Normal => current.view(),
                    Direction::Transpose => current.t(),
                };
                for known in [array![1., -2., 3.], array![-3., 1., 2.], array![0., 0., 0.]] {
                    // Independent equations from actual replacement columns,
                    // never reconstructed from the eta representation.
                    let rhs = matrix.dot(&known);
                    let report = updated.solve(&rhs, direction).unwrap();
                    let reference = fresh.solve(&rhs, direction).unwrap();
                    for result in [&report, &reference] {
                        assert!((&result.values - &known).iter().all(|v| v.abs() < 1e-10));
                        let residual = &matrix.dot(&result.values) - &rhs;
                        assert!(residual.iter().all(|v| v.is_finite() && v.abs() < 1e-10));
                        assert!(result.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
                    }
                    assert!(
                        (&report.values - &reference.values)
                            .iter()
                            .all(|v| v.abs() < 1e-10)
                    );
                }
            }
        }
    }

    #[test]
    fn test_basis_rejects_unusable_replacements_without_changing_current_basis() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        basis.replace_column(0, &array![4., 2.]).unwrap();
        for column in [array![0., 0.], array![1e-14, 1.]] {
            // Isolate zero and deliberately tiny relative pivots.
            let mut identity = Basis::factor(Array2::eye(2)).unwrap();
            assert!(
                identity
                    .replace_column(0, &column)
                    .unwrap_err()
                    .contains("unusable replacement pivot")
            );
        }
        assert!(
            basis
                .replace_column(0, &array![1., 3.])
                .unwrap_err()
                .contains("unusable replacement pivot")
        );
        for (position, column) in [
            (2, array![1., 2.]),
            (0, array![1.]),
            (0, array![f64::NAN, 2.]),
            (1, array![1., f64::INFINITY]),
            (0, array![1e308, -1e308]),
        ] {
            assert!(basis.replace_column(position, &column).is_err());
        }
        assert_eq!(basis.update_count(), 1);
        for (direction, rhs) in [
            (Direction::Normal, array![2., -4.]),
            (Direction::Transpose, array![0., -5.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert!(
                (&report.values - &array![1., -2.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
        }
    }

    #[test]
    fn test_basis_replacement_handles_negative_pivots_and_reports_overflow() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2.]]).unwrap();
        basis.replace_column(0, &array![-4.]).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![8.], direction).unwrap();
            assert!((report.values[0] + 2.).abs() < 1e-10);
        }

        let mut tiny = Basis::factor(array![[1.]]).unwrap();
        assert!(
            tiny.replace_column(0, &array![1e-320])
                .unwrap_err()
                .contains("unusable replacement pivot")
        );
        tiny.replace_column(0, &array![1e-308]).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            assert!(
                tiny.solve(&array![1e308], direction)
                    .err()
                    .expect("overflow must fail")
                    .contains("nonfinite")
            );
        }
    }

    #[test]
    fn test_basis_normal_solve_with_required_permutation() {
        use super::basis_probe::{Basis, Direction};

        // A zero diagonal forces a nontrivial permutation for LU.
        // The literal right-hand side is B * [1, -2, 3].
        let basis = Basis::factor(array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]])
            .expect("nonsingular basis");
        let report = basis
            .solve(&array![-4., 9., 12.], Direction::Normal)
            .unwrap();
        for (actual, expected) in report.values.iter().zip([1., -2., 3.]) {
            assert!((actual - expected).abs() < 1e-10);
        }
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_transpose_solve_with_required_permutation() {
        use super::basis_probe::{Basis, Direction};

        let basis = Basis::factor(array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]]).unwrap();
        // B^T * [1, -2, 3], not B * [1, -2, 3].
        let report = basis
            .solve(&array![12., 17., 12.], Direction::Transpose)
            .unwrap();
        for (actual, expected) in report.values.iter().zip([1., -2., 3.]) {
            assert!((actual - expected).abs() < 1e-10);
        }
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_rejects_invalid_inputs() {
        use super::basis_probe::{Basis, Direction};

        assert!(Basis::factor(Array2::zeros((0, 0))).is_err());
        assert!(Basis::factor(Array2::zeros((2, 3))).is_err());
        assert!(Basis::factor(array![[f64::NAN]]).is_err());
        assert!(Basis::factor(array![[f64::INFINITY]]).is_err());
        let basis = Basis::factor(array![[2.]]).unwrap();
        assert!(basis.solve(&array![1., 2.], Direction::Normal).is_err());
        assert!(basis.solve(&array![f64::NAN], Direction::Normal).is_err());
        assert!(
            basis
                .solve(&array![f64::INFINITY], Direction::Transpose)
                .is_err()
        );
    }

    #[test]
    fn test_basis_reports_nonfinite_solution_as_failure() {
        use super::basis_probe::{Basis, Direction};

        let basis = Basis::factor(array![[1e-308]]).unwrap();
        assert!(basis.solve(&array![1e308], Direction::Normal).is_err());
    }

    #[test]
    fn test_basis_reports_singular_system_as_failure() {
        use super::basis_probe::{Basis, Direction};

        // Accept either a factorization error or a checked solve error.
        // A basis-operation failure is not an LP infeasibility claim.
        for matrix in [array![[1., 0.], [0., 0.]], array![[1., 2.], [2., 4.]]] {
            if let Ok(basis) = Basis::factor(matrix) {
                assert!(basis.solve(&array![0., 1.], Direction::Normal).is_err());
            }
        }
    }

    #[test]
    fn test_basis_reuses_factorization_for_distinct_and_zero_rhs() {
        use super::basis_probe::{Basis, Direction};

        let basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        for (rhs, direction, expected) in [
            (array![4., 6.], Direction::Normal, array![1., 2.]),
            (array![-2., 5.], Direction::Transpose, array![-1., 2.]),
            (array![0., 0.], Direction::Normal, array![0., 0.]),
            (array![0., 0.], Direction::Transpose, array![0., 0.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert!((&report.values - &expected).iter().all(|v| v.abs() < 1e-10));
            assert!(report.backward_error.is_finite());
            assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
        }
    }

    #[test]
    fn test_simple_maximization() {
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

        if let SimplexResult::Optimal(val, x) = result {
            // Max value should be 12 at x=4, y=0 or similar.
            // Wait, 3(4) + 2(0) = 12.
            // 3(2) + 2(2) = 6 + 4 = 10.
            // So x=4, y=0 is better.
            // Our solver returns the objective value of the minimization problem (-12)
            assert!((val + 12.0).abs() < 1e-9);
            assert!((x[0] - 4.0).abs() < 1e-9);
            assert!((x[1] - 0.0).abs() < 1e-9);
        } else {
            panic!("Expected optimal result, got {:?}", result);
        }
    }

    #[test]
    fn test_unbounded() {
        // Maximize x + y  => Minimize -x - y
        // Subject to:
        // x - y <= 1
        // x, y >= 0
        // (y can grow indefinitely, making objective arbitrarily large)

        let c = array![-1.0, -1.0];
        let a = array![[1.0, -1.0]];
        let b = array![1.0];

        let mut solver = SimplexSolver::new(c, a, b);
        let result = solver.solve();

        assert_eq!(result, SimplexResult::Unbounded);
    }
}
