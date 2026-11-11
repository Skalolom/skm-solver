//! signed-schulz-v1: bounded fresh-request experiment, never a lifecycle policy.
//! The proposal is untrusted. Only an outward enclosure of I-M*A can certify it.
use super::online_study::{add_up, div_up, finite, mul_up};
use super::*;
use ndarray::Array2;

pub(crate) const MAX_DIMENSION: usize = 64;
pub(crate) const PASSES: usize = 12;

#[derive(Default)]
pub(crate) struct SignedWork {
    pub products: usize,
    pub checks: usize,
    pub terms: usize,
    /// Retain the final proposed inverse even when its certificate fails.
    pub inverse: Option<Array2<f64>>,
    pub contraction: Option<f64>,
}

pub(crate) struct SignedCertificate {
    pub supported: bool,
    pub absolute: f64,
    pub relative: f64,
    pub backward: f64,
}

/// Closed interval arithmetic, including gradual underflow. Each elementary
/// rounding is expanded by a whole adjacent float. No gamma_n assumption or
/// exclusion of subnormal products is needed. Overflow is a refusal.
#[derive(Clone, Copy)]
struct Interval(f64, f64);
impl Interval {
    fn point(x: f64) -> Self {
        Self(x, x)
    }
    fn add(self, other: Self) -> Result<Self, String> {
        Ok(Self(
            finite((self.0 + other.0).next_down())?,
            finite((self.1 + other.1).next_up())?,
        ))
    }
    fn product(a: f64, b: f64) -> Result<Self, String> {
        if a == 0. || b == 0. {
            return Ok(Self::point(0.));
        }
        let value = finite(a * b)?;
        Ok(Self(finite(value.next_down())?, finite(value.next_up())?))
    }
    fn magnitude(self) -> f64 {
        self.0.abs().max(self.1.abs())
    }
}

fn multiply(
    a: &Array2<f64>,
    b: &Array2<f64>,
    work: &mut SignedWork,
) -> Result<Array2<f64>, String> {
    work.products += 1;
    let n = a.nrows();
    let mut out = Array2::zeros((n, n));
    for i in 0..n {
        for j in 0..n {
            for k in 0..n {
                work.terms += 1;
                out[[i, j]] = finite(a[[i, k]].mul_add(b[[k, j]], out[[i, j]]))?;
            }
        }
    }
    Ok(out)
}

/// M starts from a normalized transpose and receives exactly 12 Newton-Schulz
/// proposal passes. These are matrix products, not unit-RHS factor solves.
/// No convergence inference enters acceptance; the final defect is checked.
fn propose(a: &Array2<f64>, work: &mut SignedWork) -> Result<Array2<f64>, String> {
    let scale = a.iter().fold(0_f64, |m, v| m.max(v.abs()));
    if scale == 0. {
        return Err("zero matrix".into());
    }
    let b = a.mapv(|v| v / scale);
    let n = a.nrows();
    let row = (0..n)
        .map(|i| b.row(i).iter().map(|v| v.abs()).sum::<f64>())
        .fold(0_f64, f64::max);
    let col = (0..n)
        .map(|i| b.column(i).iter().map(|v| v.abs()).sum::<f64>())
        .fold(0_f64, f64::max);
    let mut x = b.t().mapv(|v| v / (row * col));
    for _ in 0..PASSES {
        let bx = multiply(&b, &x, work)?;
        let xbx = multiply(&x, &bx, work)?;
        for (v, correction) in x.iter_mut().zip(xbx) {
            *v = finite(2. * *v - correction)?;
        }
    }
    // Reuse the f64 buffer: mapping to Result would allocate an enum array
    // larger than the numeric payload accounted for by the proof's bound.
    for value in &mut x {
        *value = finite(*value / scale)?;
    }
    Ok(x)
}

/// For Q=I-M*A, ||Q||inf <= q < 1 proves nonsingularity and
/// ||x_exact-x||inf <= ||M||inf * ||b-A*x||inf / (1-q).
/// Both defect and residual use the original supplied bits in this direction.
/// The relative denominator is a lower bound on max(1,||x_exact||inf).
pub(crate) fn certify(
    matrix: &Array2<f64>,
    rhs: &Array1<f64>,
    candidate: &Array1<f64>,
    direction: Direction,
    forward_limit: f64,
    backward_limit: f64,
    work: &mut SignedWork,
) -> Result<SignedCertificate, String> {
    let n = matrix.nrows();
    if n == 0
        || n > MAX_DIMENSION
        || matrix.ncols() != n
        || rhs.len() != n
        || candidate.len() != n
        || matrix
            .iter()
            .chain(rhs)
            .chain(candidate)
            .any(|v| !v.is_finite())
        || !forward_limit.is_finite()
        || !(0. ..=1e-10).contains(&forward_limit)
        || !backward_limit.is_finite()
        || !(0. ..=1e-12).contains(&backward_limit)
    {
        return Err("unsupported signed proof domain or limits".into());
    }
    let a = match direction {
        // Copy logical elements only: an owned sliced array can retain a much
        // larger backing buffer, which clone() would also duplicate.
        Direction::Normal => matrix.to_owned(),
        Direction::Transpose => matrix.t().to_owned(),
    };
    let m = propose(&a, work)?;
    work.inverse = Some(m.clone());
    work.checks += 1;
    let mut q = 0_f64;
    let mut inverse_norm = 0_f64;
    let mut residual = 0_f64;
    let mut matrix_norm_lower = 0_f64;
    for i in 0..n {
        let mut row = 0.;
        let mut mrow = 0.;
        let mut anorm = 0_f64;
        let mut r = Interval::point(rhs[i]);
        for j in 0..n {
            let mut defect = Interval::point(if i == j { 1. } else { 0. });
            for k in 0..n {
                work.terms += 1;
                defect = defect.add(Interval::product(-m[[i, k]], a[[k, j]])?)?;
            }
            row = finite(add_up(row, defect.magnitude()))?;
            mrow = finite(add_up(mrow, m[[i, j]].abs()))?;
            anorm = finite((anorm + a[[i, j]].abs()).next_down().max(0.))?;
            work.terms += 1;
            r = r.add(Interval::product(-a[[i, j]], candidate[j])?)?;
        }
        q = q.max(row);
        inverse_norm = inverse_norm.max(mrow);
        residual = residual.max(r.magnitude());
        matrix_norm_lower = matrix_norm_lower.max(anorm);
    }
    work.contraction = Some(q);
    if q >= 1. {
        return Err("signed defect does not contract".into());
    }
    let absolute = finite(div_up(mul_up(inverse_norm, residual), (1. - q).next_down()))?;
    let relative = finite(div_up(
        absolute,
        (inf(candidate) - absolute).next_down().max(1.),
    ))?;
    let denominator = ((matrix_norm_lower * inf(candidate)).next_down().max(0.) + inf(rhs))
        .next_down()
        .max(0.);
    let backward = if denominator > 0. {
        finite(div_up(residual, denominator))?
    } else if residual == 0. {
        0.
    } else {
        return Err("zero backward denominator".into());
    };
    Ok(SignedCertificate {
        supported: relative <= forward_limit && backward <= backward_limit,
        absolute,
        relative,
        backward,
    })
}
