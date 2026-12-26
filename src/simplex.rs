use ndarray::{Array1, Array2};

pub mod afiro_prototype;
pub mod basis_probe;
mod products;

#[derive(Debug, PartialEq)]
pub enum SimplexResult {
    Optimal(f64, Array1<f64>),
    Unbounded,
    Infeasible,
}

/// A simple implementation of the Simplex algorithm.
///
/// Minimizes c^T * x
/// subject to A * x <= b, x >= 0
///
/// This implementation uses a standard tableau approach.
/// Note: this solver assumes b >= 0 to ensure that slack variables
/// provide an initial basic feasible solution.
pub struct SimplexSolver {
    tableau: Array2<f64>,
    num_vars: usize,
    num_constraints: usize,
    basis: Vec<usize>,
}

impl SimplexSolver {
    pub fn new(c: Array1<f64>, a: Array2<f64>, b: Array1<f64>) -> Self {
        let num_vars = c.len();
        let num_constraints = b.len();

        // Tableau layout:
        // [ A | I | b ]  <- constraints (num_constraints rows)
        // [ c | 0 | 0 ]  <- objective (1 row)
        // Size: (num_constraints + 1) x (num_vars + num_constraints + 1)

        let mut tableau = Array2::zeros((num_constraints + 1, num_vars + num_constraints + 1));

        // Fill A
        for i in 0..num_constraints {
            for j in 0..num_vars {
                tableau[[i, j]] = a[[i, j]];
            }
        }

        // Fill slack variables (I)
        for i in 0..num_constraints {
            tableau[[i, num_vars + i]] = 1.0;
        }

        // Fill b
        for i in 0..num_constraints {
            tableau[[i, num_vars + num_constraints]] = b[i];
        }

        // Fill objective (minimization: c^T * x)
        for j in 0..num_vars {
            tableau[[num_constraints, j]] = c[j];
        }

        let basis = (num_vars..num_vars + num_constraints).collect();

        SimplexSolver {
            tableau,
            num_vars,
            num_constraints,
            basis,
        }
    }

    pub fn solve(&mut self) -> SimplexResult {
        loop {
            // Find pivot column (most negative value in the objective row)
            let obj_row = self.num_constraints;
            let mut pivot_col = None;
            let mut min_val = -1e-9; // Small epsilon for numerical stability

            for j in 0..(self.num_vars + self.num_constraints) {
                if self.tableau[[obj_row, j]] < min_val {
                    min_val = self.tableau[[obj_row, j]];
                    pivot_col = Some(j);
                }
            }

            let Some(j_pivot) = pivot_col else {
                // No more negative values, optimal solution found
                let optimal_value = -self.tableau[[obj_row, self.num_vars + self.num_constraints]];
                let mut x = Array1::zeros(self.num_vars);
                for (i, &var_idx) in self.basis.iter().enumerate() {
                    if var_idx < self.num_vars {
                        x[var_idx] = self.tableau[[i, self.num_vars + self.num_constraints]];
                    }
                }
                return SimplexResult::Optimal(optimal_value, x);
            };

            // Find pivot row (minimum positive ratio)
            let mut pivot_row = None;
            let mut min_ratio = f64::INFINITY;

            for i in 0..self.num_constraints {
                let a_ij = self.tableau[[i, j_pivot]];
                if a_ij > 1e-9 {
                    let ratio = self.tableau[[i, self.num_vars + self.num_constraints]] / a_ij;
                    if ratio < min_ratio {
                        min_ratio = ratio;
                        pivot_row = Some(i);
                    }
                }
            }

            let Some(i_pivot) = pivot_row else {
                return SimplexResult::Unbounded;
            };

            // Pivot
            self.pivot(i_pivot, j_pivot);
            self.basis[i_pivot] = j_pivot;
        }
    }

    fn pivot(&mut self, row: usize, col: usize) {
        let pivot_val = self.tableau[[row, col]];

        // Normalize pivot row
        for j in 0..self.tableau.ncols() {
            self.tableau[[row, j]] /= pivot_val;
        }

        // Eliminate other rows
        for i in 0..self.tableau.nrows() {
            if i != row {
                let factor = self.tableau[[i, col]];
                for j in 0..self.tableau.ncols() {
                    let val = self.tableau[[row, j]];
                    self.tableau[[i, j]] -= factor * val;
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn test_dual_price_for_free_variable_in_coupled_equality() {
        // X + Y = 1/3 + 2Y/3. The lower bound on Y proves the optimum
        // even though X has no lower bound and 1/3 rounds in binary64.
        let input = "NAME MIX\nROWS\n N COST\n E LINK\nCOLUMNS\n X COST 1 LINK 3\n Y COST 1 LINK 1\nRHS\n R LINK 1\nBOUNDS\n FR B X\nENDATA\n";
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert!((result.objective - 1. / 3.).abs() <= 1e-7);
        assert_eq!(result.prices.len(), 1);
        let price = result.prices[0];
        assert!((price - 1. / 3.).abs() <= 1e-7);
        assert!(3_f64.mul_add(-price, 1.).abs() <= 1e-7);
        assert!((1. - price - 2. / 3.).abs() <= 1e-7);
    }

    #[test]
    fn test_free_variable_keeps_original_row_prices() {
        const TOL: f64 = 1e-7;
        // X is unrestricted. The two rows alone delimit [-3, 5].
        for (cost, objective, prices) in [(1, -3., [1., 0.]), (-1, -5., [0., -1.])] {
            let input = format!(
                "NAME FREE\nROWS\n N COST\n G LOW\n L HIGH\nCOLUMNS\n X LOW 1 HIGH 1\n X COST {cost}\nRHS\n R LOW -3 HIGH 5\nBOUNDS\n FR B X\nENDATA\n"
            );
            let result = afiro_prototype::basis_checks::dual_result(&input).unwrap();
            assert!((result.objective - objective).abs() <= TOL);
            assert_eq!(result.prices.len(), prices.len());
            for (price, expected) in result.prices.iter().zip(prices) {
                assert!((price - expected).abs() <= TOL);
            }
        }
    }

    #[test]
    fn test_signed_variables_with_a_fractional_unbounded_start() {
        // (0, 4/3) + t (1, 1) preserves the equality and decreases -Y.
        let input = "NAME RAY\nROWS\n N COST\n E SUM\nCOLUMNS\n X SUM -3\n Y SUM 3 COST -1\nRHS\n R SUM 4\nBOUNDS\n LO B X -3\n LO B Y -2\nENDATA\n";
        assert_eq!(afiro_prototype::run_mps(input).unwrap_err(), "unbounded");
    }

    #[test]
    fn test_large_negative_lower_bound_preserves_small_rhs_and_price() {
        // A direct shift would round 1 + 1e16 to 1e16 and lose the unit demand.
        let input = "NAME WIDE\nROWS\n N COST\n G NEED\nCOLUMNS\n X NEED 1 COST 1\nRHS\n R NEED 1\nBOUNDS\n LO B X -1e16\nENDATA\n";
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert!((result.objective - 1.).abs() <= 1e-9);
        assert_eq!(result.prices.len(), 1);
        assert!((result.prices[0] - 1.).abs() <= 1e-9);
    }

    #[test]
    fn test_dual_cold_start_charges_tiny_reduced_cost_over_long_step() {
        // A price of zero misses an improvement of one at the cap.
        let input = "NAME LONG\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1 COST -1e-10\nRHS\n R CAP 1e10\nENDATA\n";
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert!((result.objective + 1.).abs() <= 1e-7);
        assert!((result.prices[0] * 1e10 - result.objective).abs() <= 1e-7);
    }

    #[test]
    fn test_dual_cold_start_recovers_prices_without_variable_caps() {
        use afiro_prototype::basis_checks::dual_result;
        // The binding rows give (19/11, 2/11) and (9/5, 1/5).
        // Neither variable has a finite upper bound in either model.
        for (input, objective) in [
            (
                "NAME LOWER\nROWS\n N COST\n G A\n G B\n G C\nCOLUMNS\n X COST 1\n Y COST -2\n X A 2 C 1\n Y A 3 B 3\n Y C -4\nRHS\n R A 4 C 1\nENDATA\n",
                15. / 11.,
            ),
            (
                "NAME UPPER\nROWS\n N COST\n L A\n L B\n L C\nCOLUMNS\n X COST -3\n Y COST 3\n X A 3 B 2\n X C -2\n Y A -2 B -3\n Y C -4\nRHS\n R A 5 B 3\n R C 4\nENDATA\n",
                -24. / 5.,
            ),
        ] {
            let result = dual_result(input).unwrap();
            assert!((result.objective - objective).abs() <= 1e-7);
        }
    }

    #[test]
    fn test_dual_cold_start_checks_all_rows_for_improving_rays() {
        use afiro_prototype::basis_checks::dual_result;
        // (5, 3) + t (4, 3) and (2, 0) + t (1, 0) satisfy both rows
        // for every t >= 0. Their respective cost slopes are -6 and -2.
        for input in [
            "NAME LINK\nROWS\n N COST\n E A\n G B\nCOLUMNS\n X COST -3\n Y COST 2\n X A 3 B 4\n Y A -4 B 4\nRHS\n R A 3 B 6\nENDATA\n",
            "NAME FLOOR\nROWS\n N COST\n G A\n G B\nCOLUMNS\n X COST -2\n Y COST -2\n X A 3 B 2\n Y A -3 B 3\nRHS\n R A 4 B 2\nENDATA\n",
        ] {
            assert_eq!(dual_result(input).err().unwrap(), "unbounded");
        }
    }

    fn cold_start_errors(input: &str) -> [(&'static str, String); 2] {
        use afiro_prototype::basis_checks::dual_result;
        [
            ("primal", afiro_prototype::run_mps(input).unwrap_err()),
            (
                "dual",
                dual_result(input).err().expect("dual returned an optimum"),
            ),
        ]
    }

    #[test]
    fn test_cold_starts_reject_unverified_scaled_points() {
        // The cap is strictly below 1/3, even though multiplying it by
        // three in binary64 rounds to one. Y alone can grow indefinitely.
        let input = "NAME SHORT\nROWS\n N COST\n E A\nCOLUMNS\n X A 3\n Y COST -1\nRHS\n R A 1\nBOUNDS\n UP B X 0.3333333333333333\nENDATA\n";
        for (algorithm, error) in cold_start_errors(input) {
            assert!(
                error == "infeasible" || error.starts_with("numerical failure"),
                "{algorithm}: {error}"
            );
        }
        // A rounded equality alone cannot certify a point beyond the
        // denominator search budget.
        let input =
            "NAME LARGE\nROWS\n N COST\n E A\nCOLUMNS\n X A 131\n Y COST -1\nRHS\n R A 1\nENDATA\n";
        for (algorithm, error) in cold_start_errors(input) {
            assert!(
                error.starts_with("numerical failure"),
                "{algorithm}: {error}"
            );
        }
    }

    #[test]
    fn test_cold_starts_verify_fractional_point_before_unboundedness() {
        use afiro_prototype::basis_checks::dual_result;
        // (0, 1/3) + t (1, 1) is feasible and improves -y. No pair
        // of binary64 numbers has difference exactly 1/3.
        let lp = |bounds| {
            format!(
                "NAME THIRD\nROWS\n N COST\n E LINK\nCOLUMNS\n X LINK -3\n Y LINK 3 COST -1\nRHS\n R LINK 1\n{bounds}ENDATA\n"
            )
        };
        for (algorithm, error) in cold_start_errors(&lp("")) {
            assert_eq!(error, "unbounded", "{algorithm}");
        }
        let bounded = dual_result(&lp("BOUNDS\n UP B Y 1\n")).unwrap();
        assert!((bounded.objective + 1.).abs() <= 1e-7);
    }

    #[test]
    fn test_dual_cold_start_skips_phase_one_for_nonnegative_costs() {
        let input =
            "NAME LP\nROWS\n N COST\n G NEED\nCOLUMNS\n X NEED 1 COST 2\nRHS\n R NEED 3\nENDATA\n";
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert_eq!(result.phase_one, 0);
        assert!(result.phase_two > 0);
        assert!((result.objective - 6.).abs() <= 1e-7);
        assert!((result.prices[0] - 2.).abs() <= 1e-7);
    }

    #[test]
    fn test_dual_cold_start_restores_original_rhs_then_meets_demand() {
        // min -2x + 3y, x <= 4, y >= 2. Phase I must price CAP
        // at -2. With the original RHS, NEED still violates feasibility.
        let input = "NAME LP\nROWS\n N COST\n L CAP\n G NEED\nCOLUMNS\n X CAP 1 COST -2\n Y NEED 1 COST 3\nRHS\n R CAP 4 NEED 2\nENDATA\n";
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert!(result.phase_one > 0 && result.phase_two > 0);
        assert!((result.objective + 2.).abs() <= 1e-7);
        assert!((result.prices[0] + 2.).abs() <= 1e-7);
        assert!((result.prices[1] - 3.).abs() <= 1e-7);
    }

    #[test]
    fn test_dual_cold_start_checks_feasibility_before_reporting_unbounded() {
        use afiro_prototype::basis_checks::dual_result;
        // Y is an improving ray in both LPs, but only the first has a
        // feasible point. The second requires X >= 3 and X <= 2.
        for (rhs, expected) in [(1, "unbounded"), (3, "infeasible")] {
            let input = format!(
                "NAME LP\nROWS\n N COST\n G NEED\n L CAP\nCOLUMNS\n X NEED 1 CAP 1\n Y COST -1\nRHS\n R NEED {rhs} CAP 2\nENDATA\n"
            );
            assert_eq!(dual_result(&input).err().unwrap(), expected);
        }
    }

    #[test]
    fn test_dual_cold_start_verifies_rescaled_ray_and_alternate_point() {
        // The rounded (1/3, 0) fails strict verification, but (1, 2)
        // is feasible and (1, 3) is an improving direction.
        let input = "NAME LP\nROWS\n N COST\n E FIX\nCOLUMNS\n X FIX 3\n Y FIX -1 COST -1\nRHS\n R FIX 1\nENDATA\n";
        assert_eq!(
            afiro_prototype::basis_checks::dual_result(input)
                .err()
                .unwrap(),
            "unbounded"
        );
    }

    #[test]
    fn test_dual_cold_start_refactorizes_in_both_phases() {
        // Ten independent copies require more than one eta chain in
        // each phase. Duplicate caps leave basic slacks at zero.
        let mut rows = String::new();
        let mut cols = String::new();
        let mut rhs = String::new();
        for i in 0..10 {
            rows += &format!(" L C{i}\n L D{i}\n G N{i}\n");
            cols += &format!(" X{i} C{i} 1 D{i} 1\n X{i} COST -2\n Y{i} N{i} 1 COST 3\n");
            rhs += &format!(" R C{i} 4 D{i} 4\n R N{i} 2\n");
        }
        let input = format!("NAME MANY\nROWS\n N COST\n{rows}COLUMNS\n{cols}RHS\n{rhs}ENDATA\n");
        let result = afiro_prototype::basis_checks::dual_result(&input).unwrap();
        assert!((result.objective + 20.).abs() <= 1e-7);
        assert!(result.eta_one > 0 && result.eta_two > 0);
        assert!(result.limit_lu >= 2 && result.verification_lu >= 2);
    }

    #[test]
    fn test_dual_cold_start_verifies_point_with_increasing_basic_variables() {
        // y = 2x and 2x + 4y >= 6. The rounded vertex (0.6, 1.2)
        // cannot prove feasibility. Moving to (1, 2) can.
        let input = "NAME LP\nROWS\n N COST\n G NEED\n E LINK\nCOLUMNS\n X NEED 2 LINK 4\n X COST 1\n Y NEED 4 LINK -2\n Y COST -2\nRHS\n R NEED 6\nENDATA\n";
        assert_eq!(
            afiro_prototype::basis_checks::dual_result(input)
                .err()
                .unwrap(),
            "unbounded"
        );
    }

    #[test]
    fn test_reoptimize_demand_from_retained_basis() {
        use afiro_prototype::basis_checks::warm_result;
        let demand = |n: usize, b: usize| {
            let mut rows = String::new();
            let mut cols = String::new();
            let mut rhs = String::new();
            let mut bounds = String::new();
            for i in 0..n {
                rows += &format!(" G D{i}\n");
                cols += &format!(" X{i} D{i} 1 COST 1\n Y{i} D{i} 1 COST 2\n");
                rhs += &format!(" R D{i} {b}\n");
                bounds += &format!(" UP B X{i} 3\n");
            }
            format!(
                "NAME DEMAND\nROWS\n N COST\n{rows}COLUMNS\n{cols}RHS\n{rhs}BOUNDS\n{bounds}ENDATA\n"
            )
        };
        let (obj, pivots, _) = warm_result(&demand(1, 1), &demand(1, 2)).unwrap();
        assert_eq!(pivots, 0);
        assert!((obj - 2.).abs() < 1e-9);
        let (obj, pivots, limits) = warm_result(&demand(10, 1), &demand(10, 5)).unwrap();
        assert!(pivots > 0 && limits > 0);
        assert!((obj - 70.).abs() < 1e-9);
    }

    #[test]
    fn test_eta_chain_matches_fresh_until_limit_and_after_restart() {
        let columns = [
            array![1., 0.],
            array![0., 1.],
            array![2., 1.],
            array![1., 3.],
        ];
        let limit = basis_probe::RecoveryPolicy::default().max_updates;
        let steps: Vec<_> = (0..=limit)
            .map(|i| (i % 2, [2, 3, 0, 1][i % 4], true))
            .collect();
        let (updates, limits, rejected) =
            afiro_prototype::basis_checks::check_exchanges(&columns, &steps);
        assert_eq!((updates, limits, rejected), (limit, 1, 0));
    }

    #[test]
    fn test_rejected_exchange_recovers_or_keeps_previous_eta_chain() {
        let columns = [
            array![1., 0.],
            array![0., 1.],
            array![0., 2.],
            array![1e-14, 1.],
        ];
        // A singular exchange must preserve the previous eta. The final
        // small relative pivot also fails the eta check but fresh LU works.
        let steps = [(1, 2, true), (0, 1, false), (0, 3, true)];
        let (updates, limits, rejected) =
            afiro_prototype::basis_checks::check_exchanges(&columns, &steps);
        assert_eq!((updates, limits, rejected), (1, 0, 2));
    }

    #[test]
    fn test_eta_solve_retries_once_on_the_same_basic_columns() {
        use afiro_prototype::basis_checks::retry_phase_one;
        // Old LU overflows on the large RHS before the eta can rescale it.
        assert!(retry_phase_one(1.).unwrap());
        assert!(
            retry_phase_one(2e-100)
                .unwrap_err()
                .starts_with("numerical failure")
        );
    }

    fn check_tight_cap(cap: f64, solve: impl Fn(f64) -> Result<(), String>) {
        solve(cap).unwrap();
        let error = solve(cap.next_down()).unwrap_err();
        assert!(
            error == "infeasible" || error.starts_with("numerical failure"),
            "{error}"
        );
    }

    #[test]
    fn test_recover_linked_equalities_without_relaxing_the_cap() {
        // X = 1 - Y rounds up at Y = 0.2. Correcting X must satisfy both
        // TOTAL and CAP. Their exact activities are 1 and 3, respectively.
        let solve = |cap: f64| {
            super::afiro_prototype::run_mps(&format!(
                "\
NAME LINKED
ROWS
 N COST
 E TOTAL
 E FIX
 L CAP
 E ZERO
COLUMNS
 X TOTAL 1 CAP 3
 X COST 1
 Y TOTAL 1 FIX 1
 Y CAP 3
 W ZERO -1
RHS
 R TOTAL 1 FIX 0.2
 R CAP {cap}
ENDATA
"
            ))
        };
        check_tight_cap(3., solve);
    }

    #[test]
    fn test_recover_zero_slack_without_accepting_a_tighter_cap() {
        // The equalities force X = Y = 1. The slack in CAP is exactly
        // zero at 15, but strictly negative one binary64 step below it.
        let solve = |cap: f64| {
            super::afiro_prototype::run_mps(&format!(
                "\
NAME ZERO_SLACK
ROWS
 N COST
 E A
 E B
 L CAP
COLUMNS
 X A 4 B 3
 X CAP 9 COST 1
 Y A 14 B 11
 Y CAP 6 COST 1
RHS
 R A 18 B 14
 R CAP {cap}
ENDATA
"
            ))
        };
        check_tight_cap(15., solve);
    }

    #[test]
    fn test_name_annotation_can_contain_spaces() {
        let input = "\
NAME          BLEND (base model)
ROWS
 N COST
 E FIX
COLUMNS
 X FIX 1 COST 1
RHS
 CONST FIX 2
ENDATA
";
        super::afiro_prototype::run_mps(input).unwrap();
    }

    #[test]
    fn test_repeated_objective_entries_preserve_costs_across_rhs_changes() {
        use afiro_prototype::basis_checks::{dual_result, warm_result};
        // The interleaved entries sum to -X - 2Y. At capacity b the
        // optimum is (0, b), even when the small terms arrive first.
        let initial = "NAME MIX\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1 COST 1e16\n Y CAP 1 COST -2\n X COST -1\n Y COST 1e17\n X COST -1e16\n Y COST -1e17\nRHS\n R CAP 1\nENDATA\n";
        let changed = "NAME MIX\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1 COST -1\n Y CAP 1 COST -2\nRHS\n R CAP 3\nENDATA\n";
        assert!((dual_result(initial).unwrap().objective + 2.).abs() <= 1e-7);
        let (objective, _, _) = warm_result(initial, changed).unwrap();
        assert!((objective + 6.).abs() <= 1e-7);
    }

    #[test]
    fn test_rounded_row_coefficient_cannot_prove_infeasibility() {
        // Rounding 1e16 - 1 before cancellation would leave a zero
        // coefficient and falsely exclude the feasible point X = 1.
        let input = "NAME CANCEL\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1e16\n X CAP -1\n X CAP -1e16 COST 1\nRHS\n R CAP -1\nENDATA\n";
        afiro_prototype::run_mps(input).unwrap();
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert!((result.objective - 1.).abs() <= 1e-7);
    }

    #[test]
    fn test_row_cancellation_avoids_intermediate_overflow() {
        // The large terms cancel exactly, leaving -X <= -1.
        let input = "NAME CANCEL\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1e308 CAP 1e308\n X CAP -1 COST 1\n X CAP -1e308 CAP -1e308\nRHS\n R CAP -1\nENDATA\n";
        afiro_prototype::run_mps(input).unwrap();
        let result = afiro_prototype::basis_checks::dual_result(input).unwrap();
        assert!((result.objective - 1.).abs() <= 1e-7);
    }

    #[test]
    fn test_large_product_cancellation_preserves_fixed_row_residual() {
        // The large terms cancel. The RHS equals the rounded product of
        // the two binary64 tenths, but the exact product is smaller.
        let input = "\
NAME RESIDUAL
ROWS
 N COST
 E FIX
COLUMNS
 A FIX 1e154
 B FIX 1e154
 C FIX -1e154
 D FIX -1e154
 E FIX 0.1 COST 1
RHS
 R FIX 0.010000000000000002
BOUNDS
 FX V A 1e154
 FX V B 1e154
 FX V C 1e154
 FX V D 1e154
 FX V E 0.1
ENDATA
";
        for (algorithm, error) in cold_start_errors(input) {
            assert_eq!(error, "infeasible", "{algorithm}");
        }
    }

    #[test]
    fn test_overflowing_products_preserve_fixed_row_residual() {
        // The products have different factors but exactly opposite values.
        // The remaining product of the binary64 tenths is below the RHS.
        let input = "\
NAME RESIDUAL
ROWS
 N COST
 E FIX
COLUMNS
 A FIX 1e155
 B FIX -2e155
 C FIX 0.1 COST 1
RHS
 R FIX 0.010000000000000002
BOUNDS
 FX V A 1e155
 FX V B 5e154
 FX V C 0.1
ENDATA
";
        for (algorithm, error) in cold_start_errors(input) {
            assert_eq!(error, "infeasible", "{algorithm}");
        }
    }

    #[test]
    fn test_overflowing_products_do_not_hide_a_low_bit() {
        // (M+d)(M-d) + M² - 2M² = -d². Rounding the scaled products
        // before summing would yield zero and certify a false objective.
        let m = 2_f64.powi(520);
        let d = 2_f64.powi(468);
        let input = format!(
            "NAME LOWBIT\nROWS\n N COST\n G FLOOR\nCOLUMNS\n \
             A COST {:e}\n B COST {m:e}\n C COST {:e}\n X COST 1 FLOOR 1\n\
             RHS\n R FLOOR 1\nBOUNDS\n FX V A {:e}\n FX V B {m:e}\n FX V C {m:e}\nENDATA\n",
            m + d,
            -2. * m,
            m - d,
        );
        for (algorithm, error) in cold_start_errors(&input) {
            assert!(
                error.starts_with("numerical failure"),
                "{algorithm}: {error}"
            );
        }
    }

    #[test]
    fn test_overflowed_row_coefficient_cannot_prove_infeasibility() {
        // X = 1e-310 gives activity near 0.02, but adding the two
        // coefficients first overflows before the bound is applied.
        let input = "NAME LARGE\nROWS\n N COST\n L CAP\nCOLUMNS\n X CAP 1e308\n X CAP 1e308 COST 1\nRHS\n R CAP 1\nBOUNDS\n LO V X 1e-310\nENDATA\n";
        for (algorithm, error) in cold_start_errors(input) {
            assert!(
                error.starts_with("numerical failure"),
                "{algorithm}: {error}"
            );
        }
    }

    #[test]
    fn test_fixed_and_nonnegative_terms_exceed_row_limit() {
        // A = 1 and B,C >= 0 force A + B + C >= 1 in every feasible point.
        let input = "NAME LOAD\nROWS\n N COST\n L LIMIT\nCOLUMNS\n A LIMIT 1\n B LIMIT 1 COST 1\n C LIMIT 1\nRHS\n R LIMIT 0.9\nBOUNDS\n FX V A 1\n UP V B 1\n UP V C 1\nENDATA\n";
        for (algorithm, error) in cold_start_errors(input) {
            assert_eq!(error, "infeasible", "{algorithm}");
        }
    }

    #[test]
    fn test_fixed_value_below_a_lower_row_proves_infeasibility() {
        // Even a contradiction smaller than the feasibility tolerance
        // excludes every point when X is fixed at zero.
        let input = "\
NAME FIXED_CONFLICT
ROWS
 N COST
 G FLOOR
COLUMNS
 X FLOOR 1 COST 1
RHS
 CONST FLOOR 1e-10
BOUNDS
 FX LIMIT X 0
ENDATA
";
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "infeasible"
        );
    }

    #[test]
    fn test_rounding_cannot_hide_a_violated_variable_upper_bound() {
        // Y = 1e7 + 1e-10 rounds to its cap. The rounded point cannot
        // establish feasibility, and the solver has no verified contradiction.
        let input = "\
NAME ROUNDED_BOUND
ROWS
 N COST
 E FIX
 E OFFSET
COLUMNS
 X FIX 2 OFFSET -1
 X COST 1
 Y OFFSET 1
RHS
 CONST FIX 2e7 OFFSET 1e-10
BOUNDS
 UP LIMIT Y 1e7
ENDATA
";
        let error = super::afiro_prototype::run_mps(input).unwrap_err();
        assert!(error.starts_with("numerical failure"), "{error}");
    }

    #[test]
    fn test_tied_columns_with_an_indirect_bound_terminate() {
        // X and Y have the same cost and share the cap 1/21. The
        // rounded value of Z cannot satisfy 3Z = 1 exactly.
        let input = "\
NAME INDIRECT_TIE
ROWS
 N COST
 L CAP
 E FIX
COLUMNS
 X CAP 7 COST -61
 Y CAP 7 COST -61
 Z CAP -1 FIX 3
RHS
 CONST CAP 0 FIX 1
ENDATA
";
        super::afiro_prototype::run_mps(input).unwrap();
    }

    #[test]
    fn test_lower_row_cannot_cap_a_small_improving_objective() {
        // The tight point X = 1/3 rounds. X = 1 is an exact start for
        // the improving ray, even though its cost per unit is tiny.
        let input = "\
NAME LOWER_RAY
ROWS
 N COST
 G FLOOR
COLUMNS
 X FLOOR 3 COST -5e-10
RHS
 CONST FLOOR 1
ENDATA
";
        assert_eq!(
            afiro_prototype::basis_checks::dual_result(input)
                .err()
                .unwrap(),
            "unbounded"
        );
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "unbounded"
        );
    }

    #[test]
    fn test_signed_inequalities_with_fractional_infeasibility_certificate() {
        // 2*(X - 3Y) + 3*(-4X + 2Y) >= -2 + 9 contradicts X >= 0.
        // The Phase I price on the first row rounds when expressed as 2/3.
        let input = "NAME CONFLICT\nROWS\n N COST\n G A\n G B\nCOLUMNS\n X A 1 B -4\n Y A -3 B 2\nRHS\n R A -1 B 3\nENDATA\n";
        assert_eq!(afiro_prototype::run_mps(input).unwrap_err(), "infeasible");
    }

    #[test]
    fn test_negative_rhs_equality_conflicts_with_upper_row() {
        // X = Y + 2 forces X >= 2, while CAP requires X <= 1.
        let input = "\
NAME SIGNED_CONFLICT
ROWS
 N COST
 E OFFSET
 L CAP
COLUMNS
 X OFFSET -1 CAP 1
 Y OFFSET 1 COST -1
RHS
 CONST OFFSET -2 CAP 1
ENDATA
";
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "infeasible"
        );
    }

    #[test]
    fn test_unbounded_ray_from_a_recovered_feasible_point() {
        // (1, 48.5) + t (1, 49) preserves the equality and decreases -Y.
        // The initial X = 0.5 / 49 cannot be represented exactly.
        let input = "\
NAME RECOVER
ROWS
 N COST
 E FIX
COLUMNS
 X FIX 49
 Y FIX -1 COST -1
RHS
 CONST FIX 0.5
ENDATA
";
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "unbounded"
        );
    }

    #[test]
    fn test_recover_unbounded_start_with_coupled_fractional_values() {
        // Fixing Z = 2 gives X = 2/5, which rounds. Fixing X = 1 gives
        // the exact point (X, Y, Z) = (1, 2, 5) and ray (1, 3, 5).
        let input = "\
NAME COUPLED_START
ROWS
 N COST
 E SCALE
 E FIX
COLUMNS
 Z SCALE 1
 X FIX 3 SCALE -5
 Y FIX -1 COST -1
RHS
 CONST FIX 1
ENDATA
";
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "unbounded"
        );
    }

    #[test]
    fn test_unbounded_ray_without_an_exact_unit_normalization() {
        // (3, 7) or (3, 5) works, but neither unit normalization is exact.
        // The last row is the second row divided by eight.
        for (a, b) in [(7., 3.), (5., 3.), (0.625, 0.375)] {
            let input = format!(
                "\
NAME NONUNIT
ROWS
 N COST
 E FIX
COLUMNS
 X FIX {a}
 Y FIX -{b} COST -1
RHS
 CONST FIX 0
ENDATA
"
            );
            assert_eq!(
                super::afiro_prototype::run_mps(&input).unwrap_err(),
                "unbounded",
                "{a} X - {b} Y = 0"
            );
        }
    }

    #[test]
    fn test_unbounded_ray_preserves_coupled_equalities() {
        // (1, 1, 0) + t (1, 1, 1) preserves both rows and decreases -Z.
        let input = "\
NAME COUPLED_ROWS
ROWS
 N COST
 E BALANCE
 E OFFSET
COLUMNS
 X BALANCE 1
 Y BALANCE 1 OFFSET 1
 Z BALANCE -2 OFFSET -1
 Z COST -1
RHS
 CONST BALANCE 2 OFFSET 1
ENDATA
";
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "unbounded"
        );
    }

    #[test]
    fn test_unbounded_ray_preserves_equality() {
        // Starting at (1, 0), increasing both variables preserves X - Y = 1.
        let input = "\
NAME COUPLED
ROWS
 N COST
 E FIX
COLUMNS
 X FIX 1 COST 1
 Y FIX -1 COST -2
RHS
 CONST FIX 1
ENDATA
";
        assert_eq!(
            super::afiro_prototype::run_mps(input).unwrap_err(),
            "unbounded"
        );
    }

    #[test]
    fn test_unbounded_ray_requires_a_feasible_point() {
        // Y is unrestricted above, but -X = 1e-10 has no nonnegative solution.
        // A tolerance-sized artificial variable cannot certify unboundedness.
        let input = "\
NAME NO_POINT
ROWS
 N COST
 E FIX
COLUMNS
 X FIX -1
 Y COST -1
RHS
 CONST FIX 1e-10
ENDATA
";
        let error = super::afiro_prototype::run_mps(input).unwrap_err();
        assert!(
            error == "infeasible" || error.starts_with("numerical failure"),
            "{error}"
        );
    }

    #[test]
    fn test_nearly_parallel_equalities_with_an_unreliable_pivot() {
        // Subtracting A from B gives 2^-41 Y = 1. This is feasible, but
        // the pivot is too small relative to the unit change in X.
        let input = format!(
            "\
NAME TINY_DIFFERENCE
ROWS
 N COST
 E A
 E B
COLUMNS
 X A 1 B 1
 X COST 1
 Y A -1 B {}
RHS
 CONST A 1 B 2
ENDATA
",
            -1. + 2_f64.powi(-41)
        );
        let error = super::afiro_prototype::run_mps(&input).unwrap_err();
        assert!(error.starts_with("numerical failure"), "{error}");
    }

    #[test]
    fn test_rounded_ratio_tie_does_not_hide_a_tiny_blocker() {
        // 1 / 1e-13 rounds to 1e13, but the binary64 coefficient times
        // 1e13 exceeds one. Choosing CAP would overstate the improvement.
        let input = "\
NAME ROUNDED_TIE
ROWS
 N COST
 L CAP
 L TIGHT
COLUMNS
 X CAP 1 COST -1
 X TIGHT 1e-13
RHS
 CONST CAP 1e13 TIGHT 1
ENDATA
";
        assert!(
            super::afiro_prototype::run_mps(input)
                .unwrap_err()
                .starts_with("numerical failure")
        );
    }

    #[test]
    fn test_ordered_equilibrated_certificate_maps_both_directions() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::ordering_equilibration::{
            Budget, certify,
        };
        use basis_probe::storage::SparseColumns;
        use ndarray::array;
        // Independent exact answers: A=[[0,8],[1/2,0]], x=[1,2].
        let a = SparseColumns::from_csc(2, &[0, 1, 2], &[1, 0], &[0.5, 8.]).unwrap();
        for (direction, rhs) in [
            (Direction::Normal, array![16., 0.5]),
            (Direction::Transpose, array![1., 8.]),
        ] {
            let mut budget = Budget::new(&a).unwrap();
            let proposal = certify(
                &a,
                &rhs,
                &array![1., 2.],
                direction,
                (1e-10, 1e-12),
                1,
                &mut budget,
            )
            .unwrap();
            assert_eq!(proposal.permutation, vec![1, 0]);
            assert!(proposal.certificate.supported);
            assert!(proposal.certificate.absolute < 1e-10);
        }
    }

    #[test]
    fn test_ordered_equilibrated_certificate_preserves_failed_request_budgets() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::ordering_equilibration::{
            Budget, certify,
        };
        use basis_probe::storage::SparseColumns;
        use ndarray::array;
        let a = SparseColumns::from_csc(2, &[0, 1, 2], &[0, 0], &[1., 2.]).unwrap();
        let mut budget = Budget::new(&a).unwrap();
        // Both a failed energy proof and a failed bijection spend a proposal.
        for index in 0..2 {
            assert!(
                certify(
                    &a,
                    &array![1., 0.],
                    &array![1., 0.],
                    Direction::Normal,
                    (1e-10, 1e-12),
                    index,
                    &mut budget
                )
                .is_err()
            );
            assert_eq!(budget.attempts, index + 1);
        }
        let spent = budget.terms;
        assert!(
            certify(
                &a,
                &array![1., 0.],
                &array![1., 0.],
                Direction::Normal,
                (1e-10, 1e-12),
                0,
                &mut budget
            )
            .is_err()
        );
        assert_eq!(budget.terms, spent);
        for limit in 0..3 {
            let mut budget = Budget::new(&a).unwrap();
            match limit {
                0 => budget.term_limit = 0,
                1 => budget.fill_limit = 0,
                _ => budget.heap_limit = 0,
            };
            assert!(
                certify(
                    &a,
                    &array![1., 0.],
                    &array![1., 0.],
                    Direction::Normal,
                    (1e-10, 1e-12),
                    0,
                    &mut budget
                )
                .is_err()
            );
            assert_eq!(budget.attempts, 0, "refuse before allocation");
        }
    }

    #[test]
    fn test_ordered_equilibrated_certificate_refuses_loss_and_wrong_direction() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::ordering_equilibration::{
            Budget, certify,
        };
        use basis_probe::storage::SparseColumns;
        use ndarray::array;
        let lossy =
            SparseColumns::from_csc(2, &[0, 1, 3], &[0, 0, 1], &[2., f64::from_bits(1), 1.])
                .unwrap();
        let mut budget = Budget::new(&lossy).unwrap();
        assert!(
            certify(
                &lossy,
                &array![0., 0.],
                &array![0., 0.],
                Direction::Normal,
                (1e-10, 1e-12),
                0,
                &mut budget
            )
            .err()
            .unwrap()
            .contains("lossy")
        );
        let a = SparseColumns::from_csc(2, &[0, 1, 2], &[1, 0], &[0.5, 8.]).unwrap();
        let mut budget = Budget::new(&a).unwrap();
        let wrong = certify(
            &a,
            &array![16., 0.5],
            &array![1., 2.],
            Direction::Transpose,
            (1e-10, 1e-12),
            1,
            &mut budget,
        )
        .unwrap();
        assert!(!wrong.certificate.supported);
        let zero = certify(
            &a,
            &array![0., 0.],
            &array![0., 0.],
            Direction::Transpose,
            (0., 0.),
            1,
            &mut budget,
        )
        .unwrap();
        assert!(zero.certificate.supported);
        assert_eq!(zero.certificate.absolute, 0.);
    }
    #[test]
    fn test_energy_certification_charges_invalid_vector_validation() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::dependency_controlled::{
            Work, certify,
        };
        let input = crate::readiness_probe::equations(&array![[2., 0.], [0., 1.]])
            .input()
            .unwrap();
        let mut work = Work::default();
        assert!(
            certify(
                &input,
                &array![1., f64::NAN],
                &array![1., 1.],
                Direction::Normal,
                (1e-10, 1e-12),
                &mut work
            )
            .is_err()
        );
        assert!(work.terms > 0 && work.terms <= work.term_limit);
        assert_eq!(work.fill, 0);
        assert_eq!(work.heap_peak, 0);
    }

    #[test]
    fn test_energy_certification_preserves_supplied_direction_and_tight_limits() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::dependency_controlled::{
            Work, certify,
        };
        let input = crate::readiness_probe::equations(&array![[2., 1.], [-1., 1.]])
            .input()
            .unwrap();
        // Hand-checked exact solution is [1,2], with unequal positive diagonals.
        for (direction, rhs) in [
            (Direction::Normal, array![4., 1.]),
            (Direction::Transpose, array![0., 3.]),
        ] {
            let mut work = Work::default();
            assert!(
                certify(
                    &input,
                    &rhs,
                    &array![1., 2.],
                    direction,
                    (1e-10, 1e-12),
                    &mut work
                )
                .unwrap()
                .supported
            );
            assert_eq!(work.alpha, 1.);
            assert!(work.terms <= work.term_limit && work.heap_peak <= work.heap_limit);
            assert!(
                !certify(
                    &input,
                    &rhs,
                    &array![1.000001, 2.],
                    direction,
                    (1e-10, 1e-12),
                    &mut work
                )
                .unwrap()
                .supported
            );
            let thirds = crate::readiness_probe::equations(&array![[3.]])
                .input()
                .unwrap();
            assert!(
                !certify(
                    &thirds,
                    &array![1.],
                    &array![1. / 3.],
                    direction,
                    (0., 0.),
                    &mut work
                )
                .unwrap()
                .supported
            );
            assert!(
                certify(
                    &input,
                    &array![0., 0.],
                    &array![0., 0.],
                    direction,
                    (0., 0.),
                    &mut work
                )
                .unwrap()
                .supported
            );
        }
    }

    #[test]
    fn test_energy_certification_refuses_nonpositive_margin_and_keeps_failed_work() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::dependency_controlled::{
            Work, certify,
        };
        // Nonsingular, but the symmetric part cannot prove an energy bound.
        let input = crate::readiness_probe::equations(&array![[0.125, 1.], [-2., 0.125]])
            .input()
            .unwrap();
        let mut work = Work::default();
        assert!(
            certify(
                &input,
                &array![1., 1.],
                &array![1., 1.],
                Direction::Normal,
                (1e-10, 1e-12),
                &mut work
            )
            .is_err()
        );
        assert!(!work.complete && work.terms > 0 && work.fill == 4);
        assert!(work.terms <= work.term_limit && work.heap_peak <= work.heap_limit);
    }

    #[test]
    fn test_connected_signed_fresh_request_zero_tight_and_inaccurate_controls() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::{Work, certify};
        let matrix = crate::readiness_probe::equations(&array![[1., 1.], [-1., 1.]])
            .input()
            .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let mut work = Work::default();
            assert!(
                certify(
                    &matrix,
                    &array![0., 0.],
                    &array![0., 0.],
                    direction,
                    0.,
                    0.,
                    &mut work
                )
                .unwrap()
                .supported
            );
            let matrix = crate::readiness_probe::equations(&array![[3.]])
                .input()
                .unwrap();
            assert!(
                !certify(
                    &matrix,
                    &array![1.],
                    &array![1. / 3.],
                    direction,
                    0.,
                    0.,
                    &mut work
                )
                .unwrap()
                .supported
            );
            let e = 2_f64.powi(-48);
            let matrix = crate::readiness_probe::equations(&array![[1., -1.], [-1., 1. + e]])
                .input()
                .unwrap();
            let result = certify(
                &matrix,
                &array![0., e],
                &array![1.000001, 1.000001],
                direction,
                1e-10,
                1e-12,
                &mut work,
            );
            assert!(!result.is_ok_and(|c| c.supported));
            let matrix = crate::readiness_probe::equations(&array![[0.]])
                .input()
                .unwrap();
            assert!(
                certify(
                    &matrix,
                    &array![0.],
                    &array![0.],
                    direction,
                    0.,
                    0.,
                    &mut work
                )
                .is_err()
            );
        }
    }

    #[test]
    fn test_connected_signed_fresh_request_fill_refusal_keeps_budget() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::{Work, certify};
        let n = 128;
        let a = Array2::from_shape_fn((n, n), |(i, j)| {
            if i == 0 && j == 0 {
                128.
            } else if i == j {
                4.
            } else if i == 0 || j == 0 {
                1.
            } else {
                0.
            }
        });
        let matrix = crate::readiness_probe::equations(&a).input().unwrap();
        let x = Array1::ones(n);
        let rhs = a.dot(&x);
        let mut work = Work::default();
        let result = certify(
            &matrix,
            &rhs,
            &x,
            Direction::Normal,
            1e-10,
            1e-12,
            &mut work,
        );
        assert_eq!(result.err().as_deref(), Some("interval proof fill limit"));
        assert_eq!(work.fill_peak, work.fill_limit);
        assert!(!work.complete);
        assert!(work.terms <= work.term_limit);
        assert!(work.heap_peak <= 24 * work.fill_limit + 96 * n);
    }

    #[test]
    fn test_connected_signed_fresh_request_original_error_enclosure() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::connected_signed::{Work, certify};
        let n = 96;
        let a = Array2::from_shape_fn((n, n), |(i, j)| {
            if i == j {
                0.125
            } else if j == i + 1 {
                1.
            } else if i == j + 1 {
                -1.
            } else {
                0.
            }
        });
        let matrix = crate::readiness_probe::equations(&a).input().unwrap();
        let x = Array1::ones(n);
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = match direction {
                Direction::Normal => a.dot(&x),
                Direction::Transpose => a.t().dot(&x),
            };
            let mut work = Work::default();
            let certificate =
                certify(&matrix, &rhs, &x, direction, 1e-10, 1e-12, &mut work).unwrap();
            assert!(certificate.supported);
            assert!(work.complete);
            assert!(work.error.iter().all(|v| v.0 <= 0. && v.1 >= 0.));
            assert!(work.fill_peak <= work.fill_limit && work.terms <= work.term_limit);
        }
    }

    #[test]
    fn test_sparse_signed_fresh_request_refuses_fill_before_proposal() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::sparse_signed::{Work, certify};
        let a = Array2::from_shape_fn((65, 65), |(i, j)| {
            if i == j {
                0.125
            } else if j == i + 1 {
                1.
            } else if i == j + 1 {
                -1.
            } else {
                0.
            }
        });
        let input = crate::readiness_probe::equations(&a).input().unwrap();
        let mut work = Work::default();
        assert!(
            certify(
                &input,
                &Array1::ones(65),
                &Array1::ones(65),
                Direction::Normal,
                1e-10,
                1e-12,
                &mut work
            )
            .is_err()
        );
        assert!(work.inverse.is_none());
        assert_eq!(work.proposal_terms, 0);
        assert_eq!(work.check_terms, 0);
    }

    #[test]
    fn test_sparse_signed_fresh_request_zero_and_tight_limits() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::sparse_signed::{Work, certify};
        for direction in [Direction::Normal, Direction::Transpose] {
            let input = crate::readiness_probe::equations(&array![[1., 1.], [-1., 1.]])
                .input()
                .unwrap();
            let zero = array![0., 0.];
            let a = certify(
                &input,
                &zero,
                &zero,
                direction,
                0.,
                0.,
                &mut Work::default(),
            )
            .unwrap();
            assert!(a.supported);
            assert_eq!(a.absolute, 0.);
            let input = crate::readiness_probe::equations(&array![[3.]])
                .input()
                .unwrap();
            let a = certify(
                &input,
                &array![1.],
                &array![1. / 3.],
                direction,
                0.,
                0.,
                &mut Work::default(),
            )
            .unwrap();
            assert!(!a.supported);
            assert!(a.absolute > 0.);
        }
    }

    #[test]
    fn test_sparse_signed_fresh_request_above_dimension_64() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::sparse_signed::{Work, certify};
        let n = 128;
        let a = Array2::from_shape_fn((n, n), |(i, j)| {
            if i == j {
                1.
            } else if i / 2 == j / 2 {
                if i % 2 == 0 { 1. } else { -1. }
            } else {
                0.
            }
        });
        let input = crate::readiness_probe::equations(&a).input().unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let x = Array1::ones(n);
            let rhs = match direction {
                Direction::Normal => a.dot(&x),
                Direction::Transpose => a.t().dot(&x),
            };
            let mut work = Work::default();
            assert!(
                certify(&input, &rhs, &x, direction, 1e-10, 1e-12, &mut work)
                    .unwrap()
                    .supported
            );
            assert!(work.entries <= 32 * n);
            assert!(work.check_terms <= 32 * input.entries().count());
        }
    }
    #[test]
    fn test_signed_fresh_request_refuses_inaccurate_and_tight_answers() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::signed_accuracy::{SignedWork, certify};
        for direction in [Direction::Normal, Direction::Transpose] {
            let mut work = SignedWork::default();
            let result = certify(
                &array![[3.]],
                &array![1.],
                &array![1. / 3.],
                direction,
                0.,
                0.,
                &mut work,
            )
            .unwrap();
            assert!(!result.supported);
            let mut work = SignedWork::default();
            let result = certify(
                &array![[1., 1.], [-1., 1.]],
                &array![3., 1.],
                &array![1.01, 2.],
                direction,
                1e-10,
                1e-12,
                &mut work,
            )
            .unwrap();
            assert!(!result.supported);
            for matrix in [array![[1., 1.], [1., 1.]], array![[f64::NAN, 0.], [0., 1.]]] {
                let mut work = SignedWork::default();
                assert!(
                    certify(
                        &matrix,
                        &array![1., 1.],
                        &array![1., 1.],
                        direction,
                        1e-10,
                        1e-12,
                        &mut work
                    )
                    .is_err()
                );
                assert!(work.products <= 24 && work.checks <= 1);
            }
        }
    }

    #[test]
    fn test_signed_fresh_request_never_accepts_inaccurate_small_residual() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::signed_accuracy::{SignedWork, certify};
        let a = array![[1., -1.], [-1., 1. + 2_f64.powi(-48)]];
        let rhs = array![0., 2_f64.powi(-48)];
        let inaccurate = array![1.000001, 1.000001];
        // The exact supplied-system solution is [1,1]. The candidate has a
        // tiny residual but a forward error about 1e-6 in both directions.
        for direction in [Direction::Normal, Direction::Transpose] {
            let mut work = SignedWork::default();
            let result = certify(&a, &rhs, &inaccurate, direction, 1e-10, 1e-12, &mut work);
            assert!(result.is_err() || !result.unwrap().supported);
        }
    }

    #[test]
    fn test_signed_fresh_request_certifies_cancellation_in_both_directions() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
        use basis_probe::scaling::safeguards::signed_accuracy::{SignedWork, certify};
        let a = array![[1., 1.], [-1., 1.]];
        for (direction, rhs) in [
            (Direction::Normal, array![3., 1.]),
            (Direction::Transpose, array![-1., 3.]),
        ] {
            let trial = fresh_trial(
                crate::readiness_probe::equations(&a).input().unwrap(),
                Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
                &rhs,
                direction,
                3,
                None,
            );
            assert!(trial.assessment.is_err());
            let candidate = trial.refinement.candidate.as_ref().unwrap();
            assert_eq!(candidate, &array![1., 2.]);
            assert!(trial.refinement.diagnostics.raw_solves <= 6);
            assert!(trial.refinement.diagnostics.refinements <= 3);
            assert!(trial.refinement.diagnostics.refactor_attempts <= 1);
            let mut work = SignedWork::default();
            let proof = certify(&a, &rhs, candidate, direction, 1e-10, 1e-12, &mut work).unwrap();
            assert!(proof.supported);
            assert!(proof.relative <= 1e-10);
            assert!(work.products <= 24 && work.checks == 1);
        }
    }
    use super::*;
    use ndarray::array;

    fn sparse_test_basis(matrix: &Array2<f64>) -> basis_probe::storage::SparseColumns {
        let mut offsets = vec![0];
        let mut rows = Vec::new();
        let mut values = Vec::new();
        for column in matrix.columns() {
            for (i, &value) in column.iter().enumerate() {
                if value != 0. {
                    rows.push(i);
                    values.push(value);
                }
            }
            offsets.push(rows.len());
        }
        basis_probe::storage::SparseColumns::from_csc(matrix.nrows(), &offsets, &rows, &values)
            .unwrap()
    }

    #[test]
    fn test_foundation_storage_observations_follow_accepted_sparse_basis() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        let original = SparseColumns::from_csc(2, &[0, 1, 2], &[0, 1], &[4., 3.]).unwrap();
        let mut basis = SafeguardedBasis::factor(
            original,
            Scaling::new(array![0.5, 2.], array![2., 0.5]).unwrap(),
            SafeguardPolicy::default(),
        )
        .unwrap();
        let initial = basis.storage_stats();
        assert_eq!(initial.original.nonzeros, 2);
        assert_eq!(initial.scaled.nonzeros, 2);
        assert_eq!(initial.scaled.eta_entries, 0);
        basis
            .replace_sparse_column(0, &[0, 1], &[5., 0.25])
            .unwrap();
        let updated = basis.storage_stats();
        assert_eq!(updated.original.nonzeros, 3);
        assert_eq!(updated.scaled.nonzeros, 3);
        assert_eq!(updated.original.eta_entries, 0);
        assert_eq!(updated.scaled.eta_entries, 2);
        assert!(basis.replace_sparse_column(1, &[], &[]).is_err());
        let retained = basis.storage_stats();
        assert_eq!(retained.original.nonzeros, 3);
        assert_eq!(retained.scaled.nonzeros, 3);
        assert_eq!(retained.scaled.eta_entries, 2);
    }

    #[test]
    fn test_safeguarded_sparse_original_requests_use_bounded_checks() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let original =
                SparseColumns::from_csc(3, &[0, 1, 3, 5], &[2, 0, 2, 1, 2], &[4., 2., 5., 3., 6.])
                    .unwrap();
            let mut basis = SafeguardedBasis::factor(
                original,
                Scaling::new(array![0.5, 2., 0.25], array![4., 0.5, 2.]).unwrap(),
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            let initial = basis.last_diagnostics();
            assert_eq!(initial.lu_factorizations, 1);
            assert_eq!(
                initial.exhaustive_solves,
                if mode == CheckMode::Exhaustive { 6 } else { 0 }
            );
            if mode == CheckMode::Operational {
                assert!(
                    initial.raw_solves
                        <= basis_probe::scaling::safeguards::OPERATIONAL_FACTOR_SOLVES
                );
            }
            for (direction, rhs) in [
                (Direction::Normal, array![-4., 9., 12.]),
                (Direction::Transpose, array![12., 17., 12.]),
            ] {
                let report = basis.solve(&rhs, direction).unwrap();
                assert!(
                    (&report.values - &array![1., -2., 3.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
                assert!(report.backward_error <= 1e-12);
                assert!(report.forward_indicator <= 1e-10);
                assert_eq!(report.diagnostics.refactor_attempts, 0);
                assert_eq!(report.diagnostics.raw_solves, 1);
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_replacements_validate_before_acceptance() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveryPolicy};
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let original = SparseColumns::from_csc(2, &[0, 1, 2], &[0, 1], &[1., 1.]).unwrap();
            let mut basis = SafeguardedBasis::factor(
                original,
                Scaling::new(array![0.5, 2.], array![2., 0.5]).unwrap(),
                SafeguardPolicy {
                    mode,
                    recovery: RecoveryPolicy {
                        max_updates: 2,
                        ..RecoveryPolicy::default()
                    },
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            // This eta has a usable pivot but fails candidate conditioning.
            let rejected = basis.replace_sparse_column(0, &[0], &[1e7]).err().unwrap();
            assert_eq!(rejected.diagnostics.refactor_attempts, 1);
            assert_eq!(basis.update_count(), 0);
            for direction in [Direction::Normal, Direction::Transpose] {
                let report = basis.solve(&array![2., -1.], direction).unwrap();
                assert!(
                    (&report.values - &array![2., -1.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
            basis.replace_sparse_column(0, &[0, 1], &[2., 1.]).unwrap();
            assert_eq!(basis.update_count(), 1);
            basis.replace_sparse_column(1, &[0, 1], &[1., 3.]).unwrap();
            assert_eq!(basis.update_count(), 0);
            assert_eq!(basis.last_diagnostics().refactor_attempts, 1);
            assert!(basis.replace_sparse_column(1, &[0, 1], &[2., 1.]).is_err());
            for (direction, rhs) in [
                (Direction::Normal, array![0., -5.]),
                (Direction::Transpose, array![0., -5.]),
            ] {
                let report = basis.solve(&rhs, direction).unwrap();
                assert!(
                    (&report.values - &array![1., -2.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_refines_requested_original_equations() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let original =
                SparseColumns::from_csc(2, &[0, 2, 4], &[0, 1, 0, 1], &[1., 1., 1., 1.00001])
                    .unwrap();
            let mut basis = SafeguardedBasis::factor(
                original,
                Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                let report = basis.solve(&array![2., 2.00001], direction).unwrap();
                assert!(report.diagnostics.refinements > 0);
                assert_eq!(report.diagnostics.refactor_attempts, 0);
                assert!(
                    (&report.values - &array![1., 1.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
                assert_eq!(report.residual_inf, 0.);
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_shared_budget_retains_stagnation() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::scaling::{ReliabilityPolicy, Scaling};
        use basis_probe::storage::SparseColumns;
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            for direction in [Direction::Normal, Direction::Transpose] {
                let original =
                    SparseColumns::from_csc(2, &[0, 2, 4], &[0, 1, 0, 1], &[1., 1., 1., 1.00001])
                        .unwrap();
                let mut basis = SafeguardedBasis::factor(
                    original,
                    Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                    SafeguardPolicy {
                        mode,
                        ..SafeguardPolicy::default()
                    },
                )
                .unwrap();
                let failed = basis
                    .solve_with_policy(
                        &array![0.1, 0.2],
                        direction,
                        ReliabilityPolicy {
                            forward_error_limit: 8.881874e-11,
                            ..ReliabilityPolicy::default()
                        },
                    )
                    .err()
                    .unwrap();
                assert_eq!(failed.diagnostics.refactor_attempts, 1);
                assert!(failed.diagnostics.refinements <= 3);
                assert!(failed.message.contains("budget") || failed.message.contains("stagnated"));
                assert!(
                    failed
                        .diagnostics
                        .events
                        .iter()
                        .any(|e| e.contains("stagnated"))
                );
                assert!(
                    failed.diagnostics.raw_solves
                        <= if mode == CheckMode::Operational {
                            basis_probe::scaling::safeguards::OPERATIONAL_REQUEST_SOLVES
                        } else {
                            15
                        }
                );
                let no_corrections = basis
                    .solve_with_policy(
                        &array![2., 2.00001],
                        direction,
                        ReliabilityPolicy {
                            max_refinements: 0,
                            ..ReliabilityPolicy::default()
                        },
                    )
                    .err()
                    .unwrap();
                assert_eq!(no_corrections.diagnostics.refinements, 0);
                assert_eq!(no_corrections.diagnostics.refactor_attempts, 1);
                let valid = basis.solve(&array![2., 2.00001], direction).unwrap();
                assert!(
                    (&valid.values - &array![1., 1.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_recovers_one_dimensional_eta_overflow() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RefactorTrigger};
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            for (initial, current, rhs, known, direction) in [
                (1e-150, 1e150, 1e200, 1e50, Direction::Normal),
                (1e150, 1e-150, 1e150, 1e300, Direction::Transpose),
            ] {
                let original = SparseColumns::from_csc(1, &[0, 1], &[0], &[initial]).unwrap();
                let mut basis = SafeguardedBasis::factor(
                    original,
                    Scaling::new(array![0.5], array![2.]).unwrap(),
                    SafeguardPolicy {
                        mode,
                        ..SafeguardPolicy::default()
                    },
                )
                .unwrap();
                basis.replace_sparse_column(0, &[0], &[current]).unwrap();
                assert_eq!(basis.update_count(), 1);
                let report = basis.solve(&array![rhs], direction).unwrap();
                assert!((report.values[0] - known).abs() / known.max(1.) <= 1e-10);
                assert_eq!(report.diagnostics.refactor_attempts, 1);
                assert_eq!(
                    report.diagnostics.trigger,
                    Some(RefactorTrigger::SolveCheck)
                );
                assert_eq!(basis.update_count(), 0);
                basis
                    .replace_sparse_column(0, &[0], &[current * 2.])
                    .unwrap();
                for direction in [Direction::Normal, Direction::Transpose] {
                    let report = basis.solve(&array![current * 2.], direction).unwrap();
                    assert!((report.values[0] - 1.).abs() <= 1e-10);
                }
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_rejects_original_singularity_despite_selected_rhs() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Basis, Direction};
        // Scaling rounds this exactly singular original basis to a matrix whose
        // selected scaled RHS passes the historical backward-only check.
        let rounded = array![[0.1 * 0.7, 0.1 * 0.9], [0.3 * 0.7, 0.3 * 0.9]];
        let raw = Basis::factor(rounded).unwrap();
        assert!(raw.solve(&array![0.2, 0.6], Direction::Normal).is_ok());
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let original =
                SparseColumns::from_csc(2, &[0, 2, 4], &[0, 1, 0, 1], &[1., 1., 1., 1.]).unwrap();
            assert!(
                SafeguardedBasis::factor(
                    original,
                    Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                    SafeguardPolicy {
                        mode,
                        ..SafeguardPolicy::default()
                    }
                )
                .is_err()
            );
            let nearly = SparseColumns::from_csc(
                2,
                &[0, 2, 4],
                &[0, 1, 0, 1],
                &[1., 1., 1., 1. + 2_f64.powi(-50)],
            )
            .unwrap();
            assert!(
                SafeguardedBasis::factor(
                    nearly,
                    Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
                    SafeguardPolicy {
                        mode,
                        ..SafeguardPolicy::default()
                    }
                )
                .is_err()
            );
        }
    }

    #[test]
    fn test_safeguarded_sparse_nonfinite_and_invalid_requests_preserve_state() {
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::scaling::{ReliabilityPolicy, Scaling};
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveryPolicy};
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let original = SparseColumns::from_csc(1, &[0, 1], &[0], &[1e-308]).unwrap();
            let mut basis = SafeguardedBasis::factor(
                original,
                Scaling::new(array![1.], array![1.]).unwrap(),
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                for rhs in [array![f64::NAN], array![1., 2.]] {
                    let failed = basis.solve(&rhs, direction).err().unwrap();
                    assert_eq!(failed.diagnostics.raw_solves, 0);
                    assert_eq!(failed.diagnostics.refactor_attempts, 0);
                }
                for policy in [
                    ReliabilityPolicy {
                        max_refinements: 6,
                        ..ReliabilityPolicy::default()
                    },
                    ReliabilityPolicy {
                        forward_error_limit: 1e-9,
                        ..ReliabilityPolicy::default()
                    },
                ] {
                    let failed = basis
                        .solve_with_policy(&array![1e-308], direction, policy)
                        .err()
                        .unwrap();
                    assert_eq!(failed.diagnostics.raw_solves, 0);
                }
                let failed = basis.solve(&array![10.], direction).err().unwrap();
                assert_eq!(failed.diagnostics.refactor_attempts, 1);
                assert!(!basis.last_diagnostics().accepted);
                let valid = basis.solve(&array![1e-308], direction).unwrap();
                assert!((valid.values[0] - 1.).abs() <= 1e-10);
            }
            for (position, rows, values) in [
                (1, vec![0], vec![1.]),
                (0, vec![0, 0], vec![1., 1.]),
                (0, vec![0], vec![f64::INFINITY]),
            ] {
                let failed = basis
                    .replace_sparse_column(position, &rows, &values)
                    .err()
                    .unwrap();
                assert_eq!(failed.diagnostics.refactor_attempts, 0);
                assert_eq!(failed.diagnostics.raw_solves, 0);
            }
            let original = SparseColumns::from_csc(1, &[0, 1], &[0], &[3.]).unwrap();
            let strict = SafeguardedBasis::factor(
                original,
                Scaling::new(array![1.], array![1.]).unwrap(),
                SafeguardPolicy {
                    mode,
                    recovery: RecoveryPolicy {
                        backward_error_limit: 0.,
                        ..RecoveryPolicy::default()
                    },
                    ..SafeguardPolicy::default()
                },
            );
            assert!(strict.is_err());
            let original = SparseColumns::from_csc(1, &[0, 1], &[0], &[1e300]).unwrap();
            let overflow = SafeguardedBasis::factor(
                original,
                Scaling::new(array![1e300], array![1.]).unwrap(),
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .err()
            .unwrap();
            assert_eq!(overflow.diagnostics.lu_factorizations, 0);
        }
    }

    #[test]
    fn test_safeguarded_sparse_recovers_candidate_pivot_with_actual_columns() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveryPolicy, RefactorTrigger};
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let original = SparseColumns::from_csc(2, &[0, 1, 2], &[0, 1], &[1., 1.]).unwrap();
            let mut basis = SafeguardedBasis::factor(
                original,
                Scaling::new(array![0.5, 2.], array![2., 0.5]).unwrap(),
                SafeguardPolicy {
                    mode,
                    recovery: RecoveryPolicy {
                        pivot_ratio_limit: 0.5,
                        ..RecoveryPolicy::default()
                    },
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            let report = basis.replace_sparse_column(0, &[0, 1], &[1., 4.]).unwrap();
            assert_eq!(report.trigger, Some(RefactorTrigger::ReplacementCheck));
            assert_eq!(report.refactor_attempts, 1);
            assert_eq!(basis.update_count(), 0);
            for (direction, rhs) in [
                (Direction::Normal, array![1., 2.]),
                (Direction::Transpose, array![-7., -2.]),
            ] {
                let answer = basis.solve(&rhs, direction).unwrap();
                assert!(
                    (&answer.values - &array![1., -2.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_long_chains_match_exhaustive_and_original_equations() {
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::scaling::{Scaling, ScalingMode};
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveryPolicy};
        let n = 96;
        let factors: Vec<_> = (0..n).map(|i| 10_f64.powi((i % 5) as i32 - 2)).collect();
        let coefficients: Vec<_> = factors.iter().map(|v| v * 4.).collect();
        let original = SparseColumns::from_csc(
            n,
            &(0..=n).collect::<Vec<_>>(),
            &(0..n).collect::<Vec<_>>(),
            &coefficients,
        )
        .unwrap();
        let scaling = Scaling::equilibrate_sparse(&original, ScalingMode::RowsAndColumns).unwrap();
        for max_updates in [4, 32] {
            let policy = SafeguardPolicy {
                recovery: RecoveryPolicy {
                    max_updates,
                    ..RecoveryPolicy::default()
                },
                ..SafeguardPolicy::default()
            };
            let mut operational =
                SafeguardedBasis::factor(original.clone(), scaling.clone(), policy).unwrap();
            assert!(
                operational.last_diagnostics().raw_solves
                    <= basis_probe::scaling::safeguards::OPERATIONAL_FACTOR_SOLVES
            );
            let mut exhaustive = SafeguardedBasis::factor(
                original.clone(),
                scaling.clone(),
                SafeguardPolicy {
                    mode: CheckMode::Exhaustive,
                    ..policy
                },
            )
            .unwrap();
            let mut oracle = Array2::from_diag(&Array1::from_vec(coefficients.clone()));
            let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.5));
            for step in 0..20 {
                let p = step * 3;
                let rows = [p, p + 5];
                let values = [5. * factors[p], 0.25 * factors[p + 5]];
                operational
                    .replace_sparse_column(p, &rows, &values)
                    .unwrap();
                exhaustive.replace_sparse_column(p, &rows, &values).unwrap();
                oracle[[p, p]] = values[0];
                oracle[[p + 5, p]] = values[1];
                for direction in [Direction::Normal, Direction::Transpose] {
                    let rhs = match direction {
                        Direction::Normal => oracle.dot(&known),
                        Direction::Transpose => oracle.t().dot(&known),
                    };
                    let a = operational.solve(&rhs, direction).unwrap();
                    let b = exhaustive.solve(&rhs, direction).unwrap();
                    assert!(
                        crate::independent_accuracy(
                            &oracle, direction, &rhs, &known, &a.values, 1e-12
                        )
                        .is_ok()
                    );
                    assert!(
                        crate::independent_accuracy(
                            &oracle, direction, &rhs, &known, &b.values, 1e-12
                        )
                        .is_ok()
                    );
                    assert!((&a.values - &b.values).iter().all(|v| v.abs() <= 1e-10));
                    assert_eq!(a.diagnostics.exhaustive_solves, 0);
                }
            }
            assert_eq!(
                operational.update_count(),
                if max_updates == 4 { 0 } else { 20 }
            );
        }
    }

    #[test]
    fn test_safeguarded_sparse_rejects_retained_condition_counterexample() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        // Leading block is the rounded inverse of the integer matrix with rows
        // [3,-3,-2,2], [-1,2,-3,-4], [-4,-4,-4,2], [4,4,-4,3].
        // Its true inverse infinity norm is about 15, but the bounded iteration
        // estimates about 10. This is retained evidence, not a certificate.
        let matrix = array![
            [
                0.18352059925093633,
                0.033707865168539325,
                -0.11891385767790262,
                0.0018726591760299626,
                0.
            ],
            [
                -0.17228464419475656,
                -0.011235955056179775,
                -0.015917602996254682,
                0.1104868913857678,
                0.
            ],
            [
                -0.056179775280898875,
                -0.11235955056179775,
                -0.07584269662921349,
                -0.06179775280898876,
                0.
            ],
            [
                -0.0898876404494382,
                -0.1797752808988764,
                0.07865168539325842,
                0.10112359550561797,
                0.
            ],
            [0., 0., 0., 0., 33333.333333333336],
        ];
        let original = sparse_test_basis(&matrix);
        let scaling = Scaling::new(Array1::ones(5), Array1::ones(5)).unwrap();
        let operational = SafeguardedBasis::factor(
            original.clone(),
            scaling.clone(),
            SafeguardPolicy::default(),
        )
        .err()
        .expect("operational conditioning gate must reject the retained counterexample");
        let exhaustive = SafeguardedBasis::factor(
            original,
            scaling,
            SafeguardPolicy {
                mode: CheckMode::Exhaustive,
                ..SafeguardPolicy::default()
            },
        )
        .err()
        .unwrap();
        assert!(operational.diagnostics.conditions[0].unwrap() > 4.9e5);
        assert!(exhaustive.diagnostics.conditions[0].unwrap() > 4.9e5);
        assert_eq!(operational.diagnostics.exhaustive_solves, 0);
    }

    #[test]
    fn test_safeguarded_sparse_conditioning_permutations_and_thresholds() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{SafeguardPolicy, SafeguardedBasis};
        // Independently known inverse leading block has infinity norm 15.
        // Permuting rows/columns preserves infinity norms; transposition swaps
        // the normal/transpose gates. The fifth diagonal controls the norm.
        for diagonal in [20_000., 30_000., 30_200., 100_000. / 3.] {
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
                        let result = SafeguardedBasis::factor(
                            sparse_test_basis(&matrix),
                            Scaling::new(Array1::ones(5), Array1::ones(5)).unwrap(),
                            SafeguardPolicy::default(),
                        );
                        if diagonal > 30_000. {
                            assert!(
                                result.is_err(),
                                "missed conditioning gate: diagonal={diagonal} row={row_shift} col={column_shift} transpose={transposed}"
                            );
                        } else {
                            let mut basis = result.unwrap();
                            let known = array![1., -2., 3., -1., 0.5];
                            for direction in [Direction::Normal, Direction::Transpose] {
                                let rhs = match direction {
                                    Direction::Normal => matrix.dot(&known),
                                    Direction::Transpose => matrix.t().dot(&known),
                                };
                                let report = basis.solve(&rhs, direction).unwrap();
                                assert!(
                                    crate::independent_accuracy(
                                        &matrix,
                                        direction,
                                        &rhs,
                                        &known,
                                        &report.values,
                                        1e-12
                                    )
                                    .is_ok()
                                );
                                assert!(report.forward_indicator <= 1e-10);
                            }
                        }
                    }
                }
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_conditioning_rejection_keeps_accepted_basis() {
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{
            OPERATIONAL_REPLACEMENT_SOLVES, SafeguardPolicy, SafeguardedBasis,
        };
        use basis_probe::{Direction, RecoveryPolicy, RefactorTrigger};
        let mut matrix = array![
            [49. / 267., 3. / 89., -127. / 1068., 1. / 534., 0.],
            [-46. / 267., -1. / 89., -17. / 1068., 59. / 534., 0.],
            [-5. / 89., -10. / 89., -27. / 356., -11. / 178., 0.],
            [-8. / 89., -16. / 89., 7. / 89., 9. / 89., 0.],
            [0., 0., 0., 0., 20_000.],
        ];
        let mut basis = SafeguardedBasis::factor(
            sparse_test_basis(&matrix),
            Scaling::new(Array1::ones(5), Array1::ones(5)).unwrap(),
            SafeguardPolicy {
                recovery: RecoveryPolicy {
                    max_updates: 2,
                    ..RecoveryPolicy::default()
                },
                ..SafeguardPolicy::default()
            },
        )
        .unwrap();
        for (diagonal, accepted) in [(20_001., true), (30_000., true), (100_000. / 3., false)] {
            let result = basis.replace_sparse_column(4, &[4], &[diagonal]);
            if accepted {
                let d = result.unwrap();
                if diagonal == 30_000. {
                    assert_eq!(d.trigger, Some(RefactorTrigger::UpdateLimit));
                }
                matrix[[4, 4]] = diagonal;
            } else {
                let failure = result.unwrap_err();
                assert_eq!(failure.diagnostics.refactor_attempts, 1);
                assert_eq!(failure.diagnostics.exhaustive_solves, 0);
                assert!(failure.diagnostics.raw_solves <= OPERATIONAL_REPLACEMENT_SOLVES);
            }
            let known = array![1., -2., 3., -1., 0.5];
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => matrix.dot(&known),
                    Direction::Transpose => matrix.t().dot(&known),
                };
                let report = basis.solve(&rhs, direction).unwrap();
                assert!(
                    crate::independent_accuracy(
                        &matrix,
                        direction,
                        &rhs,
                        &known,
                        &report.values,
                        1e-12
                    )
                    .is_ok()
                );
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_cyclic_subnormal_tails_preserve_original_answers() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        use basis_probe::scaling::{Scaling, ScalingMode};
        let n = 1024;
        let factor = |i: usize| 2_f64.powi((i % 5) as i32 - 2);
        let mut matrix = Array2::zeros((n, n));
        for j in 0..n {
            matrix[[j, j]] = 4. * factor(j);
            matrix[[(j + 1) % n, j]] = -0.25 * factor((j + 1) % n);
        }
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let mut actual = matrix.clone();
            let input = sparse_test_basis(&actual);
            let scaling = Scaling::equilibrate_sparse(&input, ScalingMode::RowsAndColumns).unwrap();
            let mut basis = SafeguardedBasis::factor(
                input,
                scaling,
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            for updated in [false, true] {
                if updated {
                    basis
                        .replace_sparse_column(0, &[0, 3], &[5. * factor(0), 0.5 * factor(3)])
                        .unwrap();
                    actual.column_mut(0).fill(0.);
                    actual[[0, 0]] = 5. * factor(0);
                    actual[[3, 0]] = 0.5 * factor(3);
                }
                let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.5));
                for direction in [Direction::Normal, Direction::Transpose] {
                    let rhs = match direction {
                        Direction::Normal => actual.dot(&known),
                        Direction::Transpose => actual.t().dot(&known),
                    };
                    let report = basis.solve(&rhs, direction).unwrap();
                    assert!(
                        crate::independent_accuracy(
                            &actual,
                            direction,
                            &rhs,
                            &known,
                            &report.values,
                            1e-12
                        )
                        .is_ok()
                    );
                    assert!(report.forward_indicator <= 1e-10);
                }
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_answer_rounding_preserves_material_tiny_requests() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        let tiny = f64::from_bits(1);
        let matrix = array![[3., 0.], [0., 1.]];
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let mut basis = SafeguardedBasis::factor(
                sparse_test_basis(&matrix),
                Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap(),
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            // Only the tiny answer tail rounds; the dominant equation remains
            // exact and the absolute mapping error is negligible for this RHS.
            for (rhs, first) in [(array![tiny, 1.], 0.), (array![4. * tiny, 1.], 2. * tiny)] {
                let report = basis.solve(&rhs, Direction::Transpose).unwrap();
                assert_eq!(report.values, array![first, 1.]);
                assert!(report.diagnostics.rounded_answer_components > 0);
                assert!(report.diagnostics.mapping_backward_bound <= 1e-12);
                assert!(report.backward_error <= 1e-12);
                assert!(report.forward_indicator <= 1e-10);
            }
            // A tiny RHS carrying the entire problem cannot be dropped, even
            // though absolute error is tiny. Failed requests retain the basis.
            assert!(
                basis
                    .solve(&array![tiny, 0.], Direction::Transpose)
                    .is_err()
            );
            // Incoming RHS transformation is still strict, even with a large
            // companion component that would make a normwise loss look small.
            assert!(basis.solve(&array![tiny, 1.], Direction::Normal).is_err());
            for direction in [Direction::Normal, Direction::Transpose] {
                let report = basis.solve(&array![3., 1.], direction).unwrap();
                assert_eq!(report.values, array![1., 1.]);
            }
        }
    }

    #[test]
    fn test_safeguarded_sparse_underflowing_coefficients_are_transactional() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{SafeguardPolicy, SafeguardedBasis};
        let mut basis = SafeguardedBasis::factor(
            sparse_test_basis(&Array2::eye(2)),
            Scaling::new(array![1., 0.5], array![1., 1.]).unwrap(),
            SafeguardPolicy::default(),
        )
        .unwrap();
        let failure = basis
            .replace_sparse_column(0, &[0, 1], &[1., f64::from_bits(1)])
            .unwrap_err();
        assert_eq!(failure.diagnostics.refactor_attempts, 0);
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![1., -2.], direction).unwrap();
            assert_eq!(report.values, array![1., -2.]);
        }
    }

    #[test]
    fn test_safeguarded_sparse_refinement_checks_rounded_correction_answers() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{CheckMode, SafeguardPolicy, SafeguardedBasis};
        let matrix = array![[1., 1., 0.], [1., 1.00001, 0.], [0., 0., 1.5]];
        for mode in [CheckMode::Operational, CheckMode::Exhaustive] {
            let mut basis = SafeguardedBasis::factor(
                sparse_test_basis(&matrix),
                Scaling::new(array![0.1, 0.3, 0.5], array![0.7, 0.9, 1.]).unwrap(),
                SafeguardPolicy {
                    mode,
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            let report = basis
                .solve(
                    &array![2., 2.00001, f64::from_bits(1)],
                    Direction::Transpose,
                )
                .unwrap();
            assert!(report.diagnostics.refinements > 0);
            assert!(report.diagnostics.mapping_checks >= 2);
            assert!(
                (&report.values - array![1., 1., 0.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
            assert!(report.forward_indicator <= 1e-10);
        }
    }

    #[test]
    fn test_safeguarded_sparse_zero_backward_limit_rejects_mapping_allowance() {
        use basis_probe::Direction;
        use basis_probe::RecoveryPolicy;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::{SafeguardPolicy, SafeguardedBasis};
        for limit in [1e-12, 0.] {
            let mut basis = SafeguardedBasis::factor(
                sparse_test_basis(&array![[2., 0.], [0., 1.]]),
                Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap(),
                SafeguardPolicy {
                    recovery: RecoveryPolicy {
                        backward_error_limit: limit,
                        ..RecoveryPolicy::default()
                    },
                    ..SafeguardPolicy::default()
                },
            )
            .unwrap();
            let result = basis.solve(&array![f64::from_bits(1), 1.], Direction::Transpose);
            if limit == 0. {
                let failure = result.err().unwrap();
                assert!(failure.message.contains("rounded answer mapping"));
                assert!(failure.diagnostics.mapping_backward_bound > 0.);
            } else {
                assert!(result.is_ok());
            }
        }
    }

    #[test]
    fn test_revised_basis_recovers_identical_requests_with_input_diagnostics() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty,
        };
        for (initial, entering, rhs, expected, direction) in [
            (1e-50, 1e100, 1e300, 1e200, Direction::Normal),
            (1e100, 1e-50, 1e200, 1e250, Direction::Transpose),
        ] {
            let mut basis = BoundedBasis::factor(
                sparse_test_basis(&(Array2::eye(2) * initial)),
                Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
                BoundedPolicy::revised(),
            )
            .unwrap();
            for i in 0..2 {
                basis.replace_sparse_column(i, &[i], &[entering]).unwrap();
            }
            assert_eq!(basis.update_count(), 2);
            let report =
                basis.solve_with_input(&array![rhs, rhs], direction, &InputUncertainty::Fixed);
            let answer = report.answer.unwrap();
            assert!(
                answer
                    .values
                    .iter()
                    .all(|&v| ((v - expected) / expected).abs() < 1e-10)
            );
            assert_eq!(answer.diagnostics.refactor_attempts, 1);
            assert!(answer.diagnostics.raw_solves <= 7);
            assert!(matches!(report.confidence, InputConfidence::Supported(_)));
            assert_eq!(basis.update_count(), 0);
        }
    }

    #[test]
    fn test_revised_basis_uncertainty_follows_changing_order_and_columns() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty,
        };
        let mut actual = array![[1., 2.], [2., 1.]];
        let mut basis = BoundedBasis::factor(
            sparse_test_basis(&actual),
            Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
            BoundedPolicy::revised(),
        )
        .unwrap();
        for (p, col) in [
            (0, array![4., 1.]),
            (1, array![1., 3.]),
            (0, array![1., 4.]),
            (1, array![3., 1.]),
        ] {
            basis
                .replace_sparse_column(p, &[0, 1], col.as_slice().unwrap())
                .unwrap();
            actual.column_mut(p).assign(&col);
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => actual.dot(&array![1., -2.]),
                    Direction::Transpose => actual.t().dot(&array![1., -2.]),
                };
                let r = basis.solve_with_input(
                    &rhs,
                    direction,
                    &InputUncertainty::Box {
                        coefficients: sparse_test_basis(&array![[0., 1e-6], [2e-6, 0.]]),
                        rhs: array![1e-6, 2e-6],
                    },
                );
                assert!(
                    (&r.answer.unwrap().values - array![1., -2.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
                assert!(matches!(r.confidence, InputConfidence::Supported(_)));
            }
        }
    }

    #[test]
    fn test_revised_basis_ordered_uncertainty_is_separate_from_nominal_solving() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty,
        };
        let actual = array![[0., 4., 1.], [0., 1., 8.], [16., 1., 0.]];
        let mut basis = BoundedBasis::factor(
            sparse_test_basis(&actual),
            Scaling::new(Array1::ones(3), Array1::ones(3)).unwrap(),
            BoundedPolicy::revised(),
        )
        .unwrap();
        let radii = sparse_test_basis(&array![[1e-4, 0., 0.], [0., 0., 2e-4], [0., 0., 0.]]);
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = match direction {
                Direction::Normal => array![-5., 22., 14.],
                Direction::Transpose => array![48., 5., -15.],
            };
            let nominal = basis.solve_with_input(&rhs, direction, &InputUncertainty::Unknown);
            assert!(matches!(
                nominal.confidence,
                InputConfidence::Unavailable(_)
            ));
            let values = nominal.answer.unwrap().values;
            let request = basis.solve_with_input(
                &rhs,
                direction,
                &InputUncertainty::Box {
                    coefficients: radii.clone(),
                    rhs: Array1::from_elem(3, 1e-4),
                },
            );
            assert_eq!(request.answer.unwrap().values, values);
            let InputConfidence::Supported(envelope) = request.confidence else {
                panic!("ordered uncertainty unsupported")
            };
            assert!(envelope.contraction < 1.);
            assert!(envelope.variation.iter().all(|v| *v > 0.));
            assert_eq!(request.work.comparison_checks, 1);
            assert_eq!(request.work.inverse_bounds, 2);
            let invalid = basis.solve_with_input(
                &rhs,
                direction,
                &InputUncertainty::Box {
                    coefficients: radii.clone(),
                    rhs: array![-1., 0., 0.],
                },
            );
            assert!(matches!(invalid.confidence, InputConfidence::Invalid(_)));
            assert_eq!(invalid.answer.unwrap().values, values);
            assert_eq!(basis.update_count(), 0);
        }
    }

    #[test]
    fn test_revised_basis_ordered_updates_keep_original_answers_and_rollback() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let mut actual = array![[0., 4., 1.], [0., 1., 8.], [16., 1., 0.]];
        let scaling = Scaling::new(Array1::ones(3), Array1::ones(3)).unwrap();
        let mut policy = BoundedPolicy::revised();
        policy.recovery.max_updates = 4;
        let mut basis =
            BoundedBasis::factor(sparse_test_basis(&actual), scaling.clone(), policy).unwrap();
        let known = array![1., -2., 3.];
        for step in 0..=9 {
            if step > 0 {
                let p = step % 3;
                let column = actual.column(p).to_owned() * 1.125;
                basis
                    .replace_sparse_column(p, &[0, 1, 2], column.as_slice().unwrap())
                    .unwrap();
                actual.column_mut(p).assign(&column);
            }
            let before = basis.update_count();
            let bad = actual.column(1).to_owned();
            assert!(
                basis
                    .replace_sparse_column(0, &[0, 1, 2], bad.as_slice().unwrap())
                    .is_err()
            );
            assert_eq!(basis.update_count(), before);
            let mut fresh =
                BoundedBasis::factor(sparse_test_basis(&actual), scaling.clone(), policy).unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => actual.dot(&known),
                    Direction::Transpose => actual.t().dot(&known),
                };
                for solver in [&mut basis, &mut fresh] {
                    let answer = solver.solve(&rhs, direction, None).unwrap();
                    assert!((&answer.values - &known).iter().all(|v| v.abs() < 1e-10));
                    assert!(answer.assessment.relative_error_upper <= 1e-10);
                    assert!(answer.diagnostics.raw_solves <= 7);
                }
            }
        }
    }

    #[test]
    fn test_bounded_basis_subnormal_witness_sequence_remains_available() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::{Scaling, ScalingMode};
        let initial = crate::witness_probe::cyclic();
        let known = Array1::from_iter((0..1024).map(|i| (i % 7) as f64 / 4. - 0.5));
        // Cap 1 reproduces the retained failure after two replacements; cap 8
        // also exercises an eta chain and update-limit fresh factorization.
        for (cap, broader_readiness) in [(1, false), (8, false), (1, true), (8, true)] {
            let mut actual = initial.clone();
            let input = actual.input().unwrap();
            let mut policy = BoundedPolicy {
                zero_witness_on_failure: true,
                broader_readiness,
                ..BoundedPolicy::default()
            };
            policy.recovery.max_updates = cap;
            let scaling = Scaling::equilibrate_sparse(&input, ScalingMode::RowsAndColumns).unwrap();
            let mut basis = BoundedBasis::factor(input, scaling, policy).unwrap();
            for step in 0..=16 {
                if step > 0 {
                    let (p, rows, values) = crate::witness_probe::replacement(step - 1);
                    basis.replace_sparse_column(p, &rows, &values).unwrap();
                    actual.entries.retain(|&(_, j, _)| j != p);
                    actual
                        .entries
                        .extend(rows.iter().zip(&values).map(|(&i, &v)| (i, p, v)));
                }
                for direction in [Direction::Normal, Direction::Transpose] {
                    let rhs = actual.multiply(&known, direction);
                    let answer = basis.solve(&rhs, direction, None).unwrap_or_else(|e| {
                        panic!("cap={cap} step={step} {direction:?}: {}", e.message)
                    });
                    assert!(answer.assessment.relative_error_upper <= 1e-10);
                    assert!(answer.assessment.backward_upper <= 1e-12);
                    assert!(answer.diagnostics.raw_solves <= 7);
                    assert!(answer.diagnostics.refinements <= 3);
                    assert!(answer.diagnostics.refactor_attempts <= 1);
                    assert_eq!(answer.diagnostics.exhaustive_solves, 0);
                    assert!((&answer.values - &known).iter().all(|v| v.abs() <= 1e-10));
                }
            }
        }
    }

    #[test]
    fn test_bounded_basis_zero_witness_failure_preserves_basis_and_tight_budget() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::{Scaling, ScalingMode};
        let mut actual = crate::witness_probe::cyclic();
        let input = actual.input().unwrap();
        let scaling = Scaling::equilibrate_sparse(&input, ScalingMode::RowsAndColumns).unwrap();
        let mut policy = BoundedPolicy {
            zero_witness_on_failure: true,
            ..BoundedPolicy::default()
        };
        policy.reliability.forward_error_limit = 1e-30;
        policy.reliability.max_refinements = 0;
        let mut basis = BoundedBasis::factor(input, scaling, policy).unwrap();
        for step in 0..2 {
            let (p, rows, values) = crate::witness_probe::replacement(step);
            basis.replace_sparse_column(p, &rows, &values).unwrap();
            actual.entries.retain(|&(_, j, _)| j != p);
            actual
                .entries
                .extend(rows.iter().zip(&values).map(|(&i, &v)| (i, p, v)));
        }
        let before = basis.update_count();
        let known = Array1::from_iter((0..1024).map(|i| (i % 7) as f64 / 4. - 0.5));
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = actual.multiply(&known, direction);
            let error = basis.solve(&rhs, direction, None).err().unwrap();
            assert_eq!(error.diagnostics.refinements, 0);
            assert_eq!(error.diagnostics.refactor_attempts, 1);
            assert!(error.diagnostics.raw_solves <= 4);
            assert_eq!(basis.update_count(), before);
            let answer = basis.solve(&Array1::zeros(1024), direction, None).unwrap();
            assert_eq!(answer.values, Array1::zeros(1024));
            assert_eq!(basis.update_count(), before);
        }
    }

    #[test]
    fn test_adopted_basis_tiny_requests_survive_updates_rollback_and_refactorization() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty,
        };
        for cap in [1, 8] {
            let mut policy = BoundedPolicy::adopted();
            policy.recovery.max_updates = cap;
            policy.reliability.max_refinements = 0;
            let mut basis = BoundedBasis::factor(
                sparse_test_basis(&array![[3., 0.], [0., 1.]]),
                Scaling::new(array![0.5, 1.], array![0.5, 1.]).unwrap(),
                policy,
            )
            .unwrap();
            for step in 0..12 {
                let diagonal = 3. + step as f64;
                basis.replace_sparse_column(0, &[0], &[diagonal]).unwrap();
                let before = basis.update_count();
                assert!(basis.replace_sparse_column(0, &[1], &[1.]).is_err());
                assert_eq!(basis.update_count(), before);
                for direction in [Direction::Normal, Direction::Transpose] {
                    let request = basis.solve_with_input(
                        &array![f64::from_bits(1), 1.],
                        direction,
                        &InputUncertainty::Unknown,
                    );
                    assert!(matches!(
                        request.confidence,
                        InputConfidence::Unavailable(_)
                    ));
                    let answer = request.answer.unwrap();
                    assert_eq!(answer.values, array![0., 1.]);
                    assert!(answer.assessment.relative_error_upper <= 1e-10);
                    assert!(answer.assessment.backward_upper <= 1e-12);
                    assert_eq!(answer.diagnostics.refinements, 0);
                    assert!(answer.diagnostics.raw_solves <= 4);
                    assert!(
                        basis
                            .solve(&array![f64::from_bits(1), 0.], direction, None)
                            .is_err()
                    );
                    assert_eq!(basis.update_count(), before);
                    let answer = basis.solve(&array![diagonal, 1.], direction, None).unwrap();
                    assert!(answer.values.iter().all(|v| (v - 1.).abs() < 1e-9));
                }
            }
        }
    }

    #[test]
    fn test_bounded_basis_certifies_rounded_primary_rhs_in_both_directions() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let tiny = f64::from_bits(1);
        for direction in [Direction::Normal, Direction::Transpose] {
            let scaling = match direction {
                Direction::Normal => Scaling::new(array![0.5, 1.], array![1., 1.]),
                Direction::Transpose => Scaling::new(array![1., 1.], array![0.5, 1.]),
            }
            .unwrap();
            let mut basis = BoundedBasis::factor(
                sparse_test_basis(&array![[3., 0.], [0., 1.]]),
                scaling,
                BoundedPolicy {
                    rounded_primary_rhs: true,
                    ..BoundedPolicy::revised()
                },
            )
            .unwrap();
            let answer = basis.solve(&array![tiny, 1.], direction, None).unwrap();
            assert_eq!(answer.values, array![0., 1.]);
            assert!(answer.assessment.relative_error_upper <= 1e-10);
            assert!(answer.assessment.backward_upper <= 1e-12);
            assert!(answer.diagnostics.raw_solves <= 7);
            // Exact first component is tiny/3: zero is accurate in the mixed
            // norm, but the isolated request has a backward error of one.
            assert!(basis.solve(&array![tiny, 0.], direction, None).is_err());
            assert_eq!(
                basis
                    .solve(&array![3., 1.], direction, None)
                    .unwrap()
                    .values,
                array![1., 1.]
            );
        }
    }

    #[test]
    fn test_bounded_basis_witness_policy_keeps_strict_transformations_and_continuation() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let policy = BoundedPolicy {
            zero_witness_on_failure: true,
            ..BoundedPolicy::default()
        };
        let mut basis = BoundedBasis::factor(
            sparse_test_basis(&array![[3., 0.], [0., 1.]]),
            Scaling::new(array![0.5, 1.], array![1., 1.]).unwrap(),
            policy,
        )
        .unwrap();
        let tiny = f64::from_bits(1);
        assert!(
            basis
                .replace_sparse_column(0, &[0, 1], &[tiny, 0.])
                .is_err()
        );
        assert!(
            basis
                .solve(&array![tiny, 1.], Direction::Normal, None)
                .is_err()
        );
        let answer = basis
            .solve(&array![tiny, 1.], Direction::Transpose, None)
            .unwrap();
        assert_eq!(answer.values, array![0., 1.]);
        for direction in [Direction::Normal, Direction::Transpose] {
            assert!(basis.solve(&array![tiny, 0.], direction, None).is_err());
            let answer = basis.solve(&array![3., 1.], direction, None).unwrap();
            assert_eq!(answer.values, array![1., 1.]);
        }
    }

    #[test]
    fn test_bounded_basis_adopts_supported_strong_requests_without_known_answers() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::recovery_study::binary_scaling;
        let case = crate::benchmark_workloads().pop().unwrap();
        let original = sparse_test_basis(&case.initial);
        let mut basis = BoundedBasis::factor(
            original.clone(),
            binary_scaling(&original).unwrap(),
            BoundedPolicy::default(),
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = match direction {
                Direction::Normal => case.initial.dot(&case.known),
                Direction::Transpose => case.initial.t().dot(&case.known),
            };
            let report = basis.solve(&rhs, direction, None).unwrap();
            assert!(report.assessment.supported);
            assert!(report.assessment.relative_error_upper <= 1e-10);
            assert!(report.assessment.input_variation.is_none());
            assert!(report.diagnostics.accepted);
            assert!(report.diagnostics.raw_solves <= 7);
        }
    }

    #[test]
    fn test_bounded_basis_updates_refactorizes_and_rolls_back_actual_columns() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let mut actual = array![[2., 1.], [0., 3.]];
        let mut policy = BoundedPolicy::default();
        policy.recovery.max_updates = 2;
        let mut basis = BoundedBasis::factor(
            sparse_test_basis(&actual),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            policy,
        )
        .unwrap();
        for (position, column) in [
            (0, array![4., 2.]),
            (1, array![1., 4.]),
            (0, array![3., -1.]),
        ] {
            let report = basis
                .replace_sparse_column(position, &[0, 1], column.as_slice().unwrap())
                .unwrap();
            assert!(report.accepted && report.refactor_attempts <= 1);
            actual.column_mut(position).assign(&column);
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => actual.dot(&array![1., -2.]),
                    Direction::Transpose => actual.t().dot(&array![1., -2.]),
                };
                let answer = basis.solve(&rhs, direction, None).unwrap();
                assert!(
                    (&answer.values - array![1., -2.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
        }
        let count = basis.update_count();
        assert!(basis.replace_sparse_column(0, &[0, 1], &[1., 4.]).is_err());
        assert_eq!(basis.update_count(), count);
        for (direction, rhs) in [
            (Direction::Normal, array![1., -9.]),
            (Direction::Transpose, array![5., -7.]),
        ] {
            let answer = basis.solve(&rhs, direction, None).unwrap();
            assert!(
                (&answer.values - array![1., -2.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
        }
    }

    #[test]
    fn test_bounded_basis_recovers_candidate_pivots_and_eta_overflow_in_both_directions() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let mut pivot = BoundedBasis::factor(
            sparse_test_basis(&array![[1e14, 0.], [0., 1.]]),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            BoundedPolicy::default(),
        )
        .unwrap();
        let replacement = pivot.replace_sparse_column(0, &[0, 1], &[1., 0.5]).unwrap();
        assert_eq!(replacement.refactor_attempts, 1);
        assert_eq!(pivot.update_count(), 0);
        for (direction, rhs) in [
            (Direction::Normal, array![1., -1.5]),
            (Direction::Transpose, array![0., -2.]),
        ] {
            let answer = pivot.solve(&rhs, direction, None).unwrap();
            assert!(
                (&answer.values - array![1., -2.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
        }
        for (initial, entering, rhs, expected, direction) in [
            (1e-50, 1e100, 1e300, 1e200, Direction::Normal),
            (1e100, 1e-50, 1e200, 1e250, Direction::Transpose),
        ] {
            let mut basis = BoundedBasis::factor(
                sparse_test_basis(&(Array2::eye(2) * initial)),
                Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
                BoundedPolicy::default(),
            )
            .unwrap();
            for i in 0..2 {
                basis.replace_sparse_column(i, &[i], &[entering]).unwrap();
            }
            assert_eq!(basis.update_count(), 2);
            let answer = basis.solve(&array![rhs, rhs], direction, None).unwrap();
            assert!(
                answer
                    .values
                    .iter()
                    .all(|&v| ((v - expected) / expected).abs() < 1e-10)
            );
            assert_eq!(answer.diagnostics.refactor_attempts, 1);
            assert!(answer.diagnostics.raw_solves <= 7);
            assert_eq!(basis.update_count(), 0);
        }
    }

    #[test]
    fn test_bounded_basis_failed_requests_preserve_eta_state_and_allow_continuation() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let mut basis = BoundedBasis::factor(
            sparse_test_basis(&(Array2::eye(2) * 1e-100)),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            BoundedPolicy::default(),
        )
        .unwrap();
        basis.replace_sparse_column(1, &[1], &[2e-100]).unwrap();
        let error = basis
            .solve(&array![1e300, 1e-100], Direction::Normal, None)
            .err()
            .unwrap();
        assert!(!error.diagnostics.accepted && error.diagnostics.refactor_attempts == 1);
        assert!(error.diagnostics.raw_solves <= 7 && error.diagnostics.refinements <= 3);
        assert_eq!(basis.update_count(), 1);
        assert!(!basis.last_diagnostics().accepted);
        for direction in [Direction::Normal, Direction::Transpose] {
            let answer = basis
                .solve(
                    &array![1e-100, -4e-100],
                    direction,
                    Some(&array![1e-116, 1e-116]),
                )
                .unwrap();
            assert!(
                (&answer.values - array![1., -2.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
            assert!(answer.assessment.input_variation.is_some());
        }
    }

    #[test]
    fn test_bounded_basis_preserves_zero_budget_and_requires_both_readiness_checks() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::recovery_study::binary_scaling;
        let case = crate::benchmark_workloads().pop().unwrap();
        let original = sparse_test_basis(&case.initial);
        let mut policy = BoundedPolicy::default();
        policy.reliability.max_refinements = 0;
        let mut basis =
            BoundedBasis::factor(original.clone(), binary_scaling(&original).unwrap(), policy)
                .unwrap();
        let error = basis
            .solve(
                &case.initial.t().dot(&case.known),
                Direction::Transpose,
                None,
            )
            .err()
            .unwrap();
        assert_eq!(error.diagnostics.refinements, 0);
        assert!(error.diagnostics.raw_solves <= 4 && error.diagnostics.refactor_attempts <= 1);
        assert!(
            error
                .diagnostics
                .steps
                .iter()
                .all(|s| s.backward_error <= 1e-12 && s.forward_indicator > 1e-10)
        );
        assert!(
            basis
                .solve(&case.initial.dot(&case.known), Direction::Normal, None)
                .is_ok()
        );
        assert!(
            BoundedBasis::factor(
                sparse_test_basis(&array![[2., 1.5], [0., 1.]]),
                Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
                BoundedPolicy::default()
            )
            .is_err()
        );
    }

    #[test]
    fn test_bounded_basis_rejects_lossy_columns_invalid_models_and_loosened_limits() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let original = sparse_test_basis(&Array2::eye(2));
        let scaling = Scaling::new(array![0.5, 1.], Array1::ones(2)).unwrap();
        let mut basis =
            BoundedBasis::factor(original.clone(), scaling.clone(), BoundedPolicy::default())
                .unwrap();
        assert!(
            basis
                .replace_sparse_column(0, &[0], &[f64::from_bits(1)])
                .is_err()
        );
        for rhs in [array![f64::NAN, 0.], array![1.]] {
            let error = basis.solve(&rhs, Direction::Normal, None).err().unwrap();
            assert_eq!(error.diagnostics.raw_solves, 0);
        }
        assert!(
            basis
                .solve(&array![1., 1.], Direction::Normal, Some(&array![-1., 0.]))
                .is_err()
        );
        assert_eq!(basis.last_diagnostics().raw_solves, 0);
        let answer = basis
            .solve(&array![1., -2.], Direction::Transpose, None)
            .unwrap();
        assert!(
            (&answer.values - array![1., -2.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
        for change in 0..5 {
            let mut policy = BoundedPolicy::default();
            match change {
                0 => policy.reliability.max_refinements = 4,
                1 => policy.reliability.forward_error_limit = 1e-9,
                2 => policy.recovery.backward_error_limit = 1e-11,
                3 => policy.recovery.max_updates = 0,
                _ => policy.recovery.pivot_ratio_limit = 1e-16,
            }
            assert!(BoundedBasis::factor(original.clone(), scaling.clone(), policy).is_err());
        }
        for pivot_ratio_limit in [1e-12, 1e-6] {
            let mut policy = BoundedPolicy::default();
            policy.recovery.pivot_ratio_limit = pivot_ratio_limit;
            assert!(BoundedBasis::factor(original.clone(), scaling.clone(), policy).is_ok());
        }
    }

    #[test]
    fn test_bounded_basis_stagnation_is_request_specific_and_keeps_strict_limits() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        let matrix = array![[1.00001, 1.], [1., 1.00001]];
        let mut policy = BoundedPolicy::default();
        policy.reliability.forward_error_limit = 1e-30;
        let mut basis = BoundedBasis::factor(
            sparse_test_basis(&matrix),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            policy,
        )
        .unwrap();
        let error = basis
            .solve(&array![0.1, 0.2], Direction::Normal, None)
            .err()
            .unwrap();
        assert!(error.message.contains("stagnated"));
        assert!(error.diagnostics.refinements <= 3 && error.diagnostics.refactor_attempts <= 1);
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = matrix.dot(&array![1., -2.]);
            let answer = basis.solve(&rhs, direction, None).unwrap();
            assert!(answer.assessment.relative_error_upper <= 1e-30);
            assert!(
                (&answer.values - array![1., -2.])
                    .iter()
                    .all(|v| v.abs() < 1e-12)
            );
        }
    }

    #[test]
    fn test_fresh_acceptance_supports_row_ordering_in_original_coordinates() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::{BoundedBasis, BoundedPolicy};
        use basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
        let matrix = array![[0., 4., 1.], [0., 1., 8.], [16., 1., 0.]];
        let scaling = Scaling::new(Array1::ones(3), Array1::ones(3)).unwrap();
        assert!(
            BoundedBasis::factor(
                sparse_test_basis(&matrix),
                scaling.clone(),
                BoundedPolicy::default()
            )
            .is_err()
        );
        for (direction, rhs) in [
            (Direction::Normal, array![-5., 22., 14.]),
            (Direction::Transpose, array![48., 5., -15.]),
        ] {
            let trial = fresh_trial(
                sparse_test_basis(&matrix),
                scaling.clone(),
                &rhs,
                direction,
                3,
                None,
            );
            assert!(trial.assessment.as_ref().unwrap().supported);
            let values = trial.refinement.candidate.unwrap();
            for (actual, expected) in values.iter().zip([1., -2., 3.]) {
                assert!((actual - expected).abs() <= 1e-12);
            }
        }
    }

    #[test]
    fn test_fresh_acceptance_finds_positive_weights_for_a_benign_rejected_basis() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
        let matrix = array![[1., -1., -1.], [0., 1., -1.], [0., 0., 1.]];
        for (direction, rhs) in [
            (Direction::Normal, array![0., -5., 3.]),
            (Direction::Transpose, array![1., -3., 4.]),
        ] {
            let trial = fresh_trial(
                sparse_test_basis(&matrix),
                Scaling::new(Array1::ones(3), Array1::ones(3)).unwrap(),
                &rhs,
                direction,
                3,
                None,
            );
            assert!(trial.baseline.is_err());
            assert!(trial.assessment.as_ref().unwrap().supported);
            for (actual, expected) in trial
                .refinement
                .candidate
                .unwrap()
                .iter()
                .zip([1., -2., 3.])
            {
                assert!((actual - expected).abs() <= 1e-12);
            }
        }
    }

    #[test]
    fn test_fresh_acceptance_keeps_unproved_and_unrepresentable_requests_explicit() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
        for (matrix, rhs, has_candidate) in [
            (array![[1., 1.], [-1., 1.]], array![0.1, -0.2], true),
            (array![[1., 1.], [1., 1.]], array![1., 1.], false),
            (array![[1e-308]], array![10.], false),
        ] {
            let n = rhs.len();
            for direction in [Direction::Normal, Direction::Transpose] {
                let trial = fresh_trial(
                    sparse_test_basis(&matrix),
                    Scaling::new(Array1::ones(n), Array1::ones(n)).unwrap(),
                    &rhs,
                    direction,
                    3,
                    None,
                );
                assert_eq!(trial.refinement.candidate.is_some(), has_candidate);
                assert!(trial.assessment.is_err());
                assert!(trial.refinement.diagnostics.raw_solves <= 6);
                assert!(trial.refinement.diagnostics.refactor_attempts <= 1);
                assert_eq!(trial.refinement.diagnostics.exhaustive_solves, 0);
            }
        }
    }

    #[test]
    fn test_acceptance_challenge_retains_accurate_saddle_ordering_miss() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
        // The supplied greedy ordering keeps row 0 for column 0, then cannot
        // match column 1. Swapping rows would permit a comparison proof.
        let matrix = array![[3., 1.], [1., 0.]];
        for direction in [Direction::Normal, Direction::Transpose] {
            let trial = fresh_trial(
                sparse_test_basis(&matrix),
                Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
                &array![1., 1.],
                direction,
                3,
                None,
            );
            assert!(trial.proof.is_err());
            assert!(trial.assessment.is_err());
            let values = trial.refinement.candidate.unwrap();
            for (actual, expected) in values.iter().zip([1., -2.]) {
                assert!((actual - expected).abs() <= 1e-12);
            }
            assert!(trial.refinement.diagnostics.raw_solves <= 6);
            assert_eq!(trial.refinement.diagnostics.exhaustive_solves, 0);
        }
    }

    #[test]
    fn test_acceptance_challenge_keeps_one_ulp_comparison_boundary_unsupported() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::fresh_acceptance::fresh_trial;
        // Nonsingular over the supplied bits; outward rounding cannot prove
        // strict dominance this close to one. Accurate candidates stay declined.
        let matrix = array![[1., -1.], [-1., 1. + 2_f64.powi(-52)]];
        for direction in [Direction::Normal, Direction::Transpose] {
            let trial = fresh_trial(
                sparse_test_basis(&matrix),
                Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
                &array![0., 0.],
                direction,
                3,
                None,
            );
            assert!(trial.proof.is_err());
            assert!(trial.assessment.is_err());
            assert_eq!(trial.refinement.candidate.unwrap(), array![0., 0.]);
            assert!(trial.work.checks <= 132 && trial.work.passes <= 128);
        }
    }

    #[test]
    fn test_input_uncertainty_encloses_joint_coefficient_and_rhs_changes() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty, input_trial,
        };
        let declaration = InputUncertainty::Box {
            coefficients: sparse_test_basis(&array![[0.1]]),
            rhs: array![0.2],
        };
        for direction in [Direction::Normal, Direction::Transpose] {
            let trial = input_trial(
                sparse_test_basis(&array![[2.]]),
                Scaling::new(array![1.], array![1.]).unwrap(),
                &array![4.],
                direction,
                BoundedPolicy::default(),
                &declaration,
            );
            assert!(trial.request.as_ref().unwrap().is_ok());
            let InputConfidence::Supported(envelope) = trial.confidence else {
                panic!("joint input box must have an enclosure")
            };
            // Entire real interval: (4+db)/(2+dA); extremum is 4.2/1.9.
            assert!((0.21052631578947367..0.21052631579).contains(&envelope.variation[0]));
            assert!(envelope.combined_error[0] >= envelope.variation[0]);
        }
    }

    #[test]
    fn test_input_uncertainty_distinguishes_absent_and_fixed_inputs_without_changing_the_solve() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty, input_trial,
        };
        let solve = |declaration| {
            input_trial(
                sparse_test_basis(&array![[2.]]),
                Scaling::new(array![1.], array![1.]).unwrap(),
                &array![4.],
                Direction::Normal,
                BoundedPolicy::default(),
                declaration,
            )
        };
        let absent = solve(&InputUncertainty::Unknown);
        assert!(matches!(
            absent.confidence,
            InputConfidence::Unavailable("no input model")
        ));
        let fixed = solve(&InputUncertainty::Fixed);
        let InputConfidence::Supported(envelope) = fixed.confidence else {
            panic!("explicitly fixed inputs have zero input variation")
        };
        assert_eq!(envelope.variation[0], 0.);
        let absent = absent.request.unwrap().unwrap();
        let fixed = fixed.request.unwrap().unwrap();
        assert_eq!(absent.values, fixed.values);
        assert_eq!(
            absent.assessment.absolute_error,
            fixed.assessment.absolute_error
        );
        assert_eq!(envelope.combined_error, fixed.assessment.absolute_error);
    }

    #[test]
    fn test_input_uncertainty_maps_original_coefficient_bounds_in_both_directions() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty, input_trial,
        };
        let declaration = InputUncertainty::Box {
            coefficients: sparse_test_basis(&array![[0., 0.25], [0., 0.]]),
            rhs: array![0., 0.],
        };
        for (direction, lower, upper) in [
            (Direction::Normal, 0.285714285714, 0.285714285715),
            (Direction::Transpose, 0.066666666666, 0.066666666667),
        ] {
            let trial = input_trial(
                sparse_test_basis(&array![[2., 0.], [0., 4.]]),
                Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
                &array![2., 8.],
                direction,
                BoundedPolicy::default(),
                &declaration,
            );
            let InputConfidence::Supported(envelope) = trial.confidence else {
                panic!("original coefficient box must be mapped by solve direction")
            };
            assert!((lower..upper).contains(&envelope.variation[0]));
            assert!(envelope.contraction < 1.);
        }
    }

    #[test]
    fn test_input_uncertainty_keeps_invalid_and_unsupported_models_separate_from_the_solve() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty, input_trial,
        };
        for rhs in [
            array![-1.],
            array![f64::NAN],
            array![f64::INFINITY],
            array![0., 0.],
        ] {
            let declaration = InputUncertainty::Box {
                coefficients: sparse_test_basis(&array![[0.]]),
                rhs,
            };
            let trial = input_trial(
                sparse_test_basis(&array![[2.]]),
                Scaling::new(array![1.], array![1.]).unwrap(),
                &array![4.],
                Direction::Normal,
                BoundedPolicy::default(),
                &declaration,
            );
            assert!(matches!(trial.confidence, InputConfidence::Invalid(_)));
            assert_eq!(trial.request.unwrap().unwrap().values[0], 2.);
        }
        let declaration = InputUncertainty::Box {
            coefficients: sparse_test_basis(&array![[2.]]),
            rhs: array![0.],
        };
        let trial = input_trial(
            sparse_test_basis(&array![[2.]]),
            Scaling::new(array![1.], array![1.]).unwrap(),
            &array![4.],
            Direction::Normal,
            BoundedPolicy::default(),
            &declaration,
        );
        assert!(matches!(trial.confidence, InputConfidence::Unsupported(_)));
        assert_eq!(trial.request.unwrap().unwrap().values[0], 2.);
    }

    #[test]
    fn test_input_uncertainty_requires_an_accepted_supplied_system_answer() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::bounded_basis::BoundedPolicy;
        use basis_probe::scaling::safeguards::input_uncertainty::{
            InputConfidence, InputUncertainty, input_trial,
        };
        let trial = input_trial(
            sparse_test_basis(&array![[1., 1.], [-1., 1.]]),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            &array![1., 1.],
            Direction::Normal,
            BoundedPolicy::default(),
            &InputUncertainty::Fixed,
        );
        assert!(trial.request.is_none());
        assert!(matches!(
            trial.confidence,
            InputConfidence::Unavailable("no accepted supplied-system answer")
        ));
    }

    #[test]
    fn test_online_accuracy_separates_supplied_answer_and_unknown_input_sensitivity() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::online_study::online_trial;
        let report = online_trial(
            sparse_test_basis(&array![[2., 0.], [0., 4.]]),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            &array![2., -8.],
            Direction::Normal,
            3,
            None,
        );
        let assessment = report.assessment.unwrap();
        assert!(assessment.supported);
        assert!(assessment.relative_error_upper <= 1e-10);
        assert!(assessment.input_variation.is_none());
        assert!(
            report
                .refinement
                .candidate
                .unwrap()
                .iter()
                .zip([1., -2.])
                .all(|(a, b)| (a - b).abs() <= 1e-12)
        );
        assert!(!report.refinement.diagnostics.accepted);
    }

    #[test]
    fn test_online_accuracy_supports_refined_strong_transpose_with_bounded_work() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::online_study::online_trial;
        use basis_probe::scaling::safeguards::recovery_study::binary_scaling;
        let case = crate::benchmark_workloads().pop().unwrap();
        let original = sparse_test_basis(&case.initial);
        let scaling = binary_scaling(&original).unwrap();
        let rhs = case.initial.t().dot(&case.known);
        let report = online_trial(original, scaling, &rhs, Direction::Transpose, 3, None);
        let assessment = report.assessment.unwrap();
        assert!(
            assessment.supported,
            "bound={:e}",
            assessment.relative_error_upper
        );
        assert!(report.refinement.diagnostics.raw_solves <= 6);
        assert!(report.refinement.diagnostics.refinements <= 3);
        assert!(report.refinement.diagnostics.refactor_attempts <= 1);
        assert!(!report.refinement.diagnostics.accepted);
    }

    #[test]
    fn test_online_accuracy_keeps_small_residual_failure_and_rhs_sensitivity_separate() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::online_study::online_trial;
        use basis_probe::scaling::safeguards::recovery_study::binary_scaling;
        let case = crate::benchmark_workloads().pop().unwrap();
        let original = sparse_test_basis(&case.initial);
        let scaling = binary_scaling(&original).unwrap();
        let rhs = case.initial.t().dot(&case.known);
        let report = online_trial(original, scaling, &rhs, Direction::Transpose, 0, None);
        let assessment = report.assessment.unwrap();
        assert!(!assessment.supported);
        assert!(assessment.backward_upper <= 1e-12);
        assert!(assessment.relative_error_upper > 1e-10);

        let report = online_trial(
            sparse_test_basis(&array![[2., 0.], [0., 4.]]),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            &array![2., -8.],
            Direction::Normal,
            3,
            Some(&array![2e-6, 4e-6]),
        );
        let assessment = report.assessment.unwrap();
        assert!(assessment.supported);
        // Fixed coefficients, |delta b| <= [2e-6,4e-6] gives exactly
        // |delta x| <= [1e-6,1e-6]. The computed upper bound encloses it.
        assert!(
            assessment
                .input_variation
                .unwrap()
                .iter()
                .all(|&v| (1e-6..1.001e-6).contains(&v))
        );
    }

    #[test]
    fn test_online_accuracy_declines_unproved_matrices_and_invalid_models() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::online_study::online_trial;
        let scaling = Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap();
        // Nonsingular but outside this sufficient dominance proof.
        let report = online_trial(
            sparse_test_basis(&array![[1., 2.], [2., 1.]]),
            scaling.clone(),
            &array![3., 3.],
            Direction::Normal,
            3,
            None,
        );
        assert!(report.refinement.candidate.is_some());
        assert!(report.assessment.unwrap_err().contains("dominance"));
        for delta in [array![-1., 0.], array![f64::NAN, 0.], array![0.]] {
            let report = online_trial(
                sparse_test_basis(&Array2::eye(2)),
                scaling.clone(),
                &array![1., 1.],
                Direction::Normal,
                3,
                Some(&delta),
            );
            assert!(report.assessment.unwrap_err().contains("uncertainty"));
        }
    }

    #[test]
    fn test_online_accuracy_declines_a_vanished_backward_scale() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::online_study::online_trial;
        let report = online_trial(
            sparse_test_basis(&array![[1.]]),
            Scaling::new(array![1.], array![1.]).unwrap(),
            &array![f64::from_bits(1)],
            Direction::Normal,
            3,
            None,
        );
        // A positive residual uncertainty divided by a zero lower scale
        // cannot establish a normalized backward-error upper bound.
        assert!(report.assessment.is_err());
    }

    #[test]
    fn test_binary_equilibration_solves_original_equations() {
        use basis_probe::Direction;
        use basis_probe::scaling::safeguards::recovery_study::binary_scaling;
        use basis_probe::scaling::safeguards::{SafeguardPolicy, SafeguardedBasis};
        let matrix = array![[3., 0.125], [-0.5, 7.]];
        let original = sparse_test_basis(&matrix);
        let scaling = binary_scaling(&original).unwrap();
        let mut basis =
            SafeguardedBasis::factor(original, scaling, SafeguardPolicy::default()).unwrap();
        for (direction, rhs) in [
            (Direction::Normal, array![2.75, -14.5]),
            (Direction::Transpose, array![4., -13.875]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert!(
                (&report.values - array![1., -2.])
                    .iter()
                    .all(|v| v.abs() <= 1e-10)
            );
            assert!(report.backward_error <= 1e-12);
        }
    }

    #[test]
    fn test_diagnostic_refinement_is_bounded_and_not_operational_acceptance() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::recovery_study::refinement_trial;
        let matrix = array![[3., 0.125], [-0.5, 7.]];
        for budget in [0, 3] {
            for (direction, rhs) in [
                (Direction::Normal, array![2.75, -14.5]),
                (Direction::Transpose, array![4., -13.875]),
            ] {
                let report = refinement_trial(
                    sparse_test_basis(&matrix),
                    Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                    &rhs,
                    direction,
                    budget,
                );
                let candidate = report.candidate.unwrap();
                assert!(
                    crate::independent_accuracy(
                        &matrix,
                        direction,
                        &rhs,
                        &array![1., -2.],
                        &candidate,
                        1e-12
                    )
                    .is_ok()
                );
                assert!(report.diagnostics.refinements <= budget);
                assert!(report.diagnostics.refactor_attempts <= 1);
                assert!(report.diagnostics.raw_solves <= budget + 2);
                assert!(!report.initial.accepted && !report.diagnostics.accepted);
            }
        }
        let invalid = refinement_trial(
            sparse_test_basis(&matrix),
            Scaling::new(Array1::ones(2), Array1::ones(2)).unwrap(),
            &array![1., 1.],
            Direction::Normal,
            4,
        );
        assert!(invalid.candidate.is_none());
        assert_eq!(invalid.diagnostics.raw_solves, 0);
    }

    #[test]
    fn test_strong_scale_binary_alternative_preserves_operational_rejection() {
        use basis_probe::scaling::safeguards::recovery_study::binary_scaling;
        use basis_probe::scaling::safeguards::{SafeguardPolicy, SafeguardedBasis};
        use basis_probe::scaling::{Scaling, ScalingMode};
        let case = crate::benchmark_workloads().pop().unwrap();
        for checkpoint in [0, 1, 4, 32] {
            let mut actual = case.initial.clone();
            for (position, column) in case.replacements.iter().take(checkpoint) {
                actual.column_mut(*position).assign(column);
            }
            let original = sparse_test_basis(&actual);
            for scaling in [
                Scaling::equilibrate_sparse(&original, ScalingMode::None).unwrap(),
                Scaling::equilibrate_sparse(&original, ScalingMode::RowsAndColumns).unwrap(),
                binary_scaling(&original).unwrap(),
            ] {
                let failure =
                    SafeguardedBasis::factor(original.clone(), scaling, SafeguardPolicy::default())
                        .err()
                        .unwrap();
                assert!(
                    failure
                        .diagnostics
                        .conditions
                        .iter()
                        .flatten()
                        .any(|v| v * f64::EPSILON > 1e-10)
                );
                assert_eq!(failure.diagnostics.refactor_attempts, 0);
                assert!(!failure.diagnostics.accepted);
            }
        }
    }

    #[test]
    fn test_diagnostic_refinement_retains_unrepresentable_failure() {
        use basis_probe::Direction;
        use basis_probe::scaling::Scaling;
        use basis_probe::scaling::safeguards::recovery_study::{DiagnosticStop, refinement_trial};
        let report = refinement_trial(
            sparse_test_basis(&array![[1e-308]]),
            Scaling::new(array![1.], array![1.]).unwrap(),
            &array![10.],
            Direction::Normal,
            3,
        );
        assert!(report.candidate.is_none());
        assert!(matches!(report.stop, DiagnosticStop::NumericalFailure(_)));
        assert_eq!(report.diagnostics.refactor_attempts, 1);
        assert!(report.diagnostics.raw_solves <= 5);
        assert!(report.steps.is_empty());
        assert!(!report.diagnostics.accepted);
    }

    #[test]
    fn test_sparse_basis_copied_import_solves_original_equations() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};

        // Columns of [[0,2,0], [0,0,3], [4,5,6]]; answer [1,-2,3].
        let mut rows = vec![2, 0, 2, 1, 2];
        let mut coefficients = vec![4., 2., 5., 3., 6.];
        let matrix = SparseColumns::from_csc(3, &[0, 1, 3, 5], &rows, &coefficients).unwrap();
        rows.fill(0);
        coefficients.fill(f64::NAN);
        let mut basis = RecoveringBasis::factor(matrix, RecoveryPolicy::default()).unwrap();
        for (direction, rhs) in [
            (Direction::Normal, array![-4., 9., 12.]),
            (Direction::Transpose, array![12., 17., 12.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert!(
                (&report.values - &array![1., -2., 3.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
            assert!(report.backward_error <= 1e-12);
        }
    }

    #[test]
    fn test_sparse_basis_pattern_replacements_match_independent_dense_equations() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};
        for max_updates in [2, usize::MAX] {
            let sparse =
                SparseColumns::from_csc(3, &[0, 1, 3, 5], &[2, 0, 2, 1, 2], &[4., 2., 5., 3., 6.])
                    .unwrap();
            let policy = RecoveryPolicy {
                max_updates,
                ..RecoveryPolicy::default()
            };
            let mut basis = RecoveringBasis::factor(sparse, policy).unwrap();
            let mut original = array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]];
            let known = array![1., -2., 3.];
            for (position, rows, values) in [
                (0, vec![0, 1, 2], vec![1., 1., 4.]),
                (2, vec![0, 1, 2], vec![1., -2., 3.]),
                (0, vec![0, 2], vec![2., 1.]),
                (1, vec![0, 1, 2], vec![-1., 3., 2.]),
            ] {
                basis
                    .replace_sparse_column(position, &rows, &values)
                    .unwrap();
                original.column_mut(position).fill(0.);
                for (&row, &value) in rows.iter().zip(&values) {
                    original[[row, position]] = value;
                }
                let mut reference = RecoveringBasis::factor(original.clone(), policy).unwrap();
                for direction in [Direction::Normal, Direction::Transpose] {
                    let rhs = match direction {
                        Direction::Normal => original.dot(&known),
                        Direction::Transpose => original.t().dot(&known),
                    };
                    let answer = basis.solve(&rhs, direction).unwrap();
                    let dense = reference.solve(&rhs, direction).unwrap();
                    assert!((&answer.values - &known).iter().all(|v| v.abs() < 1e-10));
                    assert!(
                        (&answer.values - &dense.values)
                            .iter()
                            .all(|v| v.abs() < 1e-10)
                    );
                    assert!((answer.residual_inf - dense.residual_inf).abs() < 1e-12);
                    assert!(answer.backward_error <= 1e-12);
                }
            }
        }
    }

    #[test]
    fn test_sparse_basis_rejects_malformed_csc_and_handles_explicit_zeros() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};
        for (n, offsets, rows, values) in [
            (0, vec![0], vec![], vec![]),
            (usize::MAX, vec![0], vec![], vec![]),
            (2, vec![0, 1], vec![0], vec![1.]),
            (2, vec![1, 1, 1], vec![0], vec![1.]),
            (2, vec![0, 2, 1], vec![0], vec![1.]),
            (2, vec![0, 1, 2], vec![0], vec![1.]),
            (2, vec![0, 1, 1], vec![2], vec![1.]),
            (2, vec![0, 2, 2], vec![1, 0], vec![1., 2.]),
            (2, vec![0, 2, 2], vec![0, 0], vec![0., 1.]),
            (2, vec![0, 1, 1], vec![0], vec![]),
            (2, vec![0, 1, 1], vec![0], vec![f64::NAN]),
            (2, vec![0, 1, 1], vec![0], vec![f64::INFINITY]),
        ] {
            assert!(SparseColumns::from_csc(n, &offsets, &rows, &values).is_err());
        }
        let sparse =
            SparseColumns::from_csc(2, &[0, 2, 4], &[0, 1, 0, 1], &[2., 0., 0., 3.]).unwrap();
        let mut basis = RecoveringBasis::factor(sparse, RecoveryPolicy::default()).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let result = basis.solve(&array![2., -3.], direction).unwrap();
            assert!(
                (&result.values - &array![1., -1.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
        }
    }

    #[test]
    fn test_sparse_basis_rejections_preserve_accepted_columns() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};
        let sparse =
            SparseColumns::from_csc(2, &[0, 2, 4], &[0, 1, 0, 1], &[2., 1., 1., 2.]).unwrap();
        let mut basis = RecoveringBasis::factor(sparse, RecoveryPolicy::default()).unwrap();
        let original = array![[2., 1.], [1., 2.]];
        for (position, rows, values, numerical) in [
            (2, vec![0], vec![1.], false),
            (0, vec![0, 0], vec![1., 2.], false),
            (0, vec![1, 0], vec![1., 2.], false),
            (0, vec![2], vec![1.], false),
            (0, vec![0], vec![], false),
            (0, vec![0], vec![f64::NAN], false),
            (0, vec![], vec![], true),
            (0, vec![0, 1], vec![1., 2.], true),
        ] {
            let before = basis.diagnostics().attempts;
            assert!(
                basis
                    .replace_sparse_column(position, &rows, &values)
                    .is_err()
            );
            assert!(basis.diagnostics().attempts - before <= 1);
            if !numerical {
                assert_eq!(basis.diagnostics().attempts, before);
            }
            if numerical {
                let mut dense =
                    RecoveringBasis::factor(original.clone(), RecoveryPolicy::default()).unwrap();
                let mut candidate = Array1::zeros(2);
                for (&i, &v) in rows.iter().zip(&values) {
                    candidate[i] = v;
                }
                assert!(dense.replace_column(position, &candidate).is_err());
            }
            for direction in [Direction::Normal, Direction::Transpose] {
                let report = basis.solve(&array![3., 0.], direction).unwrap();
                assert!(
                    (&report.values - &array![2., -1.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
        }
        for (offsets, rows, values, dense) in [
            (vec![0, 1, 1], vec![0], vec![1.], array![[1., 0.], [0., 0.]]),
            (
                vec![0, 2, 4],
                vec![0, 1, 0, 1],
                vec![1., 1., 1., 1.],
                array![[1., 1.], [1., 1.]],
            ),
        ] {
            let sparse = SparseColumns::from_csc(2, &offsets, &rows, &values).unwrap();
            assert!(RecoveringBasis::factor(sparse, RecoveryPolicy::default()).is_err());
            assert!(RecoveringBasis::factor(dense, RecoveryPolicy::default()).is_err());
        }
    }

    #[test]
    fn test_sparse_basis_recovers_actual_candidates_and_eta_overflow() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};
        let sparse = SparseColumns::from_csc(2, &[0, 1, 2], &[0, 1], &[1e14, 1.]).unwrap();
        let mut basis = RecoveringBasis::factor(sparse, RecoveryPolicy::default()).unwrap();
        basis.replace_sparse_column(0, &[0, 1], &[1., 1.]).unwrap();
        assert_eq!(
            basis.diagnostics().last_trigger,
            Some(RefactorTrigger::ReplacementCheck)
        );
        assert_eq!(basis.diagnostics().attempts, 1);
        for (direction, rhs) in [
            (Direction::Normal, array![1., -1.]),
            (Direction::Transpose, array![-1., -2.]),
        ] {
            let answer = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(
                &array![[1., 0.], [1., 1.]],
                &rhs,
                &array![1., -2.],
                direction,
                &answer,
            );
        }
        for (initial, current, rhs, known, direction) in [
            (
                1e-150,
                1e150,
                array![1e200, 1e-150],
                array![1e50, 1.],
                Direction::Normal,
            ),
            (
                1e150,
                1e-150,
                array![1e150, 1e-150],
                array![1e300, 1.],
                Direction::Transpose,
            ),
        ] {
            let sparse =
                SparseColumns::from_csc(2, &[0, 1, 2], &[0, 1], &[initial, initial]).unwrap();
            let mut basis = RecoveringBasis::factor(sparse, RecoveryPolicy::default()).unwrap();
            basis.replace_sparse_column(0, &[0], &[current]).unwrap();
            let mut matrix = array![[current, 0.], [0., initial]];
            if matches!(direction, Direction::Transpose) {
                basis.replace_sparse_column(1, &[1], &[current]).unwrap();
                matrix[[1, 1]] = current;
            }
            let answer = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&matrix, &rhs, &known, direction, &answer);
            assert_eq!(
                basis.diagnostics().last_trigger,
                Some(RefactorTrigger::SolveCheck)
            );
            assert_eq!(basis.diagnostics().attempts, 1);
            assert_eq!(basis.update_count(), 0);
            basis
                .replace_sparse_column(1, &[1], &[2. * matrix[[1, 1]]])
                .unwrap();
            matrix[[1, 1]] *= 2.;
            for direction in [Direction::Normal, Direction::Transpose] {
                let known = array![1., -2.];
                let rhs = match direction {
                    Direction::Normal => matrix.dot(&known),
                    Direction::Transpose => matrix.t().dot(&known),
                };
                let answer = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(&matrix, &rhs, &known, direction, &answer);
            }
        }
    }

    #[test]
    fn test_sparse_basis_failed_requests_bound_recovery_and_allow_continuation() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};
        for (coefficient, rhs, policy) in [
            (1e-100, 1e300, RecoveryPolicy::default()),
            (
                49.,
                1.,
                RecoveryPolicy {
                    backward_error_limit: 0.,
                    ..RecoveryPolicy::default()
                },
            ),
        ] {
            let sparse = SparseColumns::from_csc(1, &[0, 1], &[0], &[1.]).unwrap();
            let mut basis = RecoveringBasis::factor(sparse, policy).unwrap();
            basis
                .replace_sparse_column(0, &[0], &[coefficient])
                .unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                for invalid in [array![f64::NAN], array![1., 2.]] {
                    let before = basis.diagnostics().attempts;
                    assert!(basis.solve(&invalid, direction).is_err());
                    assert_eq!(basis.diagnostics().attempts, before);
                }
                let before = basis.diagnostics().attempts;
                assert!(basis.solve(&array![rhs], direction).is_err());
                assert_eq!(basis.diagnostics().attempts - before, 1);
                let result = basis.solve(&array![coefficient], direction).unwrap();
                assert!((result.values[0] - 1.).abs() < 1e-10);
            }
        }
    }

    #[test]
    fn test_sparse_basis_storage_tracks_pattern_and_refactorization() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{RecoveringBasis, RecoveryPolicy};
        let sparse = SparseColumns::from_csc(3, &[0, 1, 2, 3], &[0, 1, 2], &[2., 2., 2.]).unwrap();
        let mut basis = RecoveringBasis::factor(
            sparse,
            RecoveryPolicy {
                max_updates: 2,
                ..RecoveryPolicy::default()
            },
        )
        .unwrap();
        assert_eq!(basis.storage_stats().nonzeros, 3);
        assert_eq!(basis.storage_stats().eta_entries, 0);
        let mut rows = vec![0, 1, 2];
        let mut values = vec![3., 0., 0.5];
        basis.replace_sparse_column(0, &rows, &values).unwrap();
        rows.fill(0);
        values.fill(f64::NAN);
        assert_eq!(basis.storage_stats().nonzeros, 4);
        assert_eq!(basis.storage_stats().eta_entries, 3);
        basis.replace_sparse_column(0, &[0], &[4.]).unwrap();
        assert_eq!(basis.storage_stats().nonzeros, 3);
        assert_eq!(basis.storage_stats().eta_entries, 0);
        assert_eq!(basis.diagnostics().attempts, 1);
        let result = basis
            .solve(&array![4., -4., 6.], basis_probe::Direction::Normal)
            .unwrap();
        assert!(
            (&result.values - &array![1., -2., 3.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
    }

    #[test]
    fn test_sparse_basis_larger_case_matches_external_dense_oracle() {
        use basis_probe::storage::SparseColumns;
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};
        let n = 256;
        let offsets: Vec<_> = (0..=n).collect();
        let rows: Vec<_> = (0..n).collect();
        let sparse = SparseColumns::from_csc(n, &offsets, &rows, &vec![4.; n]).unwrap();
        let mut basis = RecoveringBasis::factor(
            sparse,
            RecoveryPolicy {
                max_updates: 3,
                ..RecoveryPolicy::default()
            },
        )
        .unwrap();
        // This dense square is exclusively the external test oracle.
        let mut original = Array2::eye(n) * 4.;
        let known = Array1::from_iter((0..n).map(|i| (i % 7) as f64 / 4. - 0.5));
        for step in 0..9 {
            let p = step * 7;
            basis
                .replace_sparse_column(p, &[p, p + 3], &[5., 0.25])
                .unwrap();
            original[[p, p]] = 5.;
            original[[p + 3, p]] = 0.25;
            for direction in [Direction::Normal, Direction::Transpose] {
                let rhs = match direction {
                    Direction::Normal => original.dot(&known),
                    Direction::Transpose => original.t().dot(&known),
                };
                let result = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(&original, &rhs, &known, direction, &result);
            }
        }
        assert_eq!(basis.storage_stats().dimension, n);
        assert_eq!(basis.storage_stats().nonzeros, n + 9);
        assert_eq!(basis.storage_stats().eta_entries, 0);
        assert_eq!(basis.diagnostics().attempts, 3);
    }

    #[test]
    fn test_scaled_basis_returns_original_normal_and_transpose_answers() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        let matrix = array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]];
        for (rows, columns) in [
            (array![1., 1., 1.], array![1., 1., 1.]),
            (array![0.5, 2., 0.25], array![1., 1., 1.]),
            (array![1., 1., 1.], array![4., 0.5, 2.]),
            (array![0.5, 2., 0.25], array![4., 0.5, 2.]),
        ] {
            let mut basis = ScaledBasis::factor(
                matrix.clone(),
                Scaling::new(rows, columns).unwrap(),
                RecoveryPolicy::default(),
            )
            .unwrap();
            for (direction, rhs) in [
                (Direction::Normal, array![-4., 9., 12.]),
                (Direction::Transpose, array![12., 17., 12.]),
            ] {
                let report = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(
                    &matrix,
                    &rhs,
                    &array![1., -2., 3.],
                    direction,
                    &report.solve,
                );
                assert!(report.solve.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
            }
        }
    }

    #[test]
    fn test_scaled_basis_replacements_refactorization_and_rejection_preserve_coordinates() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy, RefactorTrigger};

        let mut current = array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]];
        let scaling = || Scaling::new(array![0.5, 2., 0.25], array![4., 0.5, 2.]).unwrap();
        let mut basis = ScaledBasis::factor(
            current.clone(),
            scaling(),
            RecoveryPolicy {
                max_updates: 2,
                ..RecoveryPolicy::default()
            },
        )
        .unwrap();
        for (step, (position, column)) in [
            (0, array![1., 1., 4.]),
            (2, array![1., -2., 3.]),
            (0, array![2., 0., 1.]),
            (1, array![-1., 3., 2.]),
        ]
        .into_iter()
        .enumerate()
        {
            basis.replace_column(position, &column).unwrap();
            current.column_mut(position).assign(&column);
            if step % 2 == 1 {
                assert_eq!(
                    basis.diagnostics().last_trigger,
                    Some(RefactorTrigger::UpdateLimit)
                );
            }
            assert!(
                basis
                    .replace_column(0, &current.column(1).to_owned())
                    .is_err()
            );
            let mut fresh =
                ScaledBasis::factor(current.clone(), scaling(), RecoveryPolicy::default()).unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                let matrix = match direction {
                    Direction::Normal => current.view(),
                    Direction::Transpose => current.t(),
                };
                let rhs = matrix.dot(&array![1., -2., 3.]);
                let report = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(
                    &current,
                    &rhs,
                    &array![1., -2., 3.],
                    direction,
                    &report.solve,
                );
                let reference = fresh.solve(&rhs, direction).unwrap();
                assert!(
                    (&report.solve.values - &reference.solve.values)
                        .iter()
                        .all(|v| v.abs() <= 1e-10)
                );
            }
        }
    }

    #[test]
    fn test_scaled_basis_automatic_equilibration_modes() {
        use basis_probe::scaling::{ScaledBasis, Scaling, ScalingMode};
        use basis_probe::{Direction, RecoveryPolicy};

        let matrix = array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]];
        for mode in [
            ScalingMode::None,
            ScalingMode::Rows,
            ScalingMode::Columns,
            ScalingMode::RowsAndColumns,
        ] {
            let mut basis = ScaledBasis::factor(
                matrix.clone(),
                Scaling::equilibrate(&matrix, mode).unwrap(),
                RecoveryPolicy::default(),
            )
            .unwrap();
            for (direction, rhs) in [
                (Direction::Normal, array![-4., 9., 12.]),
                (Direction::Transpose, array![12., 17., 12.]),
            ] {
                let report = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(
                    &matrix,
                    &rhs,
                    &array![1., -2., 3.],
                    direction,
                    &report.solve,
                );
            }
        }
    }

    #[test]
    fn test_scaled_basis_rejects_lossy_underflow_and_keeps_previous_basis() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        let mut basis = ScaledBasis::factor(
            array![[1.]],
            Scaling::new(array![1e-20], array![1.]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        // This product is nonzero but has lost significant bits in subnormal rounding.
        assert!(basis.replace_column(0, &array![1e-300]).is_err());
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![2.], direction).unwrap();
            assert_basis_accuracy(
                &array![[1.]],
                &array![2.],
                &array![2.],
                direction,
                &report.solve,
            );
        }
    }

    #[test]
    fn test_scaled_basis_rejects_invalid_and_unrepresentable_transformations() {
        use basis_probe::scaling::{ScaledBasis, Scaling, ScalingMode};
        use basis_probe::{Direction, RecoveryPolicy};

        for (rows, columns) in [
            (array![], array![]),
            (array![1.], array![1., 1.]),
            (array![0.], array![1.]),
            (array![-1.], array![1.]),
            (array![f64::NAN], array![1.]),
            (array![1.], array![f64::INFINITY]),
            (array![f64::from_bits(1)], array![1.]),
        ] {
            assert!(Scaling::new(rows, columns).is_err());
        }
        for matrix in [
            Array2::zeros((0, 0)),
            Array2::ones((2, 3)),
            array![[f64::NAN]],
            array![[1., 2.], [0., 0.]],
            array![[1., 0.], [2., 0.]],
        ] {
            assert!(Scaling::equilibrate(&matrix, ScalingMode::RowsAndColumns).is_err());
        }
        for (matrix, rows, columns) in [
            (array![[1., 2.]], array![1.], array![1.]),
            (array![[1., 2.], [2., 4.]], array![0.5, 2.], array![2., 0.5]),
            (array![[0.]], array![1.], array![1.]),
            (array![[f64::INFINITY]], array![1.], array![1.]),
            (array![[1e308]], array![10.], array![1.]),
            (array![[f64::from_bits(1)]], array![0.5], array![1.]),
        ] {
            assert!(
                ScaledBasis::factor(
                    matrix,
                    Scaling::new(rows, columns).unwrap(),
                    RecoveryPolicy::default()
                )
                .is_err()
            );
        }
        let mut basis = ScaledBasis::factor(
            array![[1.]],
            Scaling::new(array![1e100], array![1e-100]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for (rhs, direction) in [
            (array![1e250], Direction::Normal),
            (array![1e-250], Direction::Transpose),
            (array![f64::NAN], Direction::Normal),
            (array![1., 2.], Direction::Transpose),
        ] {
            assert!(basis.solve(&rhs, direction).is_err());
        }
        for (position, column) in [
            (1, array![1.]),
            (0, array![1., 2.]),
            (0, array![f64::INFINITY]),
        ] {
            assert!(basis.replace_column(position, &column).is_err());
        }
        assert_eq!(basis.diagnostics().attempts, 0);
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![0.], direction).unwrap();
            assert_eq!(report.solve.values, array![0.]);
            assert_eq!(report.solve.backward_error, 0.);
        }
        // Transforming back can overflow or underflow even after a finite inner solve.
        for (matrix, columns) in [
            (array![[1e-200]], array![1e200]),
            (array![[1e200]], array![1e-200]),
        ] {
            let rhs = if columns[0] > 1. {
                array![1e200]
            } else {
                array![1e-200]
            };
            let mut basis = ScaledBasis::factor(
                matrix,
                Scaling::new(array![1.], columns).unwrap(),
                RecoveryPolicy::default(),
            )
            .unwrap();
            assert!(basis.solve(&rhs, Direction::Normal).is_err());
        }
    }

    #[test]
    fn test_scaled_basis_numerical_recovery_and_continuation() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy, RefactorTrigger};

        let mut basis = ScaledBasis::factor(
            array![[1e14, 0.], [0., 1.]],
            Scaling::new(array![0.5, 2.], array![2., 0.25]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        basis.replace_column(0, &array![1., 1.]).unwrap();
        assert_eq!(
            basis.diagnostics().last_trigger,
            Some(RefactorTrigger::ReplacementCheck)
        );
        assert_eq!(basis.diagnostics().attempts, 1);
        basis.replace_column(1, &array![1., 2.]).unwrap();
        let matrix = array![[1., 1.], [1., 2.]];
        for (direction, rhs) in [
            (Direction::Normal, array![-1., -3.]),
            (Direction::Transpose, array![-1., -3.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&matrix, &rhs, &array![1., -2.], direction, &report.solve);
        }
    }

    #[test]
    fn test_scaled_basis_solves_rounded_rhs_without_claiming_generating_vector_accuracy() {
        use basis_probe::scaling::{ScaledBasis, Scaling, ScalingMode};
        use basis_probe::{Direction, RecoveryPolicy};

        // In f64, 1e16 + 1 rounds to 1e16. The exact supplied system has
        // a different answer from the vector [1, 1] that generated its RHS.
        let matrix = array![[1., 0.], [1e16, 1.]];
        let mut basis = ScaledBasis::factor(
            matrix.clone(),
            Scaling::equilibrate(&matrix, ScalingMode::RowsAndColumns).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for (direction, rhs, rounded_answer) in [
            (Direction::Normal, array![1., 1e16], array![1., 0.]),
            (Direction::Transpose, array![1e16, 1.], array![0., 1.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&matrix, &rhs, &rounded_answer, direction, &report.solve);
            assert!(
                (&report.solve.values - &array![1., 1.])
                    .iter()
                    .any(|v| v.abs() > 0.5)
            );
        }
    }

    #[test]
    fn test_scaled_basis_rejects_singular_original_despite_transformation_rounding() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        let scaling = || Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap();
        // Independent products perturb the rank-one matrix enough for scaled
        // LU to return huge finite values with deceptively small backward error.
        assert!(
            ScaledBasis::factor(
                array![[1., 1.], [1., 1.]],
                scaling(),
                RecoveryPolicy::default()
            )
            .is_err()
        );
        let matrix = array![[1., 0.], [1., 1.]];
        let mut basis =
            ScaledBasis::factor(matrix.clone(), scaling(), RecoveryPolicy::default()).unwrap();
        assert!(basis.replace_column(1, &array![1., 1.]).is_err());
        for (direction, rhs) in [
            (Direction::Normal, array![1., -1.]),
            (Direction::Transpose, array![-1., -2.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&matrix, &rhs, &array![1., -2.], direction, &report.solve);
        }
    }

    #[test]
    fn test_basis_update_limit_refactorizes_and_continues_solving() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};

        let mut current = array![[2., 1.], [0., 3.]];
        let mut basis = RecoveringBasis::factor(
            current.clone(),
            RecoveryPolicy {
                max_updates: 2,
                ..RecoveryPolicy::default()
            },
        )
        .unwrap();
        for (step, (position, column)) in [
            (0, array![4., 2.]),
            (1, array![1., 4.]),
            (0, array![3., -1.]),
        ]
        .into_iter()
        .enumerate()
        {
            basis.replace_column(position, &column).unwrap();
            current.column_mut(position).assign(&column);
            assert_eq!(basis.update_count(), (step + 1) % 2);
            if step == 1 {
                assert_eq!(
                    basis.diagnostics().last_trigger,
                    Some(RefactorTrigger::UpdateLimit)
                );
                assert_eq!(basis.diagnostics().attempts, 1);
                assert_eq!(basis.diagnostics().refactorizations, 1);
            }
            for direction in [Direction::Normal, Direction::Transpose] {
                let matrix = match direction {
                    Direction::Normal => current.view(),
                    Direction::Transpose => current.t(),
                };
                let known = array![1., -2.];
                let rhs = matrix.dot(&known);
                let report = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(&current, &rhs, &known, direction, &report);
            }
        }
    }

    #[test]
    fn test_basis_recovers_unusable_pivot_by_factoring_actual_candidate() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};

        let mut basis =
            RecoveringBasis::factor(array![[1e14, 0.], [0., 1.]], RecoveryPolicy::default())
                .unwrap();
        // d = [1e-14, 1] has an unusable relative pivot, but the actual
        // requested basis [[1, 0], [1, 1]] is well conditioned.
        basis.replace_column(0, &array![1., 1.]).unwrap();
        assert_eq!(
            basis.diagnostics().last_trigger,
            Some(RefactorTrigger::ReplacementCheck)
        );
        assert_eq!(basis.diagnostics().attempts, 1);
        assert_eq!(basis.diagnostics().refactorizations, 1);
        assert_eq!(basis.update_count(), 0);
        basis.replace_column(1, &array![1., 2.]).unwrap();
        let current = array![[1., 1.], [1., 2.]];
        for direction in [Direction::Normal, Direction::Transpose] {
            let matrix = match direction {
                Direction::Normal => current.view(),
                Direction::Transpose => current.t(),
            };
            let known = array![1., -2.];
            let rhs = matrix.dot(&known);
            let report = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&current, &rhs, &known, direction, &report);
        }
    }

    fn assert_basis_accuracy(
        matrix: &Array2<f64>,
        rhs: &Array1<f64>,
        known: &Array1<f64>,
        direction: basis_probe::Direction,
        report: &basis_probe::SolveReport,
    ) {
        let matrix = match direction {
            basis_probe::Direction::Normal => matrix.view(),
            basis_probe::Direction::Transpose => matrix.t(),
        };
        let known_norm = known.iter().fold(1_f64, |m, v| m.max(v.abs()));
        assert!(report.values.iter().all(|v| v.is_finite()));
        assert!(
            (&report.values - known)
                .iter()
                .all(|v| v.abs() / known_norm <= 1e-10)
        );
        let residual = &matrix.dot(&report.values) - rhs;
        assert!(residual.iter().all(|v| v.is_finite()));
        let residual_inf = residual.iter().fold(0_f64, |m, v| m.max(v.abs()));
        let matrix_norm = matrix
            .rows()
            .into_iter()
            .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
            .fold(0_f64, f64::max);
        let x_norm = report.values.iter().fold(0_f64, |m, v| m.max(v.abs()));
        let rhs_norm = rhs.iter().fold(0_f64, |m, v| m.max(v.abs()));
        let scale = matrix_norm * x_norm + rhs_norm;
        assert!(scale.is_finite());
        assert!(residual_inf / scale <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_recovers_stressed_normal_and_transpose_solves() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};

        for (initial, column, rhs, known, direction) in [
            (
                array![[1e-150, 0.], [0., 1e-150]],
                array![1e150, 0.],
                array![1e200, 1e-150],
                array![1e50, 1.],
                Direction::Normal,
            ),
            (
                array![[1e150, 0.], [0., 1e150]],
                array![1e-150, 0.],
                array![1e150, 1e-150],
                array![1e300, 1.],
                Direction::Transpose,
            ),
        ] {
            let mut current = initial.clone();
            let mut basis = RecoveringBasis::factor(initial, RecoveryPolicy::default()).unwrap();
            basis.replace_column(0, &column).unwrap();
            current.column_mut(0).assign(&column);
            if matches!(direction, Direction::Transpose) {
                let second = array![0., column[0]];
                basis.replace_column(1, &second).unwrap();
                current.column_mut(1).assign(&second);
            }
            assert_eq!(basis.diagnostics().attempts, 0);
            let report = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&current, &rhs, &known, direction, &report);
            assert_eq!(
                basis.diagnostics().last_trigger,
                Some(RefactorTrigger::SolveCheck)
            );
            assert_eq!(basis.diagnostics().attempts, 1);
            assert_eq!(basis.diagnostics().refactorizations, 1);
            assert_eq!(basis.update_count(), 0);
            // Continue updating the recovered basis and check both directions.
            let next = &current.column(1).to_owned() * 2.;
            basis.replace_column(1, &next).unwrap();
            current.column_mut(1).assign(&next);
            for direction in [Direction::Normal, Direction::Transpose] {
                let known = array![1., -2.];
                let rhs = match direction {
                    Direction::Normal => current.dot(&known),
                    Direction::Transpose => current.t().dot(&known),
                };
                let report = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(&current, &rhs, &known, direction, &report);
            }
        }
    }

    #[test]
    fn test_basis_overflowing_products_cancel_in_both_directions() {
        use basis_probe::{Basis, Direction};

        let m = 2_f64.powi(1023);
        let matrix = array![[m, -m], [0., 1.]];
        for direction in [Direction::Normal, Direction::Transpose] {
            let a = match direction {
                Direction::Normal => matrix.clone(),
                Direction::Transpose => matrix.t().to_owned(),
            };
            let basis = Basis::factor(sparse_test_basis(&a)).unwrap();
            let report = basis.solve(&array![0., 2.], direction).unwrap();
            // M(x - y) = 0 and y = 2. Neither Mx nor My fits in f64.
            let [x, y] = [report.values[0], report.values[1]];
            assert!((m * (x - y)).abs() < 1e-9);
            assert!((y - 2.).abs() < 1e-9);
            assert!(report.residual_inf < 1e-9);
        }
    }

    #[test]
    fn test_basis_overflowing_products_preserve_finite_residual() {
        use basis_probe::{Basis, Direction, RecoveringBasis, RecoveryPolicy};

        let m = 2_f64.powi(1023);
        let matrix = array![[m, -m], [0., 1.]];
        let rhs = array![1., 2.];
        for direction in [Direction::Normal, Direction::Transpose] {
            let a = match direction {
                Direction::Normal => matrix.clone(),
                Direction::Transpose => matrix.t().to_owned(),
            };
            // x = 2 + 1/M rounds to 2. The residual is one even though
            // the backward error 1/(4M + 2) is subnormal.
            let basis = Basis::factor(a.clone()).unwrap();
            let report = basis.solve(&rhs, direction).unwrap();
            let residual = (m * (report.values[0] - report.values[1]) - 1.).abs();
            assert!((residual - 1.).abs() < 1e-9);
            assert!((report.residual_inf - residual).abs() < 1e-9);
            assert!((report.backward_error * m - 0.25).abs() < 1e-14);
            let policy = RecoveryPolicy {
                backward_error_limit: 0.125 / m,
                ..RecoveryPolicy::default()
            };
            let mut strict = RecoveringBasis::factor(a, policy).unwrap();
            let error = strict.solve(&rhs, direction).err().expect("above limit");
            assert!(error.contains("inaccurate solve"), "{error}");
        }
    }

    #[test]
    fn test_basis_overflowing_backward_error_scale() {
        use basis_probe::{Basis, Direction};

        let big = 2_f64.powi(1023);
        let matrix = array![[49., 0.], [0., 1.]];
        let basis = Basis::factor(sparse_test_basis(&matrix)).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![big, big], direction).unwrap();
            let residual = (49. * report.values[0] - big).abs();
            assert!(residual > 0.);
            assert!((report.values[1] / big - 1.).abs() < 1e-14);
            assert!((report.residual_inf / residual - 1.).abs() < 1e-14);
            // Divide by big first: the original denominator is 50 * big.
            let expected = (residual / big) / 50.;
            assert!((report.backward_error / expected - 1.).abs() < 1e-14);
        }
    }

    #[test]
    fn test_basis_overflowing_row_and_column_norms() {
        use basis_probe::{Basis, Direction};

        let big = 2_f64.powi(1023);
        // Both norms are 2 * big. The last equation contributes a small
        // rounding residual, independent of the triangular block.
        let coefficient = 49. * 2_f64.powi(1015);
        let matrix = array![[big, big, 0.], [0., big, 0.], [0., 0., coefficient]];
        let basis = Basis::factor(matrix).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![big, big, big], direction).unwrap();
            let x = report.values[2];
            let residual = (coefficient * x - big).abs();
            assert!(residual > 0. && x > 1.);
            let expected = (residual / big) / (2. * x + 1.);
            assert!((report.backward_error / expected - 1.).abs() < 1e-14);
        }
    }

    #[test]
    fn test_basis_overflowing_scale_rejects_inaccurate_eta_solve() {
        use basis_probe::{Basis, Direction};

        // The intermediate basis has a small relative pivot. The eta
        // subtractions lose precision in both directions even though
        // the final matrix is well conditioned.
        let scale = 2_f64.powi(1022);
        let small = scale * 2_f64.powi(-30);
        let mut basis = Basis::factor(Array2::eye(2) * scale).unwrap();
        basis.replace_column(0, &array![small, scale]).unwrap();
        // Insert a smaller column first to keep its validation finite.
        basis.replace_column(1, &array![small, small]).unwrap();
        basis.replace_column(1, &array![scale, scale]).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let error = basis
                .solve(&array![scale / 3., 2. * scale], direction)
                .err()
                .expect("eta cancellation exceeds the default tolerance");
            assert!(error.contains("inaccurate solve"), "{error}");
        }
    }

    #[test]
    fn test_basis_overflowing_scale_preserves_zero_tolerance() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};

        let policy = RecoveryPolicy {
            backward_error_limit: 0.,
            ..RecoveryPolicy::default()
        };
        let mut basis = RecoveringBasis::factor(Array2::eye(2), policy).unwrap();
        basis.replace_column(0, &array![49., 0.]).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            // The first residual is nonzero but its normalized ratio is
            // smaller than the least positive binary64 number.
            let error = basis
                .solve(&array![2_f64.powi(-10), 2_f64.powi(1023)], direction)
                .err()
                .expect("zero tolerance requires exact equations");
            assert!(error.contains("inaccurate solve"), "{error}");
        }
    }

    #[test]
    fn test_basis_configurable_checks_bound_unrecoverable_accuracy_failure() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};

        // 49 * (1 / 49) does not round back to exactly one. Requiring zero
        // backward error deliberately rejects this otherwise useful solve.
        let policy = RecoveryPolicy {
            backward_error_limit: 0.,
            ..RecoveryPolicy::default()
        };
        let mut basis = RecoveringBasis::factor(array![[1.]], policy).unwrap();
        basis.replace_column(0, &array![49.]).unwrap();
        let error = basis
            .solve(&array![1.], Direction::Normal)
            .err()
            .expect("strict accuracy failure");
        assert!(error.contains("numerical failure") && error.contains("inaccurate solve"));
        assert_eq!(
            basis.diagnostics().last_trigger,
            Some(RefactorTrigger::SolveCheck)
        );
        assert_eq!(basis.diagnostics().attempts, 1);
        assert_eq!(basis.diagnostics().refactorizations, 1);
        // The rejected retry does not change the requested matrix or tolerance.
        assert!(basis.solve(&array![1.], Direction::Transpose).is_err());
        assert_eq!(basis.diagnostics().attempts, 2);
    }

    #[test]
    fn test_basis_configurable_pivot_check_triggers_candidate_refactorization() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};

        let policy = RecoveryPolicy {
            pivot_ratio_limit: 0.5,
            ..RecoveryPolicy::default()
        };
        let mut basis = RecoveringBasis::factor(Array2::eye(2), policy).unwrap();
        basis.replace_column(0, &array![1., 4.]).unwrap();
        assert_eq!(
            basis.diagnostics().last_trigger,
            Some(RefactorTrigger::ReplacementCheck)
        );
        assert_eq!(basis.diagnostics().attempts, 1);
        let current = array![[1., 0.], [4., 1.]];
        for (direction, rhs) in [
            (Direction::Normal, array![1., 2.]),
            (Direction::Transpose, array![-7., -2.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert_basis_accuracy(&current, &rhs, &array![1., -2.], direction, &report);
        }
    }

    #[test]
    fn test_basis_unrecoverable_replacement_preserves_previous_basis() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy, RefactorTrigger};

        for (limit, trigger) in [
            (1, RefactorTrigger::UpdateLimit),
            (8, RefactorTrigger::ReplacementCheck),
        ] {
            let mut basis = RecoveringBasis::factor(
                array![[2., 1.], [0., 3.]],
                RecoveryPolicy {
                    max_updates: limit,
                    ..RecoveryPolicy::default()
                },
            )
            .unwrap();
            // Replacing column 0 by column 1 makes the requested basis singular.
            let error = basis.replace_column(0, &array![1., 3.]).unwrap_err();
            assert!(error.contains("numerical failure"));
            assert_eq!(basis.diagnostics().last_trigger, Some(trigger));
            assert_eq!(basis.diagnostics().attempts, 1);
            assert_eq!(basis.update_count(), 0);
            for (direction, rhs) in [
                (Direction::Normal, array![0., -6.]),
                (Direction::Transpose, array![2., -5.]),
            ] {
                let report = basis.solve(&rhs, direction).unwrap();
                assert_basis_accuracy(
                    &array![[2., 1.], [0., 3.]],
                    &rhs,
                    &array![1., -2.],
                    direction,
                    &report,
                );
            }
        }
    }

    #[test]
    fn test_basis_reports_nonfinite_fresh_solve_and_invalid_recovery_inputs() {
        use basis_probe::{Direction, RecoveringBasis, RecoveryPolicy};

        let mut basis =
            RecoveringBasis::factor(array![[1e-100]], RecoveryPolicy::default()).unwrap();
        let error = basis
            .solve(&array![1e300], Direction::Normal)
            .err()
            .expect("unrepresentable solution");
        assert!(error.contains("numerical failure") && error.contains("nonfinite"));
        assert_eq!(basis.diagnostics().attempts, 1);
        assert_eq!(basis.diagnostics().refactorizations, 1);
        assert!(basis.solve(&array![f64::NAN], Direction::Normal).is_err());
        assert!(basis.replace_column(1, &array![1.]).is_err());
        assert!(basis.replace_column(0, &array![f64::INFINITY]).is_err());
        assert_eq!(basis.diagnostics().attempts, 1); // invalid input never retries
        assert!(
            RecoveringBasis::factor(array![[1., 2.], [2., 4.]], RecoveryPolicy::default()).is_err()
        );
        for policy in [
            RecoveryPolicy {
                max_updates: 0,
                ..RecoveryPolicy::default()
            },
            RecoveryPolicy {
                backward_error_limit: f64::NAN,
                ..RecoveryPolicy::default()
            },
            RecoveryPolicy {
                backward_error_limit: -1.,
                ..RecoveryPolicy::default()
            },
            RecoveryPolicy {
                pivot_ratio_limit: 0.,
                ..RecoveryPolicy::default()
            },
            RecoveryPolicy {
                pivot_ratio_limit: f64::INFINITY,
                ..RecoveryPolicy::default()
            },
        ] {
            assert!(RecoveringBasis::factor(array![[1.]], policy).is_err());
        }
    }

    #[test]
    fn test_basis_single_column_replacement_normal_solve() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        basis.replace_column(0, &array![4., 2.]).unwrap();
        // The actual current basis is [[4, 1], [2, 3]].
        let report = basis.solve(&array![2., -4.], Direction::Normal).unwrap();
        assert!(
            (&report.values - &array![1., -2.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_column_replacement_transpose_solve() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        basis.replace_column(0, &array![4., 2.]).unwrap();
        let report = basis.solve(&array![0., -5.], Direction::Transpose).unwrap();
        assert!(
            (&report.values - &array![1., -2.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_multiple_replacements_match_actual_columns_and_fresh_lu() {
        use super::basis_probe::{Basis, Direction};

        let mut current = array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]];
        let mut updated = Basis::factor(current.clone()).unwrap();
        // Determinants after each replacement: -3, -7, 16, 25.
        // The first two etas do not commute; position 0 is changed twice.
        for (step, (position, column)) in [
            (0, array![1., 1., 4.]),
            (2, array![1., -2., 3.]),
            (0, array![2., 0., 1.]),
            (1, array![-1., 3., 2.]),
        ]
        .into_iter()
        .enumerate()
        {
            updated.replace_column(position, &column).unwrap();
            current.column_mut(position).assign(&column);
            assert_eq!(updated.update_count(), step + 1);
            let fresh = Basis::factor(current.clone()).unwrap();
            for direction in [Direction::Normal, Direction::Transpose] {
                let matrix = match direction {
                    Direction::Normal => current.view(),
                    Direction::Transpose => current.t(),
                };
                for known in [array![1., -2., 3.], array![-3., 1., 2.], array![0., 0., 0.]] {
                    // Independent equations from actual replacement columns,
                    // never reconstructed from the eta representation.
                    let rhs = matrix.dot(&known);
                    let report = updated.solve(&rhs, direction).unwrap();
                    let reference = fresh.solve(&rhs, direction).unwrap();
                    for result in [&report, &reference] {
                        assert!((&result.values - &known).iter().all(|v| v.abs() < 1e-10));
                        let residual = &matrix.dot(&result.values) - &rhs;
                        assert!(residual.iter().all(|v| v.is_finite() && v.abs() < 1e-10));
                        assert!(result.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
                    }
                    assert!(
                        (&report.values - &reference.values)
                            .iter()
                            .all(|v| v.abs() < 1e-10)
                    );
                }
            }
        }
    }

    #[test]
    fn test_basis_rejects_unusable_replacements_without_changing_current_basis() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        basis.replace_column(0, &array![4., 2.]).unwrap();
        for column in [array![0., 0.], array![1e-14, 1.]] {
            // Isolate zero and deliberately tiny relative pivots.
            let mut identity = Basis::factor(Array2::eye(2)).unwrap();
            assert!(
                identity
                    .replace_column(0, &column)
                    .unwrap_err()
                    .contains("unusable replacement pivot")
            );
        }
        assert!(
            basis
                .replace_column(0, &array![1., 3.])
                .unwrap_err()
                .contains("unusable replacement pivot")
        );
        for (position, column) in [
            (2, array![1., 2.]),
            (0, array![1.]),
            (0, array![f64::NAN, 2.]),
            (1, array![1., f64::INFINITY]),
            (0, array![1e308, -1e308]),
        ] {
            assert!(basis.replace_column(position, &column).is_err());
        }
        assert_eq!(basis.update_count(), 1);
        for (direction, rhs) in [
            (Direction::Normal, array![2., -4.]),
            (Direction::Transpose, array![0., -5.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert!(
                (&report.values - &array![1., -2.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
        }
    }

    #[test]
    fn test_basis_replacement_handles_negative_pivots_and_reports_overflow() {
        use super::basis_probe::{Basis, Direction};

        let mut basis = Basis::factor(array![[2.]]).unwrap();
        basis.replace_column(0, &array![-4.]).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let report = basis.solve(&array![8.], direction).unwrap();
            assert!((report.values[0] + 2.).abs() < 1e-10);
        }

        let mut tiny = Basis::factor(array![[1.]]).unwrap();
        assert!(
            tiny.replace_column(0, &array![1e-320])
                .unwrap_err()
                .contains("unusable replacement pivot")
        );
        tiny.replace_column(0, &array![1e-308]).unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            assert!(
                tiny.solve(&array![1e308], direction)
                    .err()
                    .expect("overflow must fail")
                    .contains("nonfinite")
            );
        }
    }

    #[test]
    fn test_basis_normal_solve_with_required_permutation() {
        use super::basis_probe::{Basis, Direction};

        // A zero diagonal forces a nontrivial permutation for LU.
        // The literal right-hand side is B * [1, -2, 3].
        let basis = Basis::factor(array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]])
            .expect("nonsingular basis");
        let report = basis
            .solve(&array![-4., 9., 12.], Direction::Normal)
            .unwrap();
        for (actual, expected) in report.values.iter().zip([1., -2., 3.]) {
            assert!((actual - expected).abs() < 1e-10);
        }
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_transpose_solve_with_required_permutation() {
        use super::basis_probe::{Basis, Direction};

        let basis = Basis::factor(array![[0., 2., 0.], [0., 0., 3.], [4., 5., 6.]]).unwrap();
        // B^T * [1, -2, 3], not B * [1, -2, 3].
        let report = basis
            .solve(&array![12., 17., 12.], Direction::Transpose)
            .unwrap();
        for (actual, expected) in report.values.iter().zip([1., -2., 3.]) {
            assert!((actual - expected).abs() < 1e-10);
        }
        assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
    }

    #[test]
    fn test_basis_rejects_invalid_inputs() {
        use super::basis_probe::{Basis, Direction};

        assert!(Basis::factor(Array2::zeros((0, 0))).is_err());
        assert!(Basis::factor(Array2::zeros((2, 3))).is_err());
        assert!(Basis::factor(array![[f64::NAN]]).is_err());
        assert!(Basis::factor(array![[f64::INFINITY]]).is_err());
        let basis = Basis::factor(array![[2.]]).unwrap();
        assert!(basis.solve(&array![1., 2.], Direction::Normal).is_err());
        assert!(basis.solve(&array![f64::NAN], Direction::Normal).is_err());
        assert!(
            basis
                .solve(&array![f64::INFINITY], Direction::Transpose)
                .is_err()
        );
    }

    #[test]
    fn test_basis_reports_nonfinite_solution_as_failure() {
        use super::basis_probe::{Basis, Direction};

        let basis = Basis::factor(array![[1e-308]]).unwrap();
        assert!(basis.solve(&array![1e308], Direction::Normal).is_err());
    }

    #[test]
    fn test_basis_reports_singular_system_as_failure() {
        use super::basis_probe::{Basis, Direction};

        // Accept either a factorization error or a checked solve error.
        // A basis-operation failure is not an LP infeasibility claim.
        for matrix in [array![[1., 0.], [0., 0.]], array![[1., 2.], [2., 4.]]] {
            if let Ok(basis) = Basis::factor(matrix) {
                assert!(basis.solve(&array![0., 1.], Direction::Normal).is_err());
            }
        }
    }

    #[test]
    fn test_basis_reuses_factorization_for_distinct_and_zero_rhs() {
        use super::basis_probe::{Basis, Direction};

        let basis = Basis::factor(array![[2., 1.], [0., 3.]]).unwrap();
        for (rhs, direction, expected) in [
            (array![4., 6.], Direction::Normal, array![1., 2.]),
            (array![-2., 5.], Direction::Transpose, array![-1., 2.]),
            (array![0., 0.], Direction::Normal, array![0., 0.]),
            (array![0., 0.], Direction::Transpose, array![0., 0.]),
        ] {
            let report = basis.solve(&rhs, direction).unwrap();
            assert!((&report.values - &expected).iter().all(|v| v.abs() < 1e-10));
            assert!(report.backward_error.is_finite());
            assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
        }
    }

    #[test]
    fn test_simple_maximization() {
        // Maximize 3x + 2y  => Minimize -3x - 2y
        // Subject to:
        // x + y <= 4
        // x + 2y <= 6
        // x, y >= 0

        let c = array![-3.0, -2.0];
        let a = array![[1.0, 1.0], [1.0, 2.0]];
        let b = array![4.0, 6.0];

        let mut solver = SimplexSolver::new(c, a, b);
        let result = solver.solve();

        if let SimplexResult::Optimal(val, x) = result {
            // Max value should be 12 at x=4, y=0 or similar.
            // Wait, 3(4) + 2(0) = 12.
            // 3(2) + 2(2) = 6 + 4 = 10.
            // So x=4, y=0 is better.
            // Our solver returns the objective value of the minimization problem (-12)
            assert!((val + 12.0).abs() < 1e-9);
            assert!((x[0] - 4.0).abs() < 1e-9);
            assert!((x[1] - 0.0).abs() < 1e-9);
        } else {
            panic!("Expected optimal result, got {:?}", result);
        }
    }

    #[test]
    fn test_unbounded() {
        // Maximize x + y  => Minimize -x - y
        // Subject to:
        // x - y <= 1
        // x, y >= 0
        // (y can grow indefinitely, making objective arbitrarily large)

        let c = array![-1.0, -1.0];
        let a = array![[1.0, -1.0]];
        let b = array![1.0];

        let mut solver = SimplexSolver::new(c, a, b);
        let result = solver.solve();

        assert_eq!(result, SimplexResult::Unbounded);
    }

    #[test]
    fn test_reliable_scaled_basis_reports_original_accuracy_in_both_directions() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        let matrix = array![[4., 1.], [2., 3.]];
        let mut basis = ScaledBasis::factor(
            matrix,
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for (direction, rhs, condition) in [
            (Direction::Normal, array![6., 8.], 3.0),
            (Direction::Transpose, array![8., 7.], 3.0),
        ] {
            let report = basis.solve_reliable(&rhs, direction).unwrap();
            assert!(
                (&report.values - &array![1., 2.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
            assert!(report.backward_error <= basis_probe::BACKWARD_ERROR_LIMIT);
            assert!((report.diagnostics.condition_estimate.unwrap() - condition).abs() < 1e-12);
            assert!(report.diagnostics.forward_indicator.unwrap() <= 1e-10);
            assert!(basis.last_reliability().unwrap().failure.is_none());
        }
    }

    #[test]
    fn test_reliable_scaled_basis_rejects_small_residual_and_preserves_basis() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        let delta = 2_f64.powi(-50);
        let matrix = array![[1., 1.], [1., 1. + delta]];
        let mut basis = ScaledBasis::factor(
            matrix,
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let rhs = array![2., 2. + delta];
            let legacy = basis.solve(&rhs, direction).unwrap();
            assert!(legacy.solve.backward_error < 1e-12);
            assert!(
                (&legacy.solve.values - &array![1., 1.])
                    .iter()
                    .any(|v| v.abs() > 1e-10)
            );
            assert!(basis.solve_reliable(&rhs, direction).is_err());
            let diagnostic = basis.last_reliability().unwrap();
            assert!(
                diagnostic
                    .failure
                    .as_ref()
                    .unwrap()
                    .contains("rounding sensitivity")
            );
            assert_eq!(diagnostic.refactorizations, 1);
            assert_eq!(diagnostic.refinements, 0);
            assert_eq!(diagnostic.steps.len(), 2);
        }
        // A valid replacement after failed requests restores a well-conditioned
        // basis; errors did not poison its columns or retry budget.
        basis.replace_column(1, &array![0., 1.]).unwrap();
        let report = basis
            .solve_reliable(&array![1., 3.], Direction::Normal)
            .unwrap();
        assert!(
            (&report.values - &array![1., 2.])
                .iter()
                .all(|v| v.abs() < 1e-10)
        );
    }

    #[test]
    fn test_reliable_scaled_basis_refines_original_equations() {
        use basis_probe::scaling::{ReliabilityPolicy, ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        let matrix = array![[1., 1.], [1., 1.00001]];
        let mut basis = ScaledBasis::factor(
            matrix,
            Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            let result = basis.solve_reliable_with_policy(
                &array![2., 2.00001],
                direction,
                ReliabilityPolicy {
                    max_refinements: 3,
                    forward_error_limit: 9e-11,
                },
            );
            let report = result.unwrap();
            assert!(report.diagnostics.refinements > 0);
            assert!(
                (&report.values - &array![1., 1.])
                    .iter()
                    .all(|v| v.abs() < 1e-10)
            );
        }
    }

    #[test]
    fn test_reliable_scaled_basis_retains_stagnation_and_shared_budget() {
        use basis_probe::scaling::{ReliabilityPolicy, ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};

        for direction in [Direction::Normal, Direction::Transpose] {
            let mut basis = ScaledBasis::factor(
                array![[1., 1.], [1., 1.00001]],
                Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                RecoveryPolicy::default(),
            )
            .unwrap();
            let result = basis.solve_reliable_with_policy(
                &array![0.1, 0.2],
                direction,
                ReliabilityPolicy {
                    max_refinements: 3,
                    forward_error_limit: 8.881874e-11,
                },
            );
            assert!(result.is_err());
            let diagnostics = basis.last_reliability().unwrap();
            assert!(
                diagnostics.events.iter().any(|e| e.contains("stagnated"))
                    || diagnostics.failure.as_ref().unwrap().contains("stagnated")
            );
            assert!(diagnostics.refinements <= 3);
            assert_eq!(diagnostics.refactorizations, 1);
        }
    }

    #[test]
    fn test_reliable_scaled_basis_after_eta_and_fresh_rejects_singular_candidates() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};
        for max_updates in [1, 8] {
            let mut basis = ScaledBasis::factor(
                array![[4., 0.], [2., 3.]],
                Scaling::new(array![0.1, 0.3], array![0.7, 0.9]).unwrap(),
                RecoveryPolicy {
                    max_updates,
                    ..RecoveryPolicy::default()
                },
            )
            .unwrap();
            basis.replace_column(1, &array![1., 3.]).unwrap();
            assert!(basis.replace_column(1, &array![4., 2.]).is_err());
            for (direction, rhs) in [
                (Direction::Normal, array![6., 8.]),
                (Direction::Transpose, array![8., 7.]),
            ] {
                let answer = basis.solve_reliable(&rhs, direction).unwrap();
                assert!(
                    (&answer.values - &array![1., 2.])
                        .iter()
                        .all(|v| v.abs() < 1e-10)
                );
            }
        }
    }

    #[test]
    fn test_reliable_scaled_basis_failed_requests_retain_diagnostics_and_allow_continuation() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};
        let mut basis = ScaledBasis::factor(
            array![[1e-308]],
            Scaling::new(array![1.], array![1.]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            assert!(basis.solve_reliable(&array![f64::NAN], direction).is_err());
            assert_eq!(basis.last_reliability().unwrap().refactorizations, 0);
            assert!(basis.solve_reliable(&array![10.], direction).is_err());
            let diagnostics = basis.last_reliability().unwrap();
            assert_eq!(diagnostics.refactorizations, 1);
            assert_eq!(diagnostics.refinements, 0);
            assert!(diagnostics.failure.as_ref().unwrap().contains("nonfinite"));
            let answer = basis.solve_reliable(&array![1e-308], direction).unwrap();
            assert!((answer.values[0] - 1.).abs() < 1e-10);
        }
    }

    #[test]
    fn test_reliable_scaled_basis_recovers_eta_overflow_once_in_both_directions() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};
        for (initial, current, rhs, expected, direction) in [
            (
                1e-100,
                1e100,
                array![1e250, 1e100],
                array![1e150, 1.],
                Direction::Normal,
            ),
            (
                1e100,
                1e-100,
                array![1e150, 1e-100],
                array![1e250, 1.],
                Direction::Transpose,
            ),
        ] {
            let mut basis = ScaledBasis::factor(
                array![[initial, 0.], [0., initial]],
                Scaling::new(array![1., 1.], array![1., 1.]).unwrap(),
                RecoveryPolicy::default(),
            )
            .unwrap();
            basis.replace_column(0, &array![current, 0.]).unwrap();
            basis.replace_column(1, &array![0., current]).unwrap();
            let answer = basis.solve_reliable(&rhs, direction).unwrap();
            assert_eq!(
                answer.diagnostics.refactorizations, 1,
                "{direction:?}: {:?}",
                answer.diagnostics
            );
            assert!(
                (&answer.values - &expected)
                    .iter()
                    .fold(0_f64, |m, v| m.max(v.abs()))
                    / expected.iter().fold(1_f64, |m, v| m.max(v.abs()))
                    <= 1e-10
            );
            assert_eq!(answer.diagnostics.refinements, 0);
        }
    }

    #[test]
    fn test_reliable_scaled_basis_policy_cannot_loosen_limits_or_unbound_retries() {
        use basis_probe::scaling::{ReliabilityPolicy, ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};
        let mut basis = ScaledBasis::factor(
            array![[1.]],
            Scaling::new(array![1.], array![1.]).unwrap(),
            RecoveryPolicy::default(),
        )
        .unwrap();
        for policy in [
            ReliabilityPolicy {
                max_refinements: 6,
                ..ReliabilityPolicy::default()
            },
            ReliabilityPolicy {
                forward_error_limit: 1e-9,
                ..ReliabilityPolicy::default()
            },
            ReliabilityPolicy {
                forward_error_limit: f64::NAN,
                ..ReliabilityPolicy::default()
            },
        ] {
            assert!(
                basis
                    .solve_reliable_with_policy(&array![1.], Direction::Normal, policy)
                    .is_err()
            );
            assert_eq!(basis.last_reliability().unwrap().refactorizations, 0);
        }
        assert_eq!(
            basis
                .solve_reliable(&array![1.], Direction::Normal)
                .unwrap()
                .values[0],
            1.
        );
    }

    #[test]
    fn test_reliable_scaled_basis_preserves_tight_original_backward_limit() {
        use basis_probe::scaling::{ScaledBasis, Scaling};
        use basis_probe::{Direction, RecoveryPolicy};
        let mut basis = ScaledBasis::factor(
            array![[3.]],
            Scaling::new(array![1.], array![1.]).unwrap(),
            RecoveryPolicy {
                backward_error_limit: 0.,
                ..RecoveryPolicy::default()
            },
        )
        .unwrap();
        for direction in [Direction::Normal, Direction::Transpose] {
            // 3 * rounded(1/3) rounds to one in ordinary f64 arithmetic;
            // the compensated original-equation residual still detects error.
            assert!(basis.solve_reliable(&array![1.], direction).is_err());
            assert!(!basis.last_reliability().unwrap().steps.is_empty());
            assert!(
                basis
                    .last_reliability()
                    .unwrap()
                    .steps
                    .iter()
                    .all(|s| s.backward_error > 0.)
            );
            let answer = basis.solve_reliable(&array![3.], direction).unwrap();
            assert_eq!(answer.backward_error, 0.);
            assert_eq!(answer.values[0], 1.);
        }
    }
}
