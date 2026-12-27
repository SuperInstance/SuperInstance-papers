#!/usr/bin/env python3
"""Thor-revisit Sim A: cost-complete CRDT vs MESI at 64x the original node scale.

Original package (Mar 2026) modelled CRDT ops at a flat 2 cycles and did NOT
charge: merge bytes (incl. version vectors), merge bandwidth contention, or
staleness. This sim charges every cost somewhere -- latency, bytes, or
staleness -- with both protocols under the same workload.

Model (stylised, all parameters stated in output):
- N nodes, K keys, Zipf(1.1) key popularity shared across nodes.
- Each round every node issues 1 op: read w.p. 0.8, write w.p. 0.2.
- MESI (directory, write-invalidate):
  read hit = 2 cyc, miss = 120 cyc; write = 40 + 6*sharers cyc, plus
  queueing: same-key writes in one round serialise (position * write cost).
  Bytes: write -> sharers*(16 inv + 8 ack) + 64 data; miss -> 64 fill.
- CRDT (state-based LWW per key, gossip merge):
  read/write local = 2 cyc ALWAYS (op latency), but merges are charged:
  each merge round, nodes pair up (random permutation); a pair exchanges
  dirty-key deltas (16 B/dirty key) + a version vector (4 B * N).
  Merge demand is capped by a per-round bandwidth budget; unmet merge
  demand stays dirty -> staleness (in writes-behind) grows.
  A read is "stale" if the node's view of the key is behind the global
  latest version; staleness magnitude = versions behind.
State per node is (K,) int32 view versions -> N=4096, K=1024 is 64 MiB,
which is the point of running on Thor: 64x the original 64-core ceiling.
"""
import json, sys, time
import numpy as np

def zipf_probs(K, s=1.1):
    r = np.arange(1, K + 1, dtype=np.float64)
    p = 1.0 / r**s
    return p / p.sum()

def run(N, K=1024, rounds=600, seed=11, bw_bytes_per_round=None):
    rng = np.random.default_rng(seed)
    probs = zipf_probs(K)
    if bw_bytes_per_round is None:
        bw_bytes_per_round = 64 * N * 1024  # generous default: 64 KiB/node/round
    view = np.zeros((N, K), dtype=np.int32)       # per-node merged version per key
    valid = np.zeros((N, K), dtype=bool)          # MESI valid copies
    gver = np.zeros(K, dtype=np.int32)            # global latest version per key
    dirty = np.zeros((N, K), dtype=bool)          # CRDT unmerged writes
    sharers = np.zeros(K, dtype=np.int32)
    mesi_lat, mesi_bytes = [], 0
    crdt_stale_reads, crdt_reads, crdt_bytes = 0, 0, 0
    stale_mag_samples = []
    t0 = time.time()
    for rd in range(rounds):
        keys = rng.choice(K, size=N, p=probs)
        is_write = rng.random(N) < 0.2
        nodes = np.arange(N)
        # ---- MESI accounting on the same op stream ----
        wmask = is_write
        if wmask.any():
            wk = keys[wmask]
            # queueing: position among same-key writes this round
            order = np.lexsort((np.arange(wmask.sum()), wk))
            pos = np.empty(wmask.sum(), dtype=np.int32)
            # count of prior writes to same key
            sortedk = wk[order]
            prior = np.zeros(wmask.sum(), dtype=np.int32)
            same = sortedk[1:] == sortedk[:-1]
            runlen = np.zeros(wmask.sum(), dtype=np.int32)
            c = 0
            for i in range(1, len(sortedk)):
                c = c + 1 if same[i - 1] else 0
                runlen[i] = c
            prior[order] = runlen
            wcost = 40 + 6 * sharers[wk]
            mesi_lat.append((wcost * (1 + prior)).astype(np.float64))
            mesi_bytes += int((sharers[wk] * 24 + 64).sum())
            # invalidate all other copies, writer holds valid copy
            valid[:, wk] = False
            valid[nodes[wmask], wk] = True
            np.add.at(sharers, wk, 0)  # sharers recomputed below from valid
        rmask = ~is_write
        if rmask.any():
            rk = keys[rmask]; rn = nodes[rmask]
            hit = valid[rn, rk]
            mesi_lat.append(np.where(hit, 2.0, 120.0))
            mesi_bytes += int((~hit).sum()) * 64
            valid[rn, rk] = True
        sharers = valid.sum(axis=0).astype(np.int32)
        # ---- CRDT accounting ----
        if wmask.any():
            wk = keys[wmask]; wn = nodes[wmask]
            np.add.at(gver, wk, 1)
            view[wn, wk] = gver[wk]
            dirty[wn, wk] = True
        if rmask.any():
            rk = keys[rmask]; rn = nodes[rmask]
            behind = gver[rk] - view[rn, rk]
            crdt_reads += int(rmask.sum())
            crdt_stale_reads += int((behind > 0).sum())
            if rd % 25 == 0:
                stale_mag_samples.append(float(behind.mean()))
        # ---- CRDT gossip merges under bandwidth budget ----
        perm = rng.permutation(N)
        a, b = perm[: N // 2], perm[N // 2: 2 * (N // 2)]
        pair_dirty = (dirty[a] | dirty[b]).sum(axis=1)  # dirty keys per pair
        pair_cost = pair_dirty * 16 + 4 * N             # deltas + version vector
        order = np.argsort(pair_cost)
        spent, done = 0, np.zeros(len(a), dtype=bool)
        for idx in order:
            if spent + pair_cost[idx] <= bw_bytes_per_round:
                spent += pair_cost[idx]; done[idx] = True
            else:
                break
        crdt_bytes += int(spent)
        if done.any():
            aa, bb = a[done], b[done]
            merged = np.maximum(view[aa], view[bb])
            view[aa] = merged; view[bb] = merged
            # a key stays dirty for the pair iff either side had unmerged
            # writes AND the merged view is still behind the global version
            dnew = (dirty[aa] | dirty[bb]) & (merged < gver)
            dirty[aa] = dnew; dirty[bb] = dnew
    ml = np.concatenate(mesi_lat)
    return {
        "N": N, "K": K, "rounds": rounds, "seed": seed,
        "bw_bytes_per_round": bw_bytes_per_round,
        "mesi_lat_mean": float(ml.mean()), "mesi_lat_p99": float(np.percentile(ml, 99)),
        "mesi_bytes_total": mesi_bytes,
        "crdt_op_lat_cyc": 2.0,
        "crdt_bytes_total": crdt_bytes,
        "crdt_stale_read_frac": crdt_stale_reads / max(crdt_reads, 1),
        "crdt_mean_versions_behind_sampled": float(np.mean(stale_mag_samples)) if stale_mag_samples else 0.0,
        "traffic_reduction_pct": 100.0 * (1 - crdt_bytes / max(mesi_bytes, 1)),
        "wall_s": round(time.time() - t0, 1),
    }

if __name__ == "__main__":
    out = []
    for N in [64, 256, 1024, 4096]:
        for seed in [11, 23]:
            r = run(N, seed=seed)
            out.append(r)
            print(json.dumps(r), flush=True)
    with open("sim_a_results.json", "w") as f:
        json.dump(out, f, indent=1)
