//! Integrated assessment recorder. References and known vectors never enter acceptance.
use crate::simplex::basis_probe::Direction;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::{
    BoundedBasis, BoundedPolicy, BoundedSolveReport,
};
use crate::simplex::basis_probe::scaling::safeguards::{
    CheckMode, SafeguardDiagnostics, SafeguardFailure, SafeguardPolicy, SafeguardSolveReport,
    SafeguardStorageStats, SafeguardedBasis,
};
use crate::simplex::basis_probe::scaling::{ReliabilityPolicy, Scaling, ScalingMode};
use crate::sparse_probe::Equations;
use ndarray::Array1;
use std::time::Instant;

#[derive(Clone, Copy)]
pub(crate) enum Policy {
    Supported,
    WitnessFallback,
    Legacy,
    Exhaustive,
}
impl Policy {
    fn label(self) -> &'static str {
        match self {
            Self::Supported => "Supported",
            Self::WitnessFallback => "WitnessFallback",
            Self::Legacy => "Legacy",
            Self::Exhaustive => "Exhaustive",
        }
    }
}
enum NumericalBasis {
    Supported(BoundedBasis),
    Legacy(SafeguardedBasis),
}
impl NumericalBasis {
    fn diagnostics(&self) -> &SafeguardDiagnostics {
        match self {
            Self::Supported(b) => b.last_diagnostics(),
            Self::Legacy(b) => b.last_diagnostics(),
        }
    }
    fn updates(&self) -> usize {
        match self {
            Self::Supported(b) => b.update_count(),
            Self::Legacy(b) => b.update_count(),
        }
    }
    fn storage(&self) -> SafeguardStorageStats {
        match self {
            Self::Supported(b) => b.storage_stats(),
            Self::Legacy(b) => b.storage_stats(),
        }
    }
}
enum Answer {
    Supported(BoundedSolveReport),
    Legacy(SafeguardSolveReport),
}
impl Answer {
    fn diagnostics(&self) -> &SafeguardDiagnostics {
        match self {
            Self::Supported(r) => &r.diagnostics,
            Self::Legacy(r) => &r.diagnostics,
        }
    }
    fn values(&self) -> &Array1<f64> {
        match self {
            Self::Supported(r) => &r.values,
            Self::Legacy(r) => &r.values,
        }
    }
}
fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}
fn optional(values: Option<&Array1<f64>>) -> String {
    values.map_or("none".into(), |v| bits(v.iter().copied()))
}
fn failure(message: String) -> SafeguardFailure {
    SafeguardFailure {
        message,
        diagnostics: Box::default(),
    }
}

pub(crate) struct Session {
    name: String,
    mode: Policy,
    equations: Equations,
    basis: Option<NumericalBasis>,
    op: usize,
    revision: usize,
    policy: SafeguardPolicy,
}
impl Session {
    pub fn new(
        name: String,
        equations: Equations,
        scaling: Result<Scaling, String>,
        policy: SafeguardPolicy,
        mode: Policy,
    ) -> Self {
        println!(
            "R_SESSION case={name} mode={} n={} cap={} budget={} forward_limit={:e} backward_limit={:e} rows={} columns={}",
            mode.label(),
            equations.n,
            policy.recovery.max_updates,
            policy.reliability.max_refinements,
            policy.reliability.forward_error_limit,
            policy.recovery.backward_error_limit,
            scaling
                .as_ref()
                .map_or("none".into(), |s| bits(s.factors().0.iter().copied())),
            scaling
                .as_ref()
                .map_or("none".into(), |s| bits(s.factors().1.iter().copied()))
        );
        let start = Instant::now();
        let input = equations.input();
        let input_ns = start.elapsed().as_nanos();
        let result = input.map_err(failure).and_then(|input| {
            let scaling = scaling.map_err(failure)?;
            match mode {
                Policy::Supported | Policy::WitnessFallback => BoundedBasis::factor(
                    input,
                    scaling,
                    BoundedPolicy {
                        recovery: policy.recovery,
                        reliability: policy.reliability,
                        zero_witness_on_failure: matches!(mode, Policy::WitnessFallback),
                        broader_readiness: false,
                        rounded_primary_rhs: false,
                    },
                )
                .map(NumericalBasis::Supported),
                Policy::Legacy | Policy::Exhaustive => SafeguardedBasis::factor(
                    input,
                    scaling,
                    SafeguardPolicy {
                        mode: if matches!(mode, Policy::Exhaustive) {
                            CheckMode::Exhaustive
                        } else {
                            CheckMode::Operational
                        },
                        ..policy
                    },
                )
                .map(NumericalBasis::Legacy),
            }
        });
        let wall = start.elapsed().as_nanos();
        let mut s = Self {
            name,
            mode,
            equations,
            basis: None,
            op: 0,
            revision: 0,
            policy,
        };
        s.matrix();
        let (status, d, error) = match &result {
            Ok(b) => ("Accepted", b.diagnostics(), None),
            Err(e) => (
                "NumericalFailure",
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
        };
        let storage = result.as_ref().ok().map(NumericalBasis::storage);
        s.emit(
            "factor", "None", status, d, 0, 0, 0, wall, input_ns, storage, error,
        );
        s.basis = result.ok();
        s
    }
    fn matrix(&self) {
        println!(
            "R_MATRIX case={} mode={} revision={} n={} entries={}",
            self.name,
            self.mode.label(),
            self.revision,
            self.equations.n,
            self.equations
                .entries
                .iter()
                .map(|&(i, j, v)| format!("{i}:{j}:{:016x}", v.to_bits()))
                .collect::<Vec<_>>()
                .join(",")
        );
    }
    #[allow(clippy::too_many_arguments)]
    fn emit(
        &mut self,
        kind: &str,
        direction: &str,
        status: &str,
        d: &SafeguardDiagnostics,
        previous: usize,
        before: usize,
        after: usize,
        wall: u128,
        input_ns: u128,
        storage: Option<SafeguardStorageStats>,
        error: Option<&str>,
    ) {
        let (original_bytes, scaled_bytes, nnz, eta_entries) =
            storage.as_ref().map_or((0, 0, 0, 0), |s| {
                (
                    s.original.reserved_basis_bytes,
                    s.scaled.reserved_basis_bytes,
                    s.original.nonzeros,
                    s.scaled.eta_entries,
                )
            });
        let condition0 = d.conditions[0].unwrap_or(f64::NAN);
        let condition1 = d.conditions[1].unwrap_or(f64::NAN);
        let details = d.events.len();
        let components = d.rounded_answer_components;
        let zeros = d.rounded_answer_zeros;
        let mapping_checks = d.mapping_checks;
        let mapping_backward = d.mapping_backward_bound;
        let mapping_residual = d.mapping_residual_bound;
        let eta_payload_bytes = eta_entries * std::mem::size_of::<f64>();
        println!(
            "R_EVENT case={} mode={} op={} kind={kind} direction={direction} outcome={status} previous={previous} revision={} before={before} after={after} raw={} exhaustive={} corrections={} refactors={} lu_count={} steps={} trigger={:?} stored={} original_bytes={original_bytes} scaled_bytes={scaled_bytes} nnz={nnz} eta_entries={eta_entries} eta_payload_bytes={eta_payload_bytes} condition0={condition0:e} condition1={condition1:e} details={details} components={components} zeros={zeros} mapping_checks={mapping_checks} mapping_backward={mapping_backward:e} mapping_residual={mapping_residual:e} input_ns={input_ns} wall_ns={wall} total_ns={} lu_ns={} lu_solve_ns={} eta_ns={} eta_build_ns={} import_ns={} scaling_ns={} unscaling_ns={} original_check_ns={} basis_check_ns={} condition_ns={} exhaustive_ns={} refinement_ns={} recovery_ns={} mapping_ns={} error={error:?}",
            self.name,
            self.mode.label(),
            self.op,
            self.revision,
            d.raw_solves,
            d.exhaustive_solves,
            d.refinements,
            d.refactor_attempts,
            d.lu_factorizations,
            d.steps.len(),
            d.trigger,
            storage.is_some(),
            d.total_time.as_nanos(),
            d.kernel.factorization.as_nanos(),
            d.kernel.lu_solve.as_nanos(),
            d.kernel.eta_apply.as_nanos(),
            d.kernel.update_build.as_nanos(),
            d.import_time.as_nanos(),
            d.scaling_time.as_nanos(),
            d.unscaling_time.as_nanos(),
            d.original_check_time.as_nanos(),
            d.basis_check_time.as_nanos(),
            d.condition_time.as_nanos(),
            d.exhaustive_time.as_nanos(),
            d.refinement_time.as_nanos(),
            d.recovery_time.as_nanos(),
            d.mapping_check_time.as_nanos()
        );
        for (step, v) in d.steps.iter().enumerate() {
            println!(
                "R_STEP case={} mode={} op={} step={step} fresh={} residual={:e} backward={:e} forward={:e}",
                self.name,
                self.mode.label(),
                self.op,
                v.fresh,
                v.residual_inf,
                v.backward_error,
                v.forward_indicator
            );
        }
        for (direction, values) in ["Normal", "Transpose"]
            .into_iter()
            .zip(&d.inverse_norm_searches)
        {
            println!(
                "R_SEARCH case={} mode={} op={} direction={direction} values={}",
                self.name,
                self.mode.label(),
                self.op,
                values
                    .iter()
                    .map(|v| format!("{v:e}"))
                    .collect::<Vec<_>>()
                    .join(",")
            );
        }
        for (index, detail) in d.events.iter().enumerate() {
            println!(
                "R_DETAIL case={} mode={} op={} index={index} error={detail:?}",
                self.name,
                self.mode.label(),
                self.op
            );
        }
        if let Some(r) = &d.first_rounded_answer {
            println!(
                "R_ROUNDING case={} mode={} op={} direction={:?} component={} scaled={:016x} factor={:016x} mapped={:016x}",
                self.name,
                self.mode.label(),
                self.op,
                r.direction,
                r.component,
                r.scaled.to_bits(),
                r.factor.to_bits(),
                r.mapped.to_bits()
            );
        }
        self.op += 1;
    }
    pub fn replace(&mut self, position: usize, rows: &[usize], values: &[f64]) {
        println!(
            "R_COLUMN case={} mode={} op={} position={position} rows={} values={}",
            self.name,
            self.mode.label(),
            self.op,
            rows.iter()
                .map(|i| i.to_string())
                .collect::<Vec<_>>()
                .join(","),
            bits(values.iter().copied())
        );
        let previous = self.revision;
        let before = self.basis.as_ref().map_or(0, NumericalBasis::updates);
        let start = Instant::now();
        let result = self.basis.as_mut().map(|b| match b {
            NumericalBasis::Supported(b) => b.replace_sparse_column(position, rows, values),
            NumericalBasis::Legacy(b) => b.replace_sparse_column(position, rows, values),
        });
        let wall = start.elapsed().as_nanos();
        if matches!(result, Some(Ok(_))) {
            self.equations.entries.retain(|&(_, j, _)| j != position);
            self.equations.entries.extend(
                rows.iter()
                    .zip(values)
                    .filter(|(_, v)| **v != 0.)
                    .map(|(&i, &v)| (i, position, v)),
            );
            self.revision += 1;
            self.matrix();
        }
        let empty = SafeguardDiagnostics::default();
        let (status, d, error) = match &result {
            Some(Ok(d)) => ("Accepted", d, None),
            Some(Err(e)) => (
                "NumericalFailure",
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
            None => ("Unavailable", &empty, Some("no accepted basis")),
        };
        let after = self.basis.as_ref().map_or(0, NumericalBasis::updates);
        self.emit(
            "replace",
            "None",
            status,
            d,
            previous,
            before,
            after,
            wall,
            0,
            self.basis.as_ref().map(NumericalBasis::storage),
            error,
        );
    }
    pub fn solve(
        &mut self,
        rhs: &Array1<f64>,
        known: Option<&Array1<f64>>,
        direction: Direction,
        requested: Option<ReliabilityPolicy>,
        delta: Option<&Array1<f64>>,
        pattern: &str,
    ) {
        let before = self.basis.as_ref().map_or(0, NumericalBasis::updates);
        let start = Instant::now();
        let result = self.basis.as_mut().map(|b| match b {
            NumericalBasis::Supported(b) => {
                if requested.is_some() { Err(failure("per-request policy overrides unsupported; configure bounded session policy at initialization".into())) }
                else { b.solve(rhs, direction, delta).map(Answer::Supported) }
            },
            NumericalBasis::Legacy(b) => match requested { Some(p) => b.solve_with_policy(rhs, direction, p), None => b.solve(rhs, direction) }.map(Answer::Legacy),
        });
        let wall = start.elapsed().as_nanos();
        let empty = SafeguardDiagnostics::default();
        let (status, d, error) = match &result {
            Some(Ok(r)) => ("Accepted", r.diagnostics(), None),
            Some(Err(e)) => (
                "NumericalFailure",
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
            None => ("Unavailable", &empty, Some("no accepted basis")),
        };
        let answer = result.as_ref().and_then(|r| r.as_ref().ok());
        let supported = match answer {
            Some(Answer::Supported(r)) => Some(r),
            _ => None,
        };
        let assessment = supported.map(|r| &r.assessment);
        let label = match direction {
            Direction::Normal => "Normal",
            Direction::Transpose => "Transpose",
        };
        println!(
            "R_REQUEST case={} mode={} op={} direction={label} pattern={pattern} requested_budget={} requested_limit={:e} rhs={} known={} delta={} values={} witness={} absolute_bounds={} weights={} variation={} relative_upper={:e} backward_upper={:e} contraction={:e}",
            self.name,
            self.mode.label(),
            self.op,
            requested.map_or(self.policy.reliability.max_refinements, |p| p
                .max_refinements),
            requested.map_or(self.policy.reliability.forward_error_limit, |p| p
                .forward_error_limit),
            bits(rhs.iter().copied()),
            optional(known),
            optional(delta),
            optional(answer.map(Answer::values)),
            optional(supported.map(|r| &r.witness)),
            optional(assessment.map(|a| &a.absolute_error)),
            optional(assessment.map(|a| &a.weights)),
            optional(assessment.and_then(|a| a.input_variation.as_ref())),
            assessment.map_or(f64::NAN, |a| a.relative_error_upper),
            assessment.map_or(f64::NAN, |a| a.backward_upper),
            assessment.map_or(f64::NAN, |a| a.contraction)
        );
        let after = self.basis.as_ref().map_or(0, NumericalBasis::updates);
        self.emit(
            "solve",
            label,
            status,
            d,
            self.revision,
            before,
            after,
            wall,
            0,
            self.basis.as_ref().map(NumericalBasis::storage),
            error,
        );
    }
    pub fn known_requests(&mut self, known: &Array1<f64>, model: bool) {
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = self.equations.multiply(known, direction);
            let delta = model.then(|| rhs.mapv(|v| (f64::EPSILON * v.abs()).next_up()));
            self.solve(
                &rhs,
                Some(known),
                direction,
                None,
                delta.as_ref(),
                if model { "RhsBox" } else { "Unknown" },
            );
        }
    }
}
impl Drop for Session {
    fn drop(&mut self) {
        println!(
            "R_END case={} mode={} ops={} revision={} updates={}",
            self.name,
            self.mode.label(),
            self.op,
            self.revision,
            self.basis.as_ref().map_or(0, NumericalBasis::updates)
        );
    }
}

pub(crate) fn equations(matrix: &ndarray::Array2<f64>) -> Equations {
    Equations {
        n: matrix.nrows(),
        entries: matrix
            .indexed_iter()
            .filter(|(_, v)| **v != 0.)
            .map(|((i, j), &v)| (i, j, v))
            .collect(),
    }
}

fn challenge(cap: usize, reverse: bool) {
    for case in crate::conditioning_challenge::corpus() {
        let actual = equations(&case.matrix);
        let start = Instant::now();
        let scaling = actual
            .input()
            .and_then(|a| Scaling::equilibrate_sparse(&a, ScalingMode::RowsAndColumns));
        println!(
            "R_SETUP case=challenge/{} total_ns={}",
            case.name,
            start.elapsed().as_nanos()
        );
        let modes = if reverse {
            [Policy::Exhaustive, Policy::Legacy, Policy::Supported]
        } else {
            [Policy::Supported, Policy::Legacy, Policy::Exhaustive]
        };
        for mode in modes {
            let mut policy = SafeguardPolicy::default();
            policy.recovery.max_updates = cap;
            let mut s = Session::new(
                format!("challenge/{}", case.name),
                actual.clone(),
                scaling.clone(),
                policy,
                mode,
            );
            for (pattern, direction, rhs, known) in crate::conditioning_challenge::requests(&case) {
                s.solve(&rhs, known.as_ref(), direction, None, None, pattern);
            }
        }
    }
}

pub fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("readiness study requires --release");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    let start = Instant::now();
    println!(
        "READINESS_STUDY version=numerical-readiness-v1 warmups=2 repeats=5 caps=1,4,8,16 threads=1 precision=f64 faer=0.24.4 backward_limit=1e-12 forward_limit=1e-10 corrections=3"
    );
    let mut id = 0;
    for round in 0..7 {
        for order in 0..4 {
            let cap = [1, 4, 8, 16][(round + order) % 4];
            let reverse = round % 2 == 1;
            let phase = if round < 2 { "warmup" } else { "measured" };
            let repeat = if round < 2 { round } else { round - 2 };
            println!(
                "READINESS_BEGIN id={id} phase={phase} repeat={repeat} cap={cap} reverse={reverse}"
            );
            let sample = Instant::now();
            crate::safeguards_probe::readiness_trial(crate::safeguards_probe::BenchmarkTrial {
                cap,
                reverse_modes: reverse,
            });
            crate::lifecycle_probe::readiness_trial(cap);
            challenge(cap, reverse);
            println!(
                "READINESS_END id={id} elapsed_ns={}",
                sample.elapsed().as_nanos()
            );
            eprintln!("numerical-readiness-v1 {phase} {repeat} cap={cap} complete");
            id += 1;
        }
        println!("DIAGNOSTICS_BEGIN round={round}");
        let sample = Instant::now();
        crate::strong_scale_probe::run_readiness();
        println!(
            "DIAGNOSTICS_END round={round} elapsed_ns={}",
            sample.elapsed().as_nanos()
        );
    }
    println!(
        "READINESS_END_STUDY version=numerical-readiness-v1 trials={id} diagnostics=7 readiness=deferred elapsed_ns={}",
        start.elapsed().as_nanos()
    );
    false
}
