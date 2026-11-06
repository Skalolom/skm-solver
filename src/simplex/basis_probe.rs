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

/// Owns an original dense reference matrix and a sparse LU factorization.
/// The dense reference is a small-prototype validation oracle, not the intended
/// production model representation. Re-factor a new Basis to replace it for now.
pub struct Basis {
    matrix: Array2<f64>,
    lu: Lu<usize, f64>,
    pub factorization_time: Duration,
}

impl Basis {
    pub fn factor(matrix: Array2<f64>) -> Result<Self, String> {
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
            factorization_time,
        })
    }

    pub fn solve(&self, rhs: &Array1<f64>, direction: Direction) -> Result<SolveReport, String> {
        if rhs.len() != self.matrix.nrows() || rhs.iter().any(|v| !v.is_finite()) {
            return Err("right-hand side must have the basis dimension and finite values".into());
        }
        let rhs_mat = Mat::from_fn(rhs.len(), 1, |i, _| rhs[i]);
        let start = Instant::now();
        let solution = match direction {
            Direction::Normal => self.lu.solve(&rhs_mat),
            Direction::Transpose => self.lu.solve_transpose(&rhs_mat),
        };
        let solve_time = start.elapsed();
        let values = Array1::from_iter((0..rhs.len()).map(|i| solution[(i, 0)]));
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
        if backward_error > BACKWARD_ERROR_LIMIT {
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
