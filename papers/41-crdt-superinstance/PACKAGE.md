# Package Summary — Paper 41: CRDT-Enhanced SuperInstance Coordination

This folder is a research package containing a single paper on hybrid
consistency for distributed AI coordination. The paper describes a
system that routes operations between a fast CRDT path at 2 cycles
and a slow consensus path at 177 cycles, selected by a machine
learning path predictor.

The paper states that 98.8 percent of operations use the fast path,
that expected latency is 4.05 cycles (a 97.7 percent reduction versus
pure consensus), that the predictor reaches 98.8 percent accuracy,
and that zero safety violations occurred across 1,000,000 operations
in each of six AI workloads. Its workload table states that all six
workloads have average criticality below 0.2 and conflict probability
below 0.15. The package contains no executable code, no traces, no
training data, and no trained model.

The falsifiable claims extracted from this package are recorded as
data in `CLAIMS.jsonl` in this folder, in the format described by
`white-papers/thor-revisit/CLAIMS-FORMAT.md`. Their re-measurement on
the Thor is recorded in `white-papers/thor-revisit/02-consensus-crdt-coordination.md`.
