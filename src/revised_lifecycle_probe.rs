//! Ticket-21 recorder. Owns actual columns independently of numerical storage.
use crate::readiness_probe::equations;
use crate::simplex::basis_probe::scaling::safeguards::SafeguardDiagnostics;
use crate::simplex::basis_probe::scaling::safeguards::bounded_basis::{
    BoundedBasis, BoundedPolicy,
};
use crate::simplex::basis_probe::scaling::safeguards::input_uncertainty::{
    InputConfidence, InputUncertainty, InputWork, confidence,
};
use crate::simplex::basis_probe::scaling::safeguards::recovery_study::binary_scaling;
use crate::simplex::basis_probe::scaling::{Scaling, ScalingMode};
use crate::simplex::basis_probe::storage::BasisStorage;
use crate::simplex::basis_probe::{Direction, RecoveryPolicy};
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
fn optional(v: Option<&Array1<f64>>) -> String {
    v.map_or("none".into(), |v| bits(v.iter().copied()))
}
fn entries(e: &Equations) -> String {
    e.entries
        .iter()
        .map(|&(i, j, v)| format!("{i}:{j}:{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

pub(crate) struct Session {
    name: String,
    actual: Equations,
    scaling: Scaling,
    policy: BoundedPolicy,
    basis: Option<BoundedBasis>,
    op: usize,
    revision: usize,
    capture_storage: bool,
}

#[derive(Clone, Copy)]
pub(crate) enum InputModel {
    Unknown,
    Fixed,
    SmallBox,
    LargeBox,
    Invalid,
}
impl InputModel {
    fn label(self) -> &'static str {
        match self {
            Self::Unknown => "Unknown",
            Self::Fixed => "Fixed",
            Self::SmallBox => "SmallBox",
            Self::LargeBox => "LargeBox",
            Self::Invalid => "Invalid",
        }
    }
}

impl Session {
    pub(crate) fn with_storage(
        name: String,
        actual: Equations,
        scaling: Scaling,
        policy: BoundedPolicy,
        capture_storage: bool,
    ) -> Self {
        println!(
            "S_SESSION case={name} n={} cap={} budget={} forward_limit={:e} backward_limit={:e} broad={} zero={} rounded_rhs={} rows={} columns={}",
            actual.n,
            policy.recovery.max_updates,
            policy.reliability.max_refinements,
            policy.reliability.forward_error_limit,
            policy.recovery.backward_error_limit,
            policy.broader_readiness,
            policy.zero_witness_on_failure,
            policy.rounded_primary_rhs,
            bits(scaling.factors().0.iter().copied()),
            bits(scaling.factors().1.iter().copied())
        );
        let start = Instant::now();
        let result = BoundedBasis::factor(actual.input().unwrap(), scaling.clone(), policy);
        let wall = start.elapsed().as_nanos();
        let (d, error) = match &result {
            Ok(b) => (b.last_diagnostics().clone(), None),
            Err(e) => ((*e.diagnostics).clone(), Some(e.message.as_str())),
        };
        let mut session = Self {
            name,
            actual,
            scaling,
            policy,
            basis: None,
            op: 0,
            revision: 0,
            capture_storage,
        };
        session.matrix();
        // Move the accepted basis before recording its proof/state.
        let error = error.map(str::to_owned);
        session.basis = result.ok();
        session.emit("factor", (0, 0), &d, error.as_deref(), wall, false);
        session
    }
    fn matrix(&self) {
        println!(
            "S_MATRIX case={} revision={} n={} entries={}",
            self.name,
            self.revision,
            self.actual.n,
            entries(&self.actual)
        );
    }
    fn updates(&self) -> usize {
        self.basis.as_ref().map_or(0, BoundedBasis::update_count)
    }
    fn emit(
        &mut self,
        kind: &str,
        previous_state: (usize, usize),
        d: &SafeguardDiagnostics,
        error: Option<&str>,
        wall: u128,
        unavailable: bool,
    ) {
        let (previous, before) = previous_state;
        let outcome = if unavailable {
            "Unavailable"
        } else if d.accepted {
            "Accepted"
        } else {
            "NumericalFailure"
        };
        let (order, rows, columns) = self.basis.as_ref().and_then(BoundedBasis::proof).map_or(
            ("none".into(), "none".into(), "none".into()),
            |p| {
                (
                    p.row_order
                        .iter()
                        .map(usize::to_string)
                        .collect::<Vec<_>>()
                        .join(","),
                    bits(p.scaling.factors().0.iter().copied()),
                    bits(p.scaling.factors().1.iter().copied()),
                )
            },
        );
        let factor_wall_ns = d.factor_wall_time.as_nanos();
        let raw_wall_ns = d.raw_wall_time.as_nanos();
        let import_ns = d.import_time.as_nanos();
        let refinement_ns = d.refinement_time.as_nanos();
        let unscaling_ns = d.unscaling_time.as_nanos();
        let mapping_checks = d.mapping_checks;
        let rounded = d.rounded_answer_components;
        let rounded_zeros = d.rounded_answer_zeros;
        println!(
            "S_EVENT case={} op={} kind={kind} outcome={outcome} previous={previous} revision={} before={before} after={} raw={} corrections={} refactors={} lu={} exhaustive={} orderings={} checks={} passes={} order={order} proof_rows={rows} proof_columns={columns} details={} steps={} wall_ns={wall} total_ns={} proof_ns={} check_ns={} lu_ns={} solve_ns={} eta_ns={} scaling_ns={} recovery_ns={} mapping_ns={} factor_wall_ns={factor_wall_ns} raw_wall_ns={raw_wall_ns} import_ns={import_ns} refinement_ns={refinement_ns} unscaling_ns={unscaling_ns} mapping_checks={mapping_checks} rounded={rounded} rounded_zeros={rounded_zeros} trigger={:?} error={error:?}",
            self.name,
            self.op,
            self.revision,
            self.updates(),
            d.raw_solves,
            d.refinements,
            d.refactor_attempts,
            d.lu_factorizations,
            d.exhaustive_solves,
            d.proof_orderings,
            d.proof_checks,
            d.proof_passes,
            d.events.len(),
            d.steps.len(),
            d.total_time.as_nanos(),
            d.basis_check_time.as_nanos(),
            d.original_check_time.as_nanos(),
            d.kernel.factorization.as_nanos(),
            d.kernel.lu_solve.as_nanos(),
            d.kernel.eta_apply.as_nanos(),
            d.scaling_time.as_nanos(),
            d.recovery_time.as_nanos(),
            d.mapping_check_time.as_nanos(),
            d.trigger
        );
        for (index, message) in d.events.iter().enumerate() {
            println!(
                "S_DETAIL case={} op={} index={index} error={message:?}",
                self.name, self.op
            );
        }
        for (step, s) in d.steps.iter().enumerate() {
            println!(
                "S_STEP case={} op={} step={step} fresh={} residual={:e} backward={:e} forward={:e}",
                self.name, self.op, s.fresh, s.residual_inf, s.backward_error, s.forward_indicator
            );
        }
        if self.capture_storage {
            let stats = self.basis.as_ref().map(BoundedBasis::storage_stats);
            println!(
                "P_STORAGE case={} op={} stored={} original_bytes={} scaled_bytes={} nnz={} eta_entries={} eta_payload_bytes={} updates={}",
                self.name,
                self.op,
                stats.is_some(),
                stats
                    .as_ref()
                    .map_or(0, |s| s.original.reserved_basis_bytes),
                stats.as_ref().map_or(0, |s| s.scaled.reserved_basis_bytes),
                stats.as_ref().map_or(0, |s| s.original.nonzeros),
                stats.as_ref().map_or(0, |s| s.scaled.eta_entries),
                stats
                    .as_ref()
                    .map_or(0, |s| s.scaled.eta_entries * std::mem::size_of::<f64>()),
                self.updates()
            );
        }
        self.op += 1;
    }
    pub(crate) fn replace(&mut self, p: usize, rows: &[usize], values: &[f64]) {
        println!(
            "S_COLUMN case={} op={} position={p} rows={} values={}",
            self.name,
            self.op,
            rows.iter()
                .map(usize::to_string)
                .collect::<Vec<_>>()
                .join(","),
            bits(values.iter().copied())
        );
        let previous = self.revision;
        let before = self.updates();
        let start = Instant::now();
        let result = self
            .basis
            .as_mut()
            .map(|b| b.replace_sparse_column(p, rows, values));
        let wall = start.elapsed().as_nanos();
        if matches!(result, Some(Ok(_))) {
            self.actual.entries.retain(|&(_, j, _)| j != p);
            self.actual.entries.extend(
                rows.iter()
                    .zip(values)
                    .filter(|(_, v)| **v != 0.)
                    .map(|(&i, &v)| (i, p, v)),
            );
            self.revision += 1;
            self.matrix();
        }
        let (d, error) = match &result {
            Some(Ok(d)) => (d.clone(), None),
            Some(Err(e)) => ((*e.diagnostics).clone(), Some(e.message.as_str())),
            None => (SafeguardDiagnostics::default(), Some("no accepted basis")),
        };
        self.emit(
            "replace",
            (previous, before),
            &d,
            error,
            wall,
            result.is_none(),
        );
    }
    pub(crate) fn solve(
        &mut self,
        rhs: &Array1<f64>,
        known: Option<&Array1<f64>>,
        direction: Direction,
        model: InputModel,
    ) -> usize {
        self.solve_observed(rhs, known, direction, model, |_, _, _| {})
    }

    /// Research observer sees only the already returned answer and availability.
    /// It cannot change the selected policy, its candidate or its solve budget.
    pub(crate) fn solve_observed(
        &mut self,
        rhs: &Array1<f64>,
        known: Option<&Array1<f64>>,
        direction: Direction,
        model: InputModel,
        observer: impl FnOnce(usize, bool, Option<&Array1<f64>>),
    ) -> usize {
        let declaration = declaration(&self.actual, rhs, model);
        let model = model.label();
        let (kind, radius, delta) = match &declaration {
            InputUncertainty::Unknown => ("Unknown", "none".into(), "none".into()),
            InputUncertainty::Fixed => ("Fixed", "none".into(), "none".into()),
            InputUncertainty::Box { coefficients, rhs } => (
                "Box",
                entries(&Equations {
                    n: coefficients.nrows(),
                    entries: coefficients.entries().collect(),
                }),
                bits(rhs.iter().copied()),
            ),
        };
        let before = self.updates();
        let start = Instant::now();
        let request = self
            .basis
            .as_mut()
            .map(|b| b.solve_with_input(rhs, direction, &declaration));
        let mut no_work = InputWork::default();
        let missing_start = Instant::now();
        let missing = if request.is_none() {
            confidence(
                &self.actual.input().unwrap(),
                direction,
                None,
                &declaration,
                None,
                &mut no_work,
            )
        } else {
            InputConfidence::Unavailable("unused recorder placeholder")
        };
        let missing_ns = if request.is_none() {
            missing_start.elapsed().as_nanos()
        } else {
            0
        };
        let wall = start.elapsed().as_nanos();
        let (answer, input, work, input_ns) =
            request
                .as_ref()
                .map_or((None, &missing, &no_work, missing_ns), |r| {
                    (
                        Some(&r.answer),
                        &r.confidence,
                        &r.work,
                        r.sensitivity_time.as_nanos(),
                    )
                });
        let (d, error, returned) = match answer {
            Some(Ok(a)) => (a.diagnostics.clone(), None, Some(a)),
            Some(Err(e)) => ((*e.diagnostics).clone(), Some(e.message.as_str()), None),
            None => (
                SafeguardDiagnostics::default(),
                Some("no accepted basis"),
                None,
            ),
        };
        let (status, envelope, input_error) = match input {
            InputConfidence::Supported(e) => ("Supported", Some(e), None),
            InputConfidence::Unavailable(s) => ("Unavailable", None, Some(*s)),
            InputConfidence::Invalid(s) => ("Invalid", None, Some(*s)),
            InputConfidence::Unsupported(s) => ("Unsupported", None, Some(s.as_str())),
        };
        let a = returned.map(|r| &r.assessment);
        println!(
            "S_REQUEST case={} op={} direction={direction:?} model={model} declaration={kind} radii={radius} delta={delta} rhs={} known={} values={} witness={} bounds={} weights={} relative_upper={:e} backward_upper={:e} contraction={:e} confidence={status} beta={:e} variation={} combined={} visits={} comparisons={} inverse_bounds={} input_ns={input_ns} error={input_error:?}",
            self.name,
            self.op,
            bits(rhs.iter().copied()),
            optional(known),
            optional(returned.map(|r| &r.values)),
            optional(returned.map(|r| &r.witness)),
            optional(a.map(|a| &a.absolute_error)),
            optional(a.map(|a| &a.weights)),
            a.map_or(f64::NAN, |a| a.relative_error_upper),
            a.map_or(f64::NAN, |a| a.backward_upper),
            a.map_or(f64::NAN, |a| a.contraction),
            envelope.map_or(f64::NAN, |e| e.contraction),
            optional(envelope.map(|e| &e.variation)),
            optional(envelope.map(|e| &e.combined_error)),
            work.coefficient_visits,
            work.comparison_checks,
            work.inverse_bounds
        );
        let op = self.op;
        self.emit(
            "solve",
            (self.revision, before),
            &d,
            error,
            wall,
            request.is_none(),
        );
        observer(op, request.is_none(), returned.map(|r| &r.values));
        op
    }
    pub(crate) fn known(&mut self, known: &Array1<f64>, model: InputModel) -> [usize; 2] {
        [Direction::Normal, Direction::Transpose].map(|direction| {
            let rhs = self.actual.multiply(known, direction);
            self.solve(&rhs, Some(known), direction, model)
        })
    }
    pub(crate) fn checkpoint(&mut self, known: &Array1<f64>, label: usize) {
        let parent = self.known(known, InputModel::Fixed);
        let child_name = format!("{}/fresh-{label}", self.name);
        let mut child = Session::with_storage(
            child_name.clone(),
            self.actual.clone(),
            self.scaling.clone(),
            self.policy,
            self.capture_storage,
        );
        let fresh = child.known(known, InputModel::Fixed);
        for (p, c) in parent.into_iter().zip(fresh) {
            println!(
                "S_PAIR case={} op={p} fresh={child_name} fresh_op={c}",
                self.name
            );
        }
    }
    /// Compare the identical caller RHS in both representations and directions.
    pub(crate) fn checkpoint_rhs(&mut self, rhs: &Array1<f64>, label: usize) {
        let parent = [Direction::Normal, Direction::Transpose]
            .map(|d| self.solve(rhs, None, d, InputModel::Fixed));
        let child_name = format!("{}/rhs-{label}", self.name);
        let mut child = Session::with_storage(
            child_name.clone(),
            self.actual.clone(),
            self.scaling.clone(),
            self.policy,
            self.capture_storage,
        );
        let fresh = [Direction::Normal, Direction::Transpose]
            .map(|d| child.solve(rhs, None, d, InputModel::Fixed));
        for (p, c) in parent.into_iter().zip(fresh) {
            println!(
                "S_PAIR case={} op={p} fresh={child_name} fresh_op={c}",
                self.name
            );
        }
    }
}
impl Drop for Session {
    fn drop(&mut self) {
        println!(
            "S_END case={} ops={} revision={} updates={}",
            self.name,
            self.op,
            self.revision,
            self.updates()
        );
    }
}

fn declaration(actual: &Equations, rhs: &Array1<f64>, model: InputModel) -> InputUncertainty {
    let (multiplier, invalid) = match model {
        InputModel::Unknown => return InputUncertainty::Unknown,
        InputModel::Fixed => return InputUncertainty::Fixed,
        InputModel::SmallBox => (2_f64.powi(-30), false),
        InputModel::LargeBox => (4., false),
        InputModel::Invalid => (2_f64.powi(-30), true),
    };
    let mut radii = actual.clone();
    for (_, _, v) in &mut radii.entries {
        *v = v.abs() * multiplier;
    }
    // Include a coefficient radius at a nominal structural zero when available.
    if let Some((i, j)) = (0..actual.n)
        .flat_map(|i| (0..actual.n).map(move |j| (i, j)))
        .find(|&(i, j)| !actual.entries.iter().any(|&(r, c, _)| r == i && c == j))
    {
        radii.entries.push((i, j, multiplier));
    }
    let mut delta = rhs.mapv(|v| v.abs() * multiplier);
    if invalid {
        delta[0] = -1.;
    }
    InputUncertainty::Box {
        coefficients: radii.input().unwrap(),
        rhs: delta,
    }
}

pub(crate) struct Case {
    pub name: String,
    pub initial: Equations,
    pub scaling: Scaling,
    pub known: Array1<f64>,
    pub updates: Vec<(usize, Vec<usize>, Vec<f64>)>,
    pub policy: BoundedPolicy,
    pub requests: Vec<Array1<f64>>,
}
pub(crate) fn case(name: &str, a: Array2<f64>) -> Case {
    let n = a.nrows();
    let input = equations(&a);
    Case {
        name: name.into(),
        initial: input,
        scaling: Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
        known: Array1::from_iter((0..n).map(|i| if i % 2 == 0 { 1. } else { -2. })),
        updates: Vec::new(),
        policy: BoundedPolicy::revised(),
        requests: Vec::new(),
    }
}
pub(crate) fn corpus() -> Vec<Case> {
    let mut cases = Vec::new();
    let mut change = case("order-change", array![[1., 2.], [2., 1.]]);
    change.updates = vec![
        (0, vec![0, 1], vec![4., 1.]),
        (1, vec![0, 1], vec![1., 3.]),
        (0, vec![0, 1], vec![1., 4.]),
        (1, vec![0, 1], vec![3., 1.]),
    ];
    cases.push(change);
    for (name, a) in [
        (
            "ordered-3",
            array![[0., 4., 1.], [0., 1., 8.], [16., 1., 0.]],
        ),
        ("off-diagonal", array![[1., 2.], [2., 1.]]),
    ] {
        let mut c = case(name, a.clone());
        for step in 0..10 {
            let p = step % a.nrows();
            let column = a.column(p).to_owned() * (1. + (step + 1) as f64 / 16.);
            c.updates
                .push((p, (0..a.nrows()).collect(), column.to_vec()));
        }
        cases.push(c);
    }
    for c in crate::conditioning_challenge::corpus()
        .into_iter()
        .filter(|c| {
            matches!(
                c.name.as_str(),
                "triangular-n8-p0-s0"
                    | "poisson-n64-p0-s0"
                    | "grcar-n5-p3-s0"
                    | "hilbert-n8-p0-s0"
                    | "vandermonde-n8-p4-s0"
            )
        })
    {
        let mut item = case(&c.name, c.matrix.clone());
        if c.name.starts_with("triangular") || c.name.starts_with("poisson") {
            for step in 0..10 {
                let p = step % c.matrix.nrows();
                let mut col = c.matrix.column(p).to_owned();
                col[p] += 0.125 * (step + 1) as f64;
                item.updates
                    .push((p, (0..col.len()).collect(), col.to_vec()));
            }
        }
        cases.push(item);
    }
    for original in crate::benchmark_workloads().into_iter().filter(|c| {
        c.name == "cyclic-64-width3-steps32-scale-power0" || c.name.ends_with("scale-power2")
    }) {
        for mode in ["MaxNorm", "Binary"] {
            for budget in if original.name.ends_with("scale-power2") {
                vec![0, 3]
            } else {
                vec![3]
            } {
                let mut c = case(
                    &format!("{}-{mode}-b{budget}", original.name),
                    original.initial.clone(),
                );
                c.scaling = if mode == "Binary" {
                    binary_scaling(&c.initial.input().unwrap()).unwrap()
                } else {
                    Scaling::equilibrate_sparse(
                        &c.initial.input().unwrap(),
                        ScalingMode::RowsAndColumns,
                    )
                    .unwrap()
                };
                c.known = original.known.clone();
                c.policy.reliability.max_refinements = budget;
                c.updates = original
                    .replacements
                    .iter()
                    .map(|(p, col)| (*p, (0..col.len()).collect(), col.to_vec()))
                    .collect();
                cases.push(c);
            }
        }
    }
    for cap in [1, 8] {
        let initial = crate::witness_probe::cyclic();
        cases.push(Case {
            name: format!("retained-cyclic-cap{cap}"),
            scaling: Scaling::equilibrate_sparse(
                &initial.input().unwrap(),
                ScalingMode::RowsAndColumns,
            )
            .unwrap(),
            initial,
            known: Array1::from_iter((0..1024).map(|i| (i % 7) as f64 / 4. - 0.5)),
            updates: (0..16).map(crate::witness_probe::replacement).collect(),
            policy: BoundedPolicy {
                recovery: RecoveryPolicy {
                    max_updates: cap,
                    ..RecoveryPolicy::default()
                },
                ..BoundedPolicy::revised()
            },
            requests: Vec::new(),
        });
    }
    let mut rollback = case("rollback", array![[2., 1.], [0., 3.]]);
    rollback.updates = vec![
        (0, vec![0, 1], vec![4., 2.]),
        (1, vec![0, 1], vec![1., 4.]),
        (0, vec![0, 1], vec![3., -1.]),
        (0, vec![0, 1], vec![1., 4.]),
        (0, vec![0, 1], vec![5., 1.]),
    ];
    cases.push(rollback);
    let mut pivot = case("pivot-recovery", array![[1e14, 0.], [0., 1.]]);
    pivot.updates.push((0, vec![0, 1], vec![1., 0.5]));
    cases.push(pivot);
    let mut unsafe_column = case("unsafe-coefficient", Array2::eye(2));
    unsafe_column.scaling = Scaling::new(array![1., 0.5], array![1., 1.]).unwrap();
    unsafe_column
        .updates
        .push((0, vec![0, 1], vec![1., f64::from_bits(1)]));
    cases.push(unsafe_column);
    let mut unrepresentable = case("unrepresentable", Array2::eye(2) * 1e-100);
    unrepresentable.updates.push((1, vec![1], vec![2e-100]));
    unrepresentable.requests.push(array![1e300, 1e-100]);
    cases.push(unrepresentable);
    for (name, initial, entering, rhs) in [
        ("eta-overflow-normal", 1e-50, 1e100, 1e300),
        ("eta-overflow-transpose", 1e100, 1e-50, 1e200),
    ] {
        let mut c = case(name, Array2::eye(2) * initial);
        c.updates = vec![(0, vec![0], vec![entering]), (1, vec![1], vec![entering])];
        c.requests.push(array![rhs, rhs]);
        cases.push(c);
    }
    for name in ["nearby", "tight"] {
        let mut c = case(name, array![[3., 0.], [0., 1.]]);
        c.scaling = Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap();
        c.requests = vec![
            array![f64::from_bits(1), 1.],
            array![f64::from_bits(4), 1.],
            array![f64::MIN_POSITIVE, 1.],
            array![f64::from_bits(1), 0.],
            array![0., 0.],
        ];
        if name == "tight" {
            c.policy.recovery.backward_error_limit = 0.;
            c.policy.reliability.max_refinements = 0;
        }
        cases.push(c);
    }
    let mut stagnation = case("stagnation", array![[1.00001, 1.], [1., 1.00001]]);
    stagnation.scaling = Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap();
    stagnation.policy.reliability.forward_error_limit = 1e-30;
    stagnation.requests.push(array![0.1, 0.2]);
    cases.push(stagnation);
    cases.push(case("singular", array![[1., 1.], [1., 1.]]));
    cases.push(case("unsupported-rotation", array![[1., 1.], [-1., 1.]]));
    cases
}

pub(crate) fn run() -> bool {
    if cfg!(debug_assertions) {
        eprintln!("revised lifecycle study requires release build");
        return false;
    }
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "S_STUDY version=revised-lifecycle-v1 rounds=3 warmups=1 threads=1 precision=f64 cap=8 corrections=3 raw_bound=7 refactors=1 proof_checks=132 proof_passes=128 proof_orderings=2"
    );
    let cases = corpus();
    for round in 0..3 {
        for c in &cases {
            for revised in if round % 2 == 0 {
                [false, true]
            } else {
                [true, false]
            } {
                let mut policy = c.policy;
                if !revised {
                    policy.broader_readiness = false;
                    policy.zero_witness_on_failure = false;
                }
                let name = format!(
                    "r{round}/{}/{}/chain",
                    c.name,
                    if revised { "Revised" } else { "Baseline" }
                );
                replay(name, c, policy, false);
            }
        }
    }
    println!(
        "S_SUMMARY version=revised-lifecycle-v1 cases={}",
        cases.len()
    );
    diagnostics();
    true
}

pub(crate) fn replay(name: String, c: &Case, policy: BoundedPolicy, capture_storage: bool) {
    let mut session = Session::with_storage(
        name,
        c.initial.clone(),
        c.scaling.clone(),
        policy,
        capture_storage,
    );
    session.known(&c.known, InputModel::Unknown);
    for (step, (p, rows, values)) in c.updates.iter().enumerate() {
        session.replace(*p, rows, values);
        if !c.name.starts_with("eta-overflow") {
            session.known(&c.known, InputModel::Unknown);
        }
        if [1, 4, 8, c.updates.len()].contains(&(step + 1)) {
            session.checkpoint(&c.known, step + 1);
            session.known(&c.known, InputModel::SmallBox);
            session.known(&c.known, InputModel::Invalid);
        }
    }
    for rhs in &c.requests {
        for direction in [Direction::Normal, Direction::Transpose] {
            session.solve(rhs, None, direction, InputModel::Unknown);
            session.known(&c.known, InputModel::Fixed);
        }
    }
    for model in [
        InputModel::Fixed,
        InputModel::SmallBox,
        InputModel::LargeBox,
        InputModel::Invalid,
        InputModel::Unknown,
    ] {
        session.known(&c.known, model);
    }
}

pub(crate) fn diagnostics() {
    use crate::simplex::basis_probe::scaling::safeguards::recovery_study::refinement_trial;
    for c in crate::conditioning_challenge::corpus()
        .into_iter()
        .filter(|c| {
            matches!(
                c.name.as_str(),
                "vandermonde-n6-p4-s0" | "vandermonde-n8-p4-s0" | "vandermonde-n8-p8-s0"
            )
        })
    {
        let actual = equations(&c.matrix);
        let scaling =
            Scaling::equilibrate_sparse(&actual.input().unwrap(), ScalingMode::RowsAndColumns)
                .unwrap();
        println!(
            "S_DIAG_CASE case={} n={} entries={} rows={} columns={}",
            c.name,
            actual.n,
            entries(&actual),
            bits(scaling.factors().0.iter().copied()),
            bits(scaling.factors().1.iter().copied())
        );
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = Array1::from_iter((0..actual.n).map(|i| if i % 2 == 0 { 0.1 } else { -0.2 }));
            let start = Instant::now();
            let trial =
                refinement_trial(actual.input().unwrap(), scaling.clone(), &rhs, direction, 0);
            let wall = start.elapsed().as_nanos();
            let d = &trial.diagnostics;
            println!(
                "S_DIAGNOSTIC case={} direction={direction:?} operational=false rhs={} candidate={} raw={} corrections={} refactors={} exhaustive={} wall_ns={wall} error={:?}",
                c.name,
                bits(rhs.iter().copied()),
                optional(trial.candidate.as_ref()),
                d.raw_solves,
                d.refinements,
                d.refactor_attempts,
                d.exhaustive_solves,
                trial.stop
            );
        }
    }
}
