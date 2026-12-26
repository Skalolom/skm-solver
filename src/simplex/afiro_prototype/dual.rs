//! Dual revised simplex for cold starts and retained bases.
use super::*;
use crate::simplex::products::scale_for_retry;

pub(super) struct WarmBasis {
    pub(super) state: SimplexState,
    pub(super) columns: Vec<Array1<f64>>,
    pub(super) phase_one: Vec<f64>,
    pub(super) costs: Vec<f64>,
    // Original row indices preceding the generated variable-bound rows.
    pub(super) active: Vec<usize>,
    pub(super) variables: VariableMap,
    pub(super) rhs: Array1<f64>,
}

const ACCURACY: f64 = 1e-7;
type Optimum = (Solution, Array1<f64>);

enum DualPhase {
    One { upper: Vec<bool> },
    VerifyPoint,
    Two,
}

enum DualOutcome {
    DualFeasible,
    ImprovingRay(Array1<f64>),
    CandidatePoint(Array1<f64>),
    Optimal(Optimum),
}

impl WarmBasis {
    pub(super) fn cold_start(
        &mut self,
        normalized: &Model,
        original: &Model,
        stats: &mut SolveStats,
    ) -> Result<Optimum, String> {
        // Phase I minimizes the original cost on A x = 0. Temporarily cap
        // negative-cost variables at 1 and start them at that upper bound.
        // With zero-cost logical basics, all signed reduced costs are now
        // nonnegative. Any improving recession direction can be scaled to
        // fit the caps, while x = 0 is always feasible.
        if self.costs.iter().any(|&c| c < 0.) {
            stats.dual_phase_one = true;
            let upper = self.costs.iter().map(|&c| c < 0.).collect();
            match self.iterate(normalized, stats, DualPhase::One { upper })? {
                DualOutcome::DualFeasible => (),
                DualOutcome::ImprovingRay(ray) => {
                    return self.verify_unbounded(normalized, stats, &ray);
                }
                _ => return Err("numerical failure: dual Phase I inconclusive".into()),
            }
        }
        #[cfg(test)]
        basis_checks::check_dual_transition(self);
        self.state.optimizing = true;
        self.reoptimize(original, stats)
    }

    fn verify_unbounded(
        &mut self,
        model: &Model,
        stats: &mut SolveStats,
        ray: &Array1<f64>,
    ) -> Result<Optimum, String> {
        // A ray alone says nothing about feasibility. A zero objective
        // makes this basis dual feasible for a separate search on the
        // actual RHS, including the normalized variable-bound rows.
        self.costs.fill(0.);
        let DualOutcome::CandidatePoint(point) =
            self.iterate(model, stats, DualPhase::VerifyPoint)?
        else {
            return Err("numerical failure: no candidate point".into());
        };
        // A fractional equality may need a different point along the
        // ray for an outward-rounded proof. Recheck each candidate.
        let verified = |x: &Array1<f64>| verified_feasible(model, x, &model.rhs);
        if verified(&point) || has_scaled_start(model, &point) {
            return Err("unbounded".into());
        }
        // A surplus may be the only nonbasic component increasing on
        // the ray. Try moving each increasing basic variable to its
        // next integer even when no structural column can enter.
        for (&value, &d) in point.iter().zip(ray) {
            if d > 0. && value.fract() != 0. {
                let step = (value.ceil() - value) / d;
                if verified(&(&point + &(ray * step))) {
                    return Err("unbounded".into());
                }
            }
        }
        if ray.iter().enumerate().any(|(j, &v)| {
            v > 0.
                && !self.state.basic.contains(&j)
                && has_verified_start(
                    model,
                    &self.columns,
                    &self.state.basic,
                    j,
                    &point,
                    ray,
                    stats,
                )
        }) {
            return Err("unbounded".into());
        }
        Err("numerical failure: no verified feasible point".into())
    }

    pub(super) fn reoptimize(
        &mut self,
        model: &Model,
        stats: &mut SolveStats,
    ) -> Result<Optimum, String> {
        for (i, &row) in self.active.iter().enumerate() {
            self.rhs[i] = model.rhs[row];
        }
        match self.iterate(model, stats, DualPhase::Two)? {
            DualOutcome::Optimal(optimum) => Ok(optimum),
            _ => Err("numerical failure: invalid dual decision".into()),
        }
    }

    fn iterate(
        &mut self,
        model: &Model,
        stats: &mut SolveStats,
        mut phase: DualPhase,
    ) -> Result<DualOutcome, String> {
        while stats.pivots < PIVOT_LIMIT {
            let mut leaves_at_upper = false;
            let decision = self.decide(model, stats.pivots, &phase, &mut leaves_at_upper);
            if self
                .state
                .refresh_if_needed(&self.columns, &decision, stats)?
            {
                continue;
            }
            let (leaving, entering) = match decision? {
                Decision::Exchange { leaving, entering } => (leaving, entering),
                Decision::Done(outcome) => return Ok(outcome),
                Decision::Infeasible => return Err("infeasible".into()),
                _ => return Err("numerical failure: invalid dual decision".into()),
            };
            let old = self.state.basic[leaving];
            self.state
                .exchange(&self.columns, leaving, entering, stats)?;
            if let DualPhase::One { upper } = &mut phase {
                upper[old] = leaves_at_upper;
                upper[entering] = false;
            }
        }
        Err("numerical failure: dual pivot limit reached".into())
    }

    fn decide(
        &self,
        model: &Model,
        pivots: usize,
        phase: &DualPhase,
        leaves_at_upper: &mut bool,
    ) -> Result<Decision<DualOutcome>, String> {
        let state = &self.state;
        let upper = match phase {
            DualPhase::One { upper } => upper.as_slice(),
            _ => &[],
        };
        let phase_one = matches!(phase, DualPhase::One { .. });
        let sign = |j| if phase_one && upper[j] { -1. } else { 1. };
        // Nonbasic variables at their temporary cap contribute A_j to
        // the LHS. Rebuild the RHS so a retry never accumulates drift.
        let auxiliary;
        let rhs = if phase_one {
            auxiliary = Array1::from_shape_fn(self.rhs.len(), |i| {
                compensated_dot(
                    0.,
                    self.columns
                        .iter()
                        .zip(upper)
                        .filter(|&(_, &at_cap)| at_cap)
                        .map(|(a, _)| (-a[i], 1.)),
                )
            });
            &auxiliary
        } else {
            &self.rhs
        };
        let mut x = state.basis.solve(rhs, Direction::Normal)?.values;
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
            let residual = point.basis_residual(rhs, &x, None);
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
        let above_cap = |i: usize| phase_one && self.costs[state.basic[i]] < 0. && x[i] > 1.;
        let leaving = (0..state.basic.len())
            .filter(|&i| {
                above_cap(i) || x[i] < 0. || (self.phase_one[state.basic[i]] != 0. && x[i] > 0.)
            })
            .min_by_key(|&i| state.basic[i]);
        let mut basic = vec![false; self.columns.len()];
        for &j in &state.basic {
            basic[j] = true;
        }
        let mut reduced = vec![0.; self.columns.len()];
        let mut price = |costs: &[f64], prices: &Array1<f64>, accuracy: f64| {
            for (j, a) in self.columns.iter().enumerate() {
                if self.phase_one[j] != 0. {
                    continue;
                }
                let terms = prices.iter().zip(a).map(|(&p, &v)| (-p, v));
                let r = sign(j) * compensated_dot(costs[j], terms);
                if !r.is_finite() || r < -accuracy || (basic[j] && r > accuracy) {
                    return Err((j, r));
                }
                reduced[j] = r.max(0.);
            }
            Ok(())
        };
        let lost = |(j, r)| format!("numerical failure: lost dual feasibility at column {j} ({r})");
        let mut step_tol = TOL;
        if let Err(failure) = price(&self.costs, &y, ACCURACY) {
            if failure.1.is_finite() || phase_one || leaving.is_none() {
                return Err(lost(failure));
            }
            // An intermediate reduced cost may overflow even when its
            // ratio to the pivot is finite. Change objective units for
            // this ratio test only, including both absolute tolerances.
            let (prices, divisor) = scale_for_retry(&y).ok_or_else(|| lost(failure))?;
            if self
                .costs
                .iter()
                .chain([&ACCURACY, &TOL])
                .any(|&v| v / divisor * divisor != v)
            {
                return Err(lost(failure));
            }
            let costs: Vec<_> = self.costs.iter().map(|c| c / divisor).collect();
            price(&costs, &prices, ACCURACY / divisor).map_err(lost)?;
            step_tol /= divisor;
        }
        // Once no temporary upper bound carries a negative reduced
        // cost we can drop all caps and restore the original RHS.
        if phase_one && !upper.iter().any(|&at_cap| at_cap) {
            return Ok(Decision::Done(DualOutcome::DualFeasible));
        }
        if let Some(i) = leaving {
            *leaves_at_upper = above_cap(i);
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
                let pivot =
                    sign(j) * compensated_dot(0., row.iter().zip(a).map(|(&p, &v)| (-p, v)));
                if !pivot.is_finite() {
                    return Err("numerical failure: nonfinite dual row".into());
                }
                if pivot > 0. {
                    candidates.push((j, pivot));
                }
            }
            let no_candidate = candidates.is_empty();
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
                let pivot = -unit[i] * sign(j) * d[i];
                if pivot > REPLACEMENT_PIVOT_RATIO_LIMIT * norm && pivot.recip().is_finite() {
                    return Ok(Decision::Exchange {
                        leaving: i,
                        entering: j,
                    });
                }
                max_step = max_step.min((reduced[j] + step_tol) / coefficient);
            }
            // A rounded zero on the opposite of a basic column can look
            // like a tiny pivot. Require the same proof as for an empty row.
            if !phase_one && proves_infeasibility(&row, &self.columns, &self.phase_one, &self.rhs) {
                return Ok(Decision::Infeasible);
            }
            return Err(if no_candidate {
                "numerical failure: could not verify infeasibility".into()
            } else {
                "numerical failure: unreliable dual pivot".into()
            });
        }
        if phase_one {
            let mut ray = project_to_original_variables(model.names.len(), &state.basic, &x);
            for (v, &cap) in ray.iter_mut().zip(upper) {
                if cap {
                    *v = 1.;
                }
            }
            if has_verified_improving_ray(model, &ray) {
                return Ok(Decision::Done(DualOutcome::ImprovingRay(ray)));
            }
            // A cap still carrying a material price cannot be removed.
            // Use the tighter pivot tolerance for this potential sign
            // reversal. Phase II also charges any residual to the gap.
            if upper.iter().zip(reduced).all(|(&cap, r)| !cap || r <= TOL) {
                return Ok(Decision::Done(DualOutcome::DualFeasible));
            }
            return Err("numerical failure: no dual-feasible basis".into());
        }
        if matches!(phase, DualPhase::VerifyPoint) {
            let primal = project_to_original_variables(model.names.len(), &state.basic, &x);
            return Ok(Decision::Done(DualOutcome::CandidatePoint(primal)));
        }
        let negative_parts = self.variables.negative_parts();
        let primal = self.variables.restore(project_to_original_variables(
            negative_parts.end,
            &state.basic,
            &x,
        ));
        let solution = Solution::checked(model, primal, pivots).map_err(numerical_failure)?;
        let original_prices = |y: &Array1<f64>| {
            let mut prices = Array1::zeros(model.rows.len());
            for (i, &row) in self.active.iter().enumerate() {
                prices[row] = model.rows[row].1.dual_price(y[i]);
            }
            prices
        };
        let prices = original_prices(&y);
        if let Err(error) = validate(model, &solution, &prices) {
            // Retry on fresh factors first. A tiny negative reduced cost
            // on an uncapped column cannot simply be rounded to zero.
            if !state.basis.is_fresh() {
                return Err(error);
            }
            // Aim just inside the dual constraints Bᵀy <= c_B. A few
            // rounding units leave room for the transpose solve. This
            // only proposes prices; the original costs and gap still
            // decide acceptance, including all nonbasic columns.
            // Retry closer to the boundary when the RHS magnifies
            // even this margin into a material objective gap.
            for units in [8., 1.] {
                let interior = Array1::from_shape_fn(cb.len(), |i| {
                    // For a negative part, move toward the interior in
                    // original coordinates by reversing the perturbation.
                    let c = cb[i];
                    let negative_part = negative_parts.contains(&state.basic[i]);
                    let step = units * f64::EPSILON * c.abs().max(1.);
                    if negative_part { c + step } else { c - step }
                });
                let candidate = state.basis.solve(&interior, Direction::Transpose)?.values;
                let prices = original_prices(&candidate);
                if validate(model, &solution, &prices).is_ok() {
                    return Ok(Decision::Done(DualOutcome::Optimal((solution, prices))));
                }
            }
            return Err(error);
        }
        Ok(Decision::Done(DualOutcome::Optimal((solution, prices))))
    }
}

// Rows containing only x can bound even a free variable. Dividing by a
// negative coefficient reverses the inequality. Round both endpoints out.
fn singleton_bounds(model: &Model, j: usize) -> VariableBounds {
    let mut bounds = VariableBounds {
        lower: f64::NEG_INFINITY,
        upper: f64::INFINITY,
    };
    for (i, (_, kind)) in model.rows.iter().enumerate() {
        let a = model.columns[j][i];
        if a == 0.
            || model
                .columns
                .iter()
                .enumerate()
                .any(|(k, col)| k != j && col[i] != 0.)
        {
            continue;
        }
        let value = model.rhs[i] / a;
        if (a > 0. && kind.has_lower()) || (a < 0. && kind.has_upper()) {
            bounds.lower = bounds.lower.max(value.next_down());
        }
        if (a > 0. && kind.has_upper()) || (a < 0. && kind.has_lower()) {
            bounds.upper = bounds.upper.min(value.next_up());
        }
    }
    bounds
}

// A rounded price can leave a residual on a free column even when the
// coupled row proves a bound. For 3X + Y = b, price 1/3 gives the scaled
// identity 3(X + Y) = b + 2Y. Verify the entire bound before dividing by q.
fn scaled_dual_bound(model: &Model, prices: &Array1<f64>, q: f64) -> Option<f64> {
    let p = prices.mapv(|y| (q * y).round());
    if p.iter()
        .zip(prices)
        .any(|(&n, &y)| !n.is_finite() || n / q != y)
    {
        return None;
    }

    let mut terms: Vec<_> = p.iter().copied().zip(model.rhs.iter().copied()).collect();
    for ((a, &cost), bounds) in model.columns.iter().zip(&model.costs).zip(&model.bounds) {
        // Enclose q*c - Aᵀp from both sides with outward rounding. Both
        // endpoints must be zero for an unrestricted variable.
        let lower = |sign: f64| {
            sum_products_lower(
                std::iter::once((sign * cost, q))
                    .chain(p.iter().zip(a).map(|(&n, &v)| (-sign * n, v))),
            )
        };
        let mut contribution = f64::INFINITY;
        for r in [lower(1.), -lower(-1.)] {
            let side = if r == 0. {
                0.
            } else {
                bounds.minimizing_endpoint(r)
            };
            if !r.is_finite() || !side.is_finite() {
                return None;
            }
            contribution = contribution.min(sum_products_lower(std::iter::once((r, side))));
        }
        terms.push((contribution, 1.));
    }
    let scaled = sum_products_lower(terms.into_iter());
    let mut bound = scaled / q;
    // A nonzero remainder is at least one subnormal unit since q is
    // integral. The fused operation detects upward rounding without
    // widening exact quotients, where one ulp can exceed the gap limit.
    if bound.mul_add(q, -scaled) > 0. {
        bound = bound.next_down();
    }
    bound.is_finite().then_some(bound)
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
    let mut free_corrections = Vec::new();
    let mut needs_scaled_bound = false;
    // The omitted fixed activity also contributes zero to yᵀAx. Pricing
    // its columns individually could round away a small fixed cost before
    // the opposite products cancel. Retain every price for yᵀb above.
    let mut fixed_prices = prices.clone();
    for row in model.cancelling_fixed_rows() {
        fixed_prices[row] = 0.;
    }
    for (j, ((a, &c), bound)) in model
        .columns
        .iter()
        .zip(&model.costs)
        .zip(&model.bounds)
        .enumerate()
    {
        let column_prices = if bound.is_fixed() {
            &fixed_prices
        } else {
            prices
        };
        let parts = dot_partials(c, column_prices.iter().zip(a).map(|(&p, &v)| (-p, v)))
            .ok_or("numerical failure: original dual residual")?;
        // Use the rounded reduced cost to choose an endpoint only. A low
        // part lost to rounding can become material at a large bound.
        let r: f64 = parts.iter().sum();
        if r == 0. {
            continue;
        }
        let side = bound.minimizing_endpoint(r);
        if !r.is_finite() || (!side.is_finite() && r.abs() > ACCURACY) {
            return Err("numerical failure: original dual residual".into());
        }
        // An almost dual-feasible price can still miss a large improvement.
        // Price it at a proved cap for the *changed* RHS, or fail closed.
        let free = bound.is_free();
        let side = if free {
            singleton_bounds(model, j).minimizing_endpoint(r)
        } else if r < 0. && !side.is_finite() {
            caps.get_or_insert_with(|| variable_caps(model))[j]
        } else {
            side
        };
        if free && !side.is_finite() {
            needs_scaled_bound = true;
            continue;
        }
        if !side.is_finite() {
            return Err("numerical failure: unbounded dual residual".into());
        }
        let target = if free {
            &mut free_corrections
        } else {
            &mut terms
        };
        for part in parts {
            if part == 0. || side == 0. {
                continue;
            }
            // Propagated zero bounds can be subnormal after outward
            // rounding. Keep a lower bound even for a product underflow.
            let product = part * side;
            if product.abs() < 2. * f64::MIN_POSITIVE / f64::EPSILON {
                target.push((product.next_down(), 1.));
            } else {
                target.push((part, side));
            }
        }
    }
    // Free variables have no bound multiplier. Verify the reported prices
    // themselves as well as the bound corrected for any rounding residual.
    check_gap(model, solution, &terms)?;
    if needs_scaled_bound {
        // As for fractional feasibility certificates, the denominator
        // limit bounds search work. It never relaxes the gap tolerance.
        for q in 2..=128 {
            if let Some(bound) = scaled_dual_bound(model, prices, f64::from(q))
                && check_gap(model, solution, &[(bound, 1.)]).is_ok()
            {
                return Ok(());
            }
        }
        return Err("numerical failure: unbounded dual residual".into());
    }
    if !free_corrections.is_empty() {
        terms.extend(free_corrections);
        check_gap(model, solution, &terms)?;
    }
    Ok(())
}

fn check_gap(model: &Model, solution: &Solution, terms: &[(f64, f64)]) -> Result<(), String> {
    // Rounding cᵀx to the reported objective can mask a gap just
    // outside tolerance. Include the original products in the sum too.
    let dual = terms.iter().copied();
    let primal = model.costs.iter().zip(&solution.x).map(|(&c, &x)| (-c, x));
    check_objective_tolerance(-solution.objective, dual.clone())
        .and_then(|()| check_objective_tolerance(0., dual.chain(primal)))
        .map_err(|gap| format!("numerical failure: original duality gap {gap}"))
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

pub fn reoptimize_mps(original: &str, changed: &str, options: SolveOptions) -> Result<(), String> {
    let (old, original_times) = parse_timed(original)?;
    let (new, changed_times) = parse_timed(changed)?;
    let (solution, _) = solve_pair(&old, &new, options, &original_times, &changed_times)?;
    print_solution(&new, &solution, violation(&new, &solution.x))
}

pub(super) fn solve_pair(
    old: &Model,
    new: &Model,
    options: SolveOptions,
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
        solve_retained(old, options, &mut stats).map_err(|e| format!("initial solve: {e}"))?;
    if violation(old, &first.x) > ACCURACY {
        return Err("initial solve: numerical failure: initial primal residual".into());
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
    eprintln!(
        r#"{{"initial_algorithm":"{}","initial":{initial},"warm":{warm},"prices":{prices:?}}}"#,
        options.algorithm.name()
    );
    Ok((result?.0, warm_stats))
}
