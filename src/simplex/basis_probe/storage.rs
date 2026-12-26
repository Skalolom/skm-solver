//! Storage adapters for the experimental basis-solve seam. Dense storage is
//! retained for historical comparisons; sparse storage owns only actual columns.

use super::{Direction, RecoveringBasis};
use faer::sparse::{SparseColMat, Triplet};
use ndarray::{Array1, Array2};

/// The two prototype representations share numerical updates and recovery.
/// This is not the future public LP model/import interface.
pub trait BasisStorage: Clone {
    fn nrows(&self) -> usize;
    fn ncols(&self) -> usize;
    fn validate(&self) -> Result<(), String>;
    fn factor_input(&self) -> Result<SparseColMat<usize, f64>, String>;
    /// Random access for rechecking an overflowing equation only.
    fn entry(&self, row: usize, column: usize) -> f64;
    /// Scale only the absolute row sums. Always check the original equations.
    fn residual_and_norm(
        &self,
        rhs: &Array1<f64>,
        values: &Array1<f64>,
        direction: Direction,
        norm_scale: f64,
    ) -> (Array1<f64>, f64);
    /// Called only after dimensions, finite values, and numerical checks pass.
    fn set_column(&mut self, position: usize, column: &Array1<f64>);
}

fn import(
    nrows: usize,
    ncols: usize,
    entries: &[Triplet<usize, usize, f64>],
) -> Result<SparseColMat<usize, f64>, String> {
    SparseColMat::try_new_from_triplets(nrows, ncols, entries)
        .map_err(|error| format!("sparse import failed: {error:?}"))
}

impl BasisStorage for Array2<f64> {
    fn entry(&self, row: usize, column: usize) -> f64 {
        self[(row, column)]
    }

    fn nrows(&self) -> usize {
        self.nrows()
    }
    fn ncols(&self) -> usize {
        self.ncols()
    }
    fn validate(&self) -> Result<(), String> {
        if self.nrows() == 0 || self.nrows() != self.ncols() {
            return Err("basis must be nonempty and square".into());
        }
        if self.iter().any(|v| !v.is_finite()) {
            return Err("basis contains nonfinite values".into());
        }
        Ok(())
    }
    fn factor_input(&self) -> Result<SparseColMat<usize, f64>, String> {
        let entries: Vec<_> = self
            .indexed_iter()
            .filter(|(_, v)| **v != 0.)
            .map(|((i, j), &v)| Triplet::new(i, j, v))
            .collect();
        import(self.nrows(), self.ncols(), &entries)
    }
    fn residual_and_norm(
        &self,
        rhs: &Array1<f64>,
        values: &Array1<f64>,
        direction: Direction,
        norm_scale: f64,
    ) -> (Array1<f64>, f64) {
        let matrix = match direction {
            Direction::Normal => self.view(),
            Direction::Transpose => self.t(),
        };
        let residual = &matrix.dot(values) - rhs;
        let norm = matrix
            .rows()
            .into_iter()
            .map(|row| row.iter().map(|v| v.abs() * norm_scale).sum::<f64>())
            .fold(0_f64, f64::max);
        (residual, norm)
    }
    fn set_column(&mut self, position: usize, column: &Array1<f64>) {
        self.column_mut(position).assign(column);
    }
}

/// Owned square sparse columns, each sorted strictly by row. Duplicate row
/// indices are rejected (including duplicates with zero values); explicit
/// zeros are discarded after validation. Empty columns are valid storage,
/// though they cannot form a usable basis. Caller buffers are always copied.
#[derive(Clone, Debug)]
pub struct SparseColumns {
    columns: Vec<Vec<(usize, f64)>>,
}

/// Owned column heap capacity, excluding allocator bookkeeping, LU factors,
/// transient import/candidate copies, dense work vectors, and eta payloads.
#[derive(Debug)]
pub struct SparseStorageStats {
    pub dimension: usize,
    pub nonzeros: usize,
    pub reserved_basis_bytes: usize,
    pub eta_entries: usize,
}

impl SparseColumns {
    pub(super) fn storage_stats(&self, eta_entries: usize) -> SparseStorageStats {
        SparseStorageStats {
            dimension: self.columns.len(),
            nonzeros: self.columns.iter().map(Vec::len).sum(),
            reserved_basis_bytes: self.columns.capacity() * size_of::<Vec<(usize, f64)>>()
                + self
                    .columns
                    .iter()
                    .map(|c| c.capacity() * size_of::<(usize, f64)>())
                    .sum::<usize>(),
            eta_entries,
        }
    }
    /// Read-only original coefficient bits, including for experiment recorders.
    pub(crate) fn entries(&self) -> impl Iterator<Item = (usize, usize, f64)> + '_ {
        self.columns
            .iter()
            .enumerate()
            .flat_map(|(j, column)| column.iter().map(move |&(i, v)| (i, j, v)))
    }

    pub(super) fn try_map_values(
        &self,
        mut map: impl FnMut(usize, usize, f64) -> Result<f64, String>,
    ) -> Result<Self, String> {
        let mut result = self.clone();
        for (j, column) in result.columns.iter_mut().enumerate() {
            for (i, value) in column {
                *value = map(*i, j, *value)?;
                if !value.is_finite() || *value == 0. {
                    return Err("sparse coefficient transformation lost a finite nonzero".into());
                }
            }
        }
        Ok(result)
    }
    pub fn from_csc(
        n: usize,
        offsets: &[usize],
        rows: &[usize],
        values: &[f64],
    ) -> Result<Self, String> {
        if n == 0
            || n.checked_add(1) != Some(offsets.len())
            || rows.len() != values.len()
            || offsets.first() != Some(&0)
            || offsets.last() != Some(&rows.len())
            || offsets
                .windows(2)
                .any(|pair| pair[0] > pair[1] || pair[1] > rows.len())
        {
            return Err("invalid square CSC dimensions, offsets, or entry counts".into());
        }
        let mut columns = Vec::with_capacity(n);
        for j in 0..n {
            let range = offsets[j]..offsets[j + 1];
            let indices = &rows[range.clone()];
            if indices.iter().any(|&i| i >= n)
                || indices.windows(2).any(|p| p[0] >= p[1])
                || values[range.clone()].iter().any(|v| !v.is_finite())
            {
                return Err("CSC columns require finite values and strictly increasing in-range row indices; duplicates are rejected".into());
            }
            columns.push(
                indices
                    .iter()
                    .zip(&values[range])
                    .filter(|(_, v)| **v != 0.)
                    .map(|(&i, &v)| (i, v))
                    .collect(),
            );
        }
        Ok(Self { columns })
    }

    pub(super) fn replacement(
        &self,
        position: usize,
        rows: &[usize],
        values: &[f64],
    ) -> Result<Array1<f64>, String> {
        if position >= self.columns.len()
            || rows.len() != values.len()
            || rows.iter().any(|&i| i >= self.columns.len())
            || rows.windows(2).any(|p| p[0] >= p[1])
            || values.iter().any(|v| !v.is_finite())
        {
            return Err("sparse replacement requires a valid position, matching finite entries, and strictly increasing in-range rows".into());
        }
        let mut column = Array1::zeros(self.columns.len());
        for (&i, &value) in rows.iter().zip(values) {
            column[i] = value;
        }
        Ok(column)
    }
}

impl RecoveringBasis<SparseColumns> {
    pub fn storage_stats(&self) -> SparseStorageStats {
        self.basis
            .matrix
            .storage_stats(self.basis.updates.iter().map(|eta| eta.column.len()).sum())
    }

    /// The input is an actual column, never an already transformed eta column.
    pub fn replace_sparse_column(
        &mut self,
        position: usize,
        rows: &[usize],
        values: &[f64],
    ) -> Result<(), String> {
        self.begin_operation();
        let column = self.basis.matrix.replacement(position, rows, values)?;
        self.replace_column(position, &column)
    }
}

impl BasisStorage for SparseColumns {
    fn entry(&self, row: usize, column: usize) -> f64 {
        let entries = &self.columns[column];
        entries
            .binary_search_by_key(&row, |&(i, _)| i)
            .map_or(0., |k| entries[k].1)
    }

    fn nrows(&self) -> usize {
        self.columns.len()
    }
    fn ncols(&self) -> usize {
        self.columns.len()
    }
    fn validate(&self) -> Result<(), String> {
        Ok(())
    } // Constructor/private fields maintain invariants.
    fn factor_input(&self) -> Result<SparseColMat<usize, f64>, String> {
        let entries: Vec<_> = self
            .columns
            .iter()
            .enumerate()
            .flat_map(|(j, column)| column.iter().map(move |&(i, v)| Triplet::new(i, j, v)))
            .collect();
        import(self.nrows(), self.ncols(), &entries)
    }
    fn residual_and_norm(
        &self,
        rhs: &Array1<f64>,
        values: &Array1<f64>,
        direction: Direction,
        norm_scale: f64,
    ) -> (Array1<f64>, f64) {
        let mut product = Array1::<f64>::zeros(self.nrows());
        let mut sums = Array1::<f64>::zeros(self.nrows());
        for (j, column) in self.columns.iter().enumerate() {
            for &(i, v) in column {
                let (out, input) = match direction {
                    Direction::Normal => (i, j),
                    Direction::Transpose => (j, i),
                };
                product[out] += v * values[input];
                sums[out] += v.abs() * norm_scale;
            }
        }
        (product - rhs, sums.iter().copied().fold(0_f64, f64::max))
    }
    fn set_column(&mut self, position: usize, column: &Array1<f64>) {
        self.columns[position] = column
            .iter()
            .enumerate()
            .filter(|(_, v)| **v != 0.)
            .map(|(i, &v)| (i, v))
            .collect();
    }
}
