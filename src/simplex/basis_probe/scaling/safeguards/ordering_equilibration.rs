//! ordered-equilibrated-energy-v1: two bounded proof proposals, no new solves.
use super::{Certificate, Interval, dependency_controlled};
use crate::simplex::basis_probe::scaling::safeguards::online_study::{div_up, finite};
use crate::simplex::basis_probe::{
    Direction,
    storage::{BasisStorage, SparseColumns},
};
use ndarray::Array1;
use std::time::Instant;

pub(crate) struct Budget {
    pub terms: usize,
    pub term_limit: usize,
    pub fill_limit: usize,
    pub heap_limit: usize,
    pub attempts: usize,
    dimension: usize,
    reservation: usize,
    required_heap: usize,
    required_fill: usize,
    pub transform_ns: u128,
    pub proof_ns: u128,
    pub check_ns: u128,
}
impl Budget {
    pub fn new(a: &SparseColumns) -> Result<Self, String> {
        let n = a.nrows();
        // storage_stats scans column metadata only; no coefficient scan/allocation.
        let initial = n.checked_mul(3).ok_or("ordering metadata overflow")?;
        let m = a.storage_stats(0).nonzeros;
        let proof = m
            .checked_mul((usize::BITS as usize - m.leading_zeros() as usize) + 16)
            .and_then(|v| v.checked_add(n.checked_mul(24)?))
            .and_then(|v| v.checked_add(64))
            .ok_or("ordering proof bound overflow")?;
        let per = proof
            .checked_add(m.checked_mul(32).ok_or("ordering work overflow")?)
            .and_then(|v| v.checked_add(n.checked_mul(80)?))
            .ok_or("ordering work overflow")?;
        let term_limit = per
            .checked_mul(2)
            .and_then(|v| v.checked_add(initial))
            .ok_or("ordering work overflow")?;
        let heap_limit = m
            .checked_mul(128)
            .and_then(|v| v.checked_add(n.checked_mul(512)?))
            .and_then(|v| v.checked_add(64))
            .filter(|&v| v <= isize::MAX as usize)
            .ok_or("ordering storage overflow")?;
        Ok(Self {
            terms: initial,
            term_limit,
            fill_limit: m,
            heap_limit,
            attempts: 0,
            dimension: n,
            reservation: per,
            required_heap: heap_limit,
            required_fill: m,
            transform_ns: 0,
            proof_ns: 0,
            check_ns: 0,
        })
    }
    fn reserve(&mut self, terms: usize, fill: usize, bytes: usize) -> Result<(), String> {
        if self.attempts >= 2
            || terms > self.term_limit.saturating_sub(self.terms)
            || fill > self.fill_limit
            || bytes > self.heap_limit
        {
            return Err("ordering work/fill/storage budget".into());
        }
        self.terms += terms;
        self.attempts += 1;
        Ok(())
    }
}

pub(crate) struct Proposal {
    pub permutation: Vec<usize>, // new column -> supplied column; rows stay supplied
    pub rows: Vec<f64>,
    pub columns: Vec<f64>, // supplied-column indexed
    pub certificate: Certificate,
    pub alpha: f64,
    pub fill: usize,
}
fn power(maximum: f64) -> f64 {
    if maximum == 0. {
        return 1.;
    }
    // Bounded normal power-of-two factors; subnormal maxima use the lower clamp.
    let exponent = ((maximum.to_bits() >> 52) & 2047) as i32 - 1023;
    2_f64.powi(-exponent.clamp(-512, 512))
}
fn exact(v: f64, scale: f64) -> Result<f64, String> {
    let y = v * scale;
    if !y.is_finite() || (v != 0. && (y == 0. || y / scale != v)) {
        return Err("unsafe/lossy proof transformation".into());
    }
    Ok(y)
}
#[allow(clippy::too_many_arguments)]
pub(crate) fn certify(
    a: &SparseColumns,
    b: &Array1<f64>,
    x: &Array1<f64>,
    direction: Direction,
    limits: (f64, f64),
    ordering: usize,
    budget: &mut Budget,
) -> Result<Proposal, String> {
    let start = Instant::now();
    budget.transform_ns = 0;
    budget.proof_ns = 0;
    budget.check_ns = 0;
    let result = inner(a, b, x, direction, limits, ordering, budget);
    let elapsed = start.elapsed().as_nanos();
    if budget.transform_ns == 0 {
        budget.transform_ns = elapsed;
    } else {
        budget.check_ns = elapsed.saturating_sub(budget.transform_ns + budget.proof_ns);
    }
    result
}
#[allow(clippy::too_many_arguments)]
fn inner(
    a: &SparseColumns,
    b: &Array1<f64>,
    x: &Array1<f64>,
    direction: Direction,
    limits: (f64, f64),
    ordering: usize,
    budget: &mut Budget,
) -> Result<Proposal, String> {
    let start = Instant::now();
    let n = a.nrows();
    // Derive all reservations without scanning coefficients or allocating. Charge
    // the entire worst-case proposal, including a failed proof, before starting.
    budget.reserve(
        budget.reservation,
        budget.required_fill,
        budget.required_heap,
    )?;
    if n != budget.dimension || a.storage_stats(0).nonzeros != budget.fill_limit {
        return Err("ordering budget input mismatch".into());
    }
    if ordering > 1 || b.len() != n || x.len() != n || b.iter().chain(x).any(|v| !v.is_finite()) {
        return Err("invalid ordering proof input".into());
    }
    let mut maxima = vec![0_f64; n];
    let mut permutation = vec![usize::MAX; n];
    for (i, j, v) in a.entries() {
        if v.abs() > maxima[i] {
            maxima[i] = v.abs();
            permutation[i] = j;
        }
    }
    if ordering == 0 {
        permutation.iter_mut().enumerate().for_each(|(i, j)| *j = i);
    }
    let mut inverse = vec![usize::MAX; n];
    for (i, &j) in permutation.iter().enumerate() {
        if j >= n || inverse[j] != usize::MAX {
            return Err("row-maximum ordering is not bijective".into());
        }
        inverse[j] = i;
    }
    let rows: Vec<_> = maxima.into_iter().map(power).collect();
    let mut maxima = vec![0_f64; n];
    for (i, j, v) in a.entries() {
        maxima[j] = maxima[j].max(exact(v, rows[i])?.abs());
    }
    let columns: Vec<_> = maxima.into_iter().map(power).collect();
    // No fill: a column permutation preserves the sorted row invariant.
    let m = budget.fill_limit;
    let mut offsets = vec![0_usize; n + 1];
    for (_, j, _) in a.entries() {
        offsets[inverse[j] + 1] += 1;
    }
    for j in 0..n {
        offsets[j + 1] += offsets[j];
    }
    let mut cursor = offsets[..n].to_vec();
    let mut indices = vec![0; m];
    let mut values = vec![0.; m];
    for (i, j, v) in a.entries() {
        let k = cursor[inverse[j]];
        cursor[inverse[j]] += 1;
        indices[k] = i;
        values[k] = exact(exact(v, rows[i])?, columns[j])?;
    }
    let transformed = SparseColumns::from_csc(n, &offsets, &indices, &values)?;
    let mut rhs = Array1::zeros(n);
    let mut candidate = Array1::zeros(n);
    for i in 0..n {
        match direction {
            Direction::Normal => {
                rhs[i] = exact(b[i], rows[i])?;
                candidate[i] = exact(x[permutation[i]], 1. / columns[permutation[i]])?;
            }
            Direction::Transpose => {
                rhs[i] = exact(b[permutation[i]], columns[permutation[i]])?;
                candidate[i] = exact(x[i], 1. / rows[i])?;
            }
        }
    }
    budget.transform_ns = start.elapsed().as_nanos();
    let proof = Instant::now();
    let mut work = dependency_controlled::Work::default();
    let result = dependency_controlled::certify(
        &transformed,
        &rhs,
        &candidate,
        direction,
        limits,
        &mut work,
    );
    budget.proof_ns = proof.elapsed().as_nanos();
    let c = result?;
    let output_scale = match direction {
        Direction::Normal => &columns,
        Direction::Transpose => &rows,
    };
    let scale = output_scale.iter().copied().fold(0_f64, f64::max);
    let absolute = if c.absolute == 0. {
        0.
    } else {
        finite((c.absolute * scale).next_up())?
    };
    // Backward error and normalization are always in the supplied equations.
    let mut residual = b.iter().map(|&v| Interval(v, v)).collect::<Vec<_>>();
    let mut norms = vec![0_f64; n];
    for (i, j, v) in a.entries() {
        let (i, j) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        residual[i] = residual[i].add(Interval(v, v).mul(Interval(x[j], x[j]))?.neg())?;
        norms[i] = finite((norms[i] + v.abs()).next_down().max(0.))?;
    }
    let rho = residual.iter().map(|r| r.magnitude()).fold(0_f64, f64::max);
    let xn = x.iter().map(|v| v.abs()).fold(0_f64, f64::max);
    let bn = b.iter().map(|v| v.abs()).fold(0_f64, f64::max);
    let an = norms.into_iter().fold(0_f64, f64::max);
    let den = ((an * xn).next_down().max(0.) + bn).next_down().max(0.);
    let backward = if rho == 0. {
        0.
    } else if den > 0. {
        finite(div_up(rho, den))?
    } else {
        return Err("zero original denominator".into());
    };
    let relative = if absolute == 0. {
        0.
    } else {
        finite(div_up(absolute, (xn - absolute).next_down().max(1.)))?
    };
    Ok(Proposal {
        permutation,
        rows,
        columns,
        certificate: Certificate {
            absolute,
            relative,
            backward,
            supported: relative <= limits.0 && backward <= limits.1,
        },
        alpha: work.alpha,
        fill: m,
    })
}
