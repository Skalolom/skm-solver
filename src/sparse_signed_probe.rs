//! Ticket-30 observer: selected baseline first, bounded sparse signed fallback.
use crate::fresh_acceptance_probe::{Case, RhsPattern};
use crate::readiness_probe::equations;
use crate::revised_lifecycle_probe::{InputModel, Session};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::Scaling;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use crate::simplex::basis_probe::scaling::safeguards::recovery_study::refinement_trial;
use crate::simplex::basis_probe::scaling::safeguards::sparse_signed::{Work, certify};
use ndarray::{Array1, Array2, array};
use std::time::Instant;

pub(crate) fn bits(v: impl IntoIterator<Item = f64>) -> String {
    v.into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}
fn optional(v: Option<&Array1<f64>>) -> String {
    v.map_or("none".into(), |x| bits(x.iter().copied()))
}

pub(crate) fn extensions() -> Vec<Case> {
    let mut cases = Vec::new();
    for n in [96, 128] {
        for family in [
            "saddle",
            "orthogonal",
            "skew-path",
            "graded-cycle",
            "permuted-rotation",
        ] {
            let a = Array2::from_shape_fn((n, n), |(i, j)| match family {
                "saddle" => {
                    if i == j && i < n / 2 {
                        3.
                    } else if i.abs_diff(j) == n / 2 {
                        1.
                    } else {
                        0.
                    }
                }
                "orthogonal" => {
                    if i / 8 == j / 8 {
                        if (i & j).count_ones() % 2 == 0 {
                            1.
                        } else {
                            -1.
                        }
                    } else {
                        0.
                    }
                }
                "skew-path" => {
                    if i == j {
                        0.125
                    } else if j == i + 1 {
                        1.
                    } else if i == j + 1 {
                        -1.
                    } else {
                        0.
                    }
                }
                "graded-cycle" => {
                    let v = if i == j {
                        1.
                    } else if j == (i + 1) % n {
                        0.125
                    } else {
                        0.
                    };
                    v * 2_f64.powi(20 * (i % 3) as i32 - 20 * (j % 3) as i32)
                }
                _ => {
                    let (r, c) = ((i + 1) % n, n - 1 - j);
                    if r == c {
                        1.
                    } else if r / 2 == c / 2 {
                        if r % 2 == 0 { 1. } else { -1. }
                    } else {
                        0.
                    }
                }
            });
            cases.push(Case {
                name: format!("{family}-n{n}"),
                matrix: a,
                known: Array1::ones(n),
                scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
                rhs: None,
            });
        }
    }
    cases
}

#[allow(clippy::too_many_arguments)]
fn observe(
    name: &str,
    op: usize,
    c: &Case,
    rhs: &Array1<f64>,
    direction: Direction,
    budget: usize,
    missing: bool,
    returned: Option<&Array1<f64>>,
    limits: (f64, f64),
) {
    let start = Instant::now();
    let input = equations(&c.matrix).input().unwrap();
    let import_ns = start.elapsed().as_nanos();
    let generation_start = Instant::now();
    let diagnostic = generate(name, op, c, rhs, direction, budget, missing);
    let generation_ns = generation_start.elapsed().as_nanos();
    let candidate = returned.or_else(|| diagnostic.as_ref().and_then(|t| t.candidate.as_ref()));
    let mut work = Work::default();
    let proof_start = Instant::now();
    let result = candidate
        .ok_or_else(|| "no candidate".to_string())
        .and_then(|x| certify(&input, rhs, x, direction, limits.0, limits.1, &mut work));
    let proof_ns = proof_start.elapsed().as_nanos();
    let certificate = result.as_ref().ok();
    let signed = if candidate.is_none() {
        "Unavailable"
    } else {
        match certificate {
            Some(a) if a.supported => "Supported",
            Some(_) => "Rejected",
            None => "Unsupported",
        }
    };
    let baseline = returned.is_some() && !name.starts_with("diagnostic/");
    let combined = if baseline || signed == "Supported" {
        "Supported"
    } else {
        signed
    };
    let recorder_start = Instant::now();
    let inverse = work.inverse.as_ref().map_or("none".into(), |m| {
        m.iter()
            .enumerate()
            .flat_map(|(i, row)| {
                row.iter()
                    .map(move |&(j, v)| format!("{i}:{j}:{:016x}", v.to_bits()))
            })
            .collect::<Vec<_>>()
            .join(",")
    });
    let candidate_bits = optional(candidate);
    let recorder_ns = recorder_start.elapsed().as_nanos();
    println!(
        "K_RESULT case={name} op={op} direction={direction:?} baseline={baseline} signed={signed} combined={combined} candidate={candidate_bits} inverse={inverse} entries={} largest={} proposal_terms={} check_terms={} residual_terms={} heap_peak={} import_ns={import_ns} construction_ns={} checking_ns={} q={:e} absolute={:e} relative={:e} backward={:e} forward_limit={:e} backward_limit={:e} generation_ns={generation_ns} proof_ns={proof_ns} recorder_ns={recorder_ns} wall_ns={} error={:?}",
        work.entries,
        work.largest_component,
        work.proposal_terms,
        work.check_terms,
        work.residual_terms,
        work.heap_peak,
        work.construction_ns,
        work.checking_ns,
        work.q.unwrap_or(f64::NAN),
        certificate.map_or(f64::NAN, |a| a.absolute),
        certificate.map_or(f64::NAN, |a| a.relative),
        certificate.map_or(f64::NAN, |a| a.backward),
        limits.0,
        limits.1,
        start.elapsed().as_nanos(),
        result.err()
    );
}

pub(crate) fn run() -> bool {
    run_experiment(
        observe,
        extensions,
        "sparse-signed-v1",
        "K_STUDY version=sparse-signed-v1 policy=combined-comparison-rounded-block32-v1 signed=sparse-block32-neumann-v1 baseline=combined-comparison-rounded-v1 block=32 rounds=3 warmups=1 raw_bound=7 corrections=3 refactors=1 proof_checks=132 proof_passes=128 proof_orderings=2 operational=false",
    )
}

type Observer =
    fn(&str, usize, &Case, &Array1<f64>, Direction, usize, bool, Option<&Array1<f64>>, (f64, f64));

pub(crate) fn run_experiment(
    observer: Observer,
    extra: fn() -> Vec<Case>,
    version: &str,
    study: &str,
) -> bool {
    if cfg!(debug_assertions) {
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    for (name, v) in [("infinity", f64::INFINITY), ("nan", f64::NAN)] {
        let a = array![[v]];
        println!(
            "K_INVALID case={name} matrix={} rejected={} raw=0",
            bits(a.iter().copied()),
            equations(&a).input().is_err()
        );
    }
    println!("{study}");
    for round in 0..3 {
        for (dataset, corpus) in [
            ("development", crate::fresh_acceptance_probe::corpus()),
            ("development-extra", crate::fresh_acceptance_probe::corpus()),
            ("challenge", crate::wider_acceptance_challenge::corpus()),
            ("extension", extra()),
        ] {
            for c in corpus {
                for budget in [0, 3] {
                    let name = format!(
                        "r{round}/{dataset}:{}:b{budget}/Revised/chain",
                        c.name.replace('/', "~")
                    );
                    let mut policy = BoundedPolicy::adopted();
                    policy.reliability.max_refinements = budget;
                    println!(
                        "K_CASE case={name} n={} matrix={} known={} rows={} columns={}",
                        c.matrix.nrows(),
                        bits(c.matrix.iter().copied()),
                        bits(c.known.iter().copied()),
                        bits(c.scaling.factors().0.iter().copied()),
                        bits(c.scaling.factors().1.iter().copied())
                    );
                    let mut session = Session::with_storage(
                        name.clone(),
                        equations(&c.matrix),
                        c.scaling.clone(),
                        policy,
                        true,
                    );
                    for direction in [Direction::Normal, Direction::Transpose] {
                        let patterns: &[RhsPattern] = if dataset == "development" {
                            &[RhsPattern::Known, RhsPattern::Alternate]
                        } else if dataset == "development-extra" {
                            &[RhsPattern::Cancellation, RhsPattern::Zero]
                        } else {
                            &[
                                RhsPattern::Known,
                                RhsPattern::Alternate,
                                RhsPattern::Cancellation,
                                RhsPattern::Zero,
                            ]
                        };
                        for &pattern in patterns {
                            let rhs = c.rhs(direction, pattern);
                            let known = c.generating_vector(pattern);
                            let op = session.solve_observed(
                                &rhs,
                                known.as_ref(),
                                direction,
                                InputModel::Unknown,
                                |op, missing, candidate| {
                                    observer(
                                        &name,
                                        op,
                                        &c,
                                        &rhs,
                                        direction,
                                        budget,
                                        missing,
                                        candidate,
                                        (1e-10, 1e-12),
                                    )
                                },
                            );
                            println!(
                                "K_REPLAY case={name} op={op} dataset={dataset} source={} pattern={}",
                                c.name,
                                pattern.label()
                            );
                        }
                    }
                }
            }
        }
        for (label, a, rhs, limits) in [
            ("zero-limits", array![[3.]], array![1.], (0., 0.)),
            ("tighter", array![[3.]], array![1.], (1e-30, 1e-30)),
            (
                "subnormal",
                array![[3., 0.], [0., 1.]],
                array![f64::from_bits(1), 1.],
                (1e-10, 1e-12),
            ),
            (
                "zero",
                array![[1., 1.], [-1., 1.]],
                array![0., 0.],
                (0., 0.),
            ),
            (
                "near-range",
                array![[1_f64.next_down()]],
                array![f64::MAX],
                (1e-10, 1e-12),
            ),
        ] {
            let n = a.nrows();
            let c = Case {
                name: label.into(),
                matrix: a,
                known: Array1::zeros(n),
                scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
                rhs: None,
            };
            let name = format!("r{round}/control:{label}:b0/Revised/chain");
            let mut policy = BoundedPolicy::adopted();
            policy.reliability.max_refinements = 0;
            policy.reliability.forward_error_limit = limits.0;
            policy.recovery.backward_error_limit = limits.1;
            let mut session = Session::with_storage(
                name.clone(),
                equations(&c.matrix),
                c.scaling.clone(),
                policy,
                true,
            );
            for direction in [Direction::Normal, Direction::Transpose] {
                session.solve_observed(
                    &rhs,
                    None,
                    direction,
                    InputModel::Unknown,
                    |op, missing, candidate| {
                        observer(
                            &name, op, &c, &rhs, direction, 0, missing, candidate, limits,
                        )
                    },
                );
            }
        }
    }
    // Explicit inaccurate candidate: neither LU nor a returned operational answer.
    for direction in [Direction::Normal, Direction::Transpose] {
        let a = array![[1., -1.], [-1., 1. + 2_f64.powi(-48)]];
        let rhs = array![0., 2_f64.powi(-48)];
        let c = Case {
            name: "inaccurate-small-residual".into(),
            matrix: a,
            known: Array1::zeros(2),
            scaling: Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            rhs: None,
        };
        let name = format!("diagnostic/{direction:?}");
        println!(
            "K_CONTROL case={name} n=2 matrix={} rhs={} direction={direction:?}",
            bits(c.matrix.iter().copied()),
            bits(rhs.iter().copied())
        );
        observer(
            &name,
            0,
            &c,
            &rhs,
            direction,
            0,
            false,
            Some(&array![1.000001, 1.000001]),
            (1e-10, 1e-12),
        );
    }
    println!("K_SUMMARY version={version} rounds=3");
    true
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn generate(
    name: &str,
    op: usize,
    c: &Case,
    rhs: &Array1<f64>,
    direction: Direction,
    budget: usize,
    missing: bool,
) -> Option<crate::simplex::basis_probe::scaling::safeguards::recovery_study::DiagnosticTrial> {
    let input = equations(&c.matrix).input().unwrap();
    let mut diagnostic = None;
    if missing {
        let t = refinement_trial(input.clone(), c.scaling.clone(), rhs, direction, budget);
        let d = &t.diagnostics;
        println!(
            "K_WORK case={name} op={op} raw={} corrections={} refactors={} lu={} initial_lu={} exhaustive={} mapping_checks={} details={} transforms_ns={} numerical_ns={} attempts={} steps={} error={:?}",
            d.raw_solves,
            d.refinements,
            d.refactor_attempts,
            d.lu_factorizations,
            t.initial.lu_factorizations,
            d.exhaustive_solves,
            d.mapping_checks,
            t.initial.events.len() + d.events.len(),
            (t.initial.scaling_time + d.scaling_time).as_nanos(),
            (t.initial.total_time + d.total_time).as_nanos(),
            t.attempt_stops.len(),
            t.steps.len(),
            t.stop
        );
        for (index, event) in t.initial.events.iter().chain(&d.events).enumerate() {
            println!("K_DETAIL case={name} op={op} index={index} error={event:?}");
        }
        for (index, s) in t.steps.iter().enumerate() {
            println!(
                "K_STEP case={name} op={op} index={index} fresh={} corrections={} residual={:e} backward={:e} values={}",
                s.fresh,
                s.corrections,
                s.residual_inf,
                s.backward_error,
                bits(s.values.iter().copied())
            );
        }
        for (index, s) in t.attempt_stops.iter().enumerate() {
            println!("K_ATTEMPT case={name} op={op} index={index} error={s:?}");
        }
        diagnostic = Some(t);
    }
    diagnostic
}
