# Stage integer search with bounded domains

After the usable LP library, build a basic branch-and-bound solver initially requiring finite bounds on integer variables; continuous variables need not all be finitely bounded. This limits the first integer milestone while preserving general-purpose MILP as the destination. General integer domains, cuts, stronger branching, and primal heuristics follow in later stages, with algorithm choices informed by benchmarks.

An unbounded LP relaxation does not establish that the MILP is unbounded: minimizing `-y` subject to `2*x = 1`, `x,y >= 0`, and integer `x` has an unbounded LP relaxation but an infeasible MILP. Report cases the implementation cannot resolve explicitly as unresolved rather than inferring a MILP classification from an LP status. Treat integer domains outside the initial supported scope explicitly rather than silently solving a relaxation.
