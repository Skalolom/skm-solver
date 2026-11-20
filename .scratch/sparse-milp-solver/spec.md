# Build an owned Rust sparse LP and MILP solver

Status: ready-for-agent

## Problem Statement

Python and C++ callers need a general-purpose sparse mixed-integer linear program (MILP) solver, including pure integer programs (IP), that runs inside their processes and owns its optimization algorithms in Rust. The long-term goal is performance competitive with established open-source solvers, supported by correctness checks and reproducible measurements.

The current executable demonstrates dense tableau simplex for minimization with nonnegative variables, upper-bounded rows, and nonnegative right-hand sides. It does not provide a reusable library, general model bounds, sparse basis operations, infeasibility detection, integer search, or foreign-language integrations. Its declared infeasible result is not currently detected.

The project needs a staged path from this demonstration to a reliable solver that a single maintainer can develop without a fixed release deadline. Backend choices and performance claims must be supported by numerical evidence.

## Solution

Build a Rust library core that owns model data, solves sparse linear programs (LPs), and exposes reusable in-process Python and C++ integrations. Start with a numerical prototype to evaluate sparse basis solves and updates on macOS Apple Silicon. Follow with a correct, usable LP library before adding integer search.

The LP library accepts minimization and maximization, two-sided row bounds, and individual variable bounds, including equality constraints and free variables. It uses sparse dual revised simplex with basis warm starts and reports reliable outcomes, solution validity, and diagnostics. Callers can update objectives and bounds, impose limits, cancel solves, and retain independently owned result snapshots.

After the LP milestone, introduce branch-and-bound for MILPs whose integer variables have finite bounds. Extend toward general MILP using benchmark evidence to guide later algorithms. An unbounded LP relaxation must never, by itself, be treated as proof of an unbounded MILP.

## User Stories

1. As a Python caller, I want to solve models inside my process, so that I can integrate optimization without managing a solver subprocess.
2. As a C++ caller, I want to invoke a native solver library, so that I can embed optimization in an existing application.
3. As a Rust caller, I want a reusable solver core, so that I can load models and inspect structured results.
4. As a model author, I want minimization and maximization objectives, so that I can express my objective directly.
5. As a model author, I want two-sided row bounds, so that I can express lower-bounded, upper-bounded, and ranged constraints.
6. As a model author, I want equality constraints, so that I can express exact linear relationships.
7. As a model author, I want individual lower and upper variable bounds, so that I can express each variable's allowed range.
8. As a model author, I want free variables, so that I can express quantities without an artificial sign restriction.
9. As a caller, I want bulk CSR and CSC model input, so that I can submit sparse models using common representations.
10. As a caller, I want the solver to own imported model data, so that I can release or reuse my input buffers after import.
11. As a caller, I want invalid inputs rejected explicitly, so that malformed models do not produce misleading solve outcomes.
12. As a caller, I want optimal, infeasible, unbounded, and numerical-failure outcomes distinguished, so that my application can respond correctly.
13. As a caller, I want termination reason separate from solution availability and validity, so that an interrupted solve does not imply a feasible answer.
14. As a caller, I want available primal values and an objective value, so that I can use a computed solution.
15. As a caller, I want available dual values and residual diagnostics, so that I can assess the computed LP result.
16. As a caller, I want an available LP basis in the result, so that I can reuse it for a basis warm start.
17. As a caller, I want iteration counts and timings, so that I can understand solve cost.
18. As a caller, I want an immutable result snapshot with independent ownership, so that it remains usable after subsequent model changes and solves.
19. As a caller, I want results to survive destruction of the solver instance, so that result lifetimes are independent of solver lifetimes.
20. As a caller, I want objective changes between solves, so that I can evaluate related optimization problems efficiently.
21. As a caller, I want row and variable bound changes between solves, so that I can solve related scenarios without rebuilding the model.
22. As a caller, I want basis reuse where possible, so that related LP solves can benefit from retained state.
23. As a caller, I want valid models initialized without the current nonnegative-right-hand-side restriction, so that general LPs can be solved.
24. As a caller, I want an independent wall-clock limit for each solve, so that I can control latency.
25. As a caller, I want an independent iteration limit for each solve, so that I can bound iterative work.
26. As a caller, I want to cancel a solve, so that I can stop work my application no longer needs.
27. As a caller, I want to reuse an instance after interruption, so that cancellation or a limit does not require a new solver.
28. As a Python caller, I want Rust-only solving to release the GIL, so that other Python threads can make progress.
29. As an application developer, I want separate solver instances to solve concurrently, so that independent models can be processed independently.
30. As a C++ caller, I want opaque handles and contained Rust panics, so that the native boundary has predictable ownership and failure behavior.
31. As a caller, I want configurable feasibility tolerances and validation against the original model, so that numerical acceptance criteria are explicit.
32. As a caller, I want numerical failure reported when conclusions are unreliable, so that numerical difficulties are not disguised as valid classifications.
33. As a caller, I want preprocessing and scaling mapped back to my original model, so that reported values and violations remain meaningful.
34. As a caller, I want reproducible single-threaded solves for a fixed model, configuration, build, and platform, so that I can investigate repeated results.
35. As a Python user, I want installable wheels for supported standard CPython versions, so that I can use the solver without building its Rust core myself.
36. As a C++ user, I want a native library, C header, and CMake integration, so that I can build against the solver on supported platforms.
37. As a user, I want correctness checked on macOS ARM64, Linux x86-64, and Windows x86-64, so that the reference benchmark platform does not restrict where I can run the solver.
38. As a maintainer, I want sparse LU, normal and transpose solves, eta updates, and refactorization evaluated before the LP engine is built, so that the numerical foundation is chosen using evidence.
39. As a maintainer, I want recovery from unreliable basis updates evaluated, so that numerical safeguards are understood before production integration.
40. As a maintainer, I want independent primal and dual validation and differential comparisons, so that passing tests do not depend only on the solver's own claims.
41. As a maintainer, I want pinned benchmark inputs and reference solver versions, so that accuracy and performance comparisons can be repeated.
42. As a maintainer, I want parsing, import, solving, and total elapsed time reported separately, so that benchmark costs can be interpreted.
43. As a maintainer, I want numerical failures visible as unsolved problems, so that benchmark summaries reflect reliability.
44. As a MILP caller, I want continuous, integer, and binary decision variables, so that I can express mixed and pure integer models.
45. As a MILP caller, I want the first integer milestone to support finite bounds on integer variables without requiring every continuous variable to be finitely bounded, so that the initial scope remains useful and explicit.
46. As a MILP caller, I want unsupported integer domains handled explicitly, so that I do not unknowingly receive an LP relaxation as a MILP answer.
47. As a MILP caller, I want unresolved cases distinguished from proven classifications, so that an unbounded LP relaxation does not lead to an unjustified MILP conclusion.
48. As a maintainer, I want integer-search benchmarks introduced when integer search exists, so that comparisons match the solver's implemented capabilities.
49. As a user, I want initially permissive licensing, so that I can adopt published releases under clear usage terms.

## Implementation Decisions

- Own the LP and integer-search algorithms in Rust. Supporting numerical libraries are allowed; existing solvers are validation and comparison baselines rather than the optimization core.
- Stage delivery as a numerical prototype, a usable LP library with Python and C++ integrations, a bounded-integer branch-and-bound milestone, and later competitive general MILP work. These are separate implementation stages, not a requirement to deliver the entire roadmap at once.
- Begin implementation with the numerical prototype. Evaluate `faer` first for sparse LU and normal and transpose basis solves. Adoption is conditional on accuracy and measurements on macOS Apple Silicon; replace it if the evidence does not support adoption.
- Start with eta updates around a sparse LU factorization. Refactorize on numerical checks or update limits and retain full refactorization as a validation path. Select representations, thresholds, and detailed recovery policy using prototype evidence.
- Use sparse dual revised simplex for the production LP direction, including initialization for arbitrary valid models and basis warm starts. The current dense tableau demonstration is not the architecture to extend into the production engine.
- Define the public model with minimization or maximization, two-sided row bounds, and individual variable bounds. Support equalities and free variables. This explicitly revises the demonstration's restricted model assumptions.
- Accept bulk CSR and CSC input, copy caller arrays into solver-owned storage, and normalize internally. Internal model normalization and LP representation remain implementation decisions.
- Provide reusable instances supporting bulk loading, solving, result access, and objective or bound changes. Reuse bases where possible. Structural edits and user callbacks are deferred.
- Keep termination reason separate from the availability and validity of primal values, dual values, objective, basis, residuals, iterations, and timings. Fields that cannot validly be supplied remain optional. An interrupted iterate must not be assumed feasible.
- Return immutable, independently owned result snapshots. Preserve them across model mutation, further solves, and solver destruction, including through the C interface.
- Use opaque C handles and prevent Rust panics from unwinding across the foreign-language boundary. Permit one active operation per instance and concurrent solves on separate instances. Provide cancellation without requiring a second ordinary operation to execute on the same instance; the exact mechanism remains to be designed.
- Release Python's GIL during Rust-only solving. Use PyO3 and maturin for Python packaging, initially supporting standard GIL-enabled CPython 3.11 and newer supported versions.
- Provide a native library, C header, and CMake integration for C++ on macOS ARM64, Linux x86-64, and Windows x86-64.
- Give each solve independent wall-clock and iteration limits and cancellation support. Report the termination reason, preserve instance reusability, and revalidate retained state before continuing.
- Use `f64` arithmetic with explicit primal feasibility, dual feasibility, and optimality tolerances. Initial configurable primal and dual feasibility tolerances are `1e-7`; select any other numerical defaults explicitly during implementation. The later integer milestone starts with an integrality tolerance of `1e-6`.
- Validate inputs and check final solutions against the original model. Report violations without silently loosening tolerances. Use numerical failure when a reliable conclusion cannot be established.
- Include numerical scaling and basic reversible preprocessing for inconsistent bounds, empty rows, and fixed variables, with mappings to the original model.
- Start with single-threaded solving reproducible for a fixed model, configuration, build, and platform. Separate-instance concurrency does not imply parallel algorithms within a solve.
- Use macOS Apple Silicon as the reference benchmark platform while checking correctness on all three supported platforms. Record accuracy and timings for the numerical prototype.
- Use hand-checked problems and a pinned Netlib LP subset first, then pinned MIPLIB inputs once integer search exists. Pin comparison versions, with HiGHS as primary and SCIP as secondary reference. Establish baselines before setting hard performance thresholds.
- Use an existing MPS parser for the initial benchmark harness. Measure parsing, model import, solving, and total elapsed time separately; record runtime, memory, solved counts, validity, and solution quality and optimality gaps where applicable.
- After the usable LP library, implement basic branch-and-bound with finite bounds required on integer variables. Continuous variables need not all have finite bounds. Handle unsupported integer domains explicitly.
- Treat an unbounded LP relaxation as insufficient to classify the MILP as unbounded. Report cases the implementation cannot resolve as unresolved. General integer domains, cuts, stronger branching, primal heuristics, and further presolve are later stages guided by measurements.
- Use `MIT OR Apache-2.0` for initial releases. Any future proprietary licensing decision must respect rights already granted and third-party or contributor conditions; withdrawal of existing grants or exclusive ownership is not assumed.
- Detailed API signatures, low-level storage, update thresholds, and later MILP techniques are intentionally deferred to their implementation stages. No prototype-derived code or measured performance evidence is available yet.

## Testing Decisions

- The user confirmed the proposed test seams: model-in/result-out behavior through the Rust library API, focused Python/C++ integration checks, and a basis-solve seam for the numerical prototype. Prefer these boundaries over testing pivot selection, tableau indexing, or other implementation details.
- At the prototype's basis-solve boundary, verify normal and transpose solve residuals against independently computed equations. Exercise sequences of valid basis replacements, compare eta-updated solves with full refactorization, and cover numerical recovery. Record accuracy and timings; do not assert backend-private data layouts.
- At the library boundary, test accepted mathematical models and observable results: objective direction, two-sided rows, equalities, free variables, variable bounds, CSR/CSC import, and invalid input handling. Independently validate returned values against the original model.
- Extend the existing pattern of hand-checked optimal and unbounded problems with infeasible, degenerate, badly scaled, invalid-input, interrupted, and basis-warm-start cases. Existing tests demonstrate tolerance-based floating-point comparisons; new validation must use the applicable declared tolerances rather than blindly copying their `1e-9` threshold.
- For the first usable LP release, require hand-checked regressions, differential comparisons with pinned HiGHS, and independent primal and dual validation against the original model. Incorrect classifications fail the gate. Numerical failures remain visible as unsolved cases rather than being discarded from reports.
- Test objective and bound changes through repeated solves and compare valid results with cold solves. Test basis warm starts through externally visible solution correctness and validity, without requiring a particular pivot sequence or speedup.
- Test limit and cancellation termination independently from solution validity. Verify that the instance can solve again and that previously returned snapshots remain unchanged.
- At the Python and C++ boundaries, test bulk input ownership, result lifetime after instance destruction, error handling, and agreement with the Rust core on representative models. Check packaging on each supported platform. Verify GIL release and separate-instance concurrency using observable behavior.
- For basic integer search, test binary, pure integer, and mixed models with finite integer bounds against hand-checked answers and reference solvers. Cover continuous variables without finite upper bounds, unsupported integer domains, and unresolved outcomes.
- Include the recorded counterexample: minimize negative y with twice x equal to one, nonnegative x and y, and integer x. Its LP relaxation is unbounded while the MILP is infeasible; it must never produce a false unbounded-MILP classification.
- Run correctness checks on all supported platforms, with reference performance measurements on Apple Silicon. Report benchmark validity, solved counts, numerical failures, runtime, memory, and timing components. Do not impose unmeasured speed targets or promise identical behavior across platforms.

## Out of Scope

- The numerical prototype does not include a full LP engine, production foreign-language bindings, or integer search.
- The first usable LP release does not include integer search; the first integer milestone does not support unrestricted integer domains.
- Exact arithmetic, exact certification, and explicit certificate outputs are deferred.
- Other LP algorithms, aggressive presolve, advanced basis-update schemes, cuts, stronger branching, and primal heuristics are later extensions rather than initial-release requirements.
- Structural model edits, user callbacks, zero-copy input ownership, a native MPS parser, parallel solving within an instance, and free-threaded Python are outside the initial scope.
- Cross-platform reproducibility, hard performance thresholds before baseline measurements, and a fixed release deadline are not promised.
- Choosing a future proprietary license or assuming exclusive rights over contributed or third-party code is outside this implementation effort.

## Further Notes

This spec synthesizes the recorded shared understanding dated 2026-11-06, using the domain glossary and ADRs 0001–0009. No additional feature interview was conducted. The test seams were confirmed in the current conversation.

The recorded decisions describe the target architecture, not existing functionality. No conflict with those decisions was found. Low-level choices that the ADRs leave open remain open here.

The first actionable milestone is the numerical prototype. Its outcome should record whether to keep or replace `faer`, measured accuracy and timings, and resulting basis-update and refactorization guidance before the full LP engine and integrations proceed. Published status indicates that this staged specification is ready for agent work; it does not imply that the numerical or performance gates have already passed.
