//! Ticket-25 primary transformation experiment; references remain offline.
use crate::readiness_probe::equations;
use crate::revised_lifecycle_probe::{InputModel, Session};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use ndarray::{Array1, array};

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("tiny RHS study requires a release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "T_STUDY version=tiny-rhs-v1 policy=rounded-primary-v1 rounds=3 warmups=1 threads=1 precision=f64 raw_bound=7 corrections=3 refactors=1"
    );
    for round in 0..3 {
        for rounded in if round % 2 == 0 {
            [false, true]
        } else {
            [true, false]
        } {
            let mode = if rounded { "Rounded" } else { "Selected" };
            for case in [
                "rows-b0",
                "rows-b3",
                "columns-b3",
                "both-b3",
                "nonbinary-b3",
                "tight-backward",
                "tight-forward",
                "strong",
                "outside-f64",
                "near-range",
                "unsafe-coefficient",
                "singular",
            ] {
                let (a, rows, columns) = match case {
                    "columns-b3" => (array![[3., 0.], [0., 1.]], array![1., 1.], array![0.5, 1.]),
                    "both-b3" => (array![[3., 0.], [0., 1.]], array![0.5, 1.], array![0.5, 1.]),
                    "nonbinary-b3" => {
                        (array![[3., 0.], [0., 1.]], array![0.3, 1.], array![0.3, 1.])
                    }
                    "strong" => (
                        array![[3. * 2_f64.powi(500), 0.], [0., 2_f64.powi(-500)]],
                        array![2_f64.powi(-501), 2_f64.powi(500)],
                        array![1., 1.],
                    ),
                    "outside-f64" => (
                        array![[1e-100, 0.], [0., 1e-100]],
                        array![1., 1.],
                        array![1., 1.],
                    ),
                    "near-range" => (
                        array![[1_f64.next_down(), 0.], [0., 1.]],
                        array![1., 1.],
                        array![1., 1.],
                    ),
                    "unsafe-coefficient" => {
                        (array![[1., 0.], [0., 1.]], array![1., 0.5], array![1., 1.])
                    }
                    "singular" => (array![[1., 1.], [1., 1.]], array![1., 1.], array![1., 1.]),
                    _ => (array![[3., 0.], [0., 1.]], array![0.5, 1.], array![1., 1.]),
                };
                let mut policy = BoundedPolicy {
                    rounded_primary_rhs: rounded,
                    ..BoundedPolicy::revised()
                };
                if case == "rows-b0" || case.starts_with("tight-") {
                    policy.reliability.max_refinements = 0;
                }
                if case == "tight-backward" {
                    policy.recovery.backward_error_limit = 0.;
                }
                if case == "tight-forward" {
                    policy.reliability.forward_error_limit = 1e-320;
                }
                let mut s = Session::with_storage(
                    format!("r{round}/{case}/{mode}"),
                    equations(&a),
                    Scaling::new(rows, columns).unwrap(),
                    policy,
                    false,
                );
                if case == "unsafe-coefficient" {
                    s.replace(0, &[0, 1], &[1., f64::from_bits(1)]);
                }
                let tiny = f64::from_bits(1);
                let requests = match case {
                    "outside-f64" => vec![array![1e300, 1e-100], array![1e-100, 1e-100]],
                    "near-range" => vec![array![f64::MAX, 0.], array![1., 1.]],
                    "strong" => vec![
                        array![tiny, 2_f64.powi(-500)],
                        array![3. * 2_f64.powi(500), 2_f64.powi(-500)],
                    ],
                    _ => vec![
                        array![0., 1.],
                        array![tiny, 1.],
                        array![3. * tiny, 1.],
                        array![4. * tiny, 1.],
                        array![f64::MIN_POSITIVE, 1.],
                        array![tiny, 0.],
                        array![3. * tiny, 0.],
                        array![4. * tiny, 0.],
                        array![f64::MIN_POSITIVE, 0.],
                        array![3., 1.],
                        array![0., 0.],
                    ],
                };
                for rhs in requests {
                    for d in [Direction::Normal, Direction::Transpose] {
                        for model in [
                            InputModel::Unknown,
                            InputModel::Fixed,
                            InputModel::SmallBox,
                            InputModel::LargeBox,
                            InputModel::Invalid,
                        ] {
                            s.solve(&rhs, None, d, model);
                        }
                    }
                }
            }
            // Identical actual-bit retained cyclic witness workload, both eta
            // caps and both correction budgets; no primary policy can use known.
            for cap in [1, 8] {
                for budget in [0, 3] {
                    let actual = crate::witness_probe::cyclic();
                    let scaling = Scaling::equilibrate_sparse(
                        &actual.input().unwrap(),
                        ScalingMode::RowsAndColumns,
                    )
                    .unwrap();
                    let mut policy = BoundedPolicy {
                        rounded_primary_rhs: rounded,
                        ..BoundedPolicy::revised()
                    };
                    policy.recovery.max_updates = cap;
                    policy.reliability.max_refinements = budget;
                    let mut s = Session::with_storage(
                        format!("r{round}/cyclic-cap{cap}-b{budget}/{mode}"),
                        actual,
                        scaling,
                        policy,
                        false,
                    );
                    let known = Array1::from_iter((0..1024).map(|i| (i % 7) as f64 / 4. - 0.5));
                    s.known(&known, InputModel::Unknown);
                    for step in 0..16 {
                        let (p, rows, values) = crate::witness_probe::replacement(step);
                        s.replace(p, &rows, &values);
                        s.known(&known, InputModel::Unknown);
                    }
                }
            }
        }
    }
    println!("T_SUMMARY version=tiny-rhs-v1");
    true
}
