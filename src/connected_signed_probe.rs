//! Ticket-35 observer. Reuses the frozen baseline schedule, never its budget.
use crate::fresh_acceptance_probe::Case;
use crate::readiness_probe::equations;
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::Scaling;
use crate::simplex::basis_probe::scaling::safeguards::connected_signed::{Work, certify};
use crate::sparse_signed_probe::{bits, generate, run_experiment};
use ndarray::{Array1, Array2};
use std::time::Instant;

fn progression() -> Vec<Case> {
    let mut cases = crate::sparse_signed_probe::extensions();
    for n in [16, 31, 32, 33, 37, 64, 96, 128, 256, 512] {
        for &width in if n > 128 { &[1][..] } else { &[1, 3][..] } {
            for ordering in ["natural", "independent", "graded"] {
                // Independent bijections; no recognition of this family in the checker.
                let a = Array2::from_shape_fn((n, n), |(i, j)| {
                    let (r, c) = if ordering == "natural" {
                        (i, j)
                    } else {
                        ((i * 5 + 1) % n, (n - 1 - j) * 7 % n)
                    };
                    // 5 and 7 must be coprime to these selected dimensions.
                    let mut v = if r == c { 0.125 } else { 0. };
                    for d in 1..=width {
                        if c == r + d {
                            v = 1. / d as f64;
                        }
                        if r == c + d {
                            v = -1. / d as f64;
                        }
                    }
                    if ordering == "graded" {
                        v *= 2_f64.powi(20 * (i % 3) as i32 - 20 * (j % 3) as i32);
                    }
                    v
                });
                cases.push(Case {
                    name: format!("connected-n{n}-w{width}-{ordering}"),
                    matrix: a,
                    known: Array1::ones(n),
                    scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
                    rhs: None,
                });
            }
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
        .and_then(|x| certify(&input, rhs, x, direction, limits.0, limits.1, &mut w));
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
    let factors = w
        .factors
        .iter()
        .enumerate()
        .flat_map(|(i, r)| {
            r.iter().map(move |&(j, v)| {
                format!("{i}:{j}:{:016x}:{:016x}", v.0.to_bits(), v.1.to_bits())
            })
        })
        .collect::<Vec<_>>()
        .join(",");
    let order = w
        .order
        .iter()
        .map(usize::to_string)
        .collect::<Vec<_>>()
        .join(",");
    let error = w
        .error
        .iter()
        .map(|v| format!("{:016x}:{:016x}", v.0.to_bits(), v.1.to_bits()))
        .collect::<Vec<_>>()
        .join(",");
    let candidate = x.map_or("none".into(), |x| bits(x.iter().copied()));
    let recorder_ns = recorder.elapsed().as_nanos();
    println!(
        "C_RESULT case={name} op={op} direction={direction:?} baseline={baseline} signed={signed} combined={combined} candidate={candidate} nnz={nnz} factors={factors} order={order} enclosure={error} complete={} fill={} fill_limit={} terms={} term_limit={} heap_peak={} backend_fill=unavailable import_ns={import_ns} generation_ns={generation_ns} construction_ns={} checking_ns={} proof_ns={proof_ns} recorder_ns={recorder_ns} wall_ns={} absolute={:e} relative={:e} backward={:e} forward_limit={:e} backward_limit={:e} error={:?}",
        w.complete,
        w.fill_peak,
        w.fill_limit,
        w.terms,
        w.term_limit,
        w.heap_peak,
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
pub(crate) fn run() -> bool {
    run_experiment(
        observe,
        progression,
        "connected-signed-v1",
        "K_STUDY version=connected-signed-v1 policy=combined-comparison-rounded-interval-lu-v1 signed=connected-interval-lu-v1 baseline=combined-comparison-rounded-v1 rounds=3 warmups=1 raw_bound=7 corrections=3 refactors=1 proof_checks=132 proof_passes=128 proof_orderings=2 operational=false",
    )
}
