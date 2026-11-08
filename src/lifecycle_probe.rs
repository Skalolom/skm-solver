//! Independent actual-column lifecycle demonstration for the opt-in policy.

use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::{
    BoundedBasis, BoundedPolicy, BoundedSolveReport,
};
use crate::simplex::basis_probe::scaling::safeguards::recovery_study::binary_scaling;
use crate::simplex::basis_probe::scaling::safeguards::{
    CheckMode, SafeguardDiagnostics, SafeguardPolicy, SafeguardedBasis,
};
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use crate::sparse_probe::Equations;
use ndarray::{Array1, Array2, array};
use std::time::Instant;

fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}
fn optional(values: Option<&Array1<f64>>) -> String {
    values.map_or_else(|| "none".into(), |x| bits(x.iter().copied()))
}
fn input(matrix: &Array2<f64>) -> crate::simplex::basis_probe::storage::SparseColumns {
    Equations {
        n: matrix.nrows(),
        entries: matrix
            .indexed_iter()
            .filter(|(_, v)| **v != 0.)
            .map(|((i, j), &v)| (i, j, v))
            .collect(),
    }
    .input()
    .unwrap()
}

#[derive(Default)]
struct Counts {
    readiness: bool,
    events: usize,
    accepted: usize,
    failures: usize,
    unavailable: usize,
    solves: usize,
    sessions: usize,
}

struct Session<'a> {
    integrated: Option<crate::readiness_probe::Session>,
    id: usize,
    op: usize,
    revision: usize,
    actual: Array2<f64>,
    basis: Option<BoundedBasis>,
    counts: &'a mut Counts,
}

impl<'a> Session<'a> {
    fn new(
        case: &str,
        actual: Array2<f64>,
        scaling: Scaling,
        scale: &str,
        policy: BoundedPolicy,
        counts: &'a mut Counts,
    ) -> Self {
        let id = counts.sessions;
        counts.sessions += 1;
        if counts.readiness {
            let integrated = crate::readiness_probe::Session::new(
                format!("lifecycle/{case}/{scale}"),
                crate::readiness_probe::equations(&actual),
                Ok(scaling),
                SafeguardPolicy {
                    recovery: policy.recovery,
                    reliability: policy.reliability,
                    ..SafeguardPolicy::default()
                },
                crate::readiness_probe::Policy::Supported,
            );
            return Self {
                integrated: Some(integrated),
                id,
                op: 0,
                revision: 0,
                actual,
                basis: None,
                counts,
            };
        }
        println!(
            "SESSION id={id} case={case} scaling={scale} cap={} budget={} forward_limit={:e} backward_limit={:e} n={}",
            policy.recovery.max_updates,
            policy.reliability.max_refinements,
            policy.reliability.forward_error_limit,
            policy.recovery.backward_error_limit,
            actual.nrows()
        );
        let result = BoundedBasis::factor(input(&actual), scaling, policy);
        let d = match &result {
            Ok(b) => b.last_diagnostics().clone(),
            Err(e) => (*e.diagnostics).clone(),
        };
        let status = if result.is_ok() {
            "Accepted"
        } else {
            "NumericalFailure"
        };
        let message = result.as_ref().err().map(|e| e.message.as_str());
        let mut session = Self {
            integrated: None,
            id,
            op: 0,
            revision: 0,
            actual,
            basis: None,
            counts,
        };
        session.matrix();
        session.emit(
            "factor", "None", status, 0, 0, None, None, None, None, &d, message,
        );
        session.basis = result.ok();
        session
    }
    fn matrix(&self) {
        println!(
            "MATRIX session={} revision={} n={} values={}",
            self.id,
            self.revision,
            self.actual.nrows(),
            bits(self.actual.iter().copied())
        );
    }
    #[allow(clippy::too_many_arguments)]
    fn emit(
        &mut self,
        kind: &str,
        direction: &str,
        status: &str,
        previous: usize,
        before: usize,
        rhs: Option<&Array1<f64>>,
        known: Option<&Array1<f64>>,
        delta: Option<&Array1<f64>>,
        answer: Option<&BoundedSolveReport>,
        d: &SafeguardDiagnostics,
        error: Option<&str>,
    ) {
        let after = self.basis.as_ref().map_or(0, BoundedBasis::update_count);
        let assessment = answer.map(|a| &a.assessment);
        self.counts.events += 1;
        match status {
            "Accepted" => {
                self.counts.accepted += 1;
                if kind == "solve" {
                    self.counts.solves += 1;
                }
            }
            "Unavailable" => self.counts.unavailable += 1,
            _ => self.counts.failures += 1,
        }
        println!(
            "EVENT session={} op={} kind={kind} direction={direction} outcome={status} previous={previous} revision={} before_updates={before} after_updates={after} raw_solves={} corrections={} refactors={} lu_count={} exhaustive_solves={} steps={} trigger={:?} total_ns={} lu_ns={} lu_solve_ns={} eta_ns={} eta_build_ns={} scaling_ns={} original_check_ns={} basis_check_ns={} refinement_ns={} recovery_ns={} mapping_ns={} relative_upper={:e} backward_upper={:e} contraction={:e} rhs={} known={} delta={} values={} witness={} absolute_bounds={} variation={} weights={} error={error:?}",
            self.id,
            self.op,
            self.revision,
            d.raw_solves,
            d.refinements,
            d.refactor_attempts,
            d.lu_factorizations,
            d.exhaustive_solves,
            d.steps.len(),
            d.trigger,
            d.total_time.as_nanos(),
            d.kernel.factorization.as_nanos(),
            d.kernel.lu_solve.as_nanos(),
            d.kernel.eta_apply.as_nanos(),
            d.kernel.update_build.as_nanos(),
            d.scaling_time.as_nanos(),
            d.original_check_time.as_nanos(),
            d.basis_check_time.as_nanos(),
            d.refinement_time.as_nanos(),
            d.recovery_time.as_nanos(),
            d.mapping_check_time.as_nanos(),
            assessment.map_or(f64::NAN, |a| a.relative_error_upper),
            assessment.map_or(f64::NAN, |a| a.backward_upper),
            assessment.map_or(f64::NAN, |a| a.contraction),
            optional(rhs),
            optional(known),
            optional(delta),
            optional(answer.map(|a| &a.values)),
            optional(answer.map(|a| &a.witness)),
            optional(assessment.map(|a| &a.absolute_error)),
            optional(assessment.and_then(|a| a.input_variation.as_ref())),
            optional(assessment.map(|a| &a.weights))
        );
        for (step, s) in d.steps.iter().enumerate() {
            println!(
                "STEP session={} op={} step={step} fresh={} residual={:e} backward={:e} forward={:e}",
                self.id, self.op, s.fresh, s.residual_inf, s.backward_error, s.forward_indicator
            );
        }
        self.op += 1;
    }
    fn replace(&mut self, position: usize, column: &Array1<f64>) {
        if let Some(s) = &mut self.integrated {
            let (rows, values): (Vec<_>, Vec<_>) = column
                .iter()
                .enumerate()
                .filter(|(_, v)| **v != 0.)
                .map(|(i, &v)| (i, v))
                .unzip();
            s.replace(position, &rows, &values);
            return;
        }
        let previous = self.revision;
        let before = self.basis.as_ref().map_or(0, BoundedBasis::update_count);
        println!(
            "COLUMN session={} op={} position={position} values={}",
            self.id,
            self.op,
            bits(column.iter().copied())
        );
        let rows: Vec<_> = column
            .iter()
            .enumerate()
            .filter(|(_, v)| **v != 0.)
            .map(|(i, _)| i)
            .collect();
        let values: Vec<_> = rows.iter().map(|&i| column[i]).collect();
        let result = self
            .basis
            .as_mut()
            .map(|b| b.replace_sparse_column(position, &rows, &values));
        if let Some(Ok(_)) = &result {
            self.actual.column_mut(position).assign(column);
            self.revision += 1;
            self.matrix();
        }
        let (status, d, error) = match &result {
            Some(Ok(d)) => ("Accepted", d.clone(), None),
            Some(Err(e)) => (
                "NumericalFailure",
                (*e.diagnostics).clone(),
                Some(e.message.as_str()),
            ),
            None => (
                "Unavailable",
                SafeguardDiagnostics::default(),
                Some("no accepted basis"),
            ),
        };
        self.emit(
            "replace", "None", status, previous, before, None, None, None, None, &d, error,
        );
    }
    fn request(
        &mut self,
        rhs: &Array1<f64>,
        known: Option<&Array1<f64>>,
        direction: Direction,
        model: bool,
    ) {
        let delta = model.then(|| rhs.mapv(|v| (f64::EPSILON * v.abs()).next_up()));
        if let Some(s) = &mut self.integrated {
            s.solve(
                rhs,
                known,
                direction,
                None,
                delta.as_ref(),
                if model { "RhsBox" } else { "Unknown" },
            );
            return;
        }
        let before = self.basis.as_ref().map_or(0, BoundedBasis::update_count);
        let result = self
            .basis
            .as_mut()
            .map(|b| b.solve(rhs, direction, delta.as_ref()));
        let (status, d, error, answer) = match &result {
            Some(Ok(r)) => ("Accepted", r.diagnostics.clone(), None, Some(r)),
            Some(Err(e)) => (
                "NumericalFailure",
                (*e.diagnostics).clone(),
                Some(e.message.as_str()),
                None,
            ),
            None => (
                "Unavailable",
                SafeguardDiagnostics::default(),
                Some("no accepted basis"),
                None,
            ),
        };
        let label = match direction {
            Direction::Normal => "Normal",
            Direction::Transpose => "Transpose",
        };
        self.emit(
            "solve",
            label,
            status,
            self.revision,
            before,
            Some(rhs),
            known,
            delta.as_ref(),
            answer,
            &d,
            error,
        );
    }
    fn answers(&mut self, known: &Array1<f64>, model: bool) {
        if let Some(s) = &mut self.integrated {
            s.known_requests(known, model);
            return;
        }
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = match direction {
                Direction::Normal => self.actual.dot(known),
                Direction::Transpose => self.actual.t().dot(known),
            };
            self.request(&rhs, Some(known), direction, model);
        }
    }
}

pub fn run() -> bool {
    run_suite(&[1, 4, 8, 16], false)
}
pub(crate) fn readiness_trial(cap: usize) {
    run_suite(&[cap], true);
}
fn run_suite(caps: &[usize], readiness: bool) -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    let start = Instant::now();
    println!(
        "STUDY version=bounded-lifecycle-v1 threads=1 precision=f64 backward_limit=1e-12 forward_limit=1e-10 corrections=3 request_bound=7 replacement_bound=1 caps=1,4,8,16"
    );
    let mut counts = Counts {
        readiness,
        ..Counts::default()
    };
    for &cap in caps {
        for case in crate::benchmark_workloads()
            .into_iter()
            .filter(|c| c.name.starts_with("cyclic-64-width3-steps32-scale-power"))
        {
            for scale in ["MaxNorm", "Binary"] {
                let setup_start = Instant::now();
                let original = input(&case.initial);
                let scaling = if scale == "Binary" {
                    binary_scaling(&original).unwrap()
                } else {
                    Scaling::equilibrate_sparse(&original, ScalingMode::RowsAndColumns).unwrap()
                };
                if readiness {
                    println!(
                        "R_SETUP case=lifecycle/{}/{scale} total_ns={}",
                        case.name,
                        setup_start.elapsed().as_nanos()
                    );
                }
                if !readiness {
                    // Prior policy comparison on identical initial bits.
                    let old = SafeguardedBasis::factor(
                        original,
                        scaling.clone(),
                        SafeguardPolicy {
                            mode: CheckMode::Operational,
                            ..SafeguardPolicy::default()
                        },
                    );
                    println!(
                        "LEGACY session={} accepted={} error={:?}",
                        counts.sessions,
                        old.is_ok(),
                        old.as_ref().err().map(|e| e.message.as_str())
                    );
                }
                let mut policy = BoundedPolicy::default();
                policy.recovery.max_updates = cap;
                let mut session = Session::new(
                    &case.name,
                    case.initial.clone(),
                    scaling,
                    scale,
                    policy,
                    &mut counts,
                );
                session.answers(&case.known, false);
                let cancellation = Array1::from_iter(
                    (0..case.known.len()).map(|i| if i % 2 == 0 { 0.125 } else { -0.375 }),
                );
                session.answers(&cancellation, true);
                for (step, (position, column)) in case.replacements.iter().enumerate() {
                    session.replace(*position, column);
                    session.answers(&case.known, false);
                    if [1, 4, 32].contains(&(step + 1)) {
                        session.answers(&cancellation, true);
                    }
                }
            }
        }
        let identity = || Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap();
        let mut policy = BoundedPolicy::default();
        policy.recovery.max_updates = cap;
        {
            let mut s = Session::new(
                "rollback",
                array![[2., 1.], [0., 3.]],
                identity(),
                "Manual",
                policy,
                &mut counts,
            );
            s.answers(&array![1., -2.], false);
            for (p, c) in [
                (0, array![4., 2.]),
                (1, array![1., 4.]),
                (0, array![3., -1.]),
                (0, array![1., 4.]),
                (0, array![5., 1.]),
            ] {
                s.replace(p, &c);
                s.answers(&array![1., -2.], true);
            }
        }
        {
            let mut s = Session::new(
                "pivot-recovery",
                array![[1e14, 0.], [0., 1.]],
                identity(),
                "Manual",
                policy,
                &mut counts,
            );
            s.replace(0, &array![1., 0.5]);
            s.answers(&array![1., -2.], true);
        }
        for (case, initial, entering, rhs, known, direction) in [
            (
                "normal-recovery",
                1e-50,
                1e100,
                1e300,
                1e200,
                Direction::Normal,
            ),
            (
                "transpose-recovery",
                1e100,
                1e-50,
                1e200,
                1e250,
                Direction::Transpose,
            ),
        ] {
            let mut s = Session::new(
                case,
                Array2::eye(2) * initial,
                identity(),
                "Manual",
                policy,
                &mut counts,
            );
            s.replace(0, &array![entering, 0.]);
            s.replace(1, &array![0., entering]);
            s.request(
                &array![rhs, rhs],
                Some(&array![known, known]),
                direction,
                false,
            );
            s.answers(&array![1., -2.], true);
        }
        {
            let mut s = Session::new(
                "unrepresentable",
                Array2::eye(2) * 1e-100,
                identity(),
                "Manual",
                policy,
                &mut counts,
            );
            s.replace(1, &array![0., 2e-100]);
            s.request(&array![1e300, 1e-100], None, Direction::Normal, false);
            s.answers(&array![1., -2.], true);
        }
        for (name, matrix, forward) in [
            ("singular", array![[1., 1.], [1., 1.]], 1e-10),
            ("unsupported-direction", array![[2., 1.5], [0., 1.]], 1e-10),
            ("stagnation", array![[1.00001, 1.], [1., 1.00001]], 1e-30),
        ] {
            let mut p = policy;
            p.reliability.forward_error_limit = forward;
            let mut s = Session::new(name, matrix, identity(), "Manual", p, &mut counts);
            s.request(&array![0.1, 0.2], None, Direction::Normal, false);
            s.answers(&array![1., -2.], false);
        }
        {
            let case = crate::benchmark_workloads().pop().unwrap();
            let original = input(&case.initial);
            let mut p = policy;
            p.reliability.max_refinements = 0;
            let mut s = Session::new(
                "zero-budget",
                case.initial,
                binary_scaling(&original).unwrap(),
                "Binary",
                p,
                &mut counts,
            );
            s.answers(&case.known, false);
        }
    }
    println!(
        "SUMMARY study=bounded-lifecycle-v1 sessions={} events={} accepted={} accepted_solves={} failures={} unavailable={} elapsed_ns={}",
        counts.sessions,
        counts.events,
        counts.accepted,
        counts.solves,
        counts.failures,
        counts.unavailable,
        start.elapsed().as_nanos()
    );
    counts.failures == 0 && counts.unavailable == 0
}
