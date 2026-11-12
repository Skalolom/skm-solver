//! Ticket-29 integration of the selected ticket-27 policy and ticket-28 corpus.
use crate::fresh_acceptance_probe::{Case as FreshCase, RhsPattern};
use crate::readiness_probe::equations;
use crate::revised_lifecycle_probe::{Case, InputModel, Session, replay};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use ndarray::array;
use std::time::Instant;

const MODES: [(&str, usize); 5] = [
    ("Full", 1),
    ("Eta1", 1),
    ("Eta4", 4),
    ("Eta8", 8),
    ("Eta16", 16),
];

fn corpus() -> Vec<Case> {
    let mut cases = crate::planning_readiness_probe::corpus();
    let retained = cases
        .iter()
        .map(|c| c.name.clone())
        .collect::<std::collections::BTreeSet<_>>();
    cases.extend(
        crate::adopted_lifecycle_probe::corpus()
            .into_iter()
            .filter(|c| !retained.contains(&c.name)),
    );
    cases
}

fn replay_tiny(name: String, c: &Case, policy: BoundedPolicy) {
    let mut s = Session::with_storage(name, c.initial.clone(), c.scaling.clone(), policy, true);
    let requests = |s: &mut Session| {
        for rhs in &c.requests {
            for d in [Direction::Normal, Direction::Transpose] {
                for model in [InputModel::Unknown, InputModel::Fixed, InputModel::SmallBox] {
                    s.solve(rhs, None, d, model);
                }
            }
        }
    };
    s.known(&c.known, InputModel::Unknown);
    requests(&mut s);
    for (step, (p, rows, values)) in c.updates.iter().enumerate() {
        s.replace(*p, rows, values);
        s.known(&c.known, InputModel::Unknown);
        requests(&mut s);
        if [1, 4, 8, c.updates.len()].contains(&(step + 1)) {
            s.checkpoint(&c.known, step + 1);
            s.checkpoint_rhs(&c.requests[0], step + 1);
            s.known(&c.known, InputModel::SmallBox);
            s.known(&c.known, InputModel::Invalid);
        }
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

fn fresh_replay(round: usize, dataset: &str, cases: Vec<FreshCase>) {
    for c in cases {
        for budget in [0, 3] {
            let mut policy = BoundedPolicy::adopted();
            policy.reliability.max_refinements = budget;
            let name = format!(
                "r{}/{}:{}:b{budget}/Revised/chain",
                25 + round,
                dataset,
                c.name.replace('/', "~")
            );
            let mut session = Session::with_storage(
                name.clone(),
                equations(&c.matrix),
                c.scaling.clone(),
                policy,
                true,
            );
            for direction in [Direction::Normal, Direction::Transpose] {
                let patterns: &[RhsPattern] = if dataset == "challenge" {
                    &[
                        RhsPattern::Known,
                        RhsPattern::Alternate,
                        RhsPattern::Cancellation,
                        RhsPattern::Zero,
                    ]
                } else {
                    &[RhsPattern::Known, RhsPattern::Alternate]
                };
                for &pattern in patterns {
                    let rhs = c.rhs(direction, pattern);
                    let op = session.solve(
                        &rhs,
                        c.generating_vector(pattern).as_ref(),
                        direction,
                        InputModel::Unknown,
                    );
                    println!(
                        "P_REPLAY case={name} op={op} dataset={dataset} source={} direction={direction:?} pattern={} budget={budget}",
                        c.name,
                        pattern.label()
                    );
                }
            }
        }
    }
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("planning gate requires a release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    let cases = corpus();
    println!(
        "S_STUDY version=planning-gate-v1 policy=combined-comparison-rounded-v1 signed=not-adopted rounds=5 warmups=2 threads=1 precision=f64 modes=Full,Eta1,Eta4,Eta8,Eta16 corrections=3 raw_bound=7 refactors=1 proof_checks=132 proof_passes=128 proof_orderings=2"
    );
    for c in &cases {
        println!(
            "P_CASE case={} updates={} specials={} n={}",
            c.name,
            c.updates.len(),
            c.requests.len(),
            c.initial.n
        );
    }
    for round in 0..5 {
        for order in 0..MODES.len() {
            let id = round * 5 + order;
            let (mode, cap) = MODES[(round + order) % MODES.len()];
            let reverse = round % 2 == 1;
            println!(
                "P_BEGIN id={id} round={round} order={order} phase={} repeat={} mode={mode} cap={cap} reverse={reverse}",
                if round < 2 { "warmup" } else { "measured" },
                if round < 2 { round } else { round - 2 }
            );
            let start = Instant::now();
            for index in 0..cases.len() {
                let c = &cases[if reverse {
                    cases.len() - 1 - index
                } else {
                    index
                }];
                let mut policy = BoundedPolicy {
                    recovery: c.policy.recovery,
                    reliability: c.policy.reliability,
                    ..BoundedPolicy::adopted()
                };
                // In this backend, cap 1 performs a full fresh factorization at
                // every candidate replacement, before any entering-column solve.
                // Full and Eta1 deliberately exercise that identical path twice.
                policy.recovery.max_updates = cap;
                let name = format!("r{id}/m{mode}:{}/Revised/chain", c.name);
                if c.name.starts_with("tiny-") {
                    replay_tiny(name, c, policy);
                } else {
                    replay(name, c, policy, true);
                }
            }
            println!("P_END id={id} wall_ns={}", start.elapsed().as_nanos());
            eprintln!("planning-gate-v1 trial={id} mode={mode} complete");
        }
    }
    for round in 0..5 {
        println!(
            "P_REPLAY_BEGIN round={round} phase={}",
            if round < 2 { "warmup" } else { "measured" }
        );
        let start = Instant::now();
        fresh_replay(
            round,
            "challenge",
            crate::wider_acceptance_challenge::corpus(),
        );
        fresh_replay(
            round,
            "development",
            crate::fresh_acceptance_probe::corpus(),
        );
        println!(
            "P_REPLAY_END round={round} wall_ns={}",
            start.elapsed().as_nanos()
        );
    }
    for (name, value) in [("infinity", f64::INFINITY), ("nan", f64::NAN)] {
        let rejected = equations(&array![[value, 0.], [0., 1.]]).input().is_err();
        println!(
            "P_INVALID case={name} n=2 matrix={:016x},0000000000000000,0000000000000000,3ff0000000000000 rejected={rejected} raw=0 exhaustive=0",
            value.to_bits()
        );
        if !rejected {
            return false;
        }
    }
    crate::revised_lifecycle_probe::diagnostics();
    println!(
        "S_SUMMARY version=planning-gate-v1 lifecycle_cases={} trials=25 replay_rounds=5",
        cases.len()
    );
    true
}
