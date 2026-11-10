//! Independent ticket-22 corpus. Only the recorder is shared with ticket 18.
use crate::fresh_acceptance_probe::{Case, RhsPattern, run_cases};
use crate::readiness_probe::equations;
use crate::simplex::basis_probe::scaling::Scaling;
use ndarray::{Array1, Array2, array};

fn case(name: String, matrix: Array2<f64>, rhs: Option<Array1<f64>>) -> Case {
    let n = matrix.nrows();
    Case {
        name,
        matrix,
        known: Array1::from_iter((0..n).map(|i| (i % 5) as f64 - 1.5)),
        scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
        rhs,
    }
}

pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = Vec::new();
    // Signed, cyclic sparse systems: closure is absent from triangular fixtures.
    for n in [7, 11, 19, 37] {
        for gain in [0.125, 1. - 2_f64.powi(-20), 1.] {
            for permuted in [false, true] {
                let a = Array2::from_shape_fn((n, n), |(i, j)| {
                    let row = if permuted { (3 * i + 1) % n } else { i };
                    let col = if permuted { n - 1 - j } else { j };
                    let value = if row == col {
                        1.
                    } else if col == (row + 1) % n {
                        if row % 2 == 0 { gain } else { -gain }
                    } else {
                        0.
                    };
                    let power = if permuted {
                        20 * (i % 3) as i32 - 20 * (j % 3) as i32
                    } else {
                        0
                    };
                    value * 2_f64.powi(power)
                });
                cases.push(case(
                    format!("signed-cycle-n{n}-g{gain}-p{permuted}"),
                    a,
                    None,
                ));
            }
        }
    }
    // Signed orthogonal reflections are well conditioned, but absolute-value
    // comparison may discard the cancellation that makes them so.
    for n in [7, 11, 19] {
        cases.push(case(
            format!("reflection-n{n}"),
            Array2::from_shape_fn((n, n), |(i, j)| {
                let sign = if (i + j) % 2 == 0 { 1. } else { -1. };
                if i == j {
                    1. - 2. / n as f64
                } else {
                    -2. * sign / n as f64
                }
            }),
            None,
        ));
    }
    // Symmetric indefinite saddle blocks have zero diagonals in one block.
    for n in [6, 10, 18] {
        let half = n / 2;
        cases.push(case(
            format!("saddle-n{n}"),
            Array2::from_shape_fn((n, n), |(i, j)| {
                if i == j && i < half {
                    3.
                } else if i.abs_diff(j) == half {
                    1.
                } else {
                    0.
                }
            }),
            None,
        ));
    }
    for p in [12, 30, 48, 52] {
        cases.push(case(
            format!("near-block-p{p}"),
            array![[1., -1.], [-1., 1. + 2_f64.powi(-p)]],
            Some(array![0.1, -0.2]),
        ));
    }
    for n in [37, 64] {
        cases.push(case(
            format!("star-n{n}"),
            Array2::from_shape_fn((n, n), |(i, j)| {
                if i == j {
                    n as f64
                } else if i == 0 || j == 0 {
                    if (i + j) % 2 == 0 { 0.25 } else { -0.25 }
                } else {
                    0.
                }
            }),
            None,
        ));
    }
    // Retain the original estimator miss, the independent signed-dense miss,
    // and every historical inaccurate exhaustive-diagnostic matrix.
    for old in crate::conditioning_challenge::corpus() {
        if matches!(
            old.name.as_str(),
            "retained-n5-p0-s0"
                | "signed-dense-n12-p350-s0"
                | "vandermonde-n6-p4-s0"
                | "vandermonde-n6-p8-s0"
                | "vandermonde-n8-p4-s0"
                | "vandermonde-n8-p8-s0"
                | "singular-n2-p0-s0"
                | "tiny-n1-p0-s0"
        ) {
            cases.push(case(old.name, old.matrix, None));
        }
    }
    cases.push(case(
        "outside-f64".into(),
        array![[1e-308]],
        Some(array![10.]),
    ));
    // The development strong-scale cases are retained controls, not counted as
    // independent families. Their zero-budget inaccuracies must stay visible.
    cases.extend(
        crate::fresh_acceptance_probe::corpus()
            .into_iter()
            .filter(|c| c.name.ends_with("scale-power2/cp0") || c.name == "stagnation"),
    );
    cases
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        return false;
    }
    // Invalid inputs never reach a sparse basis. Keep their actual bits and
    // outcome rather than silently omitting a nonfinite reference category.
    for (name, value) in [("infinity", f64::INFINITY), ("nan", f64::NAN)] {
        let matrix = array![[value, 0.], [0., 1.]];
        let rejected = equations(&matrix).input().is_err();
        println!(
            "F_INVALID case={name} n=2 matrix={:016x},0000000000000000,0000000000000000,3ff0000000000000 rejected={rejected} raw=0 exhaustive=0",
            value.to_bits()
        );
        if !rejected {
            return false;
        }
    }
    run_cases(
        corpus(),
        "independent-acceptance-v1",
        &[
            RhsPattern::Known,
            RhsPattern::Alternate,
            RhsPattern::Cancellation,
            RhsPattern::Zero,
        ],
    )
}
