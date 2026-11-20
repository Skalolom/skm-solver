# Embed a library core in Python and C++

Python and C++ are the primary callers, and both must invoke the solver within their own processes. Build a Rust library core with a C-compatible interface usable from C++ and a Python package, supporting bulk model submission and reusable solver instances. This avoids making a subprocess or service protocol the primary integration boundary, while accepting the requirements of foreign-language ownership, error handling, and packaging; exact function signatures will be defined during implementation within the contracts below and in [ADR 0006](0006-own-imported-model-data.md).

The first usable milestone is a correct LP library with basic Python and C++ integrations, before integer search is added. It must distinguish optimal, infeasible, unbounded, and numerical-failure outcomes.

Keep termination reason separate from the availability and validity of computed solutions. Results include optional primal and dual values, objective, basis, residuals, iterations, and timings; interruption does not imply that an iterate is feasible. Explicit certificate outputs are deferred.

Each solve returns an immutable result snapshot with independent ownership. A snapshot remains valid after model changes, subsequent solves, or destruction of the solver instance, including through the C interface.

Distribute Python wheels using PyO3 and maturin, initially targeting standard GIL-enabled CPython 3.11 and newer supported versions. Provide a native library, C header, and CMake integration for C++ on the three supported platforms; free-threaded Python is outside the initial support contract.
