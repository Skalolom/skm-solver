//! Can two-phase primal revised simplex solve the archived AFIRO from its MPS?
//! Prototype scope: minimization, E/L rows, nonnegative RHS and variables.

use super::basis_probe::{Basis, Direction};
use ndarray::{Array1, Array2};

const AFIRO: &str = include_str!("../../docs/benchmarks/mathematical-benchmark-v1/afiro.mps");
const TOL: f64 = 1e-9;
const OBJECTIVE_GAP_TOL: f64 = 1e-7;

struct Model {
    name: String,
    rows: Vec<(String, bool)>, // true for an equality
    rhs: Array1<f64>,
    names: Vec<String>,
    columns: Vec<Array1<f64>>,
    costs: Vec<f64>,
}

fn parse(input: &str) -> Result<Model, String> {
    let mut model = Model {
        name: String::new(),
        rows: vec![],
        rhs: Array1::zeros(0),
        names: vec![],
        columns: vec![],
        costs: vec![],
    };
    let mut section = "";
    let mut objective = None;
    let mut rhs_name = None;
    for line in input
        .lines()
        .filter(|l| !l.trim().is_empty() && !l.starts_with('*'))
    {
        let fields: Vec<_> = line.split_whitespace().collect();
        if !line.starts_with(char::is_whitespace) {
            match fields.as_slice() {
                ["NAME", name] if section.is_empty() => {
                    model.name = name.to_string();
                    section = "NAME";
                }
                ["ROWS"] if section == "NAME" => section = "ROWS",
                ["COLUMNS"]
                    if section == "ROWS" && objective.is_some() && !model.rows.is_empty() =>
                {
                    model.rhs = Array1::zeros(model.rows.len());
                    section = "COLUMNS";
                }
                ["RHS"] if section == "COLUMNS" => section = "RHS",
                ["ENDATA"] if matches!(section, "COLUMNS" | "RHS") && !model.names.is_empty() => {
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
                "L" | "E" => model.rows.push((name.to_string(), *kind == "E")),
                _ => return Err(format!("unsupported row: {line}")),
            }
            continue;
        }
        if !matches!(section, "COLUMNS" | "RHS") || !matches!(fields.len(), 3 | 5) {
            return Err(format!("invalid MPS record: {line}"));
        }
        let name = fields[0];
        let col = if section == "COLUMNS" {
            Some(
                model
                    .names
                    .iter()
                    .position(|v| v == name)
                    .unwrap_or_else(|| {
                        model.names.push(name.to_owned());
                        model.columns.push(Array1::zeros(model.rows.len()));
                        model.costs.push(0.);
                        model.names.len() - 1
                    }),
            )
        } else {
            if rhs_name.replace(name).is_some_and(|old| old != name) {
                return Err("multiple RHS vectors unsupported".into());
            }
            None
        };
        for pair in fields[1..].as_chunks::<2>().0 {
            let value: f64 = pair[1]
                .parse()
                .map_err(|_| format!("invalid number: {line}"))?;
            if !value.is_finite() {
                return Err(format!("nonfinite number: {line}"));
            }
            if Some(pair[0]) == objective {
                model.costs[col.ok_or("objective offsets unsupported")?] += value;
            } else {
                let i = model
                    .rows
                    .iter()
                    .position(|(r, _)| r == pair[0])
                    .ok_or_else(|| format!("unknown row: {}", pair[0]))?;
                if let Some(j) = col {
                    model.columns[j][i] += value;
                } else if value >= 0. {
                    model.rhs[i] = value;
                } else {
                    return Err("negative RHS unsupported".into());
                }
            }
        }
    }
    Err("missing ENDATA".into())
}

struct Solution {
    x: Array1<f64>,
    objective: f64,
    pivots: usize,
}

// Round products and sums down, skipping rounding for exact unit products
// and addition to zero.
fn dot_lower(left: impl Iterator<Item = f64>, right: &Array1<f64>) -> f64 {
    left.zip(right)
        .filter(|&(a, &b)| a != 0. && b != 0.)
        .fold(0., |sum, (a, &b)| {
            let product = a * b;
            let lower = if a.abs() == 1. || b.abs() == 1. {
                product
            } else {
                product.next_down()
            };
            if sum == 0. {
                lower
            } else {
                (sum + lower).next_down()
            }
        })
}

fn objective_lower_bound(model: &Model, prices: &Array1<f64>) -> Option<f64> {
    // Multipliers for upper rows must be nonpositive. Charge any remaining
    // dual violation against a global upper bound on the affected variable.
    let dual: Vec<_> = prices
        .iter()
        .zip(&model.rows)
        .map(|(&price, (_, equality))| if *equality { price } else { price.min(0.) })
        .collect();
    let mut lower = dot_lower(dual.iter().copied(), &model.rhs);
    for (column, &cost) in model.columns.iter().zip(&model.costs) {
        let activity_upper = -dot_lower(dual.iter().map(|&price| -price), column);
        if activity_upper <= cost {
            continue;
        }
        let cap = (0..model.rows.len())
            .filter(|&i| column[i] > 0. && model.columns.iter().all(|other| other[i] >= 0.))
            .map(|i| (model.rhs[i] / column[i]).next_up())
            .reduce(f64::min)?;
        let reduced_lower = (cost - activity_upper).next_down();
        lower = (lower + (reduced_lower * cap).next_down()).next_down();
    }
    lower.is_finite().then_some(lower)
}

fn objective_gap_within_tolerance(model: &Model, prices: &Array1<f64>, x: &Array1<f64>) -> bool {
    // A tolerance-feasible solution need not give a valid primal bound.
    // Require feasibility with outward rounding before asserting a gap.
    if x.iter().any(|&value| value < 0.) {
        return false;
    }
    for (i, (_, equality)) in model.rows.iter().enumerate() {
        let upper = -dot_lower(model.columns.iter().map(|column| -column[i]), x);
        if !(upper <= model.rhs[i]
            && (!*equality
                || dot_lower(model.columns.iter().map(|column| column[i]), x) >= model.rhs[i]))
        {
            return false;
        }
    }
    let upper = -dot_lower(model.costs.iter().map(|&cost| -cost), x);
    objective_lower_bound(model, prices)
        .is_some_and(|lower| (0. ..=OBJECTIVE_GAP_TOL).contains(&(upper - lower).next_up()))
}

// Keep each product's FMA residual and the low parts of the sum separate.
// Accumulating all low parts into one float can lose them to cancellation again.
fn compensated_dot(offset: f64, terms: impl Iterator<Item = (f64, f64)>) -> f64 {
    let mut partials: Vec<f64> = Vec::new();
    for (a, b) in std::iter::once((offset, 1.)).chain(terms) {
        let product = a * b;
        if !product.is_finite() {
            return f64::NAN;
        }
        for mut high in [product, a.mul_add(b, -product)] {
            if high == 0. {
                continue;
            }
            partials.retain_mut(|low| {
                if high.abs() < low.abs() {
                    std::mem::swap(&mut high, low);
                }
                let sum = high + *low;
                // FastTwoSum, with the larger term in high.
                *low -= sum - high;
                high = sum;
                *low != 0.
            });
            partials.push(high);
        }
    }
    partials.into_iter().sum()
}

fn equal_products(a: f64, b: f64, c: f64, d: f64) -> bool {
    if a == 0. || b == 0. || c == 0. || d == 0. {
        return (a == 0. || b == 0.) && (c == 0. || d == 0.);
    }
    let product = a * b;
    // Leave room for the full significand of the product residual.
    const MIN_PRODUCT: f64 = f64::MIN_POSITIVE / (f64::EPSILON * f64::EPSILON);
    product.is_finite()
        && product.abs() >= MIN_PRODUCT
        && product == c * d
        && a.mul_add(b, -product) == c.mul_add(d, -product)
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

fn solve(model: &Model) -> Result<Solution, String> {
    let m = model.rows.len();
    let n = model.names.len();
    let mut columns = model.columns.clone();
    let mut phase_one = vec![0.; n];
    let mut costs = model.costs.clone();
    for (i, (_, equality)) in model.rows.iter().enumerate() {
        let mut unit = Array1::zeros(m);
        unit[i] = 1.;
        columns.push(unit);
        // Equalities start with artificial variables; upper rows start with slacks.
        phase_one.push(if *equality { 1. } else { 0. });
        costs.push(0.);
    }
    let mut basic: Vec<_> = (n..n + m).collect();
    let mut optimizing = false;
    let mut pivots = 0;
    'iterations: while pivots < 10_000 {
        let matrix = Array2::from_shape_fn((m, m), |(i, j)| columns[basic[j]][i]);
        let basis = Basis::factor(matrix)?;
        let values = basis.solve(&model.rhs, Direction::Normal)?.values;
        if values.iter().any(|v| *v < -TOL) {
            return Err("lost primal feasibility".into());
        }
        let prices = |c: &[f64]| {
            let cb = Array1::from_iter(basic.iter().map(|&j| c[j]));
            basis
                .solve(&cb, Direction::Transpose)
                .map(|report| report.values)
        };
        let feasibility_prices = prices(&phase_one)?;
        let objective_prices = optimizing.then(|| prices(&costs)).transpose()?;
        let primal = || {
            let mut x = Array1::zeros(n);
            for (&j, &value) in basic.iter().zip(&values) {
                if j < n {
                    x[j] = value;
                }
            }
            x
        };
        let check_gap = || {
            objective_prices
                .as_ref()
                .is_some_and(|prices| objective_gap_within_tolerance(model, prices, &primal()))
        };
        let mut certified_gap = None;
        let mut price_correction = None;
        // Once artificial mass reaches zero, only zero Phase I reduced-cost
        // directions stay on that optimal face (even with basic artificials).
        let mut rejected_pivot = false;
        for j in 0..columns.len() {
            if basic.contains(&j) {
                continue;
            }
            let reduced = phase_one[j] - feasibility_prices.dot(&columns[j]);
            let improving = match &objective_prices {
                None => reduced < -TOL,
                Some(y) if reduced.abs() <= TOL => {
                    let mut objective_reduced = costs[j] - y.dot(&columns[j]);
                    if objective_reduced == 0. {
                        let correction = match &price_correction {
                            Some(correction) => correction,
                            None => {
                                let residual = Array1::from_iter(basic.iter().map(|&k| {
                                    compensated_dot(
                                        costs[k],
                                        y.iter().map(|&p| -p).zip(columns[k].iter().copied()),
                                    )
                                }));
                                let report = basis.solve(&residual, Direction::Transpose).map_err(
                                    |error| {
                                        format!(
                                            "numerical failure: refining objective prices: {error}"
                                        )
                                    },
                                )?;
                                price_correction.insert(report.values)
                            }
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
                    objective_reduced < 0.
                }
                Some(_) => false,
            };
            if !improving {
                continue;
            }
            let direction = basis.solve(&columns[j], Direction::Normal)?.values;
            let leaving = (0..m)
                .filter(|&i| direction[i] > 0.)
                .min_by(|&i, &k| {
                    (values[i].max(0.) / direction[i])
                        .total_cmp(&(values[k].max(0.) / direction[k]))
                        .then(basic[i].cmp(&basic[k]))
                })
                // A small positive entry can block the step even when it
                // is too small to use as a pivot.
                .filter(|&i| direction[i] > TOL);
            if let Some(leaving) = leaving {
                basic[leaving] = j;
                pivots += 1;
                continue 'iterations;
            }
            rejected_pivot = true;
        }
        const NO_RELIABLE_PIVOT: &str =
            "numerical failure: no reliable leaving pivot for improving direction";
        if rejected_pivot && !optimizing {
            return Err(NO_RELIABLE_PIVOT.into());
        }
        let artificial_mass: f64 = basic
            .iter()
            .zip(&values)
            .map(|(&j, x)| phase_one[j] * x.abs())
            .sum();
        if artificial_mass > TOL {
            return Err("positive artificial mass at phase optimum".into());
        }
        if !optimizing {
            optimizing = true;
            continue;
        }
        if rejected_pivot && !*certified_gap.get_or_insert_with(check_gap) {
            return Err(NO_RELIABLE_PIVOT.into());
        }
        let x = primal();
        let objective = compensated_dot(0., model.costs.iter().copied().zip(x.iter().copied()));
        return Ok(Solution {
            x,
            objective,
            pivots,
        });
    }
    Err("prototype pivot limit reached".into())
}

fn violation(model: &Model, x: &Array1<f64>) -> f64 {
    let mut activity = Array1::<f64>::zeros(model.rows.len());
    for (a, &value) in model.columns.iter().zip(x) {
        activity.scaled_add(value, a);
    }
    if activity.iter().chain(x).any(|value| !value.is_finite()) {
        return f64::INFINITY;
    }
    let lower_bound_error = x.iter().fold(0.0_f64, |v, x| v.max(-x));
    model
        .rows
        .iter()
        .enumerate()
        .fold(lower_bound_error, |v, (i, (_, eq))| {
            let residual = activity[i] - model.rhs[i];
            v.max(if *eq { residual.abs() } else { residual })
        })
}

pub fn run() -> Result<(), String> {
    run_mps(AFIRO)
}

pub fn run_mps(input: &str) -> Result<(), String> {
    let model = parse(input)?;
    let result = solve(&model)?;
    if !result.objective.is_finite() {
        return Err("nonfinite objective".into());
    }
    let residual = violation(&model, &result.x);
    if residual > 1e-7 {
        return Err(format!("original model violation {residual}"));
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

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn test_afiro_matches_reference() {
        let model = parse(AFIRO).unwrap();
        let result = solve(&model).unwrap();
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
        let result = solve(&model).unwrap();
        assert!(violation(&model, &result.x) <= 1e-7);
        assert!((result.x[1] - 20480.).abs() <= TOL);
        // Exact binary64 coefficients at X = 0, Y = 20480, W = 1 give -64.
        assert!((result.objective - (-64.)).abs() <= OBJECTIVE_GAP_TOL);
    }

    #[test]
    fn test_rejects_material_gap_when_the_leaving_pivot_is_too_small() {
        // The small column still caps X at 1e10, where the objective is -5.
        let input = "NAME SMALLPIVOT\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1e-10 COST -5e-10\nRHS\n CONST CAP 1\nENDATA\n";
        let error = run_mps(input).unwrap_err();
        assert!(error.starts_with("numerical failure"), "{error}");
    }

    #[test]
    fn test_rejects_gap_check_with_an_infeasible_incumbent() {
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
        let error = run_mps(input).unwrap_err();
        assert!(error.starts_with("numerical failure"), "{error}");
    }
}
