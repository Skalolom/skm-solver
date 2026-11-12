//! sparse-block32-neumann-v1, a fresh-request experiment only.
//! Connected components bound proposal fill before any inverse allocation.
use super::online_study::{add_up, div_up, finite, mul_up};
use super::*;

pub(crate) const BLOCK: usize = 32;
pub(crate) type Rows = Vec<Vec<(usize, f64)>>;

fn rows_bytes(rows: &Rows) -> usize {
    rows.capacity() * size_of::<Vec<(usize, f64)>>()
        + rows
            .iter()
            .map(|r| r.capacity() * size_of::<(usize, f64)>())
            .sum::<usize>()
}

fn groups_bytes(groups: &Vec<Vec<usize>>) -> usize {
    groups.capacity() * size_of::<Vec<usize>>()
        + groups
            .iter()
            .map(|r| r.capacity() * size_of::<usize>())
            .sum::<usize>()
}

#[derive(Default)]
pub(crate) struct Work {
    pub heap_peak: usize,
    pub construction_ns: u128,
    pub checking_ns: u128,
    pub proposal_terms: usize,
    pub check_terms: usize,
    pub residual_terms: usize,
    pub entries: usize,
    pub largest_component: usize,
    pub inverse: Option<Rows>,
    pub q: Option<f64>,
}

pub(crate) struct Certificate {
    pub supported: bool,
    pub absolute: f64,
    pub relative: f64,
    pub backward: f64,
}

#[derive(Clone, Copy)]
struct Interval(f64, f64);
impl Interval {
    fn add(self, b: Self) -> Result<Self, String> {
        // Adding exact zero is exact, including zero-RHS checks.
        if b.0 == 0. && b.1 == 0. {
            return Ok(self);
        }
        if self.0 == 0. && self.1 == 0. {
            return Ok(b);
        }
        Ok(Self(
            finite((self.0 + b.0).next_down())?,
            finite((self.1 + b.1).next_up())?,
        ))
    }
    fn product(a: f64, b: f64) -> Result<Self, String> {
        if a == 0. || b == 0. {
            return Ok(Self(0., 0.));
        }
        let v = finite(a * b)?;
        Ok(Self(finite(v.next_down())?, finite(v.next_up())?))
    }
    fn magnitude(self) -> f64 {
        self.0.abs().max(self.1.abs())
    }
}

fn root(parent: &[usize], mut i: usize) -> usize {
    while parent[i] != i {
        i = parent[i];
    }
    i
}

/// Union by size gives logarithmic tree depth. Refuse before inverse storage
/// or block arithmetic when an undirected structural component exceeds BLOCK.
fn components(a: &Rows, work: &mut Work) -> Result<Vec<Vec<usize>>, String> {
    let n = a.len();
    let mut parent: Vec<_> = (0..n).collect();
    let mut sizes = vec![1; n];
    work.heap_peak = work
        .heap_peak
        .max(rows_bytes(a) + 2 * n * size_of::<usize>());
    for (i, row) in a.iter().enumerate() {
        for &(j, _) in row {
            let (mut p, mut q) = (root(&parent, i), root(&parent, j));
            if p == q {
                continue;
            }
            if sizes[p] < sizes[q] {
                std::mem::swap(&mut p, &mut q);
            }
            let size = sizes[p] + sizes[q];
            work.largest_component = work.largest_component.max(size);
            if size > BLOCK {
                return Err("structural component exceeds block fill limit".into());
            }
            parent[q] = p;
            sizes[p] = size;
        }
    }
    work.largest_component = work.largest_component.max(1);
    let mut groups = vec![Vec::new(); n];
    for i in 0..n {
        groups[root(&parent, i)].push(i);
    }
    work.heap_peak = work
        .heap_peak
        .max(rows_bytes(a) + groups_bytes(&groups) + 2 * n * size_of::<usize>());
    Ok(groups)
}

/// Partial-pivoted local Gauss-Jordan is only an untrusted f64 proposal.
/// There are no numerical factor solves or unit RHS probes in this path.
fn propose(a: &Rows, groups: &Vec<Vec<usize>>, work: &mut Work) -> Result<(), String> {
    let n = a.len();
    let mut local = vec![0; n];
    work.inverse = Some((0..n).map(|_| Vec::new()).collect());
    let fixed_bytes = rows_bytes(a) + groups_bytes(groups) + local.capacity() * size_of::<usize>();
    let mut inverse_bytes = rows_bytes(work.inverse.as_ref().unwrap());
    work.heap_peak = work.heap_peak.max(fixed_bytes + inverse_bytes);
    for group in groups.iter().filter(|g| !g.is_empty()) {
        let k = group.len();
        let mut block = [[0.; 2 * BLOCK]; BLOCK];
        for (p, &i) in group.iter().enumerate() {
            local[i] = p;
        }
        for (p, &i) in group.iter().enumerate() {
            for &(j, v) in &a[i] {
                block[p][local[j]] = v;
            }
            block[p][k + p] = 1.;
        }
        for p in 0..k {
            let pivot = (p..k)
                .max_by(|&i, &j| block[i][p].abs().total_cmp(&block[j][p].abs()))
                .unwrap();
            block.swap(p, pivot);
            let d = block[p][p];
            if d == 0. {
                return Err("zero proposal pivot".into());
            }
            for value in &mut block[p][..2 * k] {
                work.proposal_terms += 1;
                *value = finite(*value / d)?;
            }
            let normalized = block[p];
            for (i, row) in block.iter_mut().enumerate().take(k) {
                if i == p {
                    continue;
                }
                let multiplier = row[p];
                for (value, &pivot_value) in row[..2 * k].iter_mut().zip(&normalized[..2 * k]) {
                    work.proposal_terms += 1;
                    *value = finite((-multiplier).mul_add(pivot_value, *value))?;
                }
            }
        }
        for (p, &i) in group.iter().enumerate() {
            // Capacity is bounded before allocation; no inverse row can exceed k.
            let row = &mut work.inverse.as_mut().unwrap()[i];
            row.reserve_exact(k);
            inverse_bytes += row.capacity() * size_of::<(usize, f64)>();
            for (q, &j) in group.iter().enumerate() {
                if block[p][k + q] != 0. {
                    row.push((j, block[p][k + q]));
                    work.entries += 1;
                }
            }
            work.heap_peak = work.heap_peak.max(fixed_bytes + inverse_bytes);
        }
    }
    Ok(())
}

/// q >= ||I-M*A||inf < 1 proves nonsingularity and the Neumann bound
/// ||error||inf <= ||M||inf ||b-A*x||inf/(1-q). All checking uses original
/// supplied bits, including transpose, underflow and structural zeros.
pub(crate) fn certify(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    candidate: &Array1<f64>,
    direction: Direction,
    forward_limit: f64,
    backward_limit: f64,
    work: &mut Work,
) -> Result<Certificate, String> {
    *work = Work::default();
    let start = Instant::now();
    let result = certify_inner(
        matrix,
        rhs,
        candidate,
        direction,
        forward_limit,
        backward_limit,
        work,
        start,
    );
    let elapsed = start.elapsed().as_nanos();
    if work.construction_ns == 0 {
        work.construction_ns = elapsed;
    }
    work.checking_ns = elapsed.saturating_sub(work.construction_ns);
    result
}

#[allow(clippy::too_many_arguments)]
fn certify_inner(
    matrix: &SparseColumns,
    rhs: &Array1<f64>,
    candidate: &Array1<f64>,
    direction: Direction,
    forward_limit: f64,
    backward_limit: f64,
    work: &mut Work,
    start: Instant,
) -> Result<Certificate, String> {
    let n = matrix.nrows();
    if n == 0
        || rhs.len() != n
        || candidate.len() != n
        || rhs.iter().chain(candidate).any(|x| !x.is_finite())
        || !forward_limit.is_finite()
        || !(0. ..=1e-10).contains(&forward_limit)
        || !backward_limit.is_finite()
        || !(0. ..=1e-12).contains(&backward_limit)
    {
        return Err("unsupported sparse signed domain or limits".into());
    }
    let mut a: Rows = (0..n).map(|_| Vec::new()).collect();
    for (i, j, v) in matrix.entries() {
        let (i, j) = match direction {
            Direction::Normal => (i, j),
            Direction::Transpose => (j, i),
        };
        a[i].push((j, v));
    }
    let groups = components(&a, work)?;
    propose(&a, &groups, work)?;
    work.construction_ns = start.elapsed().as_nanos();
    let m = work.inverse.as_ref().unwrap();
    let mut local = vec![0; n];
    work.heap_peak = work.heap_peak.max(
        rows_bytes(&a)
            + groups_bytes(&groups)
            + rows_bytes(m)
            + local.capacity() * size_of::<usize>(),
    );
    let (mut q, mut inverse_norm, mut residual, mut matrix_lower) = (0_f64, 0_f64, 0_f64, 0_f64);
    for group in groups.iter().filter(|g| !g.is_empty()) {
        for (p, &i) in group.iter().enumerate() {
            local[i] = p;
        }
        for &i in group {
            let mut defect = [Interval(0., 0.); BLOCK];
            defect[local[i]] = Interval(1., 1.);
            let mut mnorm = 0.;
            for &(k, v) in &m[i] {
                mnorm = finite(add_up(mnorm, v.abs()))?;
                for &(j, w) in &a[k] {
                    work.check_terms += 1;
                    defect[local[j]] = defect[local[j]].add(Interval::product(-v, w)?)?;
                }
            }
            let mut qrow = 0.;
            for d in &defect[..group.len()] {
                qrow = finite(add_up(qrow, d.magnitude()))?;
            }
            q = q.max(qrow);
            inverse_norm = inverse_norm.max(mnorm);
            let mut r = Interval(rhs[i], rhs[i]);
            let mut anorm = 0_f64;
            for &(j, v) in &a[i] {
                work.residual_terms += 1;
                r = r.add(Interval::product(-v, candidate[j])?)?;
                anorm = finite((anorm + v.abs()).next_down().max(0.))?;
            }
            residual = residual.max(r.magnitude());
            matrix_lower = matrix_lower.max(anorm);
        }
    }
    work.q = Some(q);
    if q >= 1. {
        return Err("sparse signed defect does not contract".into());
    }
    // Exact zero residual needs no rounded division, so zero limits can pass.
    let absolute = if residual == 0. {
        0.
    } else {
        finite(div_up(mul_up(inverse_norm, residual), (1. - q).next_down()))?
    };
    let relative = if absolute == 0. {
        0.
    } else {
        finite(div_up(
            absolute,
            (inf(candidate) - absolute).next_down().max(1.),
        ))?
    };
    let denominator = ((matrix_lower * inf(candidate)).next_down().max(0.) + inf(rhs))
        .next_down()
        .max(0.);
    let backward = if residual == 0. {
        0.
    } else if denominator > 0. {
        finite(div_up(residual, denominator))?
    } else {
        return Err("zero sparse backward denominator".into());
    };
    Ok(Certificate {
        supported: relative <= forward_limit && backward <= backward_limit,
        absolute,
        relative,
        backward,
    })
}
