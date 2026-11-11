//! Ticket-24 signed proof overlay. Baseline records retain every failed attempt.
use crate::fresh_acceptance_probe::{RhsPattern, run_cases_observed};
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::signed_accuracy::{SignedWork, certify};
use ndarray::array;
use std::time::Instant;

fn bits(v: impl IntoIterator<Item = f64>) -> String {
    v.into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

pub(crate) fn run() -> bool {
    let mut cases = Vec::new();
    for (prefix, corpus) in [
        ("development", crate::fresh_acceptance_probe::corpus()),
        ("challenge", crate::acceptance_challenge::corpus()),
    ] {
        for mut c in corpus {
            c.name = format!("{prefix}/{}", c.name);
            cases.push(c);
        }
    }
    for (name, value) in [("infinity", f64::INFINITY), ("nan", f64::NAN)] {
        let matrix = array![[value, 0.], [0., 1.]];
        let rejected = crate::readiness_probe::equations(&matrix).input().is_err();
        println!(
            "S_INVALID case={name} matrix={} rejected={rejected} raw=0",
            bits(matrix.iter().copied())
        );
        if !rejected {
            return false;
        }
    }
    println!(
        "S_POLICY identity=signed-schulz-v1 dimension=64 passes=12 products=24 checks=1 terms=25*n^3+n^2 storage_f64=6*n^2+8*n raw_added=0 forward=1e-10 backward=1e-12"
    );
    // Explicitly non-operational candidates preserve the small-residual trap
    // and configured zero limits without pretending LU returned these values.
    for direction in [Direction::Normal, Direction::Transpose] {
        for (name, matrix, rhs, candidate, limit) in [
            ("tight", array![[3.]], array![1.], array![1. / 3.], 0.),
            (
                "inaccurate-small-residual",
                array![[1., -1.], [-1., 1. + 2_f64.powi(-48)]],
                array![0., 2_f64.powi(-48)],
                array![1.000001, 1.000001],
                1e-10,
            ),
        ] {
            let mut work = SignedWork::default();
            let result = certify(
                &matrix,
                &rhs,
                &candidate,
                direction,
                limit,
                limit.min(1e-12),
                &mut work,
            );
            let a = result.as_ref().ok();
            let outcome = match a {
                Some(a) if a.supported => "Supported",
                Some(_) => "Rejected",
                None => "Unsupported",
            };
            let inverse = work
                .inverse
                .as_ref()
                .map_or("none".into(), |m| bits(m.iter().copied()));
            println!(
                "S_CONTROL case={name} direction={direction:?} matrix={} rhs={} candidate={} inverse={inverse} q={:e} absolute={:e} relative={:e} backward={:e} outcome={outcome} products={} checks={} terms={} forward_limit={limit:e} backward_limit={:e} operational=false error={:?}",
                bits(matrix.iter().copied()),
                bits(rhs.iter().copied()),
                bits(candidate.iter().copied()),
                work.contraction.unwrap_or(f64::NAN),
                a.map_or(f64::NAN, |a| a.absolute),
                a.map_or(f64::NAN, |a| a.relative),
                a.map_or(f64::NAN, |a| a.backward),
                work.products,
                work.checks,
                work.terms,
                limit.min(1e-12),
                result.err()
            );
        }
    }
    run_cases_observed(
        cases,
        "bounded-signed-v1",
        &[
            RhsPattern::Known,
            RhsPattern::Alternate,
            RhsPattern::Cancellation,
            RhsPattern::Zero,
        ],
        |c, direction, pattern, budget, round, trial| {
            let start = Instant::now();
            // Evaluate every alternative, including its failed work, on exactly
            // the same candidate. No reference or generating vector is passed.
            let mut work = SignedWork::default();
            let rhs = c.rhs(direction, pattern);
            let result = trial
                .refinement
                .candidate
                .as_ref()
                .ok_or_else(|| "no candidate".into())
                .and_then(|x| certify(&c.matrix, &rhs, x, direction, 1e-10, 1e-12, &mut work));
            let a = result.as_ref().ok();
            let signed = if trial.refinement.candidate.is_none() {
                "Unavailable"
            } else {
                match a {
                    Some(a) if a.supported => "Supported",
                    Some(_) => "Rejected",
                    None => "Unsupported",
                }
            };
            let inverse = work
                .inverse
                .as_ref()
                .map_or("none".into(), |m| bits(m.iter().copied()));
            println!(
                "S_RESULT case={} direction={direction:?} pattern={} budget={budget} round={round} outcome={signed} products={} checks={} terms={} inverse={inverse} q={:e} absolute={:e} relative={:e} backward={:e} forward_limit=1e-10 backward_limit=1e-12 proof_ns={} error={:?}",
                c.name,
                pattern.label(),
                work.products,
                work.checks,
                work.terms,
                work.contraction.unwrap_or(f64::NAN),
                a.map_or(f64::NAN, |a| a.absolute),
                a.map_or(f64::NAN, |a| a.relative),
                a.map_or(f64::NAN, |a| a.backward),
                start.elapsed().as_nanos(),
                result.err()
            );
        },
    )
}
