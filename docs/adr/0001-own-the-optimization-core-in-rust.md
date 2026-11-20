# Own the optimization core in Rust

The project aims to build a general-purpose sparse MILP solver, including pure IP, with performance competitive with established open-source solvers. Implement both the LP algorithms and integer-search algorithms in Rust rather than wrapping an existing solver or relying on an external LP solver for integer search. This accepts a substantially larger development effort in exchange for owning the algorithms and their performance; supporting numerical libraries are allowed, and established solvers serve as comparison baselines.
