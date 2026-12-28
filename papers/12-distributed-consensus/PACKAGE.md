# Package Summary — Paper 12: Distributed Consensus in SuperInstance Networks

This folder is a research package from March 2026. It contains a
seven-section dissertation on Byzantine fault-tolerant consensus with
confidence-weighted voting, hierarchical gossip, thermal-regulated
propagation, and origin-centric provenance verification.

The package states a resilience bound of n at least 3f+1, a message
complexity of O(n log n) for hierarchical gossip against O(n squared)
for PBFT, convergence in O(log n) rounds under thermal regulation, and
empirical figures including 99.97 percent consensus accuracy under
30 percent Byzantine nodes and a 2.3 times throughput improvement
over PBFT at 100 nodes. Its validation section reports model checking
at 4, 7, and 10 nodes and benchmark tables at up to 10,000 nodes. The
package contains no executable code, no seeds, and no raw benchmark
data.

The falsifiable claims extracted from this package are recorded as
data in `CLAIMS.jsonl` in this folder, in the format described by
`white-papers/thor-revisit/CLAIMS-FORMAT.md`. Their re-measurement on
the Thor is recorded in `white-papers/thor-revisit/02-consensus-crdt-coordination.md`.
