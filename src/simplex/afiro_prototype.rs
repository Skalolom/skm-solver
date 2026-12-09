//! Can two-phase primal revised simplex solve the archived AFIRO from its MPS?
//! Prototype scope: minimization, E/L rows, nonnegative RHS and variables.

use super::basis_probe::{Basis, Direction};
use ndarray::{Array1, Array2};

const AFIRO: &str = include_str!("../../docs/benchmarks/mathematical-benchmark-v1/afiro.mps");
const TOL: f64 = 1e-9;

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
    while pivots < 10_000 {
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
        // Once artificial mass reaches zero, only zero Phase I reduced-cost
        // directions stay on that optimal face (even with basic artificials).
        let entering = (0..columns.len()).find(|&j| {
            if basic.contains(&j) {
                return false;
            }
            let reduced = phase_one[j] - feasibility_prices.dot(&columns[j]);
            match &objective_prices {
                None => reduced < -TOL,
                // A small reduced cost can still yield a large improvement
                // when the entering variable can take a long step.
                Some(y) => reduced.abs() <= TOL && costs[j] - y.dot(&columns[j]) < 0.,
            }
        });
        let Some(j) = entering else {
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
            let mut x = Array1::zeros(n);
            for (&j, &value) in basic.iter().zip(&values) {
                if j < n {
                    x[j] = value;
                }
            }
            let objective = model.costs.iter().zip(&x).map(|(c, v)| c * v).sum();
            return Ok(Solution {
                x,
                objective,
                pivots,
            });
        };
        let direction = basis.solve(&columns[j], Direction::Normal)?.values;
        let leaving = (0..m)
            .filter(|&i| direction[i] > TOL)
            .min_by(|&i, &k| {
                (values[i].max(0.) / direction[i])
                    .total_cmp(&(values[k].max(0.) / direction[k]))
                    .then(basic[i].cmp(&basic[k]))
            })
            // The pivot filter may exclude small positive entries, so a
            // missing leaving row alone cannot establish unboundedness.
            .ok_or("numerical failure: no reliable leaving pivot for improving direction")?;
        basic[leaving] = j;
        pivots += 1;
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
}
