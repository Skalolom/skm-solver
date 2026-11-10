//! Ticket-20 actual-bit replay; independent references run in Python.
use crate::readiness_probe::{Policy, Session, equations};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::SafeguardPolicy;
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use crate::sparse_probe::Equations;
use ndarray::{Array1, array};

/// Same entry order, actual coefficients and request accumulation as ticket 17.
pub(crate) fn cyclic() -> Equations {
    let n = 1024;
    let factor = |i: usize| 2_f64.powi((i % 5) as i32 - 2);
    let mut entries = Vec::new();
    for j in 0..n {
        entries.push((j, j, 4. * factor(j)));
        entries.push(((j + 1) % n, j, -0.25 * factor((j + 1) % n)));
    }
    Equations { n, entries }
}

pub(crate) fn replacement(step: usize) -> (usize, Vec<usize>, Vec<f64>) {
    let n = 1024;
    let p = 7 * step % n;
    let factor = |i: usize| 2_f64.powi((i % 5) as i32 - 2);
    let mut column = vec![
        (p, (5. + step as f64 / 16.) * factor(p)),
        ((p + 3) % n, 0.5 * factor((p + 3) % n)),
    ];
    if step % 2 == 1 {
        column.push(((p + 7) % n, -0.125 * factor((p + 7) % n)));
    }
    column.sort_by_key(|&(i, _)| i);
    let (rows, values) = column.into_iter().unzip();
    (p, rows, values)
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("witness study requires a release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "W_STUDY version=subnormal-witness-v1 threads=1 precision=f64 raw_bound=7 corrections=3 refactors=1 caps=1,8 rounds=3 warmups=1 backward_limit=1e-12 forward_limit=1e-10"
    );
    let initial = cyclic();
    let scaling =
        Scaling::equilibrate_sparse(&initial.input().unwrap(), ScalingMode::RowsAndColumns)
            .unwrap();
    let known = Array1::from_iter((0..1024).map(|i| (i % 7) as f64 / 4. - 0.5));
    for round in 0..3 {
        let modes = if round % 2 == 0 {
            [Policy::Supported, Policy::WitnessFallback]
        } else {
            [Policy::WitnessFallback, Policy::Supported]
        };
        for mode in modes {
            for cap in [1, 8] {
                for budget in [0, 3] {
                    let mut policy = SafeguardPolicy::default();
                    policy.recovery.max_updates = cap;
                    policy.reliability.max_refinements = budget;
                    let mut session = Session::new(
                        format!("r{round}/cyclic-cap{cap}-b{budget}"),
                        initial.clone(),
                        Ok(scaling.clone()),
                        policy,
                        mode,
                    );
                    session.known_requests(&known, false);
                    for step in 0..16 {
                        let (position, rows, values) = replacement(step);
                        session.replace(position, &rows, &values);
                        session.known_requests(&known, false);
                    }
                }
            }
            for cp in [2, 8, 16] {
                let mut actual = initial.clone();
                for step in 0..cp {
                    let (p, rows, values) = replacement(step);
                    actual.entries.retain(|&(_, j, _)| j != p);
                    actual
                        .entries
                        .extend(rows.iter().zip(&values).map(|(&i, &v)| (i, p, v)));
                }
                let mut session = Session::new(
                    format!("r{round}/fresh-cp{cp}"),
                    actual.clone(),
                    Ok(scaling.clone()),
                    SafeguardPolicy::default(),
                    mode,
                );
                session.known_requests(&known, true);
                if cp == 2 {
                    drop(session);
                    let mut policy = SafeguardPolicy::default();
                    policy.reliability.forward_error_limit = 1e-30;
                    policy.reliability.max_refinements = 0;
                    let mut session = Session::new(
                        format!("r{round}/tight-witness"),
                        actual.clone(),
                        Ok(scaling.clone()),
                        policy,
                        mode,
                    );
                    for direction in [Direction::Normal, Direction::Transpose] {
                        session.solve(
                            &actual.multiply(&known, direction),
                            Some(&known),
                            direction,
                            None,
                            None,
                            "Unknown",
                        );
                        session.solve(&Array1::zeros(1024), None, direction, None, None, "Unknown");
                    }
                }
            }
            controls(round, mode);
        }
    }
    println!("W_SUMMARY version=subnormal-witness-v1");
    true
}

fn controls(round: usize, mode: Policy) {
    let tiny = f64::from_bits(1);
    for case in [
        "nearby",
        "tight",
        "unrepresentable",
        "unsafe-coefficient",
        "singular",
    ] {
        let (actual, scaling) = match case {
            "nearby" | "tight" => (
                equations(&array![[3., 0.], [0., 1.]]),
                Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap(),
            ),
            "unrepresentable" => (
                equations(&array![[1e-100, 0.], [0., 1e-100]]),
                Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
            ),
            "unsafe-coefficient" => (
                equations(&array![[1., 0.], [0., 1.]]),
                Scaling::new(array![1., 0.5], array![1., 1.]).unwrap(),
            ),
            _ => (
                equations(&array![[1., 1.], [1., 1.]]),
                Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
            ),
        };
        let mut policy = SafeguardPolicy::default();
        if case == "tight" {
            policy.recovery.backward_error_limit = 0.;
            policy.reliability.max_refinements = 0;
        }
        let mut session = Session::new(
            format!("r{round}/{case}"),
            actual,
            Ok(scaling),
            policy,
            mode,
        );
        match case {
            "nearby" | "tight" => {
                for direction in [Direction::Normal, Direction::Transpose] {
                    for rhs in [
                        array![0., 1.],
                        array![tiny, 1.],
                        array![4. * tiny, 1.],
                        array![f64::MIN_POSITIVE, 1.],
                        array![tiny, 0.],
                    ] {
                        session.solve(&rhs, None, direction, None, None, "Unknown");
                    }
                    // Same-basis supported continuation after the failed requests.
                    session.solve(
                        &if case == "tight" {
                            array![0., 0.]
                        } else {
                            array![3., 1.]
                        },
                        None,
                        direction,
                        None,
                        None,
                        "Unknown",
                    );
                }
            }
            "unrepresentable" => {
                session.replace(1, &[1], &[2e-100]);
                for direction in [Direction::Normal, Direction::Transpose] {
                    session.solve(
                        &array![1e300, 1e-100],
                        None,
                        direction,
                        None,
                        None,
                        "Unknown",
                    );
                    session.known_requests(&array![1., -2.], false);
                }
            }
            "unsafe-coefficient" => {
                session.replace(0, &[0, 1], &[1., tiny]);
                session.known_requests(&array![1., -2.], false);
            }
            _ => session.known_requests(&array![1., -2.], false),
        }
    }
}
