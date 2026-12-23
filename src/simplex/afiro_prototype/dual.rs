//! Reoptimize the same LP after an RHS change, keeping the final Phase II LU.
use super::*;

pub(super) struct WarmBasis {
    pub(super) state: SimplexState,
    pub(super) columns: Vec<Array1<f64>>,
    pub(super) phase_one: Vec<f64>,
    pub(super) costs: Vec<f64>,
    // Original row indices preceding the generated variable-bound rows.
    pub(super) active: Vec<usize>,
    pub(super) reflected: Vec<usize>,
    pub(super) rhs: Array1<f64>,
}

const ACCURACY: f64 = 1e-7;
type Optimum = (Solution, Array1<f64>);

impl WarmBasis {
    fn reoptimize(&mut self, model: &Model, stats: &mut SolveStats) -> Result<Optimum, String> {
        for (i, &row) in self.active.iter().enumerate() {
            self.rhs[i] = model.rhs[row];
        }
        while stats.pivots < PIVOT_LIMIT {
            let decision = self.decide(model, stats.pivots);
            if self
                .state
                .refresh_if_needed(&self.columns, &decision, stats)?
            {
                continue;
            }
            match decision? {
                Decision::Exchange { leaving, entering } => {
                    self.state
                        .exchange(&self.columns, leaving, entering, stats)?
                }
                Decision::Done(optimum) => return Ok(optimum),
                Decision::Infeasible => return Err("infeasible".into()),
                _ => return Err("numerical failure: invalid dual decision".into()),
            }
        }
        Err("prototype pivot limit reached".into())
    }

    fn proves_infeasibility(&self, row: &Array1<f64>) -> bool {
        // Farkas contradiction on the equivalent nonnegative system, including
        // all slack and bound columns: w^T A >= 0, yet w^T b < 0.
        let verified =
            |w: &Array1<f64>| {
                let upper = -dot_lower(w.iter().map(|&v| -v), &self.rhs);
                upper.is_finite()
                    && upper < 0.
                    && self.columns.iter().enumerate().all(|(j, a)| {
                        self.phase_one[j] != 0. || dot_lower(w.iter().copied(), a) >= 0.
                    })
            };
        if verified(row) {
            return true;
        }
        // A multiplier such as 1/3 can spoil an exact zero in w^T A.
        // Try small common denominators, always rechecking with outward
        // rounding. The search budget limits work, never the proof accuracy.
        (1..=128).any(|scale| {
            let w = row.mapv(|v| (v * f64::from(scale)).round());
            w.iter().all(|v| v.is_finite()) && verified(&w)
        })
    }

    fn decide(&self, model: &Model, pivots: usize) -> Result<Decision<Optimum>, String> {
        let state = &self.state;
        let mut x = state.basis.solve(&self.rhs, Direction::Normal)?.values;
        // Refine possible zero steps using the actual columns. Only discard
        // signs cancelled to within roundoff of the correction, never a
        // small but accurately computed negative value.
        if x.iter().any(|v| v.abs() <= TOL) {
            let point = BasicPoint {
                basis: &state.basis,
                basic: &state.basic,
                columns: &self.columns,
                costs: &self.costs,
                values: &x,
            };
            let residual = point.basis_residual(&self.rhs, &x, None);
            let delta = state.basis.solve(&residual, Direction::Normal)?.values;
            for (value, dx) in x.iter_mut().zip(delta) {
                *value += dx;
                if value.abs() <= TOL
                    && value.abs() <= f64::EPSILON * dx.abs() * self.rhs.len() as f64
                {
                    *value = 0.;
                }
            }
        }
        let cb = Array1::from_iter(state.basic.iter().map(|&j| self.costs[j]));
        let y = state.basis.solve(&cb, Direction::Transpose)?.values;
        // A redundant row can retain a basic artificial. It is fixed at
        // zero, so a positive value requires the opposite row orientation.
        // Even a small sign violation can make the objective arbitrarily
        // optimistic when the required substitute is expensive.
        let leaving = (0..state.basic.len())
            .filter(|&i| x[i] < 0. || (self.phase_one[state.basic[i]] != 0. && x[i] > 0.))
            .min_by_key(|&i| state.basic[i]);
        let mut basic = vec![false; self.columns.len()];
        for &j in &state.basic {
            basic[j] = true;
        }
        let mut reduced = vec![0.; self.columns.len()];
        for (j, a) in self.columns.iter().enumerate() {
            if self.phase_one[j] != 0. {
                continue;
            }
            let r = compensated_dot(self.costs[j], y.iter().zip(a).map(|(&p, &v)| (-p, v)));
            if !r.is_finite() || r < -ACCURACY || (basic[j] && r > ACCURACY) {
                return Err(format!(
                    "numerical failure: lost dual feasibility at column {j} ({r})"
                ));
            }
            reduced[j] = r.max(0.);
        }
        if let Some(i) = leaving {
            let mut unit = Array1::zeros(x.len());
            unit[i] = if x[i] < 0. { 1. } else { -1. };
            let row = state.basis.solve(&unit, Direction::Transpose)?.values;
            // Minimize r_j / (-row a_j) over negative coefficients. Compare
            // exact products of binary64 values and break ties by index.
            let mut candidates = Vec::new();
            for (j, a) in self.columns.iter().enumerate() {
                if basic[j] || self.phase_one[j] != 0. {
                    continue;
                }
                let pivot = compensated_dot(0., row.iter().zip(a).map(|(&p, &v)| (-p, v)));
                if !pivot.is_finite() {
                    return Err("numerical failure: nonfinite dual row".into());
                }
                if pivot > 0. {
                    candidates.push((j, pivot));
                }
            }
            if candidates.is_empty() {
                if self.proves_infeasibility(&row) {
                    return Ok(Decision::Infeasible);
                }
                return Err("numerical failure: could not verify infeasibility".into());
            };
            candidates.sort_by(|&(j, p), &(k, q)| {
                product_magnitude(reduced[j], q)
                    .cmp(&product_magnitude(reduced[k], p))
                    .then(j.cmp(&k))
            });
            // Tiny entries from cancellation can win a ratio test.
            // Any replacement must preserve dual feasibility to tolerance.
            // The final bound charges even sub-tolerance reduced costs.
            let mut max_step = f64::INFINITY;
            for (j, coefficient) in candidates {
                let step = reduced[j] / coefficient;
                if !step.is_finite() || step > max_step {
                    break;
                }
                let d = state
                    .basis
                    .solve(&self.columns[j], Direction::Normal)?
                    .values;
                let norm = d.iter().fold(0_f64, |m, v| m.max(v.abs()));
                let pivot = -unit[i] * d[i];
                if pivot > REPLACEMENT_PIVOT_RATIO_LIMIT * norm && pivot.recip().is_finite() {
                    return Ok(Decision::Exchange {
                        leaving: i,
                        entering: j,
                    });
                }
                max_step = max_step.min((reduced[j] + TOL) / coefficient);
            }
            return Err("numerical failure: unreliable dual pivot".into());
        }
        let mut primal = project_to_original_variables(model.names.len(), &state.basic, &x);
        for &j in &self.reflected {
            primal[j] = -primal[j];
        }
        let mut prices = Array1::zeros(model.rows.len());
        for (i, &row) in self.active.iter().enumerate() {
            prices[row] = model.rows[row].1.dual_price(y[i]);
        }
        let solution = Solution::checked(model, primal, pivots)?;
        validate(model, &solution, &prices)?;
        Ok(Decision::Done((solution, prices)))
    }
}

// Compute the dual objective in original coordinates. Each variable contributes
// the minimum of its reduced cost times x over its original interval.
fn validate(model: &Model, solution: &Solution, prices: &Array1<f64>) -> Result<(), String> {
    if violation(model, &solution.x) > ACCURACY {
        return Err("numerical failure: original primal residual".into());
    }
    let mut terms: Vec<_> = prices
        .iter()
        .copied()
        .zip(model.rhs.iter().copied())
        .collect();
    let mut caps = None;
    for (j, ((a, &c), bound)) in model
        .columns
        .iter()
        .zip(&model.costs)
        .zip(&model.bounds)
        .enumerate()
    {
        let r = compensated_dot(c, prices.iter().zip(a).map(|(&p, &v)| (-p, v)));
        let side = if r < 0. { bound.upper } else { bound.lower };
        if !r.is_finite() || (!side.is_finite() && r.abs() > ACCURACY) {
            return Err("numerical failure: original dual residual".into());
        }
        // An almost dual-feasible price can still miss a large improvement.
        // Price it at a proved cap for the *changed* RHS, or fail closed.
        let side = if r < 0. && !side.is_finite() {
            caps.get_or_insert_with(|| variable_caps(model))[j]
        } else {
            side
        };
        if r != 0. {
            if !side.is_finite() {
                return Err("numerical failure: unbounded dual residual".into());
            }
            // Propagated zero bounds can be subnormal after outward
            // rounding. Keep a lower bound even for a product underflow.
            if (r * side).abs() < 2. * f64::MIN_POSITIVE / f64::EPSILON {
                terms.push(((r * side).next_down(), 1.));
            } else {
                terms.push((r, side));
            }
        }
    }
    let gap = compensated_dot(-solution.objective, terms.into_iter());
    if !gap.is_finite() || gap.abs() > ACCURACY {
        return Err(format!("numerical failure: original duality gap {gap}"));
    }
    Ok(())
}

fn metrics(time: Duration, stats: &SolveStats, input: &InputTimes) -> String {
    format!(
        r#"{{"parse_ns":{},"import_ns":{},"solve_ns":{},"pivots":{},"lu":{},"eta":{},"limit_lu":{},"replacement_lu":{},"solve_lu":{},"verification_lu":{}}}"#,
        input.parse.as_nanos(),
        input.import.as_nanos(),
        time.as_nanos(),
        stats.pivots,
        stats.main + stats.auxiliary,
        stats.eta_phase_one + stats.eta_phase_two,
        stats.limit_lu,
        stats.replacement_lu,
        stats.solve_lu,
        stats.verification_lu
    )
}

pub fn reoptimize_mps(original: &str, changed: &str, mode: BasisMode) -> Result<(), String> {
    let (old, original_times) = parse_timed(original)?;
    let (new, changed_times) = parse_timed(changed)?;
    let (solution, _) = solve_pair(&old, &new, mode, &original_times, &changed_times)?;
    print_solution(&new, &solution, violation(&new, &solution.x))
}

pub(super) fn solve_pair(
    old: &Model,
    new: &Model,
    mode: BasisMode,
    original_times: &InputTimes,
    changed_times: &InputTimes,
) -> Result<(Solution, SolveStats), String> {
    if old.rows != new.rows
        || old.names != new.names
        || old.columns != new.columns
        || old.costs != new.costs
        || old.bounds != new.bounds
    {
        return Err("only RHS changes are supported".into());
    }
    let mut stats = SolveStats::default();
    let start = Instant::now();
    let (first, mut retained) =
        solve_retained(old, mode, &mut stats).map_err(|e| format!("initial solve: {e}"))?;
    if violation(old, &first.x) > ACCURACY {
        return Err("numerical failure: initial primal residual".into());
    }
    let initial = metrics(start.elapsed(), &stats, original_times);
    let start = Instant::now();
    let mut warm_stats = SolveStats::default();
    let result = (|| {
        if new.bounds.iter().any(VariableBounds::is_fixed) {
            new.fixed_and_active()?;
        }
        match retained.as_mut() {
            Some(basis) => basis.reoptimize(new, &mut warm_stats),
            None => {
                let prices = Array1::zeros(new.rows.len());
                validate(new, &first, &prices)?;
                Ok((first, prices))
            }
        }
    })();
    let warm = metrics(start.elapsed(), &warm_stats, changed_times);
    let prices = result
        .as_ref()
        .map_or(&[][..], |(_, y)| y.as_slice().unwrap());
    eprintln!(r#"{{"initial":{initial},"warm":{warm},"prices":{prices:?}}}"#);
    Ok((result?.0, warm_stats))
}
