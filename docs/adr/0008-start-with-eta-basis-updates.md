# Start with eta basis updates

Sparse revised simplex needs to maintain basis solves efficiently between pivots without accumulating unchecked numerical error. Start with eta updates between full sparse LU refactorizations, triggering refactorization through numerical checks or update limits and retaining full refactorization as a validation path. This favors a simpler first implementation over more sophisticated factor-update schemes; revisit that choice after profiling.

The next planned engineering step is a small numerical prototype before the full LP engine and bindings. Validate sparse LU, normal and transpose solves, eta updates, refactorization, and numerical recovery on macOS Apple Silicon, reporting accuracy and timings. Use that evidence to keep or replace `faer` and to refine the basis-update design.
