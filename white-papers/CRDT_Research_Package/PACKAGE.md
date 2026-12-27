# CRDT Research Package — Package Summary

This file is a declarative summary of the CRDT Research Package. Every
statement in this file is a statement of fact about the package, its
contents, or its measured results. The machine-readable claim list for
this package is the file `CLAIMS.jsonl` in this same folder.

## Subject

The package studies Conflict-free Replicated Data Types (CRDTs) as a
coherence mechanism for AI accelerator memory systems. Its central
comparison is between CRDT memory channels, which complete writes
locally and merge in the background, and the MESI protocol, which
coordinates globally on shared writes. The package dates from March
2026 and predates the AGX Thor hardware in the fleet.

## Contents of the package

The folder `documents/` holds the doctoral dissertation and two
supplements, including a traffic analysis supplement, in Word format.
The folder `reviews/` holds an executive summary, four review rounds
(technical, academic, developer, final), and a mathematical
foundations document. The folder `simulation/` holds the original
Python simulators and their recorded result files. The file
`CLAIMS.jsonl` in this folder holds the extracted claims, one JSON
object per line.

## Original method and scale

The original evidence base is 196 deterministic simulations over 2 to
64 cores and 10 synthetic workload types. The CRDT side of the
original model charged local access cost only; merge cost was
excluded. The original reviewers recorded that exclusion as a
limitation in the iteration-4 review.

## Original headline results

The package reports a CRDT local operation latency of 2.0 cycles
against a MESI mean of 122.6 cycles, a derived latency reduction of
98.4 percent, a traffic reduction of 52.2 percent against a 70
percent target, and a 100 percent hit rate counted as local hits. The
package also reports 152,370 merges with 93,106 conflicts, and an
expert-scored estimate that 80 to 85 percent of inference operations
are CRDT-friendly.

## Thor revisit results

A revisit on the AGX Thor on 2026-12-27 re-measured the package's
claims at up to 4,096 replicas with cost-complete accounting, in fresh
seeded implementations written for the revisit. The revisit entry is
`white-papers/thor-revisit/01-crdt-thor-revisit.md` in this
repository. Its verdicts are recorded in the `status` field of
`CLAIMS.jsonl`.

The 100 percent hit rate claim is killed: the fresh-read fraction
under per-round gossip falls from 47 percent at N=64 to 2.8 percent
at N=4096. The traffic claim is narrowed: the outcome depends on
digest cadence, ranging from 715 percent more bytes than MESI under
naive gossip to 74 to 91 percent fewer bytes under amortised delta
sync. The constant local latency and the MESI degradation claims
survive, with the latency reduction narrowed to a local-operation
figure that excludes merge cost. Three revisit extensions survive:
escrow budgeting holds its invariant under partition with zero
overspend, deadband synchronisation at delta=2 moves 65 times fewer
bytes than always-sync, and e-process monitoring of the conflict
stream holds its false alarm rate where a peeked z-test does not.
The convergence derivation, the CRDT-friendly operation fraction, and
the original conflict count remain untested by any re-measurement.

## Provenance

The claims in `CLAIMS.jsonl` carry an `evidence_pointer` field naming
the file and section each claim came from. Claims originating in the
2026-12-27 revisit point at the revisit entry rather than at the
original package documents.
