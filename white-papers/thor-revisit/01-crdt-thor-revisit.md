# Thor Revisit 01 — CRDT Intra-Chip Research Package, Re-Experimented at Thor Scale

**Date:** 2026-12-27 · **Box:** Jetson AGX Thor (14-core ARM, 122 GiB unified
memory; CPU/RAM only for these runs, ≤6 GiB, GPU seat untouched) ·
**Original:** `white-papers/CRDT_Research_Package` (2026-03-13) ·
**Code + raw results:** `white-papers/thor-revisit/code/` ·
**Programme:** the pre-Thor research in this repo was written before the
AGX Thor existed in the fleet and before the constraint-native results
(escrow budgets, constraint governor, deadband/snap, e-processes,
seeded logic). This entry re-runs the CRDT package's claims at up to
**64× its node scale**, with every cost the original model left out
charged somewhere — latency, bytes, or staleness — and crosses the
package with the new machinery. Process is documented in the body, per
fleet doctrine; honest negatives are kept, including two of our own
metric errors caught mid-run (§6).

---

## 1. What the original claimed, and what it actually measured

| Claim (Mar 2026) | Original evidence | Status then |
|---|---|---|
| 98.4% latency reduction vs MESI (122.6 → 2.0 cycles) | 196 deterministic sims, 2–64 cores, 10 synthetic workloads | "Verified" in-package; its own reviewers flagged the CRDT side modelled *local access only* — merge cost excluded |
| O(1) latency scaling to 64 cores | same sims | Verified within the model |
| 70% traffic reduction | measured 52.2%; analytic bounds said 22–30% at low core counts | Partial |
| 100% hit rate | local hits; merges: 152,370 with **93,106 conflicts (61%)**, barely discussed | Asserted |
| CRDT-friendly ops ≈80–85% of inference ops | expert scoring table | Asserted, untested |

Untested when written: merge traffic at full accounting, convergence
under partition, state growth, write-heavy mixes, any scale above 64
nodes, and every interaction with a budget invariant. The package's own
iteration-4 review listed most of these as limitations; the revisit
takes that list as its work order.

## 2. Kill criteria (stated before the new runs)

- **K1 (freshness):** the "100% hit rate" claim survives only if ≥90% of
  reads are *fresh* (reader's view = latest version) at N=1024 under
  per-round gossip.
- **K2 (traffic):** "≥50% traffic reduction" survives only if total
  bytes — deltas + version vectors + MESI invalidations/fills — fall
  ≥50% below MESI at N≥1024. Tested under two disciplines: naive
  (version vector on every merge) and amortised (digest 1-in-32).
- **K3 (escrow cost):** the escrow claim "invariant at <10% cost" dies
  if gossip-rebalanced escrow strands >10% of budget *above the
  unspendable floor* under sub-supply skewed demand. (Floor correction
  explained in §6 — the naive form of this criterion was wrong.)
- **K4 (deadband):** deadband sync dies if no δ cuts sync bytes ≥10× vs
  always-sync while holding p95 per-node staleness ≤2× the δ=1 value.
- **K5 (monitoring):** e-process conflict monitoring dies if its false
  alarm rate exceeds 2α (α=0.05) or detection of an equivocating peer
  falls below 90%, while a peeked z-test is expected to false-alarm far
  more often.

## 3. Method

Fresh seeded Python models (in `code/`), written for this revisit —
not the original package's simulator. One workload family throughout:
Zipf(1.1) keys, 80/20 read/write, every node issues one op per round.

- **Sim A / A2** — N ∈ {64, 256, 1024, 4096} replicas × K=1024 keys,
  600 rounds, 2 seeds. MESI: directory write-invalidate, hit 2 cyc,
  miss 120 cyc, write 40 + 6×sharers cyc, same-key writes in a round
  serialise. CRDT: local op 2 cyc; gossip merges charge 16 B/dirty key
  + version vector 4 B×N (A), or 20 B/dirty key with the digest
  amortised 1-in-32 rounds (A2). Staleness measured exactly: versions
  behind per read.
- **Sim B / B2** — shared budget 10,000 across N=256, 50/50 partition
  for half the run. B: excess demand (8× budget) for the invariant
  contrast. B2: demand 0.6× budget, Zipf-skewed, static vs
  gossip-rebalanced escrow quotas, isolating stranding.
- **Sim C / C2** — N=512 replicas tracking a drifting K=256 vector;
  sync only when estimated divergence ≥ δ; bytes vs staleness Pareto.
- **Sim D** — merge-conflict stream, honest rate 0.05; one peer
  equivocates (0.30) from t=2500. Likelihood-ratio e-process vs
  window-200 z-test peeked every step; 60 trials × 2 seeds.

## 4. Results — original vs Thor, side by side

### 4.1 Latency and the freshness trade (Sim A)

| | Original (≤64 cores) | Thor revisit |
|---|---|---|
| CRDT op latency | 2.0 cycles, O(1) | 2.0 cycles by construction at every N — **survives, trivially**: it is the local-op cost, as the original's reviewers suspected |
| MESI mean latency | 122.6 cycles | 112.6 (N=64) → 13,941 cycles (N=4096); p99 318 → 475,904 — MESI degradation is *worse* than the original showed; hot-key serialisation dominates |
| "Hit rate" | 100% | Local-hit 100%; **fresh-read fraction: 47% (N=64), 28% (256), 12% (1024), 2.8% (4096)**; mean versions-behind 2.4 → 167 |

**K1: KILLED.** The 100% hit rate conflated local hits with fresh hits.
CRDT's real offer at scale is: O(1) local latency *paid for in
staleness*, and the exchange rate worsens with N under fixed gossip.
Any application design from the original package that assumed fresh
reads (e.g. KV-cache coherence for inference) inherits this problem.

### 4.2 Traffic (Sims A, A2)

| Discipline | Traffic change vs MESI |
|---|---|
| Original package | −52.2% claimed (merge traffic undercounted) |
| Naive gossip, VV per merge (A) | **+44% (N=64) … +715% (N=4096) more bytes than MESI** |
| Delta + digest 1-in-32 (A2) | **−91% (N=64), −85% (256), −78% (1024), −74% (4096)** |

**K2: KILLED for the naive discipline; SURVIVES for the amortised
one.** The single design variable — how often you pay the O(N) digest —
swings the result by an order of magnitude and flips its sign. The
original's 52.2% was simultaneously optimistic (for naive gossip) and
pessimistic (for disciplined delta sync), because it never said which
discipline it modelled. Useful application, stated plainly: **in CRDT
sync design, the digest cadence is the traffic budget.** This is now a
crate: `deadband-sync` (§5).

### 4.3 Budget invariant under partition (Sims B, B2) × escrow-crdt

| Arm | Overspend | Unmet demand | Stranded above floor |
|---|---|---|---|
| Ungoverned counter, partition, excess demand | **+401% of budget** | — | — |
| Escrow, any arm | **0** (by construction, audited) | — | — |
| Escrow static quotas, demand 0.6×B skewed | 0 | 39.5–40.0% of demand | +23.5 pts |
| Escrow + gossip rebalance | 0 | **0.5–0.8% of demand** | **+0.0–0.4 pts** |

**K3: SURVIVES** (with the §6 floor correction). Convergence was never
the hard part; the invariant is. Static escrow's real cost is not
safety but stranding under skew, and gossip rebalancing — rights
transfers toward equal remaining rights within reach — recovers
essentially all of it. Implemented against the real crate in
`escrow-crdt/examples/partition_budget.rs` (N=8: ungoverned overspend
24,075 on 10,000; static unmet 739; rebalanced unmet 0).

### 4.4 Deadband sync Pareto (Sims C, C2)

| δ | Sync bytes | vs always-sync | p95 per-node staleness |
|---|---|---|---|
| 0 (always) | 194,764,800 | 1× | 0 |
| 1 | 17,978,272 | 10.8× less | 7.98 |
| 2 | 3,006,912 | **65× less** | 14.87 (1.86× δ=1) |
| 4 | 12,480 | ~15,000× less | 21.87 |

**K4: SURVIVES at δ=2.** Honest limit: δ≥4 is a cliff — syncs nearly
stop (3 in 2,000 rounds) because divergence estimates saturate; the
usable region is δ≈1–2 for this drift rate. Size δ to measured drift,
not for comfort. (The Rust proving ground in `deadband-sync`
reproduces δ=1 and δ=2 within 3%: 17.9 MB and 3.10 MB.)

### 4.5 Monitoring the merge stream (Sim D) × e-process

| Detector (α=0.05 nominal) | False alarms, honest streams | Detection of equivocation | Median delay |
|---|---|---|---|
| Windowed z-test, peeked every event | **98–100%** of trials | 100% (meaningless — it alarms on honest traffic) | alarms precede onset |
| E-process (likelihood ratio) | **0–6.7%** of trials | 100% | ~1,550 events (Python LR); **164 events** with the `e-process` crate's betting in `examples/conflict_watch.rs` |

**K5: SURVIVES.** The original package reported 93,106 merge
conflicts and had no instrument for telling benign conflict load from
an equivocating peer. A peeked classical test is not that instrument;
an e-process is. This replicates the Dec-27 fleet e-process result in
the CRDT setting specifically.

## 5. What became crates (plug-and-play deliverables)

| Result | Deliverable | What it gives a developer |
|---|---|---|
| §4.2 + §4.4 digest cadence & deadband | **new crate `deadband-sync`** (repo SuperInstance/deadband-sync; enqueued with the ProArt sequencer 2026-12-27) | A zero-dependency planner: feed it change magnitudes, it tells you when to sync and whether the sync carries deltas or a full digest |
| §4.3 escrow under partition | **module in `escrow-crdt`**: `examples/partition_budget.rs` + Measured section in its README | Working three-arm demonstration against the real escrow counter, invariant asserted every step; not a new crate because the mechanism *is* escrow-crdt — a second crate would duplicate it |
| §4.5 conflict monitoring | **module in `e-process`**: `examples/conflict_watch.rs` + Measured section in its README | Copy-paste monitoring for a merge/conflict stream with an alarm that means something; not a new crate for the same reason |
| §4.1 freshness accounting | **not crate-worthy (honest)** | It is a measurement and a warning, not a mechanism. Its design consequence (budget your staleness, not just your bytes) is recorded here and in `deadband-sync`'s README |

## 6. Our own errors, kept

1. **Sim C's first staleness metric was wrong**: it sampled the global
   max over all replicas, so one laggard dominated and every δ looked
   identical (16.3). C2 reports per-node means; the Pareto only became
   readable after the fix. The first run's table is not cited anywhere.
2. **K3 as first worded was unfalsifiable-by-arithmetic**: with demand
   at 0.6× budget, ≥40% of budget is stranded *by definition*; the
   criterion was corrected to stranded-above-floor before B2 ran, and
   B2 was designed after seeing B's scarcity-dominated unmet numbers.
   Both corrections are recorded here rather than silently absorbed.
3. **Sim B's unmet-demand figure (702% of budget) is scarcity, not
   stranding** — demand was 8× budget. It is cited only for the
   overspend contrast, never as an escrow cost.

## 7. Model caveats (ours, this time)

These are stylised models, as the original's were: MESI costs are
parameterised (hit 2 / miss 120 / write 40+6·sharers + serialisation),
gossip is random-pairing per round, divergence in C is exact-tracked
rather than sampled. The claims that survive are the ones robust to
those choices: the *sign flips* (K1, K2-naive) are orders of magnitude,
not parameter edges. Real-trace validation remains undone — it was the
original's top recommendation in 2026 and it still is.

## 8. Next packages to revisit (ranked)

See `INVENTORY.md` in this directory for the full survey. Queue:
(1) `papers/12-distributed-consensus` + `papers/41-crdt-superinstance`
— consensus at 4,096-node scale on this entry's harness, with governor
and e-process instrumentation; (2) `papers/10-gpu-scaling-architecture`
— its "100K concurrent ops" claim predates a GPU that can actually be
measured; (3) federated learning (`papers/34`, `simulations/federated`)
— federated rounds *are* deadband sync + escrow budgets; (4) geometric
encoding (`papers/51–52`, `papers/04`) × exact-lattice machinery on the
GPU; (5) cellular scale (`papers/45`, "10,000+ agents") at 100k agents
in Thor RAM × seeded logic.
