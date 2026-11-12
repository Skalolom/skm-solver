//! Opt-in supplied-system policy. Basis readiness proves both comparison
//! conditions; every answer additionally needs its own original error bound.

use super::fresh_acceptance::{FreshProof, ProofWork, proof};
use super::online_study::{OnlineAssessment, assess, readiness};
use super::*;
use crate::simplex::basis_probe::REPLACEMENT_PIVOT_RATIO_LIMIT;

#[derive(Clone, Copy, Debug, Default)]
pub(crate) struct BoundedPolicy {
    pub recovery: RecoveryPolicy,
    pub reliability: ReliabilityPolicy,
    /// Opt-in ticket-20 treatment. A failed witness may be replaced by zero
    /// only when the original-coordinate enclosure still proves acceptance.
    pub zero_witness_on_failure: bool,
    /// Cache ticket-18's bounded ordering/weight proof for each accepted basis.
    pub broader_readiness: bool,
    /// Ticket-25 experiment: permit finite primary RHS underflow rounding;
    /// the unchanged original-equation enclosure must account for all loss.
    pub rounded_primary_rhs: bool,
}

impl BoundedPolicy {
    /// Ticket-27 combined-comparison-rounded-v1. Retain comparison readiness
    /// and zero-witness checking; adopt rounded-primary-v1 only. The signed
    /// fresh-request experiment supplies no lifecycle or input-box guarantee.
    pub fn adopted() -> Self {
        Self {
            rounded_primary_rhs: true,
            ..Self::revised()
        }
    }

    /// Selected ticket-21 contract; Default retains the historical policy.
    pub fn revised() -> Self {
        Self {
            zero_witness_on_failure: true,
            broader_readiness: true,
            ..Self::default()
        }
    }
    fn checked(self) -> Result<SafeguardPolicy, String> {
        let policy = SafeguardPolicy {
            recovery: self.recovery,
            reliability: self.reliability,
            mode: CheckMode::Operational,
        };
        validate_policy(policy)?;
        if !(REPLACEMENT_PIVOT_RATIO_LIMIT..1.).contains(&self.recovery.pivot_ratio_limit) {
            return Err("bounded pivot ratio must remain in [1e-12,1)".into());
        }
        if self.reliability.max_refinements > 3 {
            return Err("bounded policy permits at most three shared corrections".into());
        }
        Ok(policy)
    }
}

pub(crate) struct BoundedSolveReport {
    pub values: Array1<f64>,
    pub witness: Array1<f64>,
    pub assessment: OnlineAssessment,
    pub diagnostics: SafeguardDiagnostics,
}

pub(crate) struct BoundedBasis {
    original: SparseColumns,
    scaling: Scaling,
    basis: Basis<SparseColumns>,
    policy: BoundedPolicy,
    last: SafeguardDiagnostics,
    proof: Option<FreshProof>,
}

fn revised_proof(
    original: &SparseColumns,
    scaling: &Scaling,
    d: &mut SafeguardDiagnostics,
) -> Result<FreshProof, String> {
    let start = Instant::now();
    let mut work = ProofWork::default();
    let result = proof(original, scaling, &mut work);
    d.proof_orderings += work.orderings;
    d.proof_checks += work.checks;
    d.proof_passes += work.passes;
    d.basis_check_time += start.elapsed();
    result
}

fn failure(message: String, mut diagnostics: SafeguardDiagnostics) -> SafeguardFailure {
    diagnostics.events.push(message.clone());
    SafeguardFailure {
        message,
        diagnostics: Box::new(diagnostics),
    }
}

fn vector_bits(values: &Array1<f64>) -> String {
    values
        .iter()
        .map(|value| format!("{:016x}", value.to_bits()))
        .collect::<Vec<_>>()
        .join(",")
}

impl BoundedBasis {
    pub fn solve_with_input(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
        declaration: &super::input_uncertainty::InputUncertainty,
    ) -> super::input_uncertainty::InputRequest {
        let answer = self.solve(rhs, direction, None);
        let start = Instant::now();
        let mut work = super::input_uncertainty::InputWork::default();
        let confidence = super::input_uncertainty::confidence(
            &self.original,
            direction,
            answer.as_ref().ok(),
            declaration,
            self.proof.as_ref(),
            &mut work,
        );
        super::input_uncertainty::InputRequest {
            answer,
            confidence,
            work,
            sensitivity_time: start.elapsed(),
        }
    }

    pub fn factor(
        original: SparseColumns,
        scaling: Scaling,
        policy: BoundedPolicy,
    ) -> Result<Self, SafeguardFailure> {
        let start = Instant::now();
        let mut d = SafeguardDiagnostics::default();
        let result = (|| {
            let checked = policy.checked()?;
            let matrix = transformed(&original, &scaling, &mut d)?;
            let proof = if policy.broader_readiness {
                Some(revised_proof(&original, &scaling, &mut d)?)
            } else {
                let check_start = Instant::now();
                let ready = readiness(&original, &scaling);
                d.basis_check_time += check_start.elapsed();
                ready?;
                None
            };
            Ok((factor_raw(matrix, checked, &mut d)?, proof))
        })();
        d.total_time = start.elapsed();
        d.accepted = result.is_ok();
        match result {
            Ok((basis, proof)) => Ok(Self {
                original,
                scaling,
                basis,
                policy,
                last: d,
                proof,
            }),
            Err(message) => Err(failure(message, d)),
        }
    }

    pub fn last_diagnostics(&self) -> &SafeguardDiagnostics {
        &self.last
    }
    pub fn update_count(&self) -> usize {
        self.basis.update_count()
    }

    pub fn proof(&self) -> Option<&FreshProof> {
        self.proof.as_ref()
    }

    pub fn storage_stats(&self) -> SafeguardStorageStats {
        SafeguardStorageStats {
            original: self.original.storage_stats(0),
            scaled: self
                .basis
                .matrix
                .storage_stats(self.basis.updates.iter().map(|eta| eta.column.len()).sum()),
        }
    }

    pub fn replace_sparse_column(
        &mut self,
        position: usize,
        rows: &[usize],
        values: &[f64],
    ) -> Result<SafeguardDiagnostics, SafeguardFailure> {
        let start = Instant::now();
        let mut d = SafeguardDiagnostics::default();
        let result = (|| {
            let column = self.original.replacement(position, rows, values)?;
            let mut candidate = self.original.clone();
            candidate.set_column(position, &column);
            let scaled_candidate = transformed(&candidate, &self.scaling, &mut d)?;
            // Proof search is deterministic in the actual candidate columns;
            // a fresh LU cannot repair a missing proof. Compute it once and
            // commit it only together with the accepted numerical basis.
            let candidate_proof = if self.policy.broader_readiness {
                Some(revised_proof(&candidate, &self.scaling, &mut d)?)
            } else {
                None
            };
            if self.basis.update_count() + 1 < self.policy.recovery.max_updates {
                let mut scaled_column = Array1::zeros(column.len());
                for (i, j, value) in scaled_candidate.entries() {
                    if j == position {
                        scaled_column[i] = value;
                    }
                }
                d.raw_solves += 1;
                let check_start = Instant::now();
                let attempt = self
                    .basis
                    .replace_column_checked(position, &scaled_column, |_| {
                        if candidate_proof.is_some() {
                            Ok(())
                        } else {
                            readiness(&candidate, &self.scaling)
                        }
                    });
                d.basis_check_time += check_start.elapsed();
                match attempt {
                    Ok(phases) => {
                        d.kernel += phases;
                        self.original = candidate;
                        self.proof = candidate_proof;
                        return Ok(());
                    }
                    Err(error) => {
                        d.events.push(format!("eta/candidate check: {error}"));
                        d.trigger = Some(RefactorTrigger::ReplacementCheck);
                    }
                }
            } else {
                d.trigger = Some(RefactorTrigger::UpdateLimit);
            }
            d.refactor_attempts = 1;
            let recovery_start = Instant::now();
            let result = (|| {
                if candidate_proof.is_none() {
                    readiness(&candidate, &self.scaling)?;
                }
                let fresh = factor_raw(scaled_candidate, self.policy.checked()?, &mut d)?;
                self.basis = fresh;
                self.original = candidate;
                self.proof = candidate_proof;
                Ok(())
            })();
            d.recovery_time += recovery_start.elapsed();
            result
        })();
        d.total_time = start.elapsed();
        d.accepted = result.is_ok();
        self.last = d.clone();
        match result {
            Ok(()) => Ok(d),
            Err(message) => {
                let error = failure(message, d);
                self.last = (*error.diagnostics).clone();
                Err(error)
            }
        }
    }

    fn attempt(
        &self,
        basis: &Basis<SparseColumns>,
        rhs: &Array1<f64>,
        direction: Direction,
        delta: Option<&Array1<f64>>,
        d: &mut SafeguardDiagnostics,
    ) -> Result<BoundedSolveReport, String> {
        let mut values = raw_solve_with_rhs_rounding(
            basis,
            &self.original,
            &self.scaling,
            rhs,
            direction,
            self.policy.rounded_primary_rhs,
            d,
        )
        .inspect_err(|e| d.events.push(format!("primary failed: {e}")))?;
        d.events.push("primary succeeded".into());
        let mut previous = None;
        loop {
            let m = metrics(&self.original, rhs, &values, direction, d)?;
            // This verification solve is also the next correction if needed.
            // Its accuracy is never assumed by the error enclosure.
            let witness = raw_solve(
                basis,
                &self.original,
                &self.scaling,
                &m.residual,
                direction,
                d,
            );
            let (witness, witness_failed) = match witness {
                Ok(witness) => {
                    d.events.push("witness succeeded".into());
                    (witness, false)
                }
                Err(error) => {
                    d.events.push(format!("witness failed: {error}"));
                    if !self.policy.zero_witness_on_failure {
                        return Err(error);
                    }
                    // assess accepts an arbitrary witness and bounds its full
                    // original-equation defect. Zero avoids transforming a
                    // residual RHS, without dropping any term from that proof.
                    // A failed numerical witness is never used as a correction.
                    d.events.push("using zero witness enclosure".into());
                    (Array1::zeros(rhs.len()), true)
                }
            };
            let check_start = Instant::now();
            if self.policy.rounded_primary_rhs {
                d.events.push(format!(
                    "enclosure candidate values={} witness={} residual={}",
                    vector_bits(&values),
                    vector_bits(&witness),
                    vector_bits(&m.residual)
                ));
            }
            let assessment = if let Some(proof) = &self.proof {
                proof.assess(rhs, &values, &witness, direction, delta)
            } else {
                assess(
                    &self.original,
                    &self.scaling,
                    rhs,
                    &values,
                    &witness,
                    direction,
                    delta,
                )
            };
            d.original_check_time += check_start.elapsed();
            let assessment = assessment.map_err(|e| format!("accuracy enclosure: {e}"))?;
            if self.policy.rounded_primary_rhs {
                let bits = vector_bits(&assessment.absolute_error);
                d.events.push(format!(
                    "enclosure result bounds={bits} relative={:e} backward={:e} supported={}",
                    assessment.relative_error_upper,
                    assessment.backward_upper,
                    assessment.supported
                ));
            }
            d.forward_indicator = Some(assessment.relative_error_upper);
            d.steps.push(SafeguardStep {
                fresh: d.refactor_attempts != 0,
                residual_inf: m.residual_inf,
                backward_error: assessment.backward_upper,
                condition_estimate: f64::NAN,
                forward_indicator: assessment.relative_error_upper,
            });
            if assessment.supported
                && assessment.relative_error_upper <= self.policy.reliability.forward_error_limit
                && assessment.backward_upper <= self.policy.recovery.backward_error_limit
            {
                d.events.push("original enclosure accepted".into());
                return Ok(BoundedSolveReport {
                    values,
                    witness,
                    assessment,
                    diagnostics: SafeguardDiagnostics::default(),
                });
            }
            if witness_failed {
                return Err("zero witness enclosure did not establish the requested bounds".into());
            }
            if m.residual_inf == 0. {
                return Err("computed zero residual did not establish the requested bound".into());
            }
            if previous.is_some_and(|old| m.residual_inf >= old * 0.5) {
                return Err("bounded refinement stagnated".into());
            }
            if d.refinements >= self.policy.reliability.max_refinements {
                return Err("shared bounded correction budget exhausted".into());
            }
            previous = Some(m.residual_inf);
            d.refinements += 1;
            let correction_start = Instant::now();
            values += &witness;
            d.refinement_time += correction_start.elapsed();
            if values.iter().any(|v| !v.is_finite()) {
                return Err("bounded correction overflowed".into());
            }
        }
    }

    /// At most two requested solves and five witness solves (three applied
    /// corrections shared across attempts): seven raw solves, one fresh LU.
    /// Failed requests preserve both actual columns and the prior eta state.
    pub fn solve(
        &mut self,
        rhs: &Array1<f64>,
        direction: Direction,
        delta: Option<&Array1<f64>>,
    ) -> Result<BoundedSolveReport, SafeguardFailure> {
        let start = Instant::now();
        let mut d = SafeguardDiagnostics::default();
        let result = (|| {
            if rhs.len() != self.original.nrows() || rhs.iter().any(|v| !v.is_finite()) {
                return Err("right-hand side must match the basis and be finite".into());
            }
            if delta.is_some_and(|v| {
                v.len() != rhs.len() || v.iter().any(|&x| !x.is_finite() || x < 0.)
            }) {
                return Err("RHS uncertainty must be finite, nonnegative and matching".into());
            }
            d.events.push("initial attempt".into());
            match self.attempt(&self.basis, rhs, direction, delta, &mut d) {
                Ok(answer) => Ok(answer),
                Err(first) => {
                    d.events.push(format!("initial request: {first}"));
                    d.trigger = Some(RefactorTrigger::SolveCheck);
                    d.refactor_attempts = 1;
                    let recovery_start = Instant::now();
                    let retry = (|| {
                        let fresh =
                            factor_raw(self.basis.matrix.clone(), self.policy.checked()?, &mut d)?;
                        d.events.push("fresh attempt".into());
                        let answer = self.attempt(&fresh, rhs, direction, delta, &mut d)?;
                        self.basis = fresh;
                        Ok(answer)
                    })();
                    d.recovery_time += recovery_start.elapsed();
                    retry
                }
            }
        })();
        d.total_time = start.elapsed();
        d.accepted = result.is_ok();
        self.last = d.clone();
        match result {
            Ok(mut answer) => {
                answer.diagnostics = d;
                Ok(answer)
            }
            Err(message) => {
                let error = failure(message, d);
                self.last = (*error.diagnostics).clone();
                Err(error)
            }
        }
    }
}
