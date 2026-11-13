//! sparse-energy-gershgorin-v1: signed pairing before absolute magnitudes.
//! A sufficient original-coordinate proof, separate from numerical acceptance.
use super::{Certificate, Interval};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::online_study::{div_up, finite};
use crate::simplex::basis_probe::storage::{BasisStorage, SparseColumns};
use ndarray::Array1;
use std::time::Instant;

#[derive(Default)]
pub(crate) struct Work {
    pub terms: usize,
    pub term_limit: usize,
    pub fill: usize,
    pub fill_limit: usize,
    pub heap_peak: usize,
    pub heap_limit: usize,
    pub alpha: f64,
    pub complete: bool,
    pub construction_ns: u128,
    pub checking_ns: u128,
}
impl Work {
    fn charge(&mut self, terms: usize) -> Result<(), String> {
        if terms > self.term_limit.saturating_sub(self.terms) {
            return Err("energy proof work limit".into());
        }
        self.terms += terms;
        Ok(())
    }
}

/// If S=(A+A^T)/2 >= alpha I, then ||A^-1||2 <= 1/alpha.
/// Gershgorin on S proves this for a strictly positive row margin. Pairing
/// a_ij+a_ji before taking magnitudes cancels exact opposite supplied bits;
/// there is no repeated elimination or recursive interval dependency.
/// Consequently ||error||inf <= sqrt(n) ||b-A*x||inf / alpha.
/// Assumes IEEE nearest operations/sqrt, gradual underflow, adjacent floats,
/// and no reassociation. All proof coordinates are the supplied coordinates.
pub(crate) fn certify(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    x: &Array1<f64>,
    direction: Direction,
    limits: (f64, f64),
    w: &mut Work,
) -> Result<Certificate, String> {
    *w = Work::default();
    let start = Instant::now();
    let result = inner(matrix, rhs, x, direction, limits, w, start);
    if w.construction_ns == 0 {
        w.construction_ns = start.elapsed().as_nanos();
    }
    w.checking_ns = start.elapsed().as_nanos().saturating_sub(w.construction_ns);
    result
}
fn inner(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    x: &Array1<f64>,
    direction: Direction,
    limits: (f64, f64),
    w: &mut Work,
    start: Instant,
) -> Result<Certificate, String> {
    let n = matrix.nrows();
    w.term_limit = 64;
    w.charge(1)?;
    if n == 0
        || n as u128 > (1_u128 << 53)
        || rhs.len() != n
        || x.len() != n
        || !limits.0.is_finite()
        || !(0. ..=1e-10).contains(&limits.0)
        || !limits.1.is_finite()
        || !(0. ..=1e-12).contains(&limits.1)
    {
        return Err("unsupported energy proof domain or limits".into());
    }
    // Bound and charge the column-metadata scans before counting nonzeros.
    // This avoids an uncharged coefficient scan, including on later refusal.
    w.term_limit = n
        .checked_mul(24)
        .and_then(|v| v.checked_add(64))
        .ok_or("energy work bound overflow")?;
    w.charge(3 * n)?;
    let m = matrix.storage_stats(0).nonzeros;
    let levels = usize::BITS as usize - m.leading_zeros() as usize;
    w.fill_limit = m;
    w.term_limit = m
        .checked_mul(levels + 16)
        .and_then(|v| n.checked_mul(24)?.checked_add(v))
        .and_then(|v| v.checked_add(64))
        .ok_or("energy work bound overflow")?;
    w.heap_limit = m
        .checked_mul(24)
        .and_then(|v| n.checked_mul(48)?.checked_add(v))
        .filter(|&v| v <= isize::MAX as usize)
        .ok_or("energy storage bound overflow")?;
    w.charge(2 * n)?;
    if rhs.iter().chain(x).any(|v| !v.is_finite()) {
        return Err("nonfinite energy proof vector".into());
    }
    // Copying and vector initialization are charged before allocation.
    w.charge(m + 2 * n)?;
    let mut entries = Vec::with_capacity(m);
    for entry in matrix.entries() {
        entries.push(entry);
    }
    w.fill = entries.len();
    w.heap_peak = w.heap_limit; // conservative live payload envelope, excludes allocator metadata
    let mut diagonal = vec![0_f64; n];
    let mut off_diagonal = vec![0_f64; n];
    for &(i, j, a) in &entries {
        w.charge(1)?;
        if i == j {
            diagonal[i] = a;
            continue;
        }
        // entries are already sorted by column then row by SparseColumns' invariant.
        let (mut lo, mut hi) = (0, m);
        let mut b = 0.;
        while lo < hi {
            w.charge(1)?;
            let mid = lo + (hi - lo) / 2;
            let (r, c, v) = entries[mid];
            match (c, r).cmp(&(i, j)) {
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
                std::cmp::Ordering::Equal => {
                    b = v;
                    break;
                }
            }
        }
        // Visit an unordered pair once, including one-sided structural nonzeros.
        if i > j && b != 0. {
            continue;
        }
        w.charge(6)?;
        let magnitude = if a == -b {
            0.
        } else {
            Interval(a, a)
                .add(Interval(b, b))?
                .mul(Interval(0.5, 0.5))?
                .magnitude()
        };
        if magnitude != 0. {
            off_diagonal[i] = finite((off_diagonal[i] + magnitude).next_up())?;
            off_diagonal[j] = finite((off_diagonal[j] + magnitude).next_up())?;
        }
    }
    w.charge(n)?;
    w.alpha = diagonal
        .iter()
        .zip(&off_diagonal)
        .map(|(&d, &s)| if s == 0. { d } else { (d - s).next_down() })
        .fold(f64::INFINITY, f64::min);
    if !w.alpha.is_finite() || w.alpha <= 0. {
        return Err("symmetric part has no positive Gershgorin margin".into());
    }
    w.construction_ns = start.elapsed().as_nanos();
    w.charge(3 * n)?;
    let mut r = rhs.iter().map(|&v| Interval(v, v)).collect::<Vec<_>>();
    let mut norms = vec![0_f64; n];
    for &(i, j, v) in &entries {
        w.charge(3)?;
        let (i, j) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        r[i] = r[i].add(Interval(v, v).mul(Interval(x[j], x[j]))?.neg())?;
        norms[i] = finite((norms[i] + v.abs()).next_down().max(0.))?;
    }
    w.charge(4 * n + 16)?;
    let residual = r.iter().map(|v| v.magnitude()).fold(0_f64, f64::max);
    let absolute = if residual == 0. {
        0.
    } else {
        let root = (n as f64).sqrt().next_up();
        finite(div_up(finite((root * residual).next_up())?, w.alpha))?
    };
    let xnorm = x.iter().map(|v| v.abs()).fold(0_f64, f64::max);
    let bnorm = rhs.iter().map(|v| v.abs()).fold(0_f64, f64::max);
    let relative = if absolute == 0. {
        0.
    } else {
        finite(div_up(absolute, (xnorm - absolute).next_down().max(1.)))?
    };
    let anorm = norms.into_iter().fold(0_f64, f64::max);
    let denominator = ((anorm * xnorm).next_down().max(0.) + bnorm)
        .next_down()
        .max(0.);
    let backward = if residual == 0. {
        0.
    } else if denominator > 0. {
        finite(div_up(residual, denominator))?
    } else {
        return Err("zero energy backward denominator".into());
    };
    w.complete = true;
    Ok(Certificate {
        supported: relative <= limits.0 && backward <= limits.1,
        absolute,
        relative,
        backward,
    })
}
