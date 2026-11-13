//! Ticket-40 fresh requests from retained coefficient/RHS/scaling bits on stdin.
//! Dense reconstruction is recorder-only; proof storage is independently bounded.
use crate::fresh_acceptance_probe::Case;
use crate::readiness_probe::equations;
use crate::revised_lifecycle_probe::{InputModel, Session};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::Scaling;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
use crate::simplex::basis_probe::scaling::safeguards::connected_signed::dependency_controlled::{
    Work, certify,
};
use crate::sparse_signed_probe::{bits, generate};
use ndarray::{Array1, Array2};
use std::io::{self, BufRead};
use std::time::Instant;

fn vector(text: &str) -> Array1<f64> {
    Array1::from_iter(
        text.split(',')
            .map(|s| f64::from_bits(u64::from_str_radix(s, 16).unwrap())),
    )
}
fn direction(text: &str) -> Direction {
    match text {
        "Normal" => Direction::Normal,
        "Transpose" => Direction::Transpose,
        _ => panic!("invalid replay direction"),
    }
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
    let nnz = input.entries().count();
    let import_ns = start.elapsed().as_nanos();
    let generation = Instant::now();
    let diagnostic = generate(name, op, c, rhs, direction, budget, missing);
    let generation_ns = generation.elapsed().as_nanos();
    let x = returned.or_else(|| diagnostic.as_ref().and_then(|t| t.candidate.as_ref()));
    let mut w = Work::default();
    let proof = Instant::now();
    let result = x
        .ok_or_else(|| "no candidate".to_string())
        .and_then(|x| certify(&input, rhs, x, direction, limits, &mut w));
    let proof_ns = proof.elapsed().as_nanos();
    let cert = result.as_ref().ok();
    let signed = if x.is_none() {
        "Unavailable"
    } else {
        match cert {
            Some(c) if c.supported => "Supported",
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
    let recorder = Instant::now();
    let candidate = x.map_or("none".into(), |x| bits(x.iter().copied()));
    let recorder_ns = recorder.elapsed().as_nanos();
    if std::env::args().nth(1).as_deref() == Some("--basis-ordering-equilibration-probe") {
        observe_orderings(
            name,
            op,
            &input,
            rhs,
            x,
            direction,
            limits,
            baseline || signed == "Supported",
        );
    }
    println!(
        "D_RESULT case={name} op={op} direction={direction:?} baseline={baseline} signed={signed} combined={combined} candidate={candidate} nnz={nnz} complete={} alpha={:e} fill={} fill_limit={} terms={} term_limit={} heap_peak={} heap_limit={} backend_fill=unavailable import_ns={import_ns} generation_ns={generation_ns} construction_ns={} checking_ns={} proof_ns={proof_ns} recorder_ns={recorder_ns} wall_ns={} absolute={:e} relative={:e} backward={:e} forward_limit={:e} backward_limit={:e} error={:?}",
        w.complete,
        w.alpha,
        w.fill,
        w.fill_limit,
        w.terms,
        w.term_limit,
        w.heap_peak,
        w.heap_limit,
        w.construction_ns,
        w.checking_ns,
        start.elapsed().as_nanos(),
        cert.map_or(f64::NAN, |c| c.absolute),
        cert.map_or(f64::NAN, |c| c.relative),
        cert.map_or(f64::NAN, |c| c.backward),
        limits.0,
        limits.1,
        result.err()
    );
}

#[allow(clippy::too_many_arguments)]
fn observe_orderings(
    name: &str,
    op: usize,
    input: &crate::simplex::basis_probe::storage::SparseColumns,
    rhs: &Array1<f64>,
    x: Option<&Array1<f64>>,
    direction: Direction,
    limits: (f64, f64),
    previous: bool,
) {
    use crate::simplex::basis_probe::scaling::safeguards::connected_signed::ordering_equilibration::{Budget,certify};
    let mut supported = false;
    if let Some(x) = x {
        let mut budget = Budget::new(input).expect("bounded recorder dimensions");
        for index in 0..2 {
            let start = Instant::now();
            let result = certify(input, rhs, x, direction, limits, index, &mut budget);
            match result {
                Ok(p) => {
                    let c = &p.certificate;
                    supported |= c.supported;
                    println!(
                        "O_PROPOSAL case={name} op={op} index={index} direction={direction:?} status={} permutation={} rows={} columns={} alpha={:e} absolute={:e} relative={:e} backward={:e} fill={} terms={} term_limit={} fill_limit={} heap_limit={} attempts={} transform_ns={} proof_ns={} check_ns={} wall_ns={}",
                        if c.supported { "Supported" } else { "Rejected" },
                        p.permutation
                            .iter()
                            .map(usize::to_string)
                            .collect::<Vec<_>>()
                            .join(","),
                        bits(p.rows),
                        bits(p.columns),
                        p.alpha,
                        c.absolute,
                        c.relative,
                        c.backward,
                        p.fill,
                        budget.terms,
                        budget.term_limit,
                        budget.fill_limit,
                        budget.heap_limit,
                        budget.attempts,
                        budget.transform_ns,
                        budget.proof_ns,
                        budget.check_ns,
                        start.elapsed().as_nanos()
                    );
                }
                Err(error) => println!(
                    "O_PROPOSAL case={name} op={op} index={index} direction={direction:?} status=Unsupported terms={} term_limit={} fill_limit={} heap_limit={} attempts={} transform_ns={} proof_ns={} check_ns={} wall_ns={} error={error:?}",
                    budget.terms,
                    budget.term_limit,
                    budget.fill_limit,
                    budget.heap_limit,
                    budget.attempts,
                    budget.transform_ns,
                    budget.proof_ns,
                    budget.check_ns,
                    start.elapsed().as_nanos()
                ),
            }
        }
    }
    println!(
        "O_RESULT case={name} op={op} previous={previous} transformed={supported} union={} operational=false",
        previous || supported
    );
}
struct ReplaySession {
    name: String,
    case: Case,
    session: Session,
    budget: usize,
    limits: (f64, f64),
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "D_STUDY version=dependency-controlled-v1 policy=combined-comparison-rounded-energy-v1 signed=sparse-energy-gershgorin-v1 baseline=combined-comparison-rounded-v1 rounds=3 warmups=1 raw_bound=7 diagnostic_bound=5 corrections=3 refactors=1 operational=false"
    );
    let mut current: Option<ReplaySession> = None;
    let mut requests = 0;
    let mut sessions = 0;
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let f: Vec<_> = line.split_whitespace().collect();
        match f[0] {
            "M" => {
                // Drop the preceding session before emitting its successor.
                current.take();
                let name = f[1].to_string();
                let n: usize = f[2].parse().unwrap();
                let mut matrix = Array2::zeros((n, n));
                for entry in f[3].split(',') {
                    if entry.is_empty() {
                        continue;
                    }
                    let e: Vec<_> = entry.split(':').collect();
                    matrix[[
                        e[0].parse::<usize>().unwrap(),
                        e[1].parse::<usize>().unwrap(),
                    ]] = f64::from_bits(u64::from_str_radix(e[2], 16).unwrap());
                }
                let scaling = Scaling::new(vector(f[4]), vector(f[5])).unwrap();
                let budget = f[6].parse().unwrap();
                let limits = (f[7].parse().unwrap(), f[8].parse().unwrap());
                let c = Case {
                    name: name.clone(),
                    matrix,
                    known: Array1::zeros(n),
                    scaling: scaling.clone(),
                    rhs: None,
                };
                let mut policy = BoundedPolicy::adopted();
                policy.reliability.max_refinements = budget;
                policy.reliability.forward_error_limit = limits.0;
                policy.recovery.backward_error_limit = limits.1;
                let session = Session::with_storage(
                    name.clone(),
                    equations(&c.matrix),
                    scaling,
                    policy,
                    true,
                );
                current = Some(ReplaySession {
                    name,
                    case: c,
                    session,
                    budget,
                    limits,
                });
                sessions += 1;
            }
            "R" => {
                let ReplaySession {
                    name,
                    case: c,
                    session,
                    budget,
                    limits,
                } = current.as_mut().expect("request without matrix");
                let d = direction(f[1]);
                let rhs = vector(f[2]);
                let known = if f[3] == "none" {
                    None
                } else {
                    Some(vector(f[3]))
                };
                session.solve_observed(
                    &rhs,
                    known.as_ref(),
                    d,
                    InputModel::Unknown,
                    |op, missing, candidate| {
                        observe(name, op, c, &rhs, d, *budget, missing, candidate, *limits)
                    },
                );
                requests += 1;
            }
            "X" => {
                // Explicit inaccurate candidate, outside any numerical request.
                current.take();
                let name = f[1];
                let d = direction(f[2]);
                let flat = vector(f[3]);
                let rhs = vector(f[4]);
                let x = vector(f[5]);
                let n = rhs.len();
                let c = Case {
                    name: name.into(),
                    matrix: Array2::from_shape_vec((n, n), flat.to_vec()).unwrap(),
                    known: Array1::zeros(n),
                    scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
                    rhs: None,
                };
                println!(
                    "D_CONTROL case={name} n={n} matrix={} rhs={} direction={d:?}",
                    bits(flat),
                    bits(rhs.iter().copied())
                );
                observe(name, 0, &c, &rhs, d, 0, false, Some(&x), (1e-10, 1e-12));
            }
            _ => panic!("unknown replay record"),
        }
    }
    drop(current);
    println!("D_END version=dependency-controlled-v1 sessions={sessions} requests={requests}");
    true
}
