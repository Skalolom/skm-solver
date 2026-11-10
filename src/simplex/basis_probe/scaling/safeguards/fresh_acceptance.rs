//! Bounded proof search shared by fresh checkpoints and the selected lifecycle.
use super::online_study::{Comparison, OnlineAssessment, assess, comparison_ready, readiness};
use super::recovery_study::{DiagnosticTrial, run_trial};
use super::*;

pub(crate) struct FreshProof {
    /// Ordered row i is original row row_order[i]; columns never move.
    pub row_order: Vec<usize>,
    pub scaling: Scaling,
    matrix: SparseColumns,
}

#[derive(Default)]
pub(crate) struct ProofWork {
    pub orderings: usize,
    pub checks: usize,
    pub passes: usize,
}

pub(crate) struct FreshTrial {
    pub baseline: Result<(), String>,
    pub proof: Result<FreshProof, String>,
    pub work: ProofWork,
    pub refinement: DiagnosticTrial,
    /// Values, witnesses and all returned bounds use original coordinates.
    pub assessment: Result<OnlineAssessment, String>,
    pub proof_time: Duration,
    pub checking_time: Duration,
    pub total_time: Duration,
}

fn permute(values: &Array1<f64>, order: &[usize]) -> Array1<f64> {
    Array1::from_iter(order.iter().map(|&i| values[i]))
}

fn unpermute(values: &Array1<f64>, order: &[usize]) -> Array1<f64> {
    let mut original = Array1::zeros(values.len());
    for (i, &row) in order.iter().enumerate() {
        original[row] = values[i];
    }
    original
}

fn ordered(matrix: &SparseColumns, order: &[usize]) -> Result<SparseColumns, String> {
    let n = order.len();
    let mut inverse = vec![0; n];
    for (i, &row) in order.iter().enumerate() {
        inverse[row] = i;
    }
    let mut columns = vec![Vec::new(); n];
    for (i, j, value) in matrix.entries() {
        columns[j].push((inverse[i], value));
    }
    let mut offsets = vec![0];
    let mut rows = Vec::new();
    let mut values = Vec::new();
    for column in &mut columns {
        column.sort_unstable_by_key(|&(i, _)| i);
        for &(i, value) in column.iter() {
            rows.push(i);
            values.push(value);
        }
        offsets.push(rows.len());
    }
    SparseColumns::from_csc(n, &offsets, &rows, &values)
}

/// One greedy column pass, no matching search/backtracking. Ties retain the
/// first (smallest) original row. Failure only limits availability.
fn row_order(matrix: &SparseColumns) -> Result<Vec<usize>, String> {
    let n = matrix.nrows();
    let mut used = vec![false; n];
    let mut order = vec![usize::MAX; n];
    let mut best = 0.;
    let mut column = 0;
    for (i, j, value) in matrix.entries() {
        if j != column {
            if order[column] == usize::MAX {
                return Err("greedy row ordering has an unmatched column".into());
            }
            used[order[column]] = true;
            column = j;
            best = 0.;
        }
        if !used[i] && value.abs() > best {
            order[j] = i;
            best = value.abs();
        }
    }
    if order.contains(&usize::MAX) {
        return Err("greedy row ordering has an unmatched column".into());
    }
    Ok(order)
}

/// A fixed 32-pass search proposes weights; it never proves anything by
/// convergence. Only comparison_ready's outward-rounded check can accept them.
fn weights(
    matrix: &SparseColumns,
    seed: &Array1<f64>,
    direction: Direction,
    work: &mut ProofWork,
) -> Result<Array1<f64>, String> {
    let mut weights = seed.clone();
    let mut diagonal = Array1::<f64>::zeros(seed.len());
    for (i, j, value) in matrix.entries() {
        if i == j {
            diagonal[i] = value.abs();
        }
    }
    for pass in 0..=32 {
        work.checks += 1;
        if comparison_ready(matrix, &weights, direction).is_ok() {
            return Ok(weights);
        }
        if pass == 32 || diagonal.iter().any(|&v| v == 0.) {
            break;
        }
        let mut next = seed.clone();
        for (i, j, value) in matrix.entries() {
            let (out, input) = match direction {
                Direction::Normal => (i, j),
                Direction::Transpose => (j, i),
            };
            if out != input {
                next[out] += (value.abs() / diagonal[out]) * weights[input];
            }
        }
        work.passes += 1;
        if next.iter().any(|&v| !v.is_finite() || v <= 0.) {
            break;
        }
        weights = next;
    }
    Err("bounded positive-weight search found no sufficient comparison proof".into())
}

fn proof_scaling(
    matrix: &SparseColumns,
    seed: &Scaling,
    work: &mut ProofWork,
) -> Result<Scaling, String> {
    let columns = weights(matrix, &seed.columns, Direction::Normal, work)?;
    let rows = weights(matrix, &seed.rows, Direction::Transpose, work)?;
    Scaling::new(rows, columns)
}

pub(super) fn proof(
    matrix: &SparseColumns,
    scaling: &Scaling,
    work: &mut ProofWork,
) -> Result<FreshProof, String> {
    if matrix.nrows() != scaling.rows.len() {
        return Err("proof scaling dimension does not match basis".into());
    }
    work.orderings += 1;
    if let Ok(found) = proof_scaling(matrix, scaling, work) {
        return Ok(FreshProof {
            row_order: (0..matrix.nrows()).collect(),
            scaling: found,
            matrix: matrix.clone(),
        });
    }
    let order = row_order(matrix)?;
    let matrix = ordered(matrix, &order)?;
    let scaling = Scaling::new(permute(&scaling.rows, &order), scaling.columns.clone())?;
    work.orderings += 1;
    let scaling = proof_scaling(&matrix, &scaling, work)?;
    Ok(FreshProof {
        row_order: order,
        scaling,
        matrix,
    })
}

impl FreshProof {
    pub(super) fn assess(
        &self,
        rhs: &Array1<f64>,
        candidate: &Array1<f64>,
        witness: &Array1<f64>,
        direction: Direction,
        rhs_uncertainty: Option<&Array1<f64>>,
    ) -> Result<OnlineAssessment, String> {
        let (rhs, candidate, witness, delta) = match direction {
            Direction::Normal => (
                permute(rhs, &self.row_order),
                candidate.clone(),
                witness.clone(),
                rhs_uncertainty.map(|v| permute(v, &self.row_order)),
            ),
            Direction::Transpose => (
                rhs.clone(),
                permute(candidate, &self.row_order),
                permute(witness, &self.row_order),
                rhs_uncertainty.cloned(),
            ),
        };
        let mut assessment = assess(
            &self.matrix,
            &self.scaling,
            &rhs,
            &candidate,
            &witness,
            direction,
            delta.as_ref(),
        )?;
        if matches!(direction, Direction::Transpose) {
            assessment.absolute_error = unpermute(&assessment.absolute_error, &self.row_order);
            assessment.weights = unpermute(&assessment.weights, &self.row_order);
            assessment.input_variation = assessment
                .input_variation
                .map(|v| unpermute(&v, &self.row_order));
        }
        Ok(assessment)
    }
}

/// Apply a proof's inverse enclosure in the caller's original coordinates.
/// The same comparison object serves both input-envelope applications.
pub(super) struct OriginalComparison<'a> {
    comparison: Comparison,
    order: Option<&'a [usize]>,
    direction: Direction,
}

impl<'a> OriginalComparison<'a> {
    pub(super) fn new(
        original: &SparseColumns,
        weights: &Array1<f64>,
        direction: Direction,
        proof: Option<&'a FreshProof>,
    ) -> Result<Self, String> {
        let (comparison, order) = if let Some(proof) = proof {
            let weights = match direction {
                Direction::Normal => &proof.scaling.columns,
                Direction::Transpose => &proof.scaling.rows,
            };
            (
                Comparison::new(&proof.matrix, weights, direction)?,
                Some(proof.row_order.as_slice()),
            )
        } else {
            (Comparison::new(original, weights, direction)?, None)
        };
        Ok(Self {
            comparison,
            order,
            direction,
        })
    }

    pub(super) fn inverse_bound(&self, rhs: &Array1<f64>) -> Result<Array1<f64>, String> {
        let rhs = if matches!(self.direction, Direction::Normal) {
            self.order.map_or_else(|| rhs.clone(), |p| permute(rhs, p))
        } else {
            rhs.clone()
        };
        let bound = self.comparison.inverse_bound(&rhs)?;
        Ok(if matches!(self.direction, Direction::Transpose) {
            self.order
                .map_or_else(|| bound.clone(), |p| unpermute(&bound, p))
        } else {
            bound
        })
    }
}

/// Candidate generation uses the supplied system and fixed numerical scaling.
/// Only the sufficient proof is reordered; no LU ordering or solve RHS changes.
pub(crate) fn fresh_trial(
    original: SparseColumns,
    scaling: Scaling,
    rhs: &Array1<f64>,
    direction: Direction,
    max_corrections: usize,
    rhs_uncertainty: Option<&Array1<f64>>,
) -> FreshTrial {
    let start = Instant::now();
    let mut work = ProofWork::default();
    let proof_start = Instant::now();
    let valid = original.nrows() == scaling.rows.len()
        && rhs.len() == original.nrows()
        && rhs.iter().all(|v| v.is_finite())
        && max_corrections <= 3
        && rhs_uncertainty
            .is_none_or(|v| v.len() == rhs.len() && v.iter().all(|&x| x.is_finite() && x >= 0.));
    let baseline = if valid {
        readiness(&original, &scaling)
    } else {
        Err("invalid fresh-checkpoint controls".into())
    };
    let proof = if valid {
        proof(&original, &scaling, &mut work)
    } else {
        Err("invalid fresh-checkpoint controls".into())
    };
    let proof_time = proof_start.elapsed();
    let refinement = run_trial(original, scaling, rhs, direction, max_corrections, true);
    let checking_start = Instant::now();
    let assessment = (|| {
        let proof = proof.as_ref().map_err(Clone::clone)?;
        let candidate = refinement
            .candidate
            .as_ref()
            .ok_or("no backward-valid candidate")?;
        let zero = Array1::zeros(rhs.len());
        let witness = refinement.witness.as_ref().unwrap_or(&zero);
        proof.assess(rhs, candidate, witness, direction, rhs_uncertainty)
    })();
    FreshTrial {
        baseline,
        proof,
        work,
        refinement,
        assessment,
        proof_time,
        checking_time: checking_start.elapsed(),
        total_time: start.elapsed(),
    }
}
