//! Primal and dual revised simplex for MPS models.
//! Minimization with MPS LO, UP, FX and FR bounds, equalities and one-sided rows.
//! All row senses accept finite signed right-hand sides.

mod dual;
use dual::WarmBasis;
pub use dual::reoptimize_mps;

use super::basis_probe::{
    Basis, Direction, REPLACEMENT_PIVOT_RATIO_LIMIT, RecoveryPolicy, SolveReport,
};
use ndarray::{Array1, Array2};
use std::cmp::Ordering;
use std::collections::BTreeMap;
use std::time::{Duration, Instant};

const AFIRO: &str = include_str!("../../docs/benchmarks/mathematical-benchmark-v1/afiro.mps");
const PIVOT_LIMIT: usize = 10_000;
const TOL: f64 = 1e-9;
const OBJECTIVE_GAP_TOL: f64 = 1e-7;

#[derive(Clone, Copy, PartialEq, Eq)]
enum RowKind {
    Upper,
    Lower,
    Equality,
}

impl RowKind {
    fn has_lower(self) -> bool {
        self != Self::Upper
    }

    fn has_upper(self) -> bool {
        self != Self::Lower
    }

    fn dual_price(self, price: f64) -> f64 {
        match self {
            Self::Upper => price.min(0.),
            Self::Lower => price.max(0.),
            Self::Equality => price,
        }
    }

    fn violation(self, residual: f64) -> f64 {
        match self {
            Self::Upper => residual.max(0.),
            Self::Lower => (-residual).max(0.),
            Self::Equality => residual.abs(),
        }
    }
}

#[derive(Clone, Copy, PartialEq)]
struct VariableBounds {
    lower: f64,
    upper: f64,
}

impl VariableBounds {
    const NONNEGATIVE: Self = Self {
        lower: 0.,
        upper: f64::INFINITY,
    };

    fn is_fixed(&self) -> bool {
        self.lower == self.upper
    }

    fn is_free(&self) -> bool {
        self.lower == f64::NEG_INFINITY && self.upper == f64::INFINITY
    }

    fn minimizing_endpoint(&self, coefficient: f64) -> f64 {
        if coefficient < 0. {
            self.upper
        } else {
            self.lower
        }
    }
}

// Omitted endpoints use MPS defaults. FR explicitly sets both infinities
// and therefore conflicts with any other bound on the same variable.
#[derive(Default)]
struct MpsBounds {
    lower: Option<f64>,
    upper: Option<f64>,
}

impl MpsBounds {
    fn resolve(self) -> VariableBounds {
        let upper = self.upper.unwrap_or(f64::INFINITY);
        let default_lower = if upper < 0. { f64::NEG_INFINITY } else { 0. };
        VariableBounds {
            lower: self.lower.unwrap_or(default_lower),
            upper,
        }
    }
}

struct Model {
    name: String,
    rows: Vec<(String, RowKind)>,
    rhs: Array1<f64>,
    names: Vec<String>,
    columns: Vec<Array1<f64>>,
    costs: Vec<f64>,
    bounds: Vec<VariableBounds>,
}

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum CoefficientTarget {
    Objective,
    Row(usize),
}

impl Model {
    fn coefficient_mut(&mut self, column: usize, target: CoefficientTarget) -> &mut f64 {
        match target {
            CoefficientTarget::Row(i) => &mut self.columns[column][i],
            CoefficientTarget::Objective => &mut self.costs[column],
        }
    }

    fn has_row_bound_conflict(&self) -> bool {
        self.rows.iter().enumerate().any(|(i, (_, kind))| {
            // Write each side as a·x <= b. Only a downward-rounded minimum
            // strictly above b proves infeasibility, even for a tight row.
            let impossible = |sign: f64| {
                let terms = self
                    .columns
                    .iter()
                    .zip(&self.bounds)
                    .map(|(column, bounds)| {
                        let a = sign * column[i];
                        (a, bounds.minimizing_endpoint(a))
                    });
                let minimum = sum_products_lower(terms);
                minimum.is_finite() && minimum > sign * self.rhs[i]
            };
            (kind.has_upper() && impossible(1.)) || (kind.has_lower() && impossible(-1.))
        })
    }

    fn fixed_and_active(&self) -> Result<(Array1<f64>, Vec<usize>), String> {
        let fixed = Array1::from_iter(
            self.bounds
                .iter()
                .map(|b| if b.is_fixed() { b.lower } else { 0. }),
        );
        let active = active_rows(self, &fixed)?;
        Ok((fixed, active))
    }

    fn column_index(&self, name: &str) -> Option<usize> {
        self.names.iter().position(|v| v == name)
    }

    // Both basis construction and the dual bound can omit a row's fixed
    // terms if their sum is exactly zero, independently of RHS changes.
    fn cancelling_fixed_rows(&self) -> impl Iterator<Item = usize> {
        let fixed: Vec<_> = self
            .bounds
            .iter()
            .enumerate()
            .filter(|(_, b)| b.is_fixed() && b.lower != 0.)
            .map(|(j, b)| (j, b.lower))
            .collect();
        (0..self.rows.len()).filter(move |&i| {
            fixed.len() >= 2
                && fixed.iter().any(|&(j, _)| self.columns[j][i] != 0.)
                && compensated_dot(0., fixed.iter().map(|&(j, x)| (self.columns[j][i], x))) == 0.
        })
    }

    fn row_terms(&self, i: usize, x: &Array1<f64>) -> impl Iterator<Item = (f64, f64)> {
        self.columns
            .iter()
            .zip(x)
            .map(move |(a, &value)| (a[i], value))
    }

    fn row_residual(&self, i: usize, x: &Array1<f64>) -> f64 {
        // Rounding large products before cancellation can hide a violation
        // even when the objective is insensitive to the error.
        compensated_dot(-self.rhs[i], self.row_terms(i, x))
    }

    // A singleton column can absorb its row's residual without affecting
    // another row. Keep the low part separate when x + dx would round to x.
    fn singleton_corrections(
        &self,
        point: &Array1<f64>,
        coupled: &Array1<f64>,
    ) -> Option<Array1<f64>> {
        let mut singleton = Array1::zeros(point.len());
        for (i, &(_, kind)) in self.rows.iter().enumerate() {
            let terms = || self.row_terms(i, point).chain(self.row_terms(i, coupled));
            let residual = compensated_dot(-self.rhs[i], terms());
            if !residual.is_finite() {
                return None;
            }
            if kind.violation(residual) == 0. {
                continue;
            }
            let j = self
                .columns
                .iter()
                .position(|a| a[i].abs() == 1. && a.iter().filter(|&&v| v != 0.).count() == 1)?;
            let a = self.columns[j][i];
            singleton[j] = -residual * a;
            let terms = terms().chain([(a, singleton[j])]);
            let value =
                compensated_dot(point[j], [(1., coupled[j]), (1., singleton[j])].into_iter());
            if !value.is_finite() || value < 0. || compensated_dot(-self.rhs[i], terms) != 0. {
                return None;
            }
        }
        Some(singleton)
    }
}

fn finite_number(text: &str, line: &str) -> Result<f64, String> {
    let value: f64 = text
        .parse()
        .map_err(|_| format!("invalid number: {line}"))?;
    if !value.is_finite() {
        return Err(format!("nonfinite number: {line}"));
    }
    // Rounding a negative UP to zero would also change its default lower bound.
    if value == 0.
        && text
            .split(['e', 'E'])
            .next()
            .is_some_and(|mantissa| mantissa.bytes().any(|b| matches!(b, b'1'..=b'9')))
    {
        return Err(format!("number underflow: {line}"));
    }
    Ok(value)
}

fn parse_model_name(fields: &[&str], line: &str) -> Result<String, String> {
    let (name, annotation) = fields.split_first().unwrap_or((&"", &[]));
    // A(1)B is a name, but a standalone (BASE) is only an annotation.
    let mut has_name = false;
    let mut depth = 0usize;
    for byte in name.bytes() {
        match byte {
            b'(' => depth += 1,
            b')' if depth == 0 => return Err(format!("invalid model name: {line}")),
            b')' => depth -= 1,
            _ if depth == 0 => has_name = true,
            _ => {}
        }
    }
    if depth != 0 {
        return Err(format!("invalid model name: {line}"));
    }
    if !has_name {
        return Err(format!("missing model name: {line}"));
    }
    if !annotation.is_empty() {
        let note = annotation.join(" ");
        let content = note.strip_prefix('(').and_then(|s| s.strip_suffix(')'));
        if content.is_none_or(|s| s.trim().is_empty() || s.contains(['(', ')'])) {
            return Err(format!("invalid NAME annotation: {line}"));
        }
    }
    Ok(name.to_string())
}

#[cfg(test)]
fn parse(input: &str) -> Result<Model, String> {
    parse_timed(input).map(|(model, _)| model)
}

struct InputTimes {
    parse: Duration,
    import: Duration,
}

fn parse_timed(input: &str) -> Result<(Model, InputTimes), String> {
    let start = Instant::now();
    let records: Vec<_> = input
        .lines()
        .filter(|l| !l.trim().is_empty() && !l.starts_with('*'))
        .map(|line| (line, line.split_whitespace().collect::<Vec<_>>()))
        .collect();
    let parse = start.elapsed();
    let start = Instant::now();
    let model = import_records(records)?;
    Ok((
        model,
        InputTimes {
            parse,
            import: start.elapsed(),
        },
    ))
}

fn import_records(records: Vec<(&str, Vec<&str>)>) -> Result<Model, String> {
    let mut model = Model {
        name: String::new(),
        rows: vec![],
        rhs: Array1::zeros(0),
        names: vec![],
        columns: vec![],
        costs: vec![],
        bounds: vec![],
    };
    let mut section = "";
    let mut objective = None;
    let mut rhs_name = None;
    let mut rhs_assigned = Vec::new();
    let mut bound_name = None;
    let mut declared_bounds = Vec::<MpsBounds>::new();
    let mut repeated = BTreeMap::<(usize, CoefficientTarget), Vec<f64>>::new();
    for (line, fields) in records {
        if !line.starts_with(char::is_whitespace) {
            match fields.as_slice() {
                ["NAME", fields @ ..] if section.is_empty() => {
                    model.name = parse_model_name(fields, line)?;
                    section = "NAME";
                }
                ["ROWS"] if section == "NAME" => section = "ROWS",
                ["COLUMNS"] if section == "ROWS" && objective.is_some() => {
                    model.rhs = Array1::zeros(model.rows.len());
                    section = "COLUMNS";
                }
                ["RHS"] if section == "COLUMNS" => {
                    rhs_assigned.resize(model.rows.len(), false);
                    section = "RHS";
                }
                ["BOUNDS"] if matches!(section, "COLUMNS" | "RHS") => section = "BOUNDS",
                ["ENDATA"]
                    if matches!(section, "COLUMNS" | "RHS" | "BOUNDS")
                        && !model.names.is_empty() =>
                {
                    if section == "BOUNDS" && bound_name.is_none() {
                        return Err("empty BOUNDS section".into());
                    }
                    if model.rows.is_empty() && bound_name.is_none() {
                        return Err("missing constraints or bounds".into());
                    }
                    model.bounds = declared_bounds
                        .into_iter()
                        .map(MpsBounds::resolve)
                        .collect();
                    for ((j, target), mut entries) in repeated {
                        *model.coefficient_mut(j, target) = verified_coefficient_sum(&mut entries)
                            .ok_or_else(|| {
                                let kind = match target {
                                    CoefficientTarget::Row(_) => "row",
                                    CoefficientTarget::Objective => "objective",
                                };
                                format!("numerical failure: inexact sum of {kind} coefficients")
                            })?;
                    }
                    return Ok(model);
                }
                _ => return Err(format!("unsupported MPS header: {line}")),
            }
            continue;
        }
        if section == "ROWS" {
            let [kind, name] = fields.as_slice() else {
                return Err(format!("invalid row: {line}"));
            };
            if objective == Some(*name) || model.rows.iter().any(|(r, _)| r == name) {
                return Err(format!("duplicate row: {name}"));
            }
            match *kind {
                "N" if objective.is_none() => objective = Some(*name),
                "L" => model.rows.push((name.to_string(), RowKind::Upper)),
                "G" => model.rows.push((name.to_string(), RowKind::Lower)),
                "E" => model.rows.push((name.to_string(), RowKind::Equality)),
                _ => return Err(format!("unsupported row: {line}")),
            }
            continue;
        }
        if section == "BOUNDS" {
            let kind = fields[0];
            let [_, set, name, values @ ..] = fields.as_slice() else {
                return Err(format!("invalid {kind} record: {line}"));
            };
            let (lower, upper) = match (kind, values) {
                ("FR", []) => (Some(f64::NEG_INFINITY), Some(f64::INFINITY)),
                ("LO", [text]) => (Some(finite_number(text, line)?), None),
                ("UP", [text]) => (None, Some(finite_number(text, line)?)),
                ("FX", [text]) => {
                    let value = finite_number(text, line)?;
                    (Some(value), Some(value))
                }
                ("FR" | "LO" | "UP" | "FX", _) => {
                    return Err(format!("invalid {kind} record: {line}"));
                }
                _ => return Err(format!("unsupported bound type: {kind}")),
            };
            if bound_name.replace(*set).is_some_and(|old| old != *set) {
                return Err("multiple bound sets unsupported".into());
            }
            let j = model
                .column_index(name)
                .ok_or_else(|| format!("unknown bound variable: {name}"))?;
            let bounds = &mut declared_bounds[j];
            if (lower.is_some() && bounds.lower.is_some())
                || (upper.is_some() && bounds.upper.is_some())
            {
                return Err(format!(
                    "duplicate {kind} bound or conflicting bounds for {name}"
                ));
            }
            bounds.lower = lower.or(bounds.lower);
            bounds.upper = upper.or(bounds.upper);
            continue;
        }
        if !matches!(section, "COLUMNS" | "RHS") || !matches!(fields.len(), 3 | 5) {
            return Err(format!("invalid MPS record: {line}"));
        }
        let name = fields[0];
        let col = if section == "COLUMNS" {
            Some(model.column_index(name).unwrap_or_else(|| {
                model.names.push(name.to_owned());
                declared_bounds.push(MpsBounds::default());
                model.columns.push(Array1::zeros(model.rows.len()));
                model.costs.push(0.);
                model.names.len() - 1
            }))
        } else {
            if rhs_name.replace(name).is_some_and(|old| old != name) {
                return Err("multiple RHS vectors unsupported".into());
            }
            None
        };
        for pair in fields[1..].as_chunks::<2>().0 {
            let value = finite_number(pair[1], line)?;
            let target = if Some(pair[0]) == objective {
                CoefficientTarget::Objective
            } else {
                let i = model
                    .rows
                    .iter()
                    .position(|(r, _)| r == pair[0])
                    .ok_or_else(|| format!("unknown row: {}", pair[0]))?;
                CoefficientTarget::Row(i)
            };
            if let Some(j) = col {
                let coefficient = model.coefficient_mut(j, target);
                if *coefficient == 0. {
                    *coefficient = value;
                } else {
                    repeated
                        .entry((j, target))
                        .or_insert_with(|| vec![*coefficient])
                        .push(value);
                }
            } else {
                let CoefficientTarget::Row(i) = target else {
                    return Err("objective offsets unsupported".into());
                };
                if rhs_assigned[i] {
                    return Err(format!("duplicate RHS for row {}", pair[0]));
                }
                rhs_assigned[i] = true;
                model.rhs[i] = value;
            }
        }
    }
    Err("missing ENDATA".into())
}

fn cancellation_order(entries: &mut [f64]) -> impl Iterator<Item = f64> + Clone {
    // Choose a deterministic order that cancels large opposite terms
    // before like signs can overflow. The estimate only guides ordering.
    entries.sort_unstable_by(f64::total_cmp);
    let mut remaining = entries.iter();
    let mut estimate = 0.;
    std::iter::from_fn(move || {
        let &value = if estimate > 0. {
            remaining.next()?
        } else {
            remaining.next_back()?
        };
        estimate += value;
        Some(value)
    })
}

fn verified_coefficient_sum(entries: &mut [f64]) -> Option<f64> {
    let terms = cancellation_order(entries).map(|value| (value, 1.));
    let sum = compensated_dot(0., terms.clone());
    // Include the candidate in the compensated sum. Subtracting it after
    // rounding can hide a ray or falsely prove a row bound conflict.
    (sum.is_finite() && compensated_dot(0., terms.chain([(-sum, 1.)])) == 0.).then_some(sum)
}

struct Solution {
    x: Array1<f64>,
    objective: f64,
    pivots: usize,
}

impl Solution {
    fn checked(model: &Model, x: Array1<f64>, pivots: usize) -> Result<Self, String> {
        let terms = model.costs.iter().copied().zip(x.iter().copied());
        let objective = compensated_dot(0., terms.clone());
        if !objective.is_finite() && terms.clone().any(|(a, b)| !(a * b).is_finite()) {
            return Err("numerical failure: nonfinite objective".into());
        }
        check_objective_tolerance(-objective, terms)
            .map_err(|_| "numerical failure: cannot verify reported objective")?;
        Ok(Self {
            x,
            objective,
            pivots,
        })
    }
}

// Compare both sides before rounding the error. A product such as
// 10 * 1e-8 rounds to the tolerance even though it exceeds it.
fn check_objective_tolerance(
    offset: f64,
    terms: impl Iterator<Item = (f64, f64)> + Clone,
) -> Result<(), f64> {
    let margin = |limit| compensated_dot(offset, terms.clone().chain([(limit, 1.)]));
    if margin(-OBJECTIVE_GAP_TOL) <= 0. && margin(OBJECTIVE_GAP_TOL) >= 0. {
        Ok(())
    } else {
        // The rounded value is only for diagnostics.
        Err(compensated_dot(offset, terms))
    }
}

// FastTwoSum recovers the small addend exactly iff the sum is exact.
fn sum_with_exactness(a: f64, b: f64) -> (f64, bool) {
    let (large, small) = if a.abs() >= b.abs() { (a, b) } else { (b, a) };
    let total = large + small;
    (total, total.is_finite() && total - large == small)
}

// Round down unless the operation is exact. Widening even an exact product
// can prevent verification of both sides of an equality.
fn dot_lower(left: impl Iterator<Item = f64>, right: &Array1<f64>) -> f64 {
    sum_products_lower(left.zip(right.iter().copied()))
}

fn sum_products_lower(terms: impl Iterator<Item = (f64, f64)>) -> f64 {
    terms
        .filter(|&(a, b)| a != 0. && b != 0.)
        .fold(0., |sum, (a, b)| {
            let product = a * b;
            let lower = if a.abs() == 1. || b.abs() == 1. || equal_products(a, b, product, 1.) {
                product
            } else {
                product.next_down()
            };
            let (total, exact) = sum_with_exactness(sum, lower);
            if exact { total } else { total.next_down() }
        })
}

// For a*x <= b, move each negative term to the right using a known
// variable cap. A second pass also sees caps from later rows.
fn variable_caps(model: &Model) -> Vec<f64> {
    let mut caps: Vec<_> = model.bounds.iter().map(|b| b.upper).collect();
    // Row propagation below requires nonnegative variables. Before
    // reflection, retain only the explicit caps for signed models.
    if model.bounds.iter().any(|b| b.lower < 0.) {
        return caps;
    }
    for _ in 0..2 {
        for (i, (_, kind)) in model.rows.iter().enumerate() {
            for sign in [1., -1.] {
                if (sign > 0. && !kind.has_upper()) || (sign < 0. && !kind.has_lower()) {
                    continue;
                }
                let mut rhs = sign * model.rhs[i];
                for (column, &cap) in model.columns.iter().zip(&caps) {
                    let a = sign * column[i];
                    if a < 0. {
                        rhs = (-a).mul_add(cap, rhs).next_up();
                    }
                }
                if rhs.is_finite() {
                    for (column, cap) in model.columns.iter().zip(&mut caps) {
                        let a = sign * column[i];
                        if a > 0. {
                            *cap = cap.min((rhs / a).next_up().max(0.));
                        }
                    }
                }
            }
        }
    }
    caps
}

fn objective_lower_bound(model: &Model, prices: &Array1<f64>, costs: &[f64]) -> Option<f64> {
    // Restrict multipliers to the sign of the original inequality. Charge
    // any remaining dual violation against a global variable upper bound.
    let dual: Vec<_> = prices
        .iter()
        .zip(&model.rows)
        .map(|(&price, (_, kind))| kind.dual_price(price))
        .collect();
    let mut lower = dot_lower(dual.iter().copied(), &model.rhs);
    let mut caps = None;
    for (j, (column, &cost)) in model.columns.iter().zip(costs).enumerate() {
        let activity_upper = -dot_lower(dual.iter().map(|&price| -price), column);
        if activity_upper <= cost {
            continue;
        }
        let cap = caps.get_or_insert_with(|| variable_caps(model))[j];
        if !cap.is_finite() {
            return None;
        }
        let reduced_lower = (cost - activity_upper).next_down();
        lower = (lower + (reduced_lower * cap).next_down()).next_down();
    }
    lower.is_finite().then_some(lower)
}

fn proves_infeasibility(
    row: &Array1<f64>,
    columns: &[Array1<f64>],
    phase_one: &[f64],
    rhs: &Array1<f64>,
) -> bool {
    // Farkas contradiction on the equivalent nonnegative system, including
    // all slack and bound columns: w^T A >= 0, yet w^T b < 0.
    let verified = |w: &Array1<f64>| {
        let upper = -dot_lower(w.iter().map(|&v| -v), rhs);
        upper.is_finite()
            && upper < 0.
            && columns
                .iter()
                .enumerate()
                .all(|(j, a)| phase_one[j] != 0. || dot_lower(w.iter().copied(), a) >= 0.)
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

// A tolerance-feasible point cannot establish a primal bound or unboundedness.
// Check the original constraints with outward rounding, using zero RHS for rays.
fn verified_feasible(model: &Model, x: &Array1<f64>, rhs: &Array1<f64>) -> bool {
    if x.iter().any(|&value| !value.is_finite() || value < 0.) {
        return false;
    }
    for (i, (_, kind)) in model.rows.iter().enumerate() {
        let meets_lower = !kind.has_lower()
            || dot_lower(model.columns.iter().map(|column| column[i]), x) >= rhs[i];
        let meets_upper = !kind.has_upper()
            || -dot_lower(model.columns.iter().map(|column| -column[i]), x) <= rhs[i];
        if !meets_lower || !meets_upper {
            return false;
        }
    }
    true
}

fn objective_upper_bound(model: &Model, x: &Array1<f64>) -> f64 {
    -dot_lower(model.costs.iter().map(|&cost| -cost), x)
}

fn factor_basis(
    columns: &[Array1<f64>],
    basic: &[usize],
    completed: &mut usize,
) -> Result<Basis, String> {
    let m = basic.len();
    let basis = Basis::factor(Array2::from_shape_fn((m, m), |(i, j)| columns[basic[j]][i]))?;
    // Count completed LUs even when a subsequent solve or check fails.
    *completed += 1;
    Ok(basis)
}

fn project_to_original_variables(
    original_count: usize,
    basic: &[usize],
    entries: &Array1<f64>,
) -> Array1<f64> {
    let mut x = Array1::zeros(original_count);
    for (&j, &value) in basic.iter().zip(entries) {
        if j < original_count {
            x[j] = value;
        }
    }
    x
}

// A point p/q can satisfy an equality even when no binary64 point does.
// Check A p against q b in the normalized model (bounds included). Reject
// rounded RHS products, since even a single ulp could hide a contradiction.
// The denominator limit bounds search work, never the proof tolerance.
fn has_scaled_start(model: &Model, point: &Array1<f64>) -> bool {
    (1..=128).any(|q| {
        let q = f64::from(q);
        let rhs = &model.rhs * q;
        if !model
            .rhs
            .iter()
            .zip(&rhs)
            .all(|(&b, &scaled)| equal_products(b, q, scaled, 1.))
        {
            return false;
        }
        let numerator = point.mapv(|v| (v * q).round());
        verified_feasible(model, &numerator, &rhs)
    })
}

fn has_verified_start(
    model: &Model,
    columns: &[Array1<f64>],
    basic: &[usize],
    entering: usize,
    point: &Array1<f64>,
    ray: &Array1<f64>,
    counts: &mut SolveStats,
) -> bool {
    if verified_feasible(model, point, &model.rhs) {
        return true;
    }
    // Fix one increasing fractional variable at its next integer and solve
    // for the others. Different choices can give different rounding errors.
    for (position, &fixed) in basic.iter().enumerate() {
        if fixed >= point.len() || ray[fixed] <= 0. || point[fixed].fract() == 0. {
            continue;
        }
        let value = point[fixed].ceil();
        let rhs = Array1::from_shape_fn(model.rows.len(), |i| {
            (-value).mul_add(columns[fixed][i], model.rhs[i])
        });
        let mut alternate = basic.to_vec();
        alternate[position] = entering;
        let Ok(result) = factor_basis(columns, &alternate, &mut counts.auxiliary)
            .and_then(|basis| basis.solve(&rhs, Direction::Normal))
        else {
            continue;
        };
        let mut candidate = project_to_original_variables(point.len(), &alternate, &result.values);
        candidate[fixed] = value;
        if verified_feasible(model, &candidate, &model.rhs) {
            return true;
        }
    }
    false
}

// Success certifies that an improving ray exists. The proposed ray itself
// may fail verification even when a rescaled candidate passes.
fn has_verified_improving_ray(model: &Model, ray: &Array1<f64>) -> bool {
    let zero = Array1::zeros(model.rows.len());
    let valid = |candidate: &Array1<f64>| {
        if !verified_feasible(model, candidate, &zero) {
            return false;
        }
        if objective_upper_bound(model, candidate) < 0. {
            return true;
        }
        // Cancel large opposite terms first, then check the smaller terms
        // with the same outward rounding. Require a strict decrease.
        let mut terms: Vec<_> = model
            .costs
            .iter()
            .map(|&c| -c)
            .zip(candidate.iter().copied())
            .collect();
        terms.sort_by(|&(a, b), &(c, d)| (c * d).abs().total_cmp(&(a * b).abs()));
        sum_products_lower(terms.into_iter()) > 0.
    };
    if valid(ray) {
        return true;
    }
    for (&component, column) in ray.iter().zip(&model.columns) {
        if component <= 0. || component == 1. {
            continue;
        }
        // A different unit component can recover (1, 3) from (1/3, 1).
        if valid(&(ray / component)) {
            return true;
        }
        // Both unit normalizations can be inexact. Try the largest absolute
        // column coefficient as a denominator, e.g. 7 for 7X - 3Y = 0.
        let mut scale = column.iter().fold(0_f64, |max, a| max.max(a.abs()));
        // Clear fractional bits exactly before trying integer components.
        // For example, 0.625 X - 0.375 Y = 0 recovers the scale 5.
        while scale.fract() > 0. {
            scale *= 2.;
        }
        if scale <= 1. || !scale.is_finite() {
            continue;
        }
        let mut scaled = ray * scale;
        if valid(&scaled) {
            return true;
        }
        // The product can still miss an integer by a rounding error. Treat
        // the rounded vector as a new candidate requiring the same proof.
        scaled.mapv_inplace(f64::round);
        if valid(&scaled) {
            return true;
        }
    }
    false
}

// Bound |target - a^T b| from both sides, retaining exact zeros.
fn residual_bound(target: f64, a: &Array1<f64>, b: &Array1<f64>) -> Option<f64> {
    let bound = |sign: f64| {
        -sum_products_lower(
            std::iter::once((sign * target, 1.))
                .chain(a.iter().zip(b).map(|(&x, &y)| (-sign * x, y))),
        )
    };
    let (positive, negative) = (bound(-1.), bound(1.));
    (positive.is_finite() && negative.is_finite()).then_some(positive.max(negative))
}

struct BasicPoint<'a> {
    basis: &'a IterationBasis,
    basic: &'a [usize],
    columns: &'a [Array1<f64>],
    costs: &'a [f64],
    values: &'a Array1<f64>,
}

impl BasicPoint<'_> {
    fn price_correction(&self, prices: &Array1<f64>) -> Result<Array1<f64>, String> {
        let residual = Array1::from_iter(self.basic.iter().map(|&j| {
            // Auxiliary columns have zero cost in Phase II.
            let cost = self.costs[j];
            let terms = prices
                .iter()
                .map(|&p| -p)
                .zip(self.columns[j].iter().copied());
            compensated_dot(cost, terms)
        }));
        self.basis
            .solve(&residual, Direction::Transpose)
            .map(|report| report.values)
            .map_err(|error| format!("numerical failure: refining objective prices: {error}"))
    }

    // A degenerate basis can leave roundoff of either sign even after one
    // correction. Try the zero face, but require a feasible witness and a
    // dual bound before accepting any change to the reported point.
    fn recover_optimum(
        &self,
        model: &Model,
        prices: &Array1<f64>,
        correction: &Array1<f64>,
        pivots: usize,
    ) -> Option<Solution> {
        // A price rounded one ulp too high can leave a column without a
        // finite cap. Retry the same bound with refined dual multipliers.
        let lower = objective_lower_bound(model, prices, &model.costs).or_else(|| {
            let refined = prices + &self.price_correction(prices).ok()?;
            objective_lower_bound(model, &refined, &model.costs)
        })?;
        let refined = (self.values + correction).mapv(|v| if v.abs() <= TOL { 0. } else { v });
        let point = project_to_original_variables(model.names.len(), self.basic, &refined);
        if point.iter().any(|&v| v < 0. || !v.is_finite()) {
            return None;
        }

        let mut coupled = Array1::zeros(point.len());
        let singleton = model.singleton_corrections(&point, &coupled).or_else(|| {
            coupled = self.coupled_corrections(model, &refined)?;
            model.singleton_corrections(&point, &coupled)
        })?;
        let solution = Solution::checked(model, point, pivots).ok()?;
        let costs = model.costs.iter().map(|&c| -c).cycle();
        let upper = -sum_products_lower(
            costs.zip(solution.x.iter().chain(&coupled).chain(&singleton).copied()),
        );
        let width = upper.max(solution.objective) - lower.min(solution.objective);
        (upper.is_finite() && upper >= lower && width.next_up() <= OBJECTIVE_GAP_TOL)
            .then_some(solution)
    }

    // A row without a singleton may need several linked basic variables to
    // move together. Solve for a low part, then refine that low part once.
    // The candidate still has to pass every row and the objective gap check.
    fn coupled_corrections(&self, model: &Model, refined: &Array1<f64>) -> Option<Array1<f64>> {
        let mut delta = Array1::zeros(refined.len());
        for _ in 0..2 {
            let residual = self.basis_residual(&model.rhs, refined, Some(&delta));
            delta += &self.basis.solve(&residual, Direction::Normal).ok()?.values;
        }
        // Keep the zero face and discard noise below the resolution of the
        // low part (~epsilon times a correction of size epsilon * x).
        for (dx, &x) in delta.iter_mut().zip(refined) {
            if x == 0. || dx.abs() < f64::EPSILON.powi(2) * x.abs() {
                *dx = 0.;
            }
            if !dx.is_finite() || x < -*dx {
                return None;
            }
        }
        Some(project_to_original_variables(
            model.names.len(),
            self.basic,
            &delta,
        ))
    }

    fn basis_residual(
        &self,
        rhs: &Array1<f64>,
        point: &Array1<f64>,
        low: Option<&Array1<f64>>,
    ) -> Array1<f64> {
        // Pivot directions are usually sparse. Skip zero entries once,
        // before accumulating the residual in each row.
        let entries: Vec<_> = self
            .basic
            .iter()
            .cycle()
            .zip(point.iter().chain(low.into_iter().flatten()))
            .filter(|&(_, &x)| x != 0.)
            .collect();
        Array1::from_shape_fn(rhs.len(), |i| {
            let terms = entries.iter().map(|&(&j, &x)| (-self.columns[j][i], x));
            compensated_dot(rhs[i], terms)
        })
    }

    fn objective_gap_within_tolerance(
        &self,
        model: &Model,
        prices: &Array1<f64>,
        phase_one: &[f64],
    ) -> bool {
        let Some(lower) = objective_lower_bound(model, prices, &model.costs) else {
            return false;
        };
        let point = project_to_original_variables(model.names.len(), self.basic, self.values);
        let reported_upper = objective_upper_bound(model, &point);
        if !reported_upper.is_finite() || (reported_upper - lower).next_up() > OBJECTIVE_GAP_TOL {
            return false;
        }
        if verified_feasible(model, &point, &model.rhs) {
            return reported_upper >= lower;
        }
        // A rounded point alone cannot establish a primal bound. Include
        // both its cost and a feasible basis solution in the same interval.
        if self.basic.iter().any(|&j| phase_one[j] != 0.) {
            return false;
        }
        let reported_lower = dot_lower(model.costs.iter().copied(), &point);
        reported_lower.is_finite()
            && self.objective_upper(model, prices).is_some_and(|upper| {
                let width = upper.max(reported_upper) - lower.min(reported_lower);
                (0. ..=OBJECTIVE_GAP_TOL).contains(&width.next_up())
            })
    }

    // Verify that the exact basis solution lies in [0, 2*x] before
    // bounding its cost. Each component of x is a rounded basic value.
    fn objective_upper(&self, model: &Model, prices: &Array1<f64>) -> Option<f64> {
        let x = self.values;
        let rhs = &model.rhs;
        if x.iter().any(|&v| v < 0. || !(2. * v).is_finite()) {
            return None;
        }
        let mut upper = -dot_lower(prices.iter().map(|&p| -p), rhs);
        for (i, &j) in self.basic.iter().enumerate() {
            // Row i of an approximate inverse R. If ||I - RB||_inf < 1 and
            // R*b + (I - RB)*z stays in the box, its fixed point solves B*z=b.
            let mut unit = Array1::zeros(self.basic.len());
            unit[i] = 1.;
            let row = self.basis.solve(&unit, Direction::Transpose).ok()?.values;
            let mut error = residual_bound(x[i], &row, rhs)?;
            for (k, &col) in self.basic.iter().enumerate() {
                let defect = residual_bound(unit[k], &row, &self.columns[col])?;
                if defect >= 1. / self.basic.len() as f64 {
                    return None;
                }
                if defect != 0. && x[k] != 0. {
                    error = defect.mul_add(2. * x[k], error).next_up();
                }
            }
            if error > x[i] {
                return None;
            }
            // c^T z = prices^T b + (c - B^T prices)^T z.
            // All auxiliary columns have zero objective cost.
            let cost = self.costs[j];
            let cost_error = residual_bound(cost, prices, &self.columns[j])?;
            upper = cost_error.mul_add(2. * x[i], upper).next_up();
        }
        upper.is_finite().then_some(upper)
    }
}

// On overflow retain both finite addends and return false so the caller
// can reorder them without losing any of the sum.
fn try_add_partial(partials: &mut Vec<f64>, mut high: f64) -> bool {
    let mut overflowed = false;
    partials.retain_mut(|low| {
        if high.abs() < low.abs() {
            std::mem::swap(&mut high, low);
        }
        let sum = high + *low;
        if !sum.is_finite() {
            overflowed = true;
            return true;
        }
        // FastTwoSum, with the larger term in high.
        *low -= sum - high;
        high = sum;
        *low != 0.
    });
    partials.push(high);
    !overflowed
}

// Keep each product's FMA residual and the low parts of the sum separate.
// Accumulating all low parts into one float can lose them to cancellation again.
fn compensated_dot(offset: f64, terms: impl Iterator<Item = (f64, f64)>) -> f64 {
    dot_partials(offset, terms).map_or(f64::NAN, |parts| parts.into_iter().sum())
}

fn dot_partials(offset: f64, terms: impl Iterator<Item = (f64, f64)>) -> Option<Vec<f64>> {
    let mut partials: Vec<f64> = Vec::new();
    let mut overflowed = false;
    let mut oversized = Vec::new();
    for (a, b) in std::iter::once((offset, 1.)).chain(terms) {
        let product = a * b;
        // Even a normal product may lose its FMA residual to underflow.
        // Allow for all 106 product bits down to the smallest subnormal.
        const SAFE_PRODUCT: f64 = 2. * f64::MIN_POSITIVE / f64::EPSILON;
        if !product.is_finite() {
            if !a.is_finite() || !b.is_finite() {
                return None;
            }
            // Both finite factors of an overflowing product exceed one in
            // magnitude. Scaling each by 2^-600 is exact and puts the product
            // between 2^-177 and 2^848, with room for its full FMA residual.
            let scale = 2_f64.powi(-600);
            let (x, y) = (a * scale, b * scale);
            let high = x * y;
            if !try_add_partial(&mut oversized, high)
                || !try_add_partial(&mut oversized, x.mul_add(y, -high))
            {
                return None;
            }
            continue;
        }
        if product.abs() < SAFE_PRODUCT && a != 0. && b != 0. {
            let (exponent, significand) = product_magnitude(a, b);
            // Each input exponent omits the bias (1023) and mantissa
            // shift (52). The lowest set bit must be at least 2^-1074.
            let lowest_bit = exponent + significand.trailing_zeros() as i32 - 2 * (1023 + 52);
            if lowest_bit < -1074 {
                return None;
            }
        }
        for value in [product, a.mul_add(b, -product)] {
            if value == 0. {
                continue;
            }
            if overflowed {
                partials.push(value);
            } else {
                overflowed = !try_add_partial(&mut partials, value);
            }
        }
    }
    // Discard the scaled group only when it cancels exactly. Even a tiny
    // remaining part would be magnified by 2^1200 in the original units.
    if oversized.iter().any(|&part| part != 0.) {
        return None;
    }
    if overflowed {
        // Retry once with all remaining products, including their residuals.
        // A second overflow leaves the result unverifiable.
        let mut entries = std::mem::take(&mut partials);
        for value in cancellation_order(&mut entries) {
            if !try_add_partial(&mut partials, value) {
                return None;
            }
        }
    }
    Some(partials)
}

// Order finite product magnitudes without rounding, overflow or underflow.
// The two 53-bit significands fit in a u128 after multiplication.
fn product_magnitude(a: f64, b: f64) -> (i32, u128) {
    fn parts(x: f64) -> (i32, u128) {
        let bits = x.abs().to_bits();
        let exponent = (bits >> 52) as i32;
        let fraction = bits & ((1 << 52) - 1);
        // A subnormal has the minimum normal exponent and no implicit bit.
        let significand = if exponent == 0 {
            fraction
        } else {
            fraction | (1 << 52)
        };
        (exponent.max(1), significand as u128)
    }
    let (ea, ma) = parts(a);
    let (eb, mb) = parts(b);
    let product = ma * mb;
    if product == 0 {
        return (i32::MIN, 0);
    }
    // Align the leading bit so tuple order compares exponent, then magnitude.
    // The common exponent bias cancels in every comparison.
    let shift = product.leading_zeros();
    (ea + eb - shift as i32, product << shift)
}

fn equal_products(a: f64, b: f64, c: f64, d: f64) -> bool {
    if a == 0. || b == 0. || c == 0. || d == 0. {
        return (a == 0. || b == 0.) && (c == 0. || d == 0.);
    }
    [a, b, c, d].into_iter().all(f64::is_finite)
        && (a * b).is_sign_negative() == (c * d).is_sign_negative()
        && product_magnitude(a, b) == product_magnitude(c, d)
}

fn proportional_column(
    column: &Array1<f64>,
    cost: f64,
    reference: &Array1<f64>,
    reference_cost: f64,
) -> bool {
    // Compare cross products to recognize an exact tie even when the ratio
    // of the two columns is not representable in binary64.
    let Some(i) = column.iter().position(|&entry| entry != 0.) else {
        return false;
    };
    let (entry, reference_entry) = (column[i], reference[i]);
    reference_entry != 0.
        && entry.is_sign_positive() == reference_entry.is_sign_positive()
        && equal_products(cost, reference_entry, reference_cost, entry)
        && column
            .iter()
            .zip(reference)
            .all(|(&value, &other)| equal_products(value, reference_entry, other, entry))
}

enum Step {
    Pivot(usize),
    Unblocked,
    Unreliable,
}

fn ratio_test(values: &Array1<f64>, direction: &Array1<f64>, basic: &[usize]) -> Step {
    // Include every positive entry, even one too small to pivot on.
    let blockers = (0..basic.len()).filter(|&i| direction[i] > 0.);
    let ratio = |i: usize| values[i].max(0.) / direction[i];
    let Some(first) = blockers
        .clone()
        .min_by(|&i, &k| ratio(i).total_cmp(&ratio(k)))
    else {
        return Step::Unblocked;
    };
    let step = ratio(first);
    if !step.is_finite() {
        return Step::Unreliable;
    }

    // A small pivot can be sound when the whole column is small. Choose
    // the lowest basic index among usable pivots at the same exact step.
    let norm = direction.iter().fold(0_f64, |max, d| max.max(d.abs()));
    let usable = |i: usize| {
        direction[i] / norm > REPLACEMENT_PIVOT_RATIO_LIMIT && direction[i].recip().is_finite()
    };
    let mut leaving = first;
    for i in blockers.filter(|&i| i != first && ratio(i) == step) {
        // Equal rounded quotients can conceal a tighter constraint.
        let candidate = product_magnitude(values[i].max(0.), direction[leaving]);
        let current = product_magnitude(values[leaving].max(0.), direction[i]);
        match candidate.cmp(&current) {
            Ordering::Less => leaving = i,
            Ordering::Equal if usable(i) && (!usable(leaving) || basic[i] < basic[leaving]) => {
                leaving = i
            }
            _ => {}
        }
    }
    if usable(leaving) {
        Step::Pivot(leaving)
    } else {
        Step::Unreliable
    }
}

// Rows involving only fixed variables have one possible activity. Check
// them directly so redundant equalities cannot obscure an improving ray.
fn active_rows(model: &Model, fixed: &Array1<f64>) -> Result<Vec<usize>, String> {
    let mut active = Vec::new();
    for (i, (_, kind)) in model.rows.iter().enumerate() {
        if model
            .columns
            .iter()
            .zip(&model.bounds)
            .any(|(a, b)| a[i] != 0. && !b.is_fixed())
        {
            active.push(i);
            continue;
        }
        let residual = model.row_residual(i, fixed);
        if !residual.is_finite() {
            return Err("numerical failure: could not verify fixed row".into());
        }
        if kind.violation(residual) > 0. {
            return Err("infeasible".into());
        }
    }
    Ok(active)
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum BasisMode {
    Full,
    Eta,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Algorithm {
    Primal,
    Dual,
}

#[derive(Clone, Copy)]
pub struct SolveOptions {
    pub mode: BasisMode,
    pub algorithm: Algorithm,
}

impl Algorithm {
    fn name(self) -> &'static str {
        match self {
            Self::Primal => "primal",
            Self::Dual => "dual",
        }
    }
}

#[derive(Default)]
struct SolveStats {
    dual_phase_one: bool,
    phase_one_pivots: usize,
    prices: Vec<f64>,
    pivots: usize,
    eta_phase_one: usize,
    eta_phase_two: usize,
    limit_lu: usize,
    replacement_lu: usize,
    solve_lu: usize,
    verification_lu: usize,
    main: usize,
    auxiliary: usize,
}

#[cfg(test)]
fn solve(model: &Model, mode: BasisMode, counts: &mut SolveStats) -> Result<Solution, String> {
    solve_retained(
        model,
        SolveOptions {
            mode,
            algorithm: Algorithm::Primal,
        },
        counts,
    )
    .map(|(solution, _)| solution)
}

struct VariableMap {
    original_count: usize,
    reflected: Vec<usize>,
    // Negative parts of variables whose intervals cross zero, in column order.
    split: Vec<usize>,
}

impl VariableMap {
    fn new(original_count: usize) -> Self {
        Self {
            original_count,
            reflected: Vec::new(),
            split: Vec::new(),
        }
    }

    // The negative parts follow all the original columns in split order.
    fn negative_parts(&self) -> std::ops::Range<usize> {
        self.original_count..self.original_count + self.split.len()
    }

    fn opposite(&self, j: usize) -> Option<usize> {
        if j >= self.original_count {
            self.split.get(j - self.original_count).copied()
        } else {
            self.split
                .binary_search(&j)
                .ok()
                .map(|k| self.original_count + k)
        }
    }

    fn restore(&self, mut values: Array1<f64>) -> Array1<f64> {
        for &j in &self.reflected {
            values[j] = -values[j];
        }
        for (k, &j) in self.negative_parts().zip(&self.split) {
            values[j] -= values[k];
        }
        values.slice_move(ndarray::s![..self.original_count])
    }
}

fn solve_retained(
    model: &Model,
    options: SolveOptions,
    counts: &mut SolveStats,
) -> Result<(Solution, Option<WarmBasis>), String> {
    let mut variables = VariableMap::new(model.names.len());
    let mut lower_rows = Vec::new();
    let mut upper_rows = Vec::new();
    for (j, &bounds) in model.bounds.iter().enumerate() {
        if bounds.lower > bounds.upper {
            return Err("infeasible".into());
        }
        // Reflect x = -z on negative intervals, reversing both endpoints.
        let (lower, upper) = if bounds.upper < 0. {
            variables.reflected.push(j);
            (-bounds.upper, -bounds.lower)
        } else {
            (bounds.lower, bounds.upper)
        };
        if bounds.is_fixed() {
            let rows = if bounds.upper < 0. {
                &mut lower_rows
            } else {
                &mut upper_rows
            };
            rows.push((j, RowKind::Equality, upper));
            continue;
        }
        if lower < 0. {
            variables.split.push(j);
        }
        if lower.is_finite() && lower != 0. {
            lower_rows.push((j, RowKind::Lower, lower));
        }
        if upper.is_finite() {
            upper_rows.push((j, RowKind::Upper, upper));
        }
    }
    if model.has_row_bound_conflict() {
        return Err("infeasible".into());
    }
    if !model.rows.is_empty()
        && lower_rows.is_empty()
        && upper_rows.is_empty()
        && variables.split.is_empty()
    {
        return solve_rows(
            model,
            model,
            options,
            counts,
            (0..model.rows.len()).collect(),
            variables,
        );
    }
    let active = if model.bounds.iter().any(VariableBounds::is_fixed) {
        let (fixed, active) = model.fixed_and_active()?;
        if options.algorithm == Algorithm::Primal
            && model.bounds.iter().all(VariableBounds::is_fixed)
        {
            return Ok((Solution::checked(model, fixed, 0)?, None));
        }
        active
    } else {
        (0..model.rows.len()).collect()
    };
    // Include each cap in both simplex phases, dual bounds and ray checks.
    // Keep the original model for reporting and independent validation.
    // The basis needs at least one row. A redundant 0 <= 0 keeps a
    // rowless LP solvable without imposing a sign on any variable.
    let size = (active.len() + lower_rows.len() + upper_rows.len()).max(1);
    let extend = |column: &Array1<f64>| {
        let mut extended = Array1::zeros(size);
        for (i, &row) in active.iter().enumerate() {
            extended[i] = column[row];
        }
        extended
    };
    let mut bounded = Model {
        name: model.name.clone(),
        rows: active.iter().map(|&i| model.rows[i].clone()).collect(),
        names: model.names.clone(),
        columns: model.columns.iter().map(extend).collect(),
        rhs: extend(&model.rhs),
        costs: model.costs.clone(),
        bounds: vec![VariableBounds::NONNEGATIVE; model.names.len()],
    };
    // Keep the original rows for validation. Only the working matrix loses
    // these coefficients, before reflection and the generated bound rows.
    for row in model.cancelling_fixed_rows() {
        if let Ok(i) = active.binary_search(&row) {
            for (column, bound) in bounded.columns.iter_mut().zip(&model.bounds) {
                if bound.is_fixed() {
                    column[i] = 0.;
                }
            }
        }
    }
    for &j in &variables.reflected {
        bounded.columns[j].mapv_inplace(|a| -a);
        bounded.costs[j] = -bounded.costs[j];
    }
    // Give lower rows earlier auxiliary indices so a tied pivot can
    // remove a Phase I artificial first.
    for (j, kind, value) in lower_rows.into_iter().chain(upper_rows) {
        let i = bounded.rows.len();
        bounded.columns[j][i] = 1.;
        bounded.rhs[i] = value;
        bounded.rows.push((model.names[j].clone(), kind));
    }
    if bounded.rows.is_empty() {
        bounded.rows.push((String::new(), RowKind::Upper));
    }
    // Use x = p - n for signed variables. Opposite columns, including
    // both bound rows, cannot both be basic. Restoring x therefore
    // avoids cancellation, even when the lower bound is very large.
    for &j in &variables.split {
        bounded.columns.push(-&bounded.columns[j]);
        bounded.costs.push(-bounded.costs[j]);
        bounded.names.push(model.names[j].clone());
        bounded.bounds.push(VariableBounds::NONNEGATIVE);
    }
    solve_rows(&bounded, model, options, counts, active, variables)
}

fn solve_rows(
    model: &Model,
    original: &Model,
    SolveOptions { mode, algorithm }: SolveOptions,
    counts: &mut SolveStats,
    active: Vec<usize>,
    variables: VariableMap,
) -> Result<(Solution, Option<WarmBasis>), String> {
    let m = model.rows.len();
    let n = model.names.len();
    let mut columns = model.columns.clone();
    let mut phase_one = vec![0.; n];
    let mut costs = model.costs.clone();
    let mut add_auxiliary = |row: usize, sign, phase_one_cost| {
        let mut column = Array1::zeros(m);
        column[row] = sign;
        let index = columns.len();
        columns.push(column);
        phase_one.push(phase_one_cost);
        costs.push(0.);
        index
    };
    let mut basic = Vec::with_capacity(m);
    for (i, (_, kind)) in model.rows.iter().enumerate() {
        // Keep A*x + slack = rhs and A*x - surplus = rhs unchanged across
        // RHS updates. Only dual simplex can start with a negative basic value.
        if *kind != RowKind::Equality {
            let sign = if *kind == RowKind::Upper { 1. } else { -1. };
            let logical = add_auxiliary(i, sign, 0.);
            if algorithm == Algorithm::Dual || sign * model.rhs[i] >= 0. {
                basic.push(logical);
                continue;
            }
        }
        // Start the artificial at |rhs| without reversing the original row.
        let sign = if model.rhs[i] < 0. { -1. } else { 1. };
        basic.push(add_auxiliary(i, sign, 1.));
    }
    let mut basis = WarmBasis {
        state: SimplexState::new(mode, &columns, basic, counts)?,
        columns,
        phase_one,
        costs,
        active,
        variables,
        rhs: model.rhs.clone(),
    };
    if algorithm == Algorithm::Dual {
        let (solution, prices) = basis.cold_start(model, original, counts)?;
        counts.prices = prices.to_vec();
        return Ok((solution, Some(basis)));
    }
    let state = &mut basis.state;
    let problem = SimplexProblem {
        model,
        variables: &basis.variables,
        columns: &basis.columns,
        phase_one: &basis.phase_one,
        costs: &basis.costs,
    };
    while counts.pivots < PIVOT_LIMIT {
        match state.checked_decision(&problem, counts)? {
            Decision::Exchange { leaving, entering } => {
                state.exchange(problem.columns, leaving, entering, counts)?;
            }
            Decision::Optimize => {
                // Preserve the fresh Phase II restart in the control.
                if mode == BasisMode::Full {
                    state.basis = IterationBasis::new(factor_basis(
                        problem.columns,
                        &state.basic,
                        &mut counts.main,
                    )?);
                }
                state.optimizing = true;
            }
            Decision::Done(mut solution) => {
                solution.x = basis.variables.restore(solution.x);
                return Ok((solution, Some(basis)));
            }
            Decision::Infeasible => return Err("infeasible".into()),
            Decision::Unbounded => return Err("unbounded".into()),
        }
    }
    Err("prototype pivot limit reached".into())
}

enum Decision<T = Solution> {
    Exchange { leaving: usize, entering: usize },
    Optimize,
    Done(T),
    Infeasible,
    Unbounded,
}

// Even optional refinement solves can fail and be skipped by the pivot
// search. Remember these failures until the iteration can be retried.
struct IterationBasis {
    inner: Basis,
    failed: std::cell::Cell<bool>,
}

impl IterationBasis {
    fn new(inner: Basis) -> Self {
        Self {
            inner,
            failed: std::cell::Cell::new(false),
        }
    }

    fn try_update(
        &mut self,
        leaving: usize,
        column: &Array1<f64>,
        counts: &mut SolveStats,
    ) -> bool {
        if self.inner.update_count() + 1 >= RecoveryPolicy::default().max_updates {
            counts.limit_lu += 1;
        } else if self.inner.replace_column(leaving, column).is_err() {
            counts.replacement_lu += 1;
        } else {
            return true;
        }
        false
    }

    fn is_fresh(&self) -> bool {
        self.inner.update_count() == 0
    }

    fn needs_refactor<T>(
        &self,
        decision: &Result<Decision<T>, String>,
        counts: &mut SolveStats,
    ) -> bool {
        if self.is_fresh() {
            return false;
        }
        if self.failed.get() || decision.is_err() {
            counts.solve_lu += 1;
        } else if matches!(decision, Ok(Decision::Exchange { .. })) {
            return false;
        } else {
            counts.verification_lu += 1;
        }
        true
    }

    fn solve(&self, rhs: &Array1<f64>, direction: Direction) -> Result<SolveReport, String> {
        self.inner.solve(rhs, direction).map_err(|e| {
            self.failed.set(true);
            format!("numerical failure: basis solve: {e}")
        })
    }
}

struct SimplexProblem<'a> {
    model: &'a Model,
    variables: &'a VariableMap,
    columns: &'a [Array1<f64>],
    phase_one: &'a [f64],
    costs: &'a [f64],
}

struct SimplexState {
    mode: BasisMode,
    basic: Vec<usize>,
    basis: IterationBasis,
    optimizing: bool,
    require_gap: bool,
}

fn numerical_failure(error: String) -> String {
    if error.starts_with("numerical failure:") {
        error
    } else {
        format!("numerical failure: {error}")
    }
}

impl SimplexState {
    fn new(
        mode: BasisMode,
        columns: &[Array1<f64>],
        basic: Vec<usize>,
        counts: &mut SolveStats,
    ) -> Result<Self, String> {
        Ok(Self {
            mode,
            basis: IterationBasis::new(factor_basis(columns, &basic, &mut counts.main)?),
            basic,
            optimizing: false,
            require_gap: false,
        })
    }

    fn exchange(
        &mut self,
        columns: &[Array1<f64>],
        leaving: usize,
        entering: usize,
        counts: &mut SolveStats,
    ) -> Result<(), String> {
        if self.mode == BasisMode::Eta && self.basis.try_update(leaving, &columns[entering], counts)
        {
            if self.optimizing {
                counts.eta_phase_two += 1;
            } else {
                counts.eta_phase_one += 1;
            }
        } else {
            self.factor_replacement(columns, leaving, entering, counts)?;
        }
        self.basic[leaving] = entering;
        counts.pivots += 1;
        counts.phase_one_pivots += usize::from(!self.optimizing);
        Ok(())
    }

    fn factor_replacement(
        &mut self,
        columns: &[Array1<f64>],
        leaving: usize,
        entering: usize,
        counts: &mut SolveStats,
    ) -> Result<(), String> {
        // Publish the replacement only once its factorization is usable.
        let mut candidate = self.basic.clone();
        candidate[leaving] = entering;
        let fresh = factor_basis(columns, &candidate, &mut counts.main)
            .map_err(|e| format!("numerical failure: basis replacement: {e}"))?;
        if self.mode == BasisMode::Eta {
            // If the new column lies in the span of the retained columns,
            // no row can annihilate all of them and price the new one at 1.
            let mut unit = Array1::zeros(candidate.len());
            unit[leaving] = 1.;
            fresh
                .solve(&unit, Direction::Transpose)
                .map_err(|e| format!("numerical failure: replacement check: {e}"))?;
        }
        self.basis = IterationBasis::new(fresh);
        Ok(())
    }

    fn refresh_if_needed<T>(
        &mut self,
        columns: &[Array1<f64>],
        decision: &Result<Decision<T>, String>,
        counts: &mut SolveStats,
    ) -> Result<bool, String> {
        if !self.basis.needs_refactor(decision, counts) {
            return Ok(false);
        }
        self.basis = IterationBasis::new(
            factor_basis(columns, &self.basic, &mut counts.main)
                .map_err(|e| format!("numerical failure: basis recovery: {e}"))?,
        );
        Ok(true)
    }

    fn checked_decision(
        &mut self,
        problem: &SimplexProblem<'_>,
        counts: &mut SolveStats,
    ) -> Result<Decision, String> {
        let require_gap = self.require_gap;
        let decision = self.decide(problem, counts);
        // Retry the whole decision on the same basic columns. In particular,
        // never certify a terminal status or switch phases on an eta chain.
        if !self.refresh_if_needed(problem.columns, &decision, counts)? {
            return decision;
        }
        self.require_gap = require_gap;
        // Preserve the usual diagnostics on a first solve. After a retry,
        // every remaining error means fresh LU could not recover the result.
        self.decide(problem, counts).map_err(numerical_failure)
    }

    fn decide(
        &mut self,
        problem: &SimplexProblem<'_>,
        counts: &mut SolveStats,
    ) -> Result<Decision, String> {
        let SimplexProblem {
            model,
            variables,
            columns,
            phase_one,
            costs,
        } = *problem;
        let m = model.rows.len();
        let n = model.names.len();
        let basic = self.basic.as_slice();
        let basis = &self.basis;
        let optimizing = self.optimizing;
        let pivots = counts.pivots;
        let values = basis.solve(&model.rhs, Direction::Normal)?.values;
        if values.iter().any(|v| *v < -TOL) {
            return Err("numerical failure: lost primal feasibility".into());
        }
        let prices = |c: &[f64]| {
            let cb = Array1::from_iter(basic.iter().map(|&j| c[j]));
            basis
                .solve(&cb, Direction::Transpose)
                .map(|report| report.values)
        };
        let feasibility_prices = prices(phase_one)?;
        let objective_prices = optimizing.then(|| prices(costs)).transpose()?;
        // Phase I prices can also introduce roundoff at a zero step.
        // Scale the tie test using the active phase's prices and costs.
        let active_costs = if optimizing { costs } else { phase_one };
        let price_norm = objective_prices
            .as_ref()
            .unwrap_or(&feasibility_prices)
            .iter()
            .fold(0_f64, |norm, p| norm.max(p.abs()));
        let primal = || project_to_original_variables(n, basic, &values);
        let current = BasicPoint {
            basis,
            basic,
            columns,
            costs,
            values: &values,
        };
        let check_gap = || {
            objective_prices.as_ref().is_some_and(|prices| {
                current.objective_gap_within_tolerance(model, prices, phase_one)
            })
        };
        let mut certified_gap = None;
        let mut price_correction = None;
        let step_for = |column: &Array1<f64>| -> Result<_, String> {
            let direction = basis.solve(column, Direction::Normal)?.values;
            let step = ratio_test(&values, &direction, basic);
            Ok((direction, step))
        };
        // Once artificial mass reaches zero, only zero Phase I reduced-cost
        // directions stay on that optimal face (even with basic artificials).
        let mut rejected_pivot = false;
        let mut deferred_pivot = None;
        for j in 0..columns.len() {
            // Both the column and the cost of the other part of a signed
            // variable are negated. Its exact reduced cost is zero if basic
            // pricing has already accounted for its partner.
            if basic.contains(&j) || variables.opposite(j).is_some_and(|k| basic.contains(&k)) {
                continue;
            }
            let reduced = phase_one[j] - feasibility_prices.dot(&columns[j]);
            // A small equality coefficient can be the entire Phase I price.
            // Tighten the zero test for small terms in both phases, retaining
            // the absolute ceiling when large terms cancel.
            let price_scale = feasibility_prices
                .iter()
                .zip(&columns[j])
                .fold(phase_one[j], |s, (p, a)| s + (p * a).abs());
            let phase_one_tol = TOL * price_scale.min(1.);
            let reduced_cost = match &objective_prices {
                None if reduced < -phase_one_tol => reduced,
                Some(y) if reduced.abs() <= phase_one_tol => {
                    let mut objective_reduced = costs[j] - y.dot(&columns[j]);
                    // Cancellation can leave a positive reduced cost even
                    // when the column improves the objective. Only skip
                    // refinement if the price dot product rules that out.
                    if objective_reduced == 0.
                        || (objective_reduced > 0.
                            && -dot_lower(y.iter().map(|&p| -p), &columns[j]) >= costs[j])
                    {
                        let correction = match &price_correction {
                            Some(correction) => correction,
                            None => price_correction.insert(current.price_correction(y)?),
                        };
                        // Keep the correction separate: adding it to the
                        // prices first can round away its contribution again.
                        let prices = y.iter().chain(correction).map(|&p| -p);
                        let column = columns[j].iter().chain(&columns[j]).copied();
                        objective_reduced = compensated_dot(costs[j], prices.zip(column));
                        if objective_reduced < 0.
                            && basic.iter().any(|&k| {
                                proportional_column(&columns[j], costs[j], &columns[k], costs[k])
                            })
                        {
                            continue;
                        }
                    }
                    if !objective_reduced.is_finite() {
                        return Err("numerical failure: nonfinite objective reduced cost".into());
                    }
                    // A small price triggers a gap check. If the check fails,
                    // even a small negative price can warrant a long step.
                    if (-TOL..0.).contains(&objective_reduced)
                        && *certified_gap.get_or_insert_with(check_gap)
                    {
                        break;
                    }
                    objective_reduced
                }
                _ => continue,
            };
            if reduced_cost >= 0. {
                continue;
            }
            let (direction, mut step) = step_for(&columns[j])?;
            // Near a degenerate point, roundoff in a zero direction entry
            // can make an unusable pivot look like the first blocker.
            // Try a stable exchange only within primal feasibility tolerance.
            // Never infer an unbounded ray from the filtered direction.
            if matches!(step, Step::Unreliable) {
                let norm = direction.iter().fold(0_f64, |max, d| max.max(d.abs()));
                let mut filtered = direction.clone();
                // In Phase I a small, genuine blocker can exclude an entire
                // candidate. Only filter an entry if refinement removes
                // more than half its magnitude. Keep exact small entries intact.
                let correction = if optimizing {
                    None
                } else {
                    let residual = current.basis_residual(&columns[j], &direction, None);
                    let Ok(report) = basis.solve(&residual, Direction::Normal) else {
                        rejected_pivot = true;
                        continue;
                    };
                    Some(report.values)
                };
                for (k, (d, &x)) in filtered.iter_mut().zip(&values).enumerate() {
                    if x <= TOL
                        && d.abs() / norm <= REPLACEMENT_PIVOT_RATIO_LIMIT
                        && correction
                            .as_ref()
                            .is_none_or(|dx| (*d + dx[k]).abs() < 0.5 * d.abs())
                    {
                        *d = 0.;
                    }
                }
                if let Step::Pivot(i) = ratio_test(&values, &filtered, basic) {
                    let distance = values[i].max(0.) / direction[i];
                    if (0..m).all(|k| (-distance).mul_add(direction[k], values[k]) >= -TOL) {
                        step = Step::Pivot(i);
                        self.require_gap = true;
                    }
                }
            }
            match step {
                Step::Pivot(leaving) => {
                    // A long step can round away a material improvement.
                    // Try another entering column before giving up on this basis.
                    if optimizing {
                        let pivot = direction[leaving];
                        let value = values[leaving].max(0.);
                        let error = (value / pivot).mul_add(pivot, -value) / pivot;
                        if (reduced_cost * error).abs() > OBJECTIVE_GAP_TOL {
                            rejected_pivot = true;
                            continue;
                        }
                    }
                    // Nearly tied columns can pivot back and forth on
                    // roundoff. Prefer a clear improvement in either phase,
                    // keeping the first small price for a possible long step.
                    // Preserve Bland's order at zero steps unless the price
                    // itself is at roundoff scale. Keep that pivot available
                    // until another pivot or a verified gap settles the tie.
                    let cancellation = || {
                        let magnitude = active_costs[j].abs()
                            + price_norm * columns[j].iter().map(|a| a.abs()).sum::<f64>();
                        reduced_cost.abs() <= f64::EPSILON * magnitude
                    };
                    if reduced_cost >= -TOL && (values[leaving] > 0. || cancellation()) {
                        deferred_pivot.get_or_insert((leaving, j));
                        continue;
                    }
                    return Ok(Decision::Exchange {
                        leaving,
                        entering: j,
                    });
                }
                Step::Unblocked if optimizing => {
                    // Increasing j by one changes the basic variables by -B^-1 a_j.
                    // Discard slacks and artificials and verify the actual ray.
                    let mut ray = -project_to_original_variables(n, basic, &direction);
                    if j < n {
                        ray[j] = 1.;
                    }
                    if has_verified_improving_ray(model, &ray) {
                        let point = primal();
                        if has_verified_start(model, columns, basic, j, &point, &ray, counts)
                            || has_scaled_start(model, &point)
                        {
                            return Ok(Decision::Unbounded);
                        }
                    }
                }
                Step::Unblocked | Step::Unreliable => {}
            }
            rejected_pivot = true;
        }
        if !optimizing && let Some((leaving, entering)) = deferred_pivot {
            return Ok(Decision::Exchange { leaving, entering });
        }
        const NO_RELIABLE_PIVOT: &str =
            "numerical failure: no reliable leaving pivot for improving direction";
        if rejected_pivot && !optimizing {
            return Err(NO_RELIABLE_PIVOT.into());
        }
        // A basic artificial can round to zero even for contradictory rows.
        // Solve for the correction separately so residuals shared by duplicate
        // equalities cancel even if their common solution rounds (e.g. 1/3).
        let residual = current.basis_residual(&model.rhs, &values, None);
        let correction = basis
            .solve(&residual, Direction::Normal)
            .map_err(|error| format!("numerical failure: refining feasibility: {error}"))?
            .values;
        const UNVERIFIED_INFEASIBILITY: &str = "numerical failure: could not verify infeasibility";
        let artificials = || (0..m).filter(|&i| phase_one[basic[i]] != 0.);
        let nonzero_artificial = artificials().any(|i| values[i] != 0. || correction[i] != 0.);
        if nonzero_artificial {
            // Every feasible original point has zero Phase I cost. A strictly
            // positive lower bound using only the original rows and variables
            // proves a contradiction, even below the feasibility tolerance.
            if objective_lower_bound(model, &feasibility_prices, &phase_one[..n])
                .is_some_and(|lower| lower > 0.)
            {
                return Ok(Decision::Infeasible);
            }
            // Nearly parallel rows can leave a tiny Phase I improvement per
            // unit over a long step. Only revisit these prices after ordinary
            // pricing stalls. Require a strictly positive lower bound on the
            // improvement and a reliable pivot that removes an artificial.
            if !optimizing {
                for (j, column) in columns.iter().enumerate() {
                    if phase_one[j] != 0. || basic.contains(&j) {
                        continue;
                    }
                    let lower = dot_lower(feasibility_prices.iter().copied(), column);
                    if !lower.is_finite() || lower <= 0. {
                        continue;
                    }
                    // A failed solve rules out this candidate only.
                    if let Ok((_, Step::Pivot(leaving))) = step_for(column)
                        && phase_one[basic[leaving]] != 0.
                        && values[leaving] > 0.
                    {
                        return Ok(Decision::Exchange {
                            leaving,
                            entering: j,
                        });
                    }
                }
            }
            // A cancellation residual can remain on a degenerate artificial.
            // Allow a stable exchange below, but never start Phase II with
            // an unverified artificial, however small its value.
            if optimizing || artificials().any(|i| (values[i] + correction[i]).abs() > TOL) {
                // Negated Phase I prices are Farkas multipliers. Try small
                // common denominators when rounding spoiled the cost bound.
                if proves_infeasibility(&(-&feasibility_prices), columns, phase_one, &model.rhs) {
                    return Ok(Decision::Infeasible);
                }
                return Err(UNVERIFIED_INFEASIBILITY.into());
            }
        }
        let negative = values.iter().zip(&correction).any(|(&x, &dx)| x < -dx);
        // A zero artificial left in the basis can restrict Phase II to a
        // proper face. Exchange it at zero step for a real column or slack.
        let Some(prices) = objective_prices.as_ref() else {
            for i in 0..m {
                if phase_one[basic[i]] == 0. {
                    continue;
                }
                let mut unit = Array1::zeros(m);
                unit[i] = 1.;
                let row = basis.solve(&unit, Direction::Transpose)?.values;
                // This exchange is optional. A redundant row can leave
                // cancellation noise well above the absolute Phase I
                // tolerance, so also scale the cutoff by the dot products.
                if let Some((j, _)) = (0..columns.len())
                    .filter(|&j| phase_one[j] == 0. && !basic.contains(&j))
                    .map(|j| (j, row.dot(&columns[j]).abs()))
                    .filter(|&(j, pivot)| {
                        let scale = row
                            .iter()
                            .zip(&columns[j])
                            .map(|(r, a)| (r * a).abs())
                            .sum::<f64>();
                        pivot > TOL * scale.max(1.)
                    })
                    .max_by(|a, b| a.1.total_cmp(&b.1))
                    && let Ok(report) = basis.solve(&columns[j], Direction::Normal)
                {
                    let norm = report.values.iter().fold(0_f64, |max, d| max.max(d.abs()));
                    if report.values[i].abs() <= REPLACEMENT_PIVOT_RATIO_LIMIT * norm {
                        continue;
                    }
                    // A tiny artificial can require a large or negative step
                    // when the pivot is small. Check the entering value and
                    // the remaining basic variables before changing basis.
                    if nonzero_artificial {
                        let distance = (values[i] + correction[i]) / report.values[i];
                        if !distance.is_finite()
                            || distance < -TOL
                            || !(0..m).all(|k| {
                                (-distance).mul_add(report.values[k], values[k] + correction[k])
                                    >= -TOL
                            })
                        {
                            continue;
                        }
                    }
                    self.require_gap = true;
                    return Ok(Decision::Exchange {
                        leaving: i,
                        entering: j,
                    });
                }
            }
            if nonzero_artificial {
                return Err(UNVERIFIED_INFEASIBILITY.into());
            }
            self.require_gap |= negative;
            return Ok(Decision::Optimize);
        };
        if (self.require_gap || negative || deferred_pivot.is_some() || rejected_pivot)
            && let Some(solution) = current.recover_optimum(model, prices, &correction, pivots)
        {
            return Ok(Decision::Done(solution));
        }
        if let Some((leaving, entering)) = deferred_pivot {
            return Ok(Decision::Exchange { leaving, entering });
        }
        if negative {
            return Err("numerical failure: negative corrected basic value".into());
        }
        if (rejected_pivot || self.require_gap) && !*certified_gap.get_or_insert_with(check_gap) {
            return Err(NO_RELIABLE_PIVOT.into());
        }
        // A rounded basic value can leave a residual invisible in B*x.
        // Since B^T prices = c_B, the cost of correcting the basic values
        // is prices^T (rhs - B*x). Avoid cancellation between row errors.
        let corrections = prices
            .iter()
            .zip(&residual)
            .map(|(p, r)| (p.abs(), r.abs()));
        let excess = compensated_dot(-OBJECTIVE_GAP_TOL, corrections);
        if !excess.is_finite() || excess > 0. {
            return Err("numerical failure: excessive objective error in basis solve".into());
        }
        Solution::checked(model, primal(), pivots).map(Decision::Done)
    }
}

fn violation(model: &Model, x: &Array1<f64>) -> f64 {
    if x.iter().any(|value| !value.is_finite()) {
        return f64::INFINITY;
    }
    let mut worst = 0.0_f64;
    for (&value, bounds) in x.iter().zip(&model.bounds) {
        worst = worst.max(value - bounds.upper).max(bounds.lower - value);
    }
    for (i, (_, kind)) in model.rows.iter().enumerate() {
        let residual = model.row_residual(i, x);
        if !residual.is_finite() {
            return f64::INFINITY;
        }
        worst = worst.max(kind.violation(residual));
    }
    worst
}

pub fn run() -> Result<(), String> {
    run_mps(AFIRO)
}

pub fn run_mps(input: &str) -> Result<(), String> {
    execute_mps(
        input,
        SolveOptions {
            mode: BasisMode::Eta,
            algorithm: Algorithm::Primal,
        },
        None,
    )
}

pub fn execute_mps(
    input: &str,
    options: SolveOptions,
    load: Option<Duration>,
) -> Result<(), String> {
    let (model, input_times) = parse_timed(input)?;
    let mut counts = SolveStats::default();
    let start = Instant::now();
    let result = solve_retained(&model, options, &mut counts).map(|(solution, _)| solution);
    let elapsed = start.elapsed();
    let residual = result
        .as_ref()
        .map(|s| violation(&model, &s.x))
        .unwrap_or_default();
    if let Some(load) = load {
        let checked = start.elapsed();
        eprintln!(
            concat!(
                r#"{{"load_ns":{},"parse_import_ns":{},"solve_ns":{},"#,
                r#""parse_ns":{},"import_ns":{},"checked_solve_ns":{},"#,
                r#""pivots":{},"initial_lu":{},"refactor_lu":{},"auxiliary_lu":{},"#,
                r#""algorithm":"{}","dual_phase_one":{},"phase_one_pivots":{},"prices":{:?},"#,
                r#""basis_mode":"{}","eta_phase_one":{},"eta_phase_two":{},"#,
                r#""limit_lu":{},"replacement_lu":{},"solve_lu":{},"verification_lu":{}}}"#
            ),
            load.as_nanos(),
            (input_times.parse + input_times.import).as_nanos(),
            elapsed.as_nanos(),
            input_times.parse.as_nanos(),
            input_times.import.as_nanos(),
            checked.as_nanos(),
            counts.pivots,
            counts.main.min(1),
            counts.main.saturating_sub(1),
            counts.auxiliary,
            options.algorithm.name(),
            counts.dual_phase_one,
            counts.phase_one_pivots,
            counts.prices,
            match options.mode {
                BasisMode::Full => "full",
                BasisMode::Eta => "eta",
            },
            counts.eta_phase_one,
            counts.eta_phase_two,
            counts.limit_lu,
            counts.replacement_lu,
            counts.solve_lu,
            counts.verification_lu
        );
    }
    print_solution(&model, &result?, residual)
}

fn print_solution(model: &Model, result: &Solution, residual: f64) -> Result<(), String> {
    if residual > 1e-7 {
        return Err(format!(
            "numerical failure: original model violation {residual}"
        ));
    }
    println!(
        "{}  rows={}  variables={}  pivots={}",
        model.name,
        model.rows.len(),
        model.names.len(),
        result.pivots
    );
    println!(
        "objective={}  max_primal_violation={residual:.3e}",
        result.objective
    );
    for (name, value) in model.names.iter().zip(&result.x) {
        println!("{name} {value}");
    }
    Ok(())
}

// Keep access to the private iteration state local to this module. The
// solver tests exercise it through exchanges and a Phase I decision.
#[cfg(test)]
pub(super) mod basis_checks {
    use super::*;
    use ndarray::array;

    pub struct DualResult {
        pub objective: f64,
        pub prices: Vec<f64>,
        pub phase_one: usize,
        pub phase_two: usize,
        pub eta_one: usize,
        pub eta_two: usize,
        pub limit_lu: usize,
        pub verification_lu: usize,
    }

    pub fn dual_result(input: &str) -> Result<DualResult, String> {
        let mut stats = SolveStats::default();
        let (solution, _) = solve_retained(
            &parse(input)?,
            SolveOptions {
                mode: BasisMode::Eta,
                algorithm: Algorithm::Dual,
            },
            &mut stats,
        )?;
        Ok(DualResult {
            objective: solution.objective,
            prices: stats.prices,
            phase_one: stats.phase_one_pivots,
            phase_two: stats.pivots - stats.phase_one_pivots,
            eta_one: stats.eta_phase_one,
            eta_two: stats.eta_phase_two,
            limit_lu: stats.limit_lu,
            verification_lu: stats.verification_lu,
        })
    }

    pub fn warm_result(original: &str, changed: &str) -> Result<(f64, usize, usize), String> {
        let (old, old_times) = parse_timed(original)?;
        let (new, new_times) = parse_timed(changed)?;
        let (solution, stats) = dual::solve_pair(
            &old,
            &new,
            SolveOptions {
                mode: BasisMode::Eta,
                algorithm: Algorithm::Primal,
            },
            &old_times,
            &new_times,
        )?;
        Ok((solution.objective, stats.pivots, stats.limit_lu))
    }

    pub(super) fn check_dual_transition(basis: &WarmBasis) {
        let state = &basis.state;
        compare_fresh(state, &basis.columns);
        // Independently price the original costs using the columns
        // named by the basis. Equality artificials are fixed at zero.
        let fresh = factor_basis(&basis.columns, &state.basic, &mut 0).unwrap();
        let cb = Array1::from_iter(state.basic.iter().map(|&j| basis.costs[j]));
        let y = fresh.solve(&cb, Direction::Transpose).unwrap().values;
        for (j, a) in basis.columns.iter().enumerate() {
            if basis.phase_one[j] == 0. {
                assert!(basis.costs[j] - y.dot(a) >= -1e-7);
            }
        }
    }

    fn compare_fresh(state: &SimplexState, columns: &[Array1<f64>]) {
        let fresh = factor_basis(columns, &state.basic, &mut 0).unwrap();
        let rhs = Array1::from_shape_fn(state.basic.len(), |i| if i % 2 == 0 { 3. } else { -4. });
        for direction in [Direction::Normal, Direction::Transpose] {
            let actual = state.basis.solve(&rhs, direction).unwrap().values;
            let expected = fresh.solve(&rhs, direction).unwrap().values;
            for (a, b) in actual.iter().zip(expected) {
                assert!((a - b).abs() <= 1e-9 * b.abs().max(1.));
            }
        }
    }

    pub fn check_exchanges(
        columns: &[Array1<f64>],
        steps: &[(usize, usize, bool)],
    ) -> (usize, usize, usize) {
        let mut stats = SolveStats::default();
        let mut basic = vec![0, 1];
        let mut state =
            SimplexState::new(BasisMode::Eta, columns, basic.clone(), &mut stats).unwrap();
        let mut pivots = 0;
        for &(leaving, entering, accepted) in steps {
            let previous = state.basis.inner.update_count();
            let result = state.exchange(columns, leaving, entering, &mut stats);
            if accepted {
                result.unwrap();
                basic[leaving] = entering;
                pivots += 1;
            } else {
                assert!(matches!(result, Err(e) if e.starts_with("numerical failure")));
                assert_eq!(state.basis.inner.update_count(), previous);
            }
            assert_eq!(state.basic, basic);
            assert_eq!(stats.pivots, pivots);
            compare_fresh(&state, columns);
        }
        (stats.eta_phase_one, stats.limit_lu, stats.replacement_lu)
    }

    pub fn retry_phase_one(replacement: f64) -> Result<bool, String> {
        let model = parse(&format!("NAME RETRY\nROWS\n N COST\n E FIX\nCOLUMNS\n X FIX {replacement}\nRHS\n R FIX 1e250\nENDATA\n")).unwrap();
        let columns = [array![replacement], array![1e-100]];
        let mut stats = SolveStats::default();
        let mut state = SimplexState::new(BasisMode::Eta, &columns, vec![1], &mut stats).unwrap();
        state.exchange(&columns, 0, 0, &mut stats).unwrap();
        let result = state.checked_decision(
            &SimplexProblem {
                model: &model,
                variables: &VariableMap::new(model.names.len()),
                columns: &columns,
                phase_one: &[0., 1.],
                costs: &[0., 0.],
            },
            &mut stats,
        );
        assert_eq!((stats.solve_lu, stats.main, stats.pivots), (1, 2, 1));
        assert_eq!(state.basic, [0]);
        result.map(|decision| matches!(decision, Decision::Optimize))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_afiro_matches_reference() {
        let model = parse(AFIRO).unwrap();
        let mut counts = SolveStats::default();
        let result = solve(&model, BasisMode::Full, &mut counts).unwrap();
        // Initial factorization, one per exchange, and the Phase II restart.
        assert_eq!(counts.main, result.pivots + 2);
        assert_eq!(counts.auxiliary, 0);
        assert_eq!((model.rows.len(), model.names.len()), (27, 32));
        assert!(violation(&model, &result.x) <= 1e-7);
        // Independently retained HiGHS solution to this exact MPS.
        assert!((result.objective - (-464.7531428571428)).abs() <= 1e-7);
    }

    #[test]
    fn test_recovers_objective_after_a_rescaled_pivot() {
        // Scaling Y by 2^30 makes the pivot safe without changing the optimum.
        let input = "\
NAME ZERO_ROUNDED_SCALED
ROWS
 N COST
 L CAP
 E FIX
COLUMNS
 X CAP 5 COST -1152921504606846976
 Y CAP 0.000244140625 COST -56294995342131.2
 W FIX 1 COST 1152921504606846976
RHS
 CONST CAP 5 FIX 1
ENDATA
";
        let model = parse(input).unwrap();
        let result = solve(&model, BasisMode::Full, &mut SolveStats::default()).unwrap();
        assert!(violation(&model, &result.x) <= 1e-7);
        assert!((result.x[1] - 20480.).abs() <= TOL);
        // Exact binary64 coefficients at X = 0, Y = 20480, W = 1 give -64.
        assert!((result.objective - (-64.)).abs() <= OBJECTIVE_GAP_TOL);
    }

    #[test]
    fn test_solves_small_well_scaled_pivot() {
        // The small column still caps X at 1e10, where the objective is -5.
        let input = "NAME SMALLPIVOT\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1e-10 COST -5e-10\nRHS\n CONST CAP 1\nENDATA\n";
        let result = solve(
            &parse(input).unwrap(),
            BasisMode::Full,
            &mut SolveStats::default(),
        )
        .unwrap();
        assert!((result.x[0] - 1e10).abs() <= TOL);
        assert!((result.objective + 5.).abs() <= OBJECTIVE_GAP_TOL);
    }

    #[test]
    fn test_small_equality_is_satisfied_before_optimizing() {
        // The small equality fixes X at one. Zero violates that equality,
        // even though its residual falls within the usual feasibility tolerance.
        let input = "\
NAME SMALL_EQUALITY
ROWS
 N COST
 E FIX
 L CAP
COLUMNS
 X FIX 1e-10 COST 1
 Y CAP 1e-10 COST -5e-10
RHS
 CONST FIX 1e-10 CAP 1e-10
ENDATA
";
        let result = solve(
            &parse(input).unwrap(),
            BasisMode::Full,
            &mut SolveStats::default(),
        )
        .unwrap();
        assert!((result.x[0] - 1.).abs() <= TOL);
        assert!((result.objective - (1. - 5e-10)).abs() <= OBJECTIVE_GAP_TOL);
    }
}
