//! Ticket-27 combined lifecycle: retain comparison readiness, adopt only the
//! ticket-25 primary treatment. The ticket-24 signed experiment stays offline.
use crate::revised_lifecycle_probe::{Case, InputModel, Session, case};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::Scaling;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use ndarray::{Array1, array};

pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = crate::revised_lifecycle_probe::corpus();
    for name in [
        "tiny-rows-b0",
        "tiny-rows-b3",
        "tiny-columns",
        "tiny-nonbinary",
        "tiny-cap1",
        "tiny-tight",
        "tiny-forward",
        "tiny-strong",
    ] {
        let strong = name == "tiny-strong";
        let a = if strong {
            array![[3. * 2_f64.powi(500), 0.], [0., 2_f64.powi(-500)]]
        } else {
            array![[3., 0.], [0., 1.]]
        };
        let mut c = case(name, a.clone());
        let (rows, columns) = match name {
            "tiny-columns" => (array![1., 1.], array![0.5, 1.]),
            "tiny-nonbinary" => (array![0.3, 1.], array![0.3, 1.]),
            "tiny-strong" => (array![2_f64.powi(-501), 2_f64.powi(500)], array![1., 1.]),
            _ => (array![0.5, 1.], array![1., 1.]),
        };
        c.scaling = Scaling::new(rows, columns).unwrap();
        if name == "tiny-rows-b0" || name == "tiny-tight" || name == "tiny-forward" {
            c.policy.reliability.max_refinements = 0;
        }
        if name == "tiny-cap1" {
            c.policy.recovery.max_updates = 1;
        }
        if name == "tiny-tight" {
            c.policy.recovery.backward_error_limit = 0.;
        }
        if name == "tiny-forward" {
            c.policy.reliability.forward_error_limit = 1e-320;
        }
        for step in 0..10 {
            let p = step % 2;
            c.updates
                .push((p, vec![p], vec![a[[p, p]] * (1. + (step + 1) as f64 / 16.)]));
        }
        // Exact singular candidate, followed by a usable replacement.
        c.updates.push((0, vec![1], vec![a[[1, 1]]]));
        c.updates.push((0, vec![0], vec![a[[0, 0]]]));
        let other = if strong { 2_f64.powi(-500) } else { 1. };
        c.requests = vec![
            array![f64::from_bits(1), other],
            array![f64::from_bits(4), other],
            array![f64::from_bits(1), 0.],
            array![0., 0.],
        ];
        cases.push(c);
    }
    // Accurate but unsupported families from the negative ticket-24 outcome.
    cases.push(case("retained-saddle", array![[1., 1.], [1., -1.]]));
    cases.push(case("retained-reflection", array![[0.6, 0.8], [0.8, -0.6]]));
    let mut cancellation = case(
        "cancellation",
        array![[4., -3., 0.], [0., 4., -3.], [-3., 0., 4.]],
    );
    cancellation.known = Array1::ones(3);
    for step in 0..10 {
        let p = step % 3;
        let mut column = [0.; 3];
        column[p] = 4. + (step + 1) as f64 / 16.;
        column[(p + 2) % 3] = -3.;
        cancellation
            .updates
            .push((p, vec![0, 1, 2], column.to_vec()));
    }
    cases.push(cancellation);
    cases
}

fn requests(s: &mut Session, c: &Case) {
    for rhs in &c.requests {
        for d in [Direction::Normal, Direction::Transpose] {
            for model in [InputModel::Unknown, InputModel::Fixed, InputModel::SmallBox] {
                s.solve(rhs, None, d, model);
            }
        }
    }
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("adopted lifecycle requires release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "S_STUDY version=adopted-lifecycle-v1 policy=combined-comparison-rounded-v1 signed=not-adopted rounds=3 warmups=1 threads=1 precision=f64 cap=8 corrections=3 raw_bound=7 refactors=1 proof_checks=132 proof_passes=128 proof_orderings=2"
    );
    let cases = corpus();
    for round in 0..3 {
        for c in &cases {
            for combined in if round % 2 == 0 {
                [false, true]
            } else {
                [true, false]
            } {
                let selected = if combined {
                    BoundedPolicy::adopted()
                } else {
                    BoundedPolicy::revised()
                };
                let policy = BoundedPolicy {
                    recovery: c.policy.recovery,
                    reliability: c.policy.reliability,
                    ..selected
                };
                let name = format!(
                    "r{round}/{}/Revised/{}",
                    c.name,
                    if combined { "Combined" } else { "Selected" }
                );
                let mut s =
                    Session::with_storage(name, c.initial.clone(), c.scaling.clone(), policy, true);
                s.known(&c.known, InputModel::Unknown);
                if c.name.starts_with("tiny-") {
                    requests(&mut s, c);
                }
                for (step, (p, rows, values)) in c.updates.iter().enumerate() {
                    s.replace(*p, rows, values);
                    if !c.name.starts_with("eta-overflow") {
                        s.known(&c.known, InputModel::Unknown);
                    }
                    if c.name.starts_with("tiny-") {
                        requests(&mut s, c);
                    }
                    if [1, 4, 8, c.updates.len()].contains(&(step + 1)) {
                        s.checkpoint(&c.known, step + 1);
                        if c.name.starts_with("tiny-") {
                            s.checkpoint_rhs(&c.requests[0], step + 1);
                        }
                        s.known(&c.known, InputModel::SmallBox);
                        s.known(&c.known, InputModel::Invalid);
                    }
                }
                if !c.name.starts_with("tiny-") {
                    requests(&mut s, c);
                }
                for model in [
                    InputModel::Fixed,
                    InputModel::SmallBox,
                    InputModel::LargeBox,
                    InputModel::Invalid,
                    InputModel::Unknown,
                ] {
                    s.known(&c.known, model);
                }
            }
        }
    }
    println!(
        "S_SUMMARY version=adopted-lifecycle-v1 cases={}",
        cases.len()
    );
    crate::revised_lifecycle_probe::diagnostics();
    true
}
