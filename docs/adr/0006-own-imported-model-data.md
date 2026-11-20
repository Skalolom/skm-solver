# Own imported model data

Python and C++ callers need predictable memory lifetimes while the solver retains reusable state across solves. Copy caller-provided CSR or CSC arrays into solver-owned storage and normalize the sparse representation internally, accepting a load-time copy instead of a borrowed or zero-copy lifetime contract. The initial API supports bulk loading, solving, reading results, and objective or bound changes between solves, with basis reuse where possible; structural edits and user callbacks are deferred.

Use opaque C handles and prevent Rust panics from unwinding across the foreign-language boundary. Each instance permits one active operation at a time, while separate instances can solve concurrently; release Python's GIL during Rust-only solving. Each solve has independent wall-clock and iteration limits and supports cancellation, with its termination reason reported and the model reusable afterward; revalidate retained state before continuing.
