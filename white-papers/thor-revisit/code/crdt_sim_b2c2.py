#!/usr/bin/env python3
"""Thor-revisit Sims B2 and C2 (metric fixes for B and C).

B2 isolates STRANDING: total demand is 0.6x budget (supply exceeds
demand), demand is Zipf-skewed across nodes, a 50/50 partition runs
rounds 100..300 of 400. Three arms:
  - static escrow quotas, never rebalanced
  - escrow quotas rebalanced by gossip within reach every 10 rounds
  - ungoverned (for the invariant contrast)
Stranded = budget unspent while demand went unmet in the same run.
Pre-stated kill (in the entry, before this run): the escrow claim
' invariant at <10% cost' dies if rebalanced escrow strands >10% of B.

C2 fixes Sim C's staleness metric: Sim C sampled the GLOBAL max over
all nodes (one laggard dominates). C2 reports the mean over nodes of
each node's max divergence, plus the global max for reference.
Pre-stated kill: deadband sync dies if no delta cuts bytes >=10x vs
delta=0 while keeping p95 per-node staleness <= 2x the delta=1 p95.
"""
import json, time
import numpy as np

def sim_b2(seed=11, N=256, B=10000, rounds=400, partition_at=100, heal_at=300,
           demand_frac=0.6, rebalance=True):
    rng = np.random.default_rng(seed)
    rate = 1.0 / np.arange(1, N + 1) ** 0.9
    rate = rate / rate.sum()
    half = N // 2
    part = np.zeros(N, dtype=int); part[half:] = 1
    quota = np.full(N, B / N, dtype=float)
    spent = np.zeros(N)
    unmet = 0.0
    per_round_total = demand_frac * B / rounds
    for rd in range(rounds):
        partitioned = partition_at <= rd < heal_at
        want = rng.poisson(rate * per_round_total)
        can = np.minimum(want, quota - spent)
        unmet += float((want - can).sum())
        spent += can
        if rebalance and rd % 10 == 9:
            groups = [np.arange(N)] if not partitioned else \
                     [np.where(part == 0)[0], np.where(part == 1)[0]]
            for g in groups:
                rem = quota[g] - spent[g]
                quota[g] = spent[g] + rem.mean()
    return {"seed": seed, "rebalance": rebalance,
            "total_spent": float(spent.sum()),
            "unmet_demand": float(unmet),
            "stranded_budget": float(B - spent.sum()),
            "stranded_pct_of_B": float(100 * (B - spent.sum()) / B),
            "unmet_pct_of_demand": float(100 * unmet / max(demand_frac * B, 1))}

def sim_c2(seed=11, N=512, K=256, rounds=2000, delta=4.0):
    rng = np.random.default_rng(seed)
    truth = np.zeros(K)
    synced = np.zeros((N, K))
    est = np.zeros((N, K))
    bytes_total, syncs = 0, 0
    per_node_samples, global_samples = [], []
    for rd in range(rounds):
        w = rng.integers(0, N, size=8)
        k = rng.integers(0, K, size=8)
        dv = rng.normal(0, 1, size=8)
        truth[k] += dv
        est[w, k] += dv
        div = np.abs(est - synced).max(axis=1)
        due = div >= delta
        if due.any():
            idx = np.where(due)[0]
            changed = (synced[idx] != truth).sum(axis=1)
            bytes_total += int((changed * 16 + 64).sum())
            syncs += int(due.sum())
            synced[idx] = truth
            est[idx] = truth
        if rd % 50 == 0:
            d = np.abs(est - truth).max(axis=1)
            per_node_samples.append(float(d.mean()))
            global_samples.append(float(d.max()))
    return {"seed": seed, "delta": delta, "bytes_total": int(bytes_total),
            "syncs": int(syncs),
            "mean_pernode_max_staleness": float(np.mean(per_node_samples)),
            "p95_pernode_max_staleness": float(np.percentile(per_node_samples, 95)),
            "mean_global_max_staleness": float(np.mean(global_samples))}

if __name__ == "__main__":
    t0 = time.time()
    out = {"B2": [], "C2": []}
    for s in (11, 23, 37):
        out["B2"].append(sim_b2(seed=s, rebalance=False))
        out["B2"].append(sim_b2(seed=s, rebalance=True))
    for d in (0.0, 1.0, 2.0, 4.0, 8.0, 16.0):
        out["C2"].append(sim_c2(delta=d))
    out["wall_s"] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
    with open("sim_b2c2_results.json", "w") as f:
        json.dump(out, f, indent=1)
