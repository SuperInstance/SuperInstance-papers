#!/usr/bin/env python3
"""Thor-revisit Sim A2: same workload as Sim A, but CRDT merges use the
amortised-digest discipline real delta-state CRDTs use: pairs exchange
deltas (20 B per dirty key, key+version+value) every round, and pay the
full version-vector digest (4 B * N) only once per 32 merge rounds.
Question: does the original package's >=50% traffic-reduction claim
survive cost-complete accounting under THIS discipline? (Pre-stated in
the thor-revisit entry before this run: survives iff reduction >= 50%
at N >= 1024.)
Also reports fresh-read fraction: a read is fresh iff the node's view
of the key equals the global latest version.
"""
import json, time
import numpy as np
from crdt_sim_a import zipf_probs

def run(N, K=1024, rounds=600, seed=11, digest_every=32):
    rng = np.random.default_rng(seed)
    probs = zipf_probs(K)
    view = np.zeros((N, K), dtype=np.int32)
    valid = np.zeros((N, K), dtype=bool)
    gver = np.zeros(K, dtype=np.int32)
    dirty = np.zeros((N, K), dtype=bool)
    sharers = np.zeros(K, dtype=np.int32)
    mesi_bytes, crdt_bytes = 0, 0
    stale, reads = 0, 0
    nodes = np.arange(N)
    t0 = time.time()
    for rd in range(rounds):
        keys = rng.choice(K, size=N, p=probs)
        is_write = rng.random(N) < 0.2
        wmask, rmask = is_write, ~is_write
        if wmask.any():
            wk = keys[wmask]
            mesi_bytes += int((sharers[wk] * 24 + 64).sum())
            valid[:, wk] = False
            valid[nodes[wmask], wk] = True
            np.add.at(gver, wk, 1)
            view[nodes[wmask], wk] = gver[wk]
            dirty[nodes[wmask], wk] = True
        if rmask.any():
            rk = keys[rmask]; rn = nodes[rmask]
            hit = valid[rn, rk]
            mesi_bytes += int((~hit).sum()) * 64
            valid[rn, rk] = True
            behind = gver[rk] - view[rn, rk]
            reads += int(rmask.sum()); stale += int((behind > 0).sum())
        sharers = valid.sum(axis=0).astype(np.int32)
        perm = rng.permutation(N)
        a, b = perm[: N // 2], perm[N // 2: 2 * (N // 2)]
        pair_dirty = (dirty[a] | dirty[b]).sum(axis=1)
        cost = pair_dirty * 20
        if rd % digest_every == 0:
            cost = cost + 4 * N
        crdt_bytes += int(cost.sum())
        merged = np.maximum(view[a], view[b])
        view[a] = merged; view[b] = merged
        dnew = (dirty[a] | dirty[b]) & (merged < gver)
        dirty[a] = dnew; dirty[b] = dnew
    return {"N": N, "seed": seed, "digest_every": digest_every,
            "mesi_bytes_total": mesi_bytes, "crdt_bytes_total": crdt_bytes,
            "traffic_reduction_pct": 100.0 * (1 - crdt_bytes / max(mesi_bytes, 1)),
            "crdt_stale_read_frac": stale / max(reads, 1),
            "wall_s": round(time.time() - t0, 1)}

if __name__ == "__main__":
    out = []
    for N in [64, 256, 1024, 4096]:
        for seed in [11, 23]:
            r = run(N, seed=seed)
            out.append(r); print(json.dumps(r), flush=True)
    with open("sim_a2_results.json", "w") as f:
        json.dump(out, f, indent=1)
