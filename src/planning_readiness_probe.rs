//! Ticket-23 integration: operational timings never include the offline oracle.
use crate::fresh_acceptance_probe::{Case as FreshCase, RhsPattern};
use crate::readiness_probe::equations;
use crate::revised_lifecycle_probe::{Case, InputModel, Session, case, replay};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use crate::sparse_probe::Equations;
use ndarray::{Array1, array};
use std::time::Instant;

const MODES: [(&str, usize); 5] = [
    ("Full", 1),
    ("Eta1", 1),
    ("Eta4", 4),
    ("Eta8", 8),
    ("Eta16", 16),
];

pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = crate::revised_lifecycle_probe::corpus();
    for source in crate::benchmark_workloads() {
        let mut c = case(&format!("base-{}", source.name), source.initial);
        c.scaling =
            Scaling::equilibrate_sparse(&c.initial.input().unwrap(), ScalingMode::RowsAndColumns)
                .unwrap();
        c.known = source.known;
        c.updates = source
            .replacements
            .into_iter()
            .map(|(p, col)| (p, (0..col.len()).collect(), col.to_vec()))
            .collect();
        cases.push(c);
    }
    // Same actual sparse columns and replacement sequence as the retained
    // storage/larger-sparse studies; no dense n-by-n construction here.
    for n in [256, 1024, 2048] {
        let initial = Equations {
            n,
            entries: (0..n)
                .flat_map(|j| [(j, j, 4.), ((j + 1) % n, j, -0.25)])
                .collect(),
        };
        let updates = (0..12)
            .map(|k| {
                let p = 7 * k % n;
                let mut column = vec![(p, 5. + k as f64 / 16.), ((p + 3) % n, 0.5)];
                if k % 2 == 1 {
                    column.push(((p + 7) % n, -0.125));
                }
                column.sort_by_key(|&(i, _)| i);
                let (rows, values) = column.into_iter().unzip();
                (p, rows, values)
            })
            .collect();
        cases.push(Case {
            name: format!("larger-n{n}"),
            scaling: Scaling::equilibrate_sparse(
                &initial.input().unwrap(),
                ScalingMode::RowsAndColumns,
            )
            .unwrap(),
            initial,
            known: Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.5)),
            updates,
            policy: BoundedPolicy::revised(),
            requests: Vec::new(),
        });
    }
    cases
}

fn fresh_replay(round: usize, dataset: &str, cases: Vec<FreshCase>) {
    for c in cases {
        for budget in [0, 3] {
            let mut policy = BoundedPolicy::revised();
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
        eprintln!("planning readiness requires a release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    let cases = corpus();
    println!(
        "S_STUDY version=planning-readiness-v1 rounds=5 warmups=2 threads=1 precision=f64 modes=Full,Eta1,Eta4,Eta8,Eta16 corrections=3 raw_bound=7 refactors=1 proof_checks=132 proof_passes=128 proof_orderings=2"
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
                let mut policy = c.policy;
                // In this backend, cap 1 performs a full fresh factorization at
                // every candidate replacement, before any entering-column solve.
                // Full and Eta1 deliberately exercise that identical path twice.
                policy.recovery.max_updates = cap;
                replay(
                    format!("r{id}/m{mode}:{}/Revised/chain", c.name),
                    c,
                    policy,
                    true,
                );
            }
            println!("P_END id={id} wall_ns={}", start.elapsed().as_nanos());
            eprintln!("planning-readiness-v1 trial={id} mode={mode} complete");
        }
    }
    for round in 0..5 {
        println!(
            "P_REPLAY_BEGIN round={round} phase={}",
            if round < 2 { "warmup" } else { "measured" }
        );
        let start = Instant::now();
        fresh_replay(round, "challenge", crate::acceptance_challenge::corpus());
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
        "S_SUMMARY version=planning-readiness-v1 lifecycle_cases={} trials=25 replay_rounds=5",
        cases.len()
    );
    true
}
