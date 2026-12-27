# Thor-Revisit Inventory — SuperInstance-papers research packages

Surveyed 2026-12-27 (clone HEAD 69bca55 + constraint-native section).
"Scale" is the largest experiment the package itself reports; most
packages are design essays whose claims were never executed at any
scale — that is the opportunity the Thor (122 GiB unified RAM, big GPU)
creates. Revisit priority weighs: quantitative claims × scale-limited
when written × crossable with the Dec-2026 constraint-native machinery
(escrow-crdt, constraint-governor, deadband-sync, e-process,
seeded logic, exact lattice training).

## Packages with executable experiments / results

| Package | Topic & claim | Original scale | Left untested |
|---|---|---|---|
| `white-papers/CRDT_Research_Package` | CRDT vs MESI intra-chip coherence: 98.4% latency cut, ≥50% traffic cut, 100% hit rate | 196 deterministic sims, 2–64 cores, synthetic traces | Merge-cost accounting, partition behaviour, >64 nodes, invariants — **REVISITED: `01-crdt-thor-revisit.md`** |
| `papers/12-distributed-consensus` | Consensus in SuperInstance networks | Essay/small sims | Any scale ≥1k nodes; governor/e-process instrumentation |
| `papers/41-crdt-superinstance` | CRDT-enhanced coordination | Essay | Everything empirical; natural sequel to revisit 01 |
| `papers/10-gpu-scaling-architecture` | 100K concurrent ops at 60fps via WebGPU tiers | Browser-era estimates | A real GPU measurement — Thor's GPU can run it now |
| `papers/34-federated-learning` + `simulations/federated` | Pollen-sharing federated learning | Python sim framework | Real round counts/scales; escrow budgets + deadband sync per round |
| `papers/45-cellular-scale` (+49) | 10,000+ cellular agents in production | Claimed, framework-era | 100k-agent runs in Thor RAM; seeded-logic configuration search |
| `papers/46/47` (FPS validation, multiagent coordination) | FPS vs RTS paradigm; coordination patterns | Small experiments with reports | Replication at scale, modern baselines |
| `simulations/` (federated, evolution, lora, dreaming, hydraulic…) | Broad Python simulation framework | Toy scales | GPU/RAM-scale reruns of nearly everything |
| `research/NFDE_*` | Non-linear fractal dynamics engine | Analysis + framework code | GPU-parallel parameter sweeps |
| `research/HYPERGRAPH_CELLULAR_AUTOMATA_ANALYSIS` | Hypergraph CA | Analysis | Large-lattice runs (Thor RAM) |
| `experiments/01–07` | Conservation law, semantic distance, molting, confidence cascade… | Note-scale | Most have a falsifiable core nobody ran |

## Essay-only packages (claims asserted, nothing executed)

- `white-papers/01–29` (Universal Cell, Type System, Confidence
  Cascade, Pythagorean Tensors, Rate-Based Change, SMPbot, Tile
  Algebra, Origin-Centric Data, GPU Scaling, Quilt series, Polyformalism
  Back-Pressure, Theater-as-Cell-Graph, Five Laws, Time-Travel DAW…)
  and `WP-01…WP-12` (quilt, jev, exocortex deadband, jepa latent grid,
  jig law, purpose loops, fleet…).
- `papers/01–09, 11, 13–40, 42–44, 48, 50–60` (origin-centric data,
  type system, confidence cascade, geometric tensors, laminar/turbulent,
  Wigner-D, thermal, agent topology, multimodal fusion, neuromorphic,
  game theory, adversarial robustness, energy, causal traceability,
  structural memory, stochastic superiority, edge-to-cloud, bytecode,
  self-play, hydraulic intelligence, value networks, emergence,
  stigmergy, coevolution, granularity, health, dreaming, LoRA swarms,
  guardian angels, time-travel debug, energy-aware, ZK proofs,
  holographic memory, quantum superposition, FPS paradigm, LLM
  distillation, asymmetric understanding, geometric encoding ×2,
  thermodynamics of intelligence, anomalous conservation, uncertainty
  algebras, molt-aware coordination, oneiric zone).
- `research-papers/P61–P69` (ghost tiles, agent state, geometric
  transformers, log principle, ghost parts, causal tiles, emergence)
  + `concept-papers/` (21 essays).

For most of these the honest revisit is not a rerun — there is nothing
to rerun — but *extraction*: find the one falsifiable claim, state its
kill criterion, and build the smallest Thor experiment that can kill
it. That is slower per package than revisit 01 and is queued as such.

## Ranked revisit queue

1. **CRDT package — DONE** (`01-crdt-thor-revisit.md`).
2. `papers/12` + `papers/41` — consensus/CRDT coordination at 4,096
   nodes on revisit 01's harness; governor-held invariants vs
   ungoverned, e-process on the vote stream.
3. `papers/10` GPU scaling — first GPU-seat revisit; measure concurrent
   op throughput on the Thor GPU against the 100K/60fps claim.
4. Federated learning (`papers/34`, `simulations/federated`) —
   deadband-sync as the round scheduler, escrow-crdt as the privacy/
   contribution budget; measure rounds-to-accuracy vs both.
5. Geometric tensors/encoding (`papers/04`, `51`, `52`) × exact
   lattice (Q2 bit-identity machinery) on GPU tensor cores.
6. Cellular scale (`papers/45`) — 100k agents, seeded-logic
   configuration geometry.
7. NFDE + hypergraph CA — GPU parameter sweeps, emergence claims.
8. Confidence cascade / exocortex deadband (`papers/03`, `WP-03`) —
   the deadband formalism now has crates; re-measure with
   agent-perception's reliable-tell results.
