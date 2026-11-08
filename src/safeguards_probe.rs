//! Ticket-08 paired-mode experiment. Equations and known answers live outside
//! the integrated sparse seam, with exact supplied-system references offline.

use crate::simplex::basis_probe::scaling::safeguards::{
    CheckMode, OPERATIONAL_FACTOR_SOLVES, OPERATIONAL_REPLACEMENT_SOLVES,
    OPERATIONAL_REQUEST_SOLVES, SafeguardDiagnostics, SafeguardPolicy, SafeguardStorageStats,
    SafeguardedBasis,
};
use crate::simplex::basis_probe::scaling::{ReliabilityPolicy, Scaling, ScalingMode};
use crate::simplex::basis_probe::{Direction, RecoveryPolicy};
use crate::sparse_probe::Equations;
use ndarray::{Array1, Array2, array};
use std::collections::BTreeMap;
use std::time::{Duration, Instant};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Outcome {
    Accepted,
    NumericalFailure,
    Unavailable,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum EventKind {
    Factor,
    Replace,
    Solve,
}

impl EventKind {
    fn label(self) -> &'static str {
        match self {
            Self::Factor => "factor",
            Self::Replace => "replace",
            Self::Solve => "solve",
        }
    }
}

struct Event<'a> {
    n: usize,
    case: &'a str,
    op: usize,
    mode: CheckMode,
    kind: EventKind,
    direction: Option<Direction>,
    outcome: Outcome,
    diagnostics: &'a SafeguardDiagnostics,
    expected: Option<bool>,
    oracle: Option<bool>,
    oracle_time: Duration,
    reference: bool,
    error: Option<&'a str>,
    solution: Option<&'a Array1<f64>>,
    observation: Option<Observation>,
}

struct Observation {
    wall: Duration,
    input_import: Duration,
    model_hash: u64,
    request_hash: u64,
    storage: Option<SafeguardStorageStats>,
}

#[derive(Clone, Copy)]
pub(crate) struct BenchmarkTrial {
    pub cap: usize,
    pub reverse_modes: bool,
}

#[derive(Default)]
struct Counts {
    profile: Option<BenchmarkTrial>,
    readiness: bool,
    accepted: usize,
    failed: usize,
    unavailable: usize,
    solves: usize,
    oracle_failures: usize,
    expectations: bool,
    pairs: BTreeMap<(String, usize), [Option<Outcome>; 2]>,
    solutions: BTreeMap<(String, usize), [Option<Array1<f64>>; 2]>,
}

impl Counts {
    fn modes(&self) -> [CheckMode; 2] {
        if self.profile.is_some_and(|p| p.reverse_modes) {
            [CheckMode::Exhaustive, CheckMode::Operational]
        } else {
            [CheckMode::Operational, CheckMode::Exhaustive]
        }
    }

    fn observation(
        &self,
        equations: &Equations,
        wall: Duration,
        input_import: Duration,
        request_hash: u64,
        basis: Option<&SafeguardedBasis>,
    ) -> Option<Observation> {
        self.profile.map(|_| Observation {
            wall,
            input_import,
            request_hash,
            model_hash: model_hash(equations),
            storage: basis.map(SafeguardedBasis::storage_stats),
        })
    }

    fn record(&mut self, e: Event<'_>) {
        match e.outcome {
            Outcome::Accepted => {
                self.accepted += 1;
                if e.kind == EventKind::Solve {
                    self.solves += 1;
                }
            }
            Outcome::NumericalFailure => self.failed += 1,
            Outcome::Unavailable => self.unavailable += 1,
        }
        if let Some(expected) = e.expected {
            self.expectations &= (e.outcome == Outcome::Accepted) == expected;
        }
        if e.oracle == Some(false) {
            self.oracle_failures += 1;
            self.expectations = false;
        }
        let i = if e.mode == CheckMode::Operational {
            0
        } else {
            1
        };
        let pair = self.pairs.entry((e.case.into(), e.op)).or_default();
        assert!(pair[i].is_none(), "duplicate paired operation");
        pair[i] = Some(e.outcome);
        if let Some(values) = e.solution {
            self.solutions.entry((e.case.into(), e.op)).or_default()[i] = Some(values.clone());
        }
        let d = e.diagnostics;
        if let Some(o) = &e.observation {
            let (original_bytes, scaled_bytes, nnz, eta_entries) =
                o.storage.as_ref().map_or((0, 0, 0, 0), |s| {
                    (
                        s.original.reserved_basis_bytes,
                        s.scaled.reserved_basis_bytes,
                        s.original.nonzeros,
                        s.scaled.eta_entries,
                    )
                });
            println!(
                "BENCH case={} op={} mode={:?} wall_ns={} input_import_ns={} lu_import_ns={} transform_ns={} unscaling_ns={} model_hash={:016x} request_hash={:016x} stored={} original_bytes={original_bytes} scaled_bytes={scaled_bytes} nnz={nnz} eta_entries={eta_entries}",
                e.case,
                e.op,
                e.mode,
                o.wall.as_nanos(),
                o.input_import.as_nanos(),
                d.import_time.as_nanos(),
                d.scaling_time.saturating_sub(d.unscaling_time).as_nanos(),
                d.unscaling_time.as_nanos(),
                o.model_hash,
                o.request_hash,
                o.storage.is_some()
            );
        }
        println!(
            "EVENT case={} op={} mode={:?} kind={} direction={:?} outcome={:?} expected={:?} oracle={:?} reference={} n={} condition0={:e} condition1={:e} forward={:e} raw_solves={} exhaustive_solves={} refinements={} refactor_attempts={} lu_count={} trigger={:?} lu_ns={} lu_solve_ns={} eta_ns={} eta_build_ns={} scaled_check_ns={} scaling_ns={} raw_wall_ns={} original_check_ns={} condition_ns={} basis_check_ns={} exhaustive_ns={} factor_wall_ns={} refinement_ns={} recovery_ns={} total_ns={} oracle_ns={} error={:?}",
            e.case,
            e.op,
            e.mode,
            e.kind.label(),
            e.direction,
            e.outcome,
            e.expected,
            e.oracle,
            e.reference,
            e.n,
            d.conditions[0].unwrap_or(f64::NAN),
            d.conditions[1].unwrap_or(f64::NAN),
            d.forward_indicator.unwrap_or(f64::NAN),
            d.raw_solves,
            d.exhaustive_solves,
            d.refinements,
            d.refactor_attempts,
            d.lu_factorizations,
            d.trigger,
            d.kernel.factorization.as_nanos(),
            d.kernel.lu_solve.as_nanos(),
            d.kernel.eta_apply.as_nanos(),
            d.kernel.update_build.as_nanos(),
            d.kernel.validation.as_nanos(),
            d.scaling_time.as_nanos(),
            d.raw_wall_time.as_nanos(),
            d.original_check_time.as_nanos(),
            d.condition_time.as_nanos(),
            d.basis_check_time.as_nanos(),
            d.exhaustive_time.as_nanos(),
            d.factor_wall_time.as_nanos(),
            d.refinement_time.as_nanos(),
            d.recovery_time.as_nanos(),
            d.total_time.as_nanos(),
            e.oracle_time.as_nanos(),
            e.error
        );
        println!(
            "MAPPING case={} op={} mode={:?} components={} zeros={} checks={} residual_bound={:e} backward_bound={:e} check_ns={}",
            e.case,
            e.op,
            e.mode,
            d.rounded_answer_components,
            d.rounded_answer_zeros,
            d.mapping_checks,
            d.mapping_residual_bound,
            d.mapping_backward_bound,
            d.mapping_check_time.as_nanos()
        );
        if let Some(example) = &d.first_rounded_answer {
            println!(
                "ROUNDING case={} op={} mode={:?} direction={:?} component={} scaled={:016x} factor={:016x} mapped={:016x}",
                e.case,
                e.op,
                e.mode,
                example.direction,
                example.component,
                example.scaled.to_bits(),
                example.factor.to_bits(),
                example.mapped.to_bits()
            );
        }
        for (direction, searches) in ["Normal", "Transpose"]
            .into_iter()
            .zip(&d.inverse_norm_searches)
        {
            for (search, value) in searches.iter().enumerate() {
                println!(
                    "SEARCH case={} op={} mode={:?} direction={direction} search={search} inverse_norm={value:e} heuristic=true",
                    e.case, e.op, e.mode
                );
            }
        }
        for (step, s) in d.steps.iter().enumerate() {
            println!(
                "STEP case={} op={} mode={:?} step={step} fresh={} residual={:e} backward={:e} condition={:e} forward={:e}",
                e.case,
                e.op,
                e.mode,
                s.fresh,
                s.residual_inf,
                s.backward_error,
                s.condition_estimate,
                s.forward_indicator
            );
        }
        for event in &d.events {
            println!(
                "DETAIL case={} op={} mode={:?} event={event:?}",
                e.case, e.op, e.mode
            );
        }
    }
}

fn equations(matrix: &Array2<f64>) -> Equations {
    Equations {
        n: matrix.nrows(),
        entries: matrix
            .indexed_iter()
            .filter(|(_, v)| **v != 0.)
            .map(|((i, j), &v)| (i, j, v))
            .collect(),
    }
}

fn bits(values: impl IntoIterator<Item = f64>) -> String {
    values
        .into_iter()
        .map(|v| format!("{:016x}", v.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

fn fingerprint(words: impl IntoIterator<Item = u64>) -> u64 {
    words
        .into_iter()
        .fold(1469598103934665603_u64, |hash, word| {
            (hash ^ word).wrapping_mul(1099511628211)
        })
}

fn model_hash(equations: &Equations) -> u64 {
    fingerprint(
        std::iter::once(equations.n as u64).chain(
            equations
                .entries
                .iter()
                .flat_map(|&(i, j, v)| [i as u64, j as u64, v.to_bits()]),
        ),
    )
}

struct Request {
    direction: Direction,
    rhs: Array1<f64>,
    known: Option<Array1<f64>>,
    policy: Option<ReliabilityPolicy>,
    expected: Option<bool>,
}

struct Run<'a> {
    integrated: Option<crate::readiness_probe::Session>,
    name: &'a str,
    mode: CheckMode,
    equations: Equations,
    basis: Option<SafeguardedBasis>,
    op: usize,
    counts: &'a mut Counts,
}

impl<'a> Run<'a> {
    fn new(
        name: &'a str,
        equations: Equations,
        scaling: Scaling,
        mut policy: SafeguardPolicy,
        expected: Option<bool>,
        counts: &'a mut Counts,
    ) -> Self {
        if let Some(profile) = counts.profile {
            policy.recovery.max_updates = profile.cap;
        }
        if counts.readiness {
            let mode = if policy.mode == CheckMode::Operational {
                crate::readiness_probe::Policy::Supported
            } else {
                crate::readiness_probe::Policy::Exhaustive
            };
            let session = crate::readiness_probe::Session::new(
                format!("base/{name}"),
                equations.clone(),
                Ok(scaling),
                policy,
                mode,
            );
            return Self {
                integrated: Some(session),
                name,
                mode: policy.mode,
                equations,
                basis: None,
                op: 1,
                counts,
            };
        }
        let start = Instant::now();
        let input = equations.input().unwrap();
        let input_import = start.elapsed();
        let result = SafeguardedBasis::factor(input, scaling, policy);
        let wall = start.elapsed();
        let (outcome, d, error) = match &result {
            Ok(b) => (Outcome::Accepted, b.last_diagnostics(), None),
            Err(e) => (
                Outcome::NumericalFailure,
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
        };
        let observation = counts.observation(
            &equations,
            wall,
            input_import,
            model_hash(&equations),
            result.as_ref().ok(),
        );
        counts.record(Event {
            n: equations.n,
            case: name,
            op: 0,
            mode: policy.mode,
            kind: EventKind::Factor,
            direction: None,
            outcome,
            diagnostics: d,
            expected,
            oracle: None,
            oracle_time: Duration::ZERO,
            reference: false,
            error,
            solution: None,
            observation,
        });
        Self {
            integrated: None,
            name,
            mode: policy.mode,
            equations,
            basis: result.ok(),
            op: 1,
            counts,
        }
    }

    fn replace(&mut self, position: usize, rows: &[usize], values: &[f64], expected: Option<bool>) {
        if let Some(s) = &mut self.integrated {
            s.replace(position, rows, values);
            return;
        }
        let start = Instant::now();
        let result = self
            .basis
            .as_mut()
            .map(|b| b.replace_sparse_column(position, rows, values));
        let wall = if result.is_some() {
            start.elapsed()
        } else {
            Duration::ZERO
        };
        let unavailable = SafeguardDiagnostics::default();
        let (outcome, d, error) = match &result {
            Some(Ok(d)) => (Outcome::Accepted, d, None),
            Some(Err(e)) => (
                Outcome::NumericalFailure,
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
            None => (
                Outcome::Unavailable,
                &unavailable,
                Some("no accepted basis"),
            ),
        };
        let request_hash = fingerprint(
            [position as u64, rows.len() as u64, values.len() as u64]
                .into_iter()
                .chain(rows.iter().map(|&i| i as u64))
                .chain(values.iter().map(|v| v.to_bits())),
        );
        let observation = self.counts.observation(
            &self.equations,
            wall,
            Duration::ZERO,
            request_hash,
            self.basis.as_ref(),
        );
        self.counts.record(Event {
            n: self.equations.n,
            case: self.name,
            op: self.op,
            mode: self.mode,
            kind: EventKind::Replace,
            direction: None,
            outcome,
            diagnostics: d,
            expected,
            oracle: None,
            oracle_time: Duration::ZERO,
            reference: false,
            error,
            solution: None,
            observation,
        });
        if outcome == Outcome::Accepted {
            self.equations.entries.retain(|&(_, j, _)| j != position);
            self.equations.entries.extend(
                rows.iter()
                    .zip(values)
                    .filter(|(_, v)| **v != 0.)
                    .map(|(&i, &v)| (i, position, v)),
            );
        }
        if let Some(basis) = &self.basis {
            println!(
                "STATE case={} op={} mode={:?} updates={}",
                self.name,
                self.op,
                self.mode,
                basis.update_count()
            );
        }
        self.op += 1;
    }

    fn solve(&mut self, request: Request) {
        if let Some(s) = &mut self.integrated {
            s.solve(
                &request.rhs,
                request.known.as_ref(),
                request.direction,
                request.policy,
                None,
                "Unknown",
            );
            return;
        }
        let operation_start = Instant::now();
        let result = self.basis.as_mut().map(|b| match request.policy {
            Some(policy) => b.solve_with_policy(&request.rhs, request.direction, policy),
            None => b.solve(&request.rhs, request.direction),
        });
        let wall = if result.is_some() {
            operation_start.elapsed()
        } else {
            Duration::ZERO
        };
        let unavailable = SafeguardDiagnostics::default();
        let (outcome, d, error) = match &result {
            Some(Ok(r)) => (Outcome::Accepted, &r.diagnostics, None),
            Some(Err(e)) => (
                Outcome::NumericalFailure,
                e.diagnostics.as_ref(),
                Some(e.message.as_str()),
            ),
            None => (
                Outcome::Unavailable,
                &unavailable,
                Some("no accepted basis"),
            ),
        };
        let start = Instant::now();
        let mut display_known_error = None;
        let oracle = if let Some(Ok(report)) = &result {
            let residual =
                self.equations.multiply(&report.values, request.direction) - &request.rhs;
            let mut sums = Array1::<f64>::zeros(self.equations.n);
            for &(i, j, v) in &self.equations.entries {
                sums[if matches!(request.direction, Direction::Normal) {
                    i
                } else {
                    j
                }] += v.abs();
            }
            let norm = |v: &Array1<f64>| v.iter().fold(0_f64, |m, x| m.max(x.abs()));
            let denominator = norm(&sums) * norm(&report.values) + norm(&request.rhs);
            let backward = if denominator == 0. {
                norm(&residual)
            } else {
                norm(&residual) / denominator
            };
            let known_error = request.known.as_ref().map_or(0., |known| {
                norm(&(&report.values - known)) / norm(known).max(1.)
            });
            display_known_error = Some(known_error);
            Some(
                residual.iter().all(|v| v.is_finite())
                    && denominator.is_finite()
                    && backward <= 1e-12
                    && known_error.is_finite()
                    && known_error <= 1e-10,
            )
        } else {
            None
        };
        let oracle_time = if oracle.is_some() {
            start.elapsed()
        } else {
            Duration::ZERO
        };
        if let Some(Ok(report)) = &result {
            let known_error = display_known_error.unwrap();
            println!(
                "ANSWER case={} op={} mode={:?} direction={:?} residual={:e} backward={:e} forward={:e} known_error={known_error:e}",
                self.name,
                self.op,
                self.mode,
                request.direction,
                report.residual_inf,
                report.backward_error,
                report.forward_indicator
            );
        }
        let reference = self.equations.n <= 8;
        let request_hash = fingerprint(request.rhs.iter().map(|v| v.to_bits()));
        let observation = self.counts.observation(
            &self.equations,
            wall,
            Duration::ZERO,
            request_hash,
            self.basis.as_ref(),
        );
        self.counts.record(Event {
            n: self.equations.n,
            case: self.name,
            op: self.op,
            mode: self.mode,
            kind: EventKind::Solve,
            direction: Some(request.direction),
            outcome,
            diagnostics: d,
            expected: request.expected,
            oracle,
            oracle_time,
            reference,
            error,
            solution: match &result {
                Some(Ok(report)) => Some(&report.values),
                _ => None,
            },
            observation,
        });
        if reference {
            let n = self.equations.n;
            let mut flat = vec![0.; n * n];
            for &(i, j, v) in &self.equations.entries {
                flat[i * n + j] = v;
            }
            let values = match &result {
                Some(Ok(r)) => bits(r.values.iter().copied()),
                _ => "none".into(),
            };
            println!(
                "REFERENCE case={} op={} mode={:?} direction={:?} outcome={outcome:?} n={n} matrix={} rhs={} known={} values={values}",
                self.name,
                self.op,
                self.mode,
                request.direction,
                bits(flat),
                bits(request.rhs.iter().copied()),
                request
                    .known
                    .map_or_else(|| "none".into(), |v| bits(v.iter().copied()))
            );
        }
        self.op += 1;
    }

    fn known_requests(&mut self, known: &Array1<f64>, expected: Option<bool>) {
        if let Some(s) = &mut self.integrated {
            s.known_requests(known, false);
            return;
        }
        for direction in [Direction::Normal, Direction::Transpose] {
            self.solve(Request {
                direction,
                rhs: self.equations.multiply(known, direction),
                known: Some(known.clone()),
                policy: None,
                expected,
            });
        }
    }
}

/// Factor selection is shared by both modes and later snapshots. Keep its
/// temporary CSC conversion separate from the selection algorithm itself.
fn equilibrated(case: &str, equations: &Equations) -> Scaling {
    let start = Instant::now();
    let input = equations.input().unwrap();
    let input_time = start.elapsed();
    let selection_start = Instant::now();
    let scaling = Scaling::equilibrate_sparse(&input, ScalingMode::RowsAndColumns).unwrap();
    let selection_time = selection_start.elapsed();
    let total_time = start.elapsed();
    println!(
        "SETUP case={case} shared=true n={} selection_input_ns={} factor_selection_ns={} setup_total_ns={}",
        equations.n,
        input_time.as_nanos(),
        selection_time.as_nanos(),
        total_time.as_nanos()
    );
    scaling
}

fn controls(counts: &mut Counts) {
    for case in crate::benchmark_workloads() {
        let initial = equations(&case.initial);
        let scale = equilibrated(&case.name, &initial);
        let expected = if case.name.ends_with("scale-power1") || case.name.ends_with("scale-power2")
        {
            None
        } else {
            Some(true)
        };
        for mode in counts.modes() {
            let policy = SafeguardPolicy {
                mode,
                ..SafeguardPolicy::default()
            };
            let mut run = Run::new(
                &case.name,
                initial.clone(),
                scale.clone(),
                policy,
                expected,
                counts,
            );
            run.known_requests(&case.known, expected);
            for (position, column) in &case.replacements {
                let (rows, values): (Vec<_>, Vec<_>) = column
                    .iter()
                    .enumerate()
                    .filter(|(_, v)| **v != 0.)
                    .map(|(i, &v)| (i, v))
                    .unzip();
                run.replace(*position, &rows, &values, expected);
                run.known_requests(&case.known, expected);
            }
        }
        // Even when no initial basis is accepted, retain actual later matrices
        // as fresh snapshots, rather than pretending unavailable updates ran.
        if expected.is_none() {
            let mut original = case.initial;
            for (step, (position, column)) in case.replacements.iter().enumerate() {
                original.column_mut(*position).assign(column);
                if ![1, 4, case.replacements.len()].contains(&(step + 1)) {
                    continue;
                }
                let name = format!("{}-snapshot{}", case.name, step + 1);
                for mode in counts.modes() {
                    let mut run = Run::new(
                        &name,
                        equations(&original),
                        scale.clone(),
                        SafeguardPolicy {
                            mode,
                            ..SafeguardPolicy::default()
                        },
                        None,
                        counts,
                    );
                    run.known_requests(&case.known, None);
                }
            }
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Pattern {
    Cyclic,
    Blocks8,
    Blocks16,
}

struct SparseWorkload {
    n: usize,
    length: usize,
    cap: usize,
    pattern: Pattern,
    width: usize,
}

fn larger(counts: &mut Counts) {
    let mut workloads: Vec<_> = [
        (64, 40, 64, Pattern::Cyclic),
        (256, 24, 8, Pattern::Cyclic),
        (1024, 16, 8, Pattern::Blocks8),
        (1024, 16, 8, Pattern::Cyclic),
    ]
    .into_iter()
    .map(|(n, length, cap, pattern)| SparseWorkload {
        n,
        length,
        cap,
        pattern,
        width: 2,
    })
    .collect();
    if counts.profile.is_some() {
        workloads.extend([
            SparseWorkload {
                n: 256,
                length: 128,
                cap: 8,
                pattern: Pattern::Blocks8,
                width: 2,
            },
            SparseWorkload {
                n: 512,
                length: 64,
                cap: 8,
                pattern: Pattern::Blocks16,
                width: 7,
            },
            SparseWorkload {
                n: 2048,
                length: 16,
                cap: 8,
                pattern: Pattern::Blocks8,
                width: 2,
            },
        ]);
    }
    for SparseWorkload {
        n,
        length,
        cap,
        pattern,
        width,
    } in workloads
    {
        let factor = |i: usize| 2_f64.powi((i % 5) as i32 - 2);
        let neighbor = |p: usize, k: usize| match pattern {
            Pattern::Cyclic => (p + k) % n,
            Pattern::Blocks8 => p / 8 * 8 + (p + k) % 8,
            Pattern::Blocks16 => p / 16 * 16 + (p + k) % 16,
        };
        // The answer-mapping allowance must now support the complete cyclic
        // sequence as well as the block controls in both modes.
        let expected = Some(true);
        let mut initial = Equations {
            n,
            entries: Vec::new(),
        };
        for j in 0..n {
            initial.entries.push((
                j,
                j,
                if width == 2 {
                    4.
                } else {
                    (2 * width + 1) as f64
                } * factor(j),
            ));
            for k in 1..width {
                let row = neighbor(j, k);
                let coefficient = if width == 2 {
                    -0.25
                } else {
                    (if k % 2 == 0 { 1. } else { -1. }) / (k + 1) as f64
                };
                initial.entries.push((row, j, coefficient * factor(row)));
            }
        }
        let name = if counts.profile.is_some() {
            format!("sparse-{n}-width{width}-steps{length}-{pattern:?}")
        } else {
            format!("sparse-{n}-steps{length}-cap{cap}-{pattern:?}")
        };
        let scale = equilibrated(&name, &initial);
        let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.5));
        for mode in counts.modes() {
            let policy = SafeguardPolicy {
                mode,
                recovery: RecoveryPolicy {
                    max_updates: cap,
                    ..RecoveryPolicy::default()
                },
                ..SafeguardPolicy::default()
            };
            let mut run = Run::new(
                &name,
                initial.clone(),
                scale.clone(),
                policy,
                expected,
                counts,
            );
            run.known_requests(&known, expected);
            for step in 0..length {
                let p = 7 * step % n;
                let mut column = vec![
                    (p, (5. + step as f64 / 16.) * factor(p)),
                    (neighbor(p, 3), 0.5 * factor(neighbor(p, 3))),
                ];
                if step % 2 == 1 {
                    column.push((neighbor(p, 7), -0.125 * factor(neighbor(p, 7))));
                }
                column.sort_by_key(|&(i, _)| i);
                let (rows, values): (Vec<_>, Vec<_>) = column.into_iter().unzip();
                run.replace(p, &rows, &values, expected);
                run.known_requests(&known, expected);
            }
        }
    }
}

fn stress(counts: &mut Counts) {
    for mode in counts.modes() {
        let policy = SafeguardPolicy {
            mode,
            ..SafeguardPolicy::default()
        };
        let scaling = || Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap();
        let original = equations(&array![[1., 1.], [1., 1.00001]]);
        let mut run = Run::new(
            "refinement-stagnation",
            original,
            scaling(),
            policy,
            Some(true),
            counts,
        );
        run.known_requests(&array![1., 1.], Some(true));
        for direction in [Direction::Normal, Direction::Transpose] {
            run.solve(Request {
                direction,
                rhs: array![0.1, 0.2],
                known: None,
                policy: Some(ReliabilityPolicy {
                    forward_error_limit: 8.881874e-11,
                    ..ReliabilityPolicy::default()
                }),
                expected: Some(false),
            });
            run.solve(Request {
                direction,
                rhs: array![2., 2.00001],
                known: Some(array![1., 1.]),
                policy: Some(ReliabilityPolicy {
                    max_refinements: 0,
                    ..ReliabilityPolicy::default()
                }),
                expected: Some(false),
            });
            run.known_requests(&array![1., 1.], Some(true));
        }
        let mut run = Run::new(
            "candidate-rollback",
            equations(&Array2::eye(2)),
            Scaling::new(array![0.5, 2.], array![2., 0.5]).unwrap(),
            policy,
            Some(true),
            counts,
        );
        run.replace(0, &[0], &[1e7], Some(false));
        run.known_requests(&array![1., -2.], Some(true));
        run.replace(0, &[0, 1], &[2., 1.], Some(true));
        run.replace(1, &[0, 1], &[2., 1.], Some(false));
        run.replace(1, &[], &[], Some(false));
        run.replace(0, &[0, 0], &[1., 1.], Some(false));
        run.known_requests(&array![1., -2.], Some(true));
        let mut run = Run::new(
            "pivot-recovery",
            equations(&Array2::eye(2)),
            Scaling::new(array![0.5, 2.], array![2., 0.5]).unwrap(),
            SafeguardPolicy {
                recovery: RecoveryPolicy {
                    pivot_ratio_limit: 0.5,
                    ..RecoveryPolicy::default()
                },
                ..policy
            },
            Some(true),
            counts,
        );
        run.replace(0, &[0, 1], &[1., 4.], Some(true));
        run.known_requests(&array![1., -2.], Some(true));
        for (name, initial, current, rhs, known, direction) in [
            (
                "normal-eta-overflow",
                1e-150,
                1e150,
                1e200,
                1e50,
                Direction::Normal,
            ),
            (
                "transpose-eta-overflow",
                1e150,
                1e-150,
                1e150,
                1e300,
                Direction::Transpose,
            ),
        ] {
            let mut run = Run::new(
                name,
                equations(&array![[initial]]),
                Scaling::new(array![0.5], array![2.]).unwrap(),
                policy,
                Some(true),
                counts,
            );
            run.replace(0, &[0], &[current], Some(true));
            run.solve(Request {
                direction,
                rhs: array![rhs],
                known: Some(array![known]),
                policy: None,
                expected: Some(true),
            });
            run.replace(0, &[0], &[2. * current], Some(true));
            run.known_requests(&array![1.], Some(true));
        }
        let mut run = Run::new(
            "nonfinite-continuation",
            equations(&array![[1e-308]]),
            Scaling::new(array![1.], array![1.]).unwrap(),
            policy,
            Some(true),
            counts,
        );
        for direction in [Direction::Normal, Direction::Transpose] {
            run.solve(Request {
                direction,
                rhs: array![f64::NAN],
                known: None,
                policy: None,
                expected: Some(false),
            });
            run.solve(Request {
                direction,
                rhs: array![10.],
                known: None,
                policy: None,
                expected: Some(false),
            });
            run.solve(Request {
                direction,
                rhs: array![1e-308],
                known: Some(array![1.]),
                policy: None,
                expected: Some(true),
            });
        }
        for (name, matrix, scale) in [
            ("singular-rounded", array![[1., 1.], [1., 1.]], scaling()),
            (
                "nearly-singular",
                array![[1., 1.], [1., 1. + 2_f64.powi(-50)]],
                scaling(),
            ),
            (
                "rounded-rhs",
                array![[1., 0.], [1e16, 1.]],
                Scaling::new(array![1., 1e-16], array![1., 1e16]).unwrap(),
            ),
        ] {
            let mut run = Run::new(name, equations(&matrix), scale, policy, Some(false), counts);
            run.known_requests(&array![1., 1.], None);
        }
        let strict = SafeguardPolicy {
            recovery: RecoveryPolicy {
                backward_error_limit: 0.,
                ..RecoveryPolicy::default()
            },
            ..policy
        };
        let _run = Run::new(
            "zero-backward-limit",
            equations(&array![[3.]]),
            Scaling::new(array![1.], array![1.]).unwrap(),
            strict,
            Some(false),
            counts,
        );
    }
}

fn blind_spot(counts: &mut Counts) {
    let matrix = array![
        [49. / 267., 3. / 89., -127. / 1068., 1. / 534., 0.],
        [-46. / 267., -1. / 89., -17. / 1068., 59. / 534., 0.],
        [-5. / 89., -10. / 89., -27. / 356., -11. / 178., 0.],
        [-8. / 89., -16. / 89., 7. / 89., 9. / 89., 0.],
        [0., 0., 0., 0., 100000. / 3.],
    ];
    for mode in counts.modes() {
        let mut run = Run::new(
            "estimator-blind-spot",
            equations(&matrix),
            Scaling::new(Array1::ones(5), Array1::ones(5)).unwrap(),
            SafeguardPolicy {
                mode,
                ..SafeguardPolicy::default()
            },
            Some(false),
            counts,
        );
        run.known_requests(&array![1., -2., 3., -1., 0.5], None);
    }
}

/// Independent permutations/transpose variants and both sides of the unchanged
/// condition*EPSILON threshold. The leading inverse has infinity norm 15;
/// the offline evaluator checks that against the actual rounded matrix.
fn conditioning_family(counts: &mut Counts) {
    // Sequence counterpart: accept an eta, refactor at the cap, reject a
    // high-condition candidate, then solve against the still-accepted basis.
    for mode in counts.modes() {
        let base = array![
            [49. / 267., 3. / 89., -127. / 1068., 1. / 534., 0.],
            [-46. / 267., -1. / 89., -17. / 1068., 59. / 534., 0.],
            [-5. / 89., -10. / 89., -27. / 356., -11. / 178., 0.],
            [-8. / 89., -16. / 89., 7. / 89., 9. / 89., 0.],
            [0., 0., 0., 0., 20_000.],
        ];
        let mut run = Run::new(
            "condition-replacement",
            equations(&base),
            Scaling::new(Array1::ones(5), Array1::ones(5)).unwrap(),
            SafeguardPolicy {
                mode,
                recovery: RecoveryPolicy {
                    max_updates: 2,
                    ..RecoveryPolicy::default()
                },
                ..SafeguardPolicy::default()
            },
            Some(true),
            counts,
        );
        run.known_requests(&array![1., -2., 3., -1., 0.5], Some(true));
        for (diagonal, expected) in [(20_001., true), (30_000., true), (100_000. / 3., false)] {
            run.replace(4, &[4], &[diagonal], Some(expected));
            run.known_requests(&array![1., -2., 3., -1., 0.5], Some(true));
        }
    }
    for (level, diagonal) in [20_000., 30_000., 30_200., 100_000. / 3.]
        .into_iter()
        .enumerate()
    {
        let base = array![
            [49. / 267., 3. / 89., -127. / 1068., 1. / 534., 0.],
            [-46. / 267., -1. / 89., -17. / 1068., 59. / 534., 0.],
            [-5. / 89., -10. / 89., -27. / 356., -11. / 178., 0.],
            [-8. / 89., -16. / 89., 7. / 89., 9. / 89., 0.],
            [0., 0., 0., 0., diagonal],
        ];
        for row_shift in 0..5 {
            for column_shift in 0..5 {
                for transposed in [false, true] {
                    let matrix = Array2::from_shape_fn((5, 5), |(i, j)| {
                        let (i, j) = ((i + row_shift) % 5, (j + column_shift) % 5);
                        if transposed {
                            base[[j, i]]
                        } else {
                            base[[i, j]]
                        }
                    });
                    let name = format!(
                        "condition-level{level}-row{row_shift}-col{column_shift}-transpose{transposed}"
                    );
                    for mode in counts.modes() {
                        let expected = diagonal <= 30_000.;
                        let mut run = Run::new(
                            &name,
                            equations(&matrix),
                            Scaling::new(Array1::ones(5), Array1::ones(5)).unwrap(),
                            SafeguardPolicy {
                                mode,
                                ..SafeguardPolicy::default()
                            },
                            Some(expected),
                            counts,
                        );
                        run.known_requests(
                            &array![1., -2., 3., -1., 0.5],
                            if expected { Some(true) } else { None },
                        );
                    }
                }
            }
        }
    }
}

fn subnormal_cases(counts: &mut Counts) {
    let tiny = f64::from_bits(1);
    for mode in counts.modes() {
        let policy = SafeguardPolicy {
            mode,
            ..SafeguardPolicy::default()
        };
        let mut run = Run::new(
            "answer-quantization",
            equations(&array![[3., 0.], [0., 1.]]),
            Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap(),
            policy,
            Some(true),
            counts,
        );
        for rhs in [
            array![tiny, 1.],
            array![4. * tiny, 1.],
            array![0., 1.],
            array![f64::MIN_POSITIVE, 1.],
        ] {
            run.solve(Request {
                direction: Direction::Transpose,
                rhs,
                known: None,
                policy: None,
                expected: Some(true),
            });
        }
        for (direction, rhs) in [
            (Direction::Transpose, array![tiny, 0.]),
            (Direction::Normal, array![tiny, 1.]),
            (Direction::Transpose, array![f64::MAX, 1.]),
        ] {
            run.solve(Request {
                direction,
                rhs,
                known: None,
                policy: None,
                expected: Some(false),
            });
        }
        run.known_requests(&array![1., 1.], Some(true));
        let mut run = Run::new(
            "coefficient-underflow-rollback",
            equations(&Array2::eye(2)),
            Scaling::new(array![1., 0.5], array![1., 1.]).unwrap(),
            policy,
            Some(true),
            counts,
        );
        run.replace(0, &[0, 1], &[1., tiny], Some(false));
        run.known_requests(&array![1., -2.], Some(true));
        let mut strict = Run::new(
            "zero-mapping-allowance",
            equations(&array![[2., 0.], [0., 1.]]),
            Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap(),
            SafeguardPolicy {
                recovery: RecoveryPolicy {
                    backward_error_limit: 0.,
                    ..RecoveryPolicy::default()
                },
                ..policy
            },
            Some(true),
            counts,
        );
        strict.solve(Request {
            direction: Direction::Transpose,
            rhs: array![tiny, 1.],
            known: None,
            policy: None,
            expected: Some(false),
        });
        strict.known_requests(&array![1., 1.], Some(true));
        let mut run = Run::new(
            "rounded-correction",
            equations(&array![[1., 1., 0.], [1., 1.00001, 0.], [0., 0., 1.5]]),
            Scaling::new(array![0.1, 0.3, 0.5], array![0.7, 0.9, 1.]).unwrap(),
            policy,
            Some(true),
            counts,
        );
        run.solve(Request {
            direction: Direction::Transpose,
            rhs: array![2., 2.00001, tiny],
            known: None,
            policy: None,
            expected: Some(true),
        });
        run.known_requests(&array![1., 1., 0.], Some(true));
    }
}

#[derive(Clone, Copy, PartialEq)]
enum Corpus {
    Controls,
    Conditioning,
    Subnormal,
}

pub fn subnormal() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "EXPERIMENTAL subnormal-v1 faer=0.24.4 precision=f64 threads=1 backward_limit=1e-12 forward_limit=1e-10 corrections=3 estimator_pairs=4 estimator_starts=4 target={}-{}",
        std::env::consts::ARCH,
        std::env::consts::OS
    );
    run_suite(None, Corpus::Subnormal)
}

pub fn conditioning() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "EXPERIMENTAL conditioning-v2 faer=0.24.4 precision=f64 threads=1 starts=4 estimator_pairs=4 seed=243f6a8885a308d3 factor_bound={OPERATIONAL_FACTOR_SOLVES} replacement_bound={OPERATIONAL_REPLACEMENT_SOLVES} request_bound={OPERATIONAL_REQUEST_SOLVES} target={}-{} backward_limit=1e-12 forward_limit=1e-10 corrections=3",
        std::env::consts::ARCH,
        std::env::consts::OS
    );
    run_suite(None, Corpus::Conditioning)
}

pub fn run() -> bool {
    faer::set_global_parallelism(faer::Par::Seq);
    println!(
        "EXPERIMENTAL sparse-safeguards-v3 faer=0.24.4 f64 threads=1 target={}-{} backward_limit=1e-12 forward_limit=1e-10 corrections=3 estimator_pairs=4 estimator_starts=4",
        std::env::consts::ARCH,
        std::env::consts::OS
    );
    run_suite(None, Corpus::Controls)
}

pub(crate) fn benchmark_trial(profile: BenchmarkTrial) -> bool {
    run_suite(Some(profile), Corpus::Subnormal)
}

fn run_suite(profile: Option<BenchmarkTrial>, corpus: Corpus) -> bool {
    let mut counts = Counts {
        profile,
        expectations: true,
        ..Counts::default()
    };
    controls(&mut counts);
    larger(&mut counts);
    stress(&mut counts);
    blind_spot(&mut counts);
    if corpus != Corpus::Controls {
        conditioning_family(&mut counts);
    }
    if corpus == Corpus::Subnormal {
        subnormal_cases(&mut counts);
    }
    let mut disagreements = 0;
    for ((case, op), pair) in &counts.pairs {
        assert!(pair.iter().all(Option::is_some), "missing paired mode");
        if pair[0] != pair[1] {
            disagreements += 1;
            println!(
                "MODE_DISAGREEMENT case={case} op={op} operational={:?} exhaustive={:?}",
                pair[0].unwrap(),
                pair[1].unwrap()
            );
        }
    }
    let mut value_disagreements = 0;
    for ((case, op), pair) in &counts.solutions {
        if let [Some(a), Some(b)] = pair {
            let norm = |v: &Array1<f64>| v.iter().fold(1_f64, |m, x| m.max(x.abs()));
            let error = (a - b).iter().fold(0_f64, |m, x| m.max(x.abs())) / norm(a).max(norm(b));
            if error > 1e-10 {
                value_disagreements += 1;
            }
            println!("MODE_VALUES case={case} op={op} disagreement={error:e}");
        }
    }
    println!(
        "SUMMARY study={} events={} accepted={} numerical_failures={} unavailable={} accepted_solves={} oracle_failures={} mode_disagreements={disagreements} value_disagreements={value_disagreements} scenario_expectations={}",
        if profile.is_some() {
            "foundation-v3"
        } else if corpus == Corpus::Subnormal {
            "subnormal-v1"
        } else if corpus == Corpus::Conditioning {
            "conditioning-v2"
        } else {
            "sparse-safeguards-v3"
        },
        counts.accepted + counts.failed + counts.unavailable,
        counts.accepted,
        counts.failed,
        counts.unavailable,
        counts.solves,
        counts.oracle_failures,
        counts.expectations
    );
    counts.expectations
        && counts.failed == 0
        && counts.unavailable == 0
        && disagreements == 0
        && value_disagreements == 0
}

pub(crate) fn readiness_trial(profile: BenchmarkTrial) {
    let mut counts = Counts {
        profile: Some(profile),
        readiness: true,
        ..Counts::default()
    };
    controls(&mut counts);
    larger(&mut counts);
    stress(&mut counts);
    blind_spot(&mut counts);
    conditioning_family(&mut counts);
    subnormal_cases(&mut counts);
}
