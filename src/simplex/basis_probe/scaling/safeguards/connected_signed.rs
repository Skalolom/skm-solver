//! connected-interval-lu-v1: sparse signed elimination as a sufficient proof.
//! No inverse, numerical candidate generation, unit RHS probes or component cap.
#[path = "dependency_controlled.rs"]
pub(crate) mod dependency_controlled;
#[path = "ordering_equilibration.rs"]
pub(crate) mod ordering_equilibration;

use super::online_study::{div_up, finite};
use super::*;

#[derive(Clone, Copy, Debug)]
pub(crate) struct Interval(pub f64, pub f64);
impl Interval {
    fn point(v: f64) -> Self {
        Self(v, v)
    }
    fn zero(self) -> bool {
        self.0 == 0. && self.1 == 0.
    }
    fn magnitude(self) -> f64 {
        self.0.abs().max(self.1.abs())
    }
    fn neg(self) -> Self {
        Self(-self.1, -self.0)
    }
    fn add(self, b: Self) -> Result<Self, String> {
        if self.zero() {
            return Ok(b);
        }
        if b.zero() {
            return Ok(self);
        }
        Ok(Self(
            finite((self.0 + b.0).next_down())?,
            finite((self.1 + b.1).next_up())?,
        ))
    }
    fn mul(self, b: Self) -> Result<Self, String> {
        if self.zero() || b.zero() {
            return Ok(Self::point(0.));
        }
        let p = [self.0 * b.0, self.0 * b.1, self.1 * b.0, self.1 * b.1];
        for &v in &p {
            finite(v)?;
        }
        Ok(Self(
            finite(p.into_iter().fold(f64::INFINITY, f64::min).next_down())?,
            finite(p.into_iter().fold(f64::NEG_INFINITY, f64::max).next_up())?,
        ))
    }
    fn div(self, b: Self) -> Result<Self, String> {
        if b.0 <= 0. && b.1 >= 0. {
            return Err("interval pivot includes zero".into());
        }
        if self.zero() {
            return Ok(Self::point(0.));
        }
        let p = [self.0 / b.0, self.0 / b.1, self.1 / b.0, self.1 / b.1];
        for &v in &p {
            finite(v)?;
        }
        Ok(Self(
            finite(p.into_iter().fold(f64::INFINITY, f64::min).next_down())?,
            finite(p.into_iter().fold(f64::NEG_INFINITY, f64::max).next_up())?,
        ))
    }
}
pub(crate) type Rows = Vec<Vec<(usize, Interval)>>;
#[derive(Default)]
pub(crate) struct Work {
    pub fill_limit: usize,
    pub term_limit: usize,
    pub terms: usize,
    pub fill_peak: usize,
    pub heap_peak: usize,
    pub construction_ns: u128,
    pub checking_ns: u128,
    pub factors: Rows,
    pub order: Vec<usize>,
    pub error: Vec<Interval>,
    pub complete: bool,
}
impl Work {
    fn charge(&mut self, terms: usize) -> Result<(), String> {
        if terms > self.term_limit.saturating_sub(self.terms) {
            return Err("interval proof work limit".into());
        }
        self.terms += terms;
        Ok(())
    }
    fn insert(&mut self, i: usize, j: usize, v: Interval) -> Result<(), String> {
        let position = self.factors[i].binary_search_by_key(&j, |&(j, _)| j);
        match position {
            Ok(p) => self.factors[i][p].1 = v,
            Err(p) => {
                self.charge(2 * self.factors[i].len() - p + 1)?;
                if self.fill_peak == self.fill_limit {
                    return Err("interval proof fill limit".into());
                }
                // Exact reservation avoids geometric capacity exceeding the declared fill.
                if self.factors[i].len() == self.factors[i].capacity() {
                    self.factors[i].reserve_exact(1);
                }
                self.factors[i].insert(p, (j, v));
                self.fill_peak += 1;
            }
        }
        Ok(())
    }
    fn get(&self, i: usize, j: usize) -> Interval {
        self.factors[i]
            .binary_search_by_key(&j, |&(j, _)| j)
            .map_or(Interval::point(0.), |p| self.factors[i][p].1)
    }
    fn storage(&mut self, n: usize) {
        // Includes a pivot-row clone and both residual/error vectors at peak.
        let entries: usize = self.factors.iter().map(Vec::capacity).sum();
        self.heap_peak = entries * size_of::<(usize, Interval)>()
            + self.factors.capacity() * size_of::<Vec<(usize, Interval)>>()
            + self.order.capacity() * size_of::<usize>()
            + n * (size_of::<(usize, Interval)>() + 2 * size_of::<Interval>() + size_of::<f64>());
    }
}
pub(crate) struct Certificate {
    pub supported: bool,
    pub absolute: f64,
    pub relative: f64,
    pub backward: f64,
}

/// IEEE round-to-nearest, gradual underflow and adjacent floats are required.
/// Enclose exact Gaussian elimination of the supplied directed matrix. Pivots
/// excluding zero prove nonsingularity by induction, including row exchanges.
/// Enclose A^-1(b-A*x) with these factors, directly in original coordinates.
pub(crate) fn certify(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    candidate: &Array1<f64>,
    direction: Direction,
    forward: f64,
    backward: f64,
    work: &mut Work,
) -> Result<Certificate, String> {
    *work = Work::default();
    let start = Instant::now();
    let result = inner(
        matrix, rhs, candidate, direction, forward, backward, work, start,
    );
    if work.construction_ns == 0 {
        work.construction_ns = start.elapsed().as_nanos();
    }
    work.checking_ns = start
        .elapsed()
        .as_nanos()
        .saturating_sub(work.construction_ns);
    work.storage(matrix.nrows());
    result
}
#[allow(clippy::too_many_arguments)]
fn inner(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    x: &Array1<f64>,
    direction: Direction,
    forward: f64,
    backward: f64,
    w: &mut Work,
    start: Instant,
) -> Result<Certificate, String> {
    let n = matrix.nrows();
    if n == 0
        || rhs.len() != n
        || x.len() != n
        || rhs.iter().chain(x).any(|v| !v.is_finite())
        || !forward.is_finite()
        || !(0. ..=1e-10).contains(&forward)
        || !backward.is_finite()
        || !(0. ..=1e-12).contains(&backward)
    {
        return Err("unsupported interval proof domain or limits".into());
    }
    let m = matrix.entries().count();
    w.fill_limit = m
        .checked_mul(8)
        .and_then(|v| n.checked_mul(16)?.checked_add(v))
        .ok_or("interval fill bound overflow")?;
    w.term_limit = n
        .checked_mul(w.fill_limit)
        .and_then(|v| v.checked_mul(32))
        .and_then(|v| m.checked_mul(32)?.checked_add(v))
        .ok_or("interval work bound overflow")?;
    // Reject unrepresentable byte bounds before any proof allocations.
    w.fill_limit
        .checked_mul(size_of::<(usize, Interval)>())
        .and_then(|v| n.checked_mul(96)?.checked_add(v))
        .filter(|&v| v <= isize::MAX as usize)
        .ok_or("interval storage bound overflow")?;
    w.factors = (0..n).map(|_| Vec::new()).collect();
    w.order = (0..n).collect();
    for (i, j, v) in matrix.entries() {
        let (i, j) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        w.insert(i, j, Interval::point(v))?;
    }
    for k in 0..n {
        let mut selected = None;
        let mut best = 0.;
        for i in k..n {
            w.charge(1)?;
            let v = w.get(i, k);
            let lower = if v.0 > 0. {
                v.0
            } else if v.1 < 0. {
                -v.1
            } else {
                0.
            };
            if lower > best {
                best = lower;
                selected = Some(i);
            }
        }
        let pivot = selected.ok_or("no interval pivot excluding zero")?;
        w.factors.swap(k, pivot);
        w.order.swap(k, pivot);
        let diagonal = w.get(k, k);
        w.charge(w.factors[k].len())?;
        let row = w.factors[k].clone();
        for i in k + 1..n {
            w.charge(1)?;
            let v = w.get(i, k);
            if v.zero() {
                continue;
            }
            w.charge(1)?;
            let ratio = v.div(diagonal)?;
            w.insert(i, k, ratio)?;
            w.charge(row.len())?;
            for &(j, v) in row.iter().filter(|&&(j, _)| j > k) {
                w.charge(2)?;
                let next = w.get(i, j).add(ratio.mul(v)?.neg())?;
                w.insert(i, j, next)?;
            }
        }
    }
    w.complete = true;
    w.construction_ns = start.elapsed().as_nanos();
    let mut r = rhs.iter().map(|&v| Interval::point(v)).collect::<Vec<_>>();
    let mut lower_norms = vec![0_f64; n];
    for (i, j, v) in matrix.entries() {
        w.charge(2)?;
        let (i, j) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        r[i] = r[i].add(Interval::point(v).mul(Interval::point(x[j]))?.neg())?;
        lower_norms[i] = finite((lower_norms[i] + v.abs()).next_down().max(0.))?;
    }
    let residual = r.iter().map(|v| v.magnitude()).fold(0_f64, f64::max);
    w.error = w.order.iter().map(|&i| r[i]).collect();
    for i in 0..n {
        w.charge(w.factors[i].len())?;
        for p in 0..w.factors[i].len() {
            let (j, v) = w.factors[i][p];
            if j >= i {
                break;
            }
            w.charge(2)?;
            w.error[i] = w.error[i].add(v.mul(w.error[j])?.neg())?;
        }
    }
    for i in (0..n).rev() {
        w.charge(w.factors[i].len())?;
        for p in 0..w.factors[i].len() {
            let (j, v) = w.factors[i][p];
            if j <= i {
                continue;
            }
            w.charge(2)?;
            w.error[i] = w.error[i].add(v.mul(w.error[j])?.neg())?;
        }
        w.charge(1)?;
        w.error[i] = w.error[i].div(w.get(i, i))?;
    }
    let absolute = w.error.iter().map(|v| v.magnitude()).fold(0_f64, f64::max);
    let relative = if absolute == 0. {
        0.
    } else {
        finite(div_up(absolute, (inf(x) - absolute).next_down().max(1.)))?
    };
    let matrix_lower = lower_norms.into_iter().fold(0_f64, f64::max);
    let denominator = ((matrix_lower * inf(x)).next_down().max(0.) + inf(rhs))
        .next_down()
        .max(0.);
    let backward_bound = if residual == 0. {
        0.
    } else if denominator > 0. {
        finite(div_up(residual, denominator))?
    } else {
        return Err("zero interval backward denominator".into());
    };
    Ok(Certificate {
        supported: relative <= forward && backward_bound <= backward,
        absolute,
        relative,
        backward: backward_bound,
    })
}
