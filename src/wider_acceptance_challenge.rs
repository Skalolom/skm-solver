//! Ticket-28 recorder, overlaid only onto the immutable ticket-24 checkout.
//! Generating vectors never enter fresh_trial or its acceptance arithmetic.
use crate::fresh_acceptance_probe::{Case, RhsPattern, run_cases};
use crate::readiness_probe::equations;
use crate::simplex::basis_probe::scaling::Scaling;
use ndarray::{Array1, Array2, array};

fn case(name: String, matrix: Array2<f64>) -> Case {
    let n = matrix.nrows();
    Case {
        name,
        matrix,
        known: Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.75)),
        scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
        rhs: None,
    }
}

pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = Vec::new();
    // Sylvester sign characters: dense cancellation, with exact dyadic entries.
    // These are neither the development reflections nor their permutations.
    for n in [4usize, 8, 16] {
        for graded in [false, true] {
            let matrix = Array2::from_shape_fn((n, n), |(i, j)| {
                let sign = if (i & j).count_ones() % 2 == 0 {
                    1.
                } else {
                    -1.
                };
                let exponent = if graded {
                    30 * (i % 3) as i32 - 20 * (j % 3) as i32
                } else {
                    0
                };
                sign * 2_f64.powi(exponent)
            });
            cases.push(case(format!("new/hadamard-n{n}-graded{graded}"), matrix));
        }
    }
    // Nonuniform skew couplings on an open path, with a positive diagonal.
    // Small diagonals defeat absolute comparison despite signed stability.
    for n in [5, 10, 17] {
        for diagonal in [0.125, 4.] {
            let matrix = Array2::from_shape_fn((n, n), |(i, j)| {
                if i == j {
                    diagonal
                } else if j == i + 1 {
                    0.5 + (i % 3) as f64 / 4.
                } else if i == j + 1 {
                    -(0.5 + (j % 3) as f64 / 4.)
                } else {
                    0.
                }
            });
            cases.push(case(format!("new/skew-path-n{n}-d{diagonal}"), matrix));
        }
    }
    // Weighted two-dimensional graph Laplacians plus a positive shift.
    // Unlike cyclic/Poisson development fixtures these have varying edge
    // weights, open boundaries and two spatial coordinates.
    for width in [3usize, 4, 5, 9] {
        let n = width * width;
        for shift in [1., 2_f64.powi(-40)] {
            for reverse in [false, true] {
                let mut matrix = Array2::zeros((n, n));
                for i in 0..n {
                    matrix[[i, i]] = shift;
                }
                for i in 0..n {
                    for j in [i + 1, i + width] {
                        if j >= n || (j == i + 1 && i / width != j / width) {
                            continue;
                        }
                        let weight = 0.5 + ((i + 2 * j) % 5) as f64 / 8.;
                        matrix[[i, i]] += weight;
                        matrix[[j, j]] += weight;
                        matrix[[i, j]] = -weight;
                        matrix[[j, i]] = -weight;
                    }
                }
                if reverse {
                    // Independent row/column ordering, not a new family.
                    matrix =
                        Array2::from_shape_fn((n, n), |(i, j)| matrix[[n - 1 - i, (j + 1) % n]]);
                }
                cases.push(case(
                    format!("new/grid-w{width}-s{shift}-reverse{reverse}"),
                    matrix,
                ));
            }
        }
    }
    // Original controls and misses stay byte-for-byte identifiable. They are
    // not counted as structurally independent additions.
    cases.extend(crate::acceptance_challenge::corpus());
    cases
}

// The frozen ticket-28 overlay uses this entry point; ticket 29 reuses only its corpus.
#[allow(dead_code)]
pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        return false;
    }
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
        "wider-acceptance-v1",
        &[
            RhsPattern::Known,
            RhsPattern::Alternate,
            RhsPattern::Cancellation,
            RhsPattern::Zero,
        ],
    )
}
