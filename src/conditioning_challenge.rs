//! Offline assessment driver for ticket 16. No reference enters basis acceptance.
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::{
    CheckMode, SafeguardDiagnostics, SafeguardFailure, SafeguardPolicy, SafeguardedBasis,
};
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use crate::sparse_probe::Equations;
use ndarray::{Array1, Array2, array};
use std::collections::BTreeMap;
use std::time::Instant;

pub(crate) struct Case {
    pub name: String,
    family: &'static str,
    pub matrix: Array2<f64>,
}

pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = Vec::new();
    let mut add = |family: &'static str, n, parameter, scale, mut matrix: Array2<f64>| {
        for ((i, _), value) in matrix.indexed_iter_mut() {
            *value *= 2_f64.powi(scale * (i % 3) as i32);
        }
        cases.push(Case {
            name: format!("{family}-n{n}-p{parameter}-s{scale}"),
            family,
            matrix,
        });
    };
    for n in [3, 5, 8, 12] {
        for p in [-400, 0, 400] {
            add(
                "hilbert",
                n,
                p,
                0,
                Array2::from_shape_fn((n, n), |(i, j)| 2_f64.powi(p) / (i + j + 1) as f64),
            );
        }
    }
    for n in [4, 6, 8] {
        for p in [0, 4, 8] {
            add(
                "vandermonde",
                n,
                p,
                0,
                Array2::from_shape_fn((n, n), |(i, j)| {
                    (1. + i as f64 * 2_f64.powi(-p) / n as f64).powi(j as i32)
                }),
            );
        }
    }
    for n in [4, 8, 12] {
        for p in [14, 18, 20, 22] {
            for scale in [0, 4] {
                let mut a = Array2::eye(n);
                for j in 0..n {
                    a[[0, j]] = if j % 2 == 0 { 1. } else { -1. };
                }
                for j in 0..n {
                    a[[n - 1, j]] = a[[0, j]];
                }
                a[[n - 1, n - 1]] += 2_f64.powi(-p);
                add("near-row", n, p, scale, a);
            }
        }
    }
    for n in [5, 8, 12] {
        for scale in [0, 8, 9] {
            add(
                "grcar",
                n,
                3,
                scale,
                Array2::from_shape_fn((n, n), |(i, j)| {
                    if j >= i && j <= i + 3 {
                        1.
                    } else if i == j + 1 {
                        -1.
                    } else {
                        0.
                    }
                }),
            );
        }
    }
    for n in [8, 16, 20] {
        for p in [-400, 0, 400] {
            add(
                "triangular",
                n,
                p,
                0,
                Array2::from_shape_fn((n, n), |(i, j)| {
                    2_f64.powi(p)
                        * if i == j {
                            1.
                        } else if i < j {
                            -1.
                        } else {
                            0.
                        }
                }),
            );
        }
    }
    for n in [5, 9, 13] {
        for p in [0, 16, 20, 24] {
            for scale in [0, 4] {
                let mut a = Array2::eye(n);
                a[[0, 0]] = (n - 1) as f64 / 64. + 2_f64.powi(-p);
                for i in 1..n {
                    a[[0, i]] = 0.125;
                    a[[i, 0]] = 0.125;
                }
                add("arrowhead", n, p, scale, a);
            }
        }
    }
    for n in [8, 12] {
        for seed in 0..4 {
            for level in [0, 17, 18, 19, 20, 50, 51, 52] {
                // Fractional levels refine the gate crossing exposed by the
                // first replay; they do not tune the numerical policy.
                let (scale, multiplier) = if level >= 50 {
                    (17, 1.5 + (level - 50) as f64 / 8.)
                } else {
                    (level, 1.)
                };
                let mut state = 12345_u64 + seed as u64;
                let a = Array2::from_shape_fn((n, n), |(i, j)| {
                    state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
                    ((state >> 32) % 5) as f64 - 2. + if i == j { 2. * n as f64 } else { 0. }
                });
                // A single row scale, rather than the repeating scale above.
                let mut a = a;
                for j in 0..n {
                    a[[0, j]] *= 2_f64.powi(scale) * multiplier;
                }
                add("signed-dense", n, seed * 100 + level, 0, a);
            }
        }
    }
    for n in [64, 256] {
        for p in [0, 12] {
            for scale in [0, 8] {
                add(
                    "poisson",
                    n,
                    p,
                    scale,
                    Array2::from_shape_fn((n, n), |(i, j)| {
                        if i == j {
                            2. + if p == 0 { 0. } else { 2_f64.powi(-p) }
                        } else if i.abs_diff(j) == 1 {
                            -1.
                        } else {
                            0.
                        }
                    }),
                );
            }
        }
        for scale in [0, 8] {
            add(
                "drift",
                n,
                0,
                scale,
                Array2::from_shape_fn((n, n), |(i, j)| {
                    if i == j {
                        3.
                    } else if i == j + 1 {
                        -1.
                    } else if j == i + 1 {
                        -2.
                    } else {
                        0.
                    }
                }),
            );
        }
    }
    for (family, a) in [
        ("singular", array![[1., 1.], [1., 1.]]),
        ("nonfinite", array![[f64::INFINITY, 0.], [0., 1.]]),
        ("tiny", array![[1e-320]]),
        (
            "retained",
            array![
                [49. / 267., 3. / 89., -127. / 1068., 1. / 534., 0.],
                [-46. / 267., -1. / 89., -17. / 1068., 59. / 534., 0.],
                [-5. / 89., -10. / 89., -27. / 356., -11. / 178., 0.],
                [-8. / 89., -16. / 89., 7. / 89., 9. / 89., 0.],
                [0., 0., 0., 0., 100000. / 3.],
            ],
        ),
    ] {
        add(family, a.nrows(), 0, 0, a);
    }
    cases
}

fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

fn emit(
    case: &str,
    mode: CheckMode,
    op: usize,
    outcome: &str,
    d: &SafeguardDiagnostics,
    wall: u128,
    error: Option<&str>,
) {
    println!(
        "EVENT case={case} mode={mode:?} op={op} outcome={outcome} raw={} exhaustive={} corrections={} refactors={} lu_count={} condition0={:e} condition1={:e} wall_ns={wall} total_ns={} condition_ns={} exhaustive_ns={} lu_ns={} lu_solve_ns={} original_check_ns={} refinement_ns={} error={error:?}",
        d.raw_solves,
        d.exhaustive_solves,
        d.refinements,
        d.refactor_attempts,
        d.lu_factorizations,
        d.conditions[0].unwrap_or(f64::NAN),
        d.conditions[1].unwrap_or(f64::NAN),
        d.total_time.as_nanos(),
        d.condition_time.as_nanos(),
        d.exhaustive_time.as_nanos(),
        d.kernel.factorization.as_nanos(),
        d.kernel.lu_solve.as_nanos(),
        d.original_check_time.as_nanos(),
        d.refinement_time.as_nanos()
    );
    for (direction, searches) in ["Normal", "Transpose"]
        .into_iter()
        .zip(&d.inverse_norm_searches)
    {
        println!(
            "SEARCH case={case} mode={mode:?} op={op} direction={direction} values={}",
            searches
                .iter()
                .map(|v| format!("{v:e}"))
                .collect::<Vec<_>>()
                .join(",")
        );
    }
}

pub fn run() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "STUDY version=independent-conditioning-v1 policy=multi-start-safeguards-v3 threads=1 precision=f64 starts=4 pairs=4 factor_bound=70 request_bound=77 forward_limit=1e-10 backward_limit=1e-12 corrections=3 cap=8"
    );
    let cases = corpus();
    let mut counts = BTreeMap::<String, usize>::new();
    for case in &cases {
        let n = case.matrix.nrows();
        let equations = Equations {
            n,
            entries: case
                .matrix
                .indexed_iter()
                .filter(|(_, v)| **v != 0.)
                .map(|((i, j), &v)| (i, j, v))
                .collect(),
        };
        println!(
            "MATRIX case={} family={} n={n} entries={}",
            case.name,
            case.family,
            equations
                .entries
                .iter()
                .map(|&(i, j, v)| format!("{i}:{j}:{:016x}", v.to_bits()))
                .collect::<Vec<_>>()
                .join(",")
        );
        let requests = requests(case);
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let start = Instant::now();
            let result = equations
                .input()
                .and_then(|input| {
                    Scaling::equilibrate_sparse(&input, ScalingMode::RowsAndColumns)
                        .map(|scaling| (input, scaling))
                })
                .map_err(|message| SafeguardFailure {
                    message,
                    diagnostics: Box::default(),
                })
                .and_then(|(input, scaling)| {
                    SafeguardedBasis::factor(
                        input,
                        scaling,
                        SafeguardPolicy {
                            mode,
                            ..SafeguardPolicy::default()
                        },
                    )
                });
            let wall = start.elapsed().as_nanos();
            let (status, d, error) = match &result {
                Ok(b) => ("Accepted", b.last_diagnostics(), None),
                Err(e) => (
                    "NumericalFailure",
                    e.diagnostics.as_ref(),
                    Some(e.message.as_str()),
                ),
            };
            emit(&case.name, mode, 0, status, d, wall, error);
            *counts.entry(status.into()).or_default() += 1;
            let mut basis = result.ok();
            for (index, (pattern, direction, rhs, known)) in requests.iter().enumerate() {
                let op = index + 1;
                let start = Instant::now();
                let result = basis.as_mut().map(|b| b.solve(rhs, *direction));
                let wall = start.elapsed().as_nanos();
                let empty = SafeguardDiagnostics::default();
                let (status, d, error, values) = match &result {
                    Some(Ok(r)) => (
                        "Accepted",
                        &r.diagnostics,
                        None,
                        bits(r.values.iter().copied()),
                    ),
                    Some(Err(e)) => (
                        "NumericalFailure",
                        e.diagnostics.as_ref(),
                        Some(e.message.as_str()),
                        "none".into(),
                    ),
                    None => (
                        "Unavailable",
                        &empty,
                        Some("no accepted basis"),
                        "none".into(),
                    ),
                };
                emit(&case.name, mode, op, status, d, wall, error);
                println!(
                    "REQUEST case={} mode={mode:?} op={op} pattern={pattern} direction={direction:?} rhs={} known={} values={values}",
                    case.name,
                    bits(rhs.iter().copied()),
                    known
                        .as_ref()
                        .map_or("none".into(), |v| bits(v.iter().copied()))
                );
                *counts.entry(status.into()).or_default() += 1;
            }
        }
    }
    println!(
        "SUMMARY study=independent-conditioning-v1 cases={} events={} accepted={} failures={} unavailable={}",
        cases.len(),
        cases.len() * 18,
        counts.get("Accepted").unwrap_or(&0),
        counts.get("NumericalFailure").unwrap_or(&0),
        counts.get("Unavailable").unwrap_or(&0)
    );
    counts.get("NumericalFailure").copied().unwrap_or(0) == 0
        && counts.get("Unavailable").copied().unwrap_or(0) == 0
}

pub(crate) type ChallengeRequest = (&'static str, Direction, Array1<f64>, Option<Array1<f64>>);
pub(crate) fn requests(case: &Case) -> Vec<ChallengeRequest> {
    let n = case.matrix.nrows();
    let mut requests = Vec::new();
    for pattern in ["alternating", "cancellation", "direct", "zero"] {
        let known = Array1::from_iter((0..n).map(|i| match pattern {
            "cancellation" => {
                if i % 2 == 0 {
                    1.
                } else {
                    -1. + 2_f64.powi(-20)
                }
            }
            "zero" => 0.,
            _ => (i % 7) as f64 - 2.5,
        }));
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = if pattern == "direct" {
                Array1::from_iter((0..n).map(|i| if i == n / 2 { 1. } else { 0. }))
            } else {
                let a = if matches!(direction, Direction::Normal) {
                    case.matrix.view()
                } else {
                    case.matrix.t()
                };
                a.dot(&known)
            };
            requests.push((
                pattern,
                direction,
                rhs,
                (pattern != "direct").then(|| known.clone()),
            ));
        }
    }
    requests
}
