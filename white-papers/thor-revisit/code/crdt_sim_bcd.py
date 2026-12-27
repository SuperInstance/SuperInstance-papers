#!/usr/bin/env python3
"""Thor-revisit Sims B, C, D.

B: Partition + shared-budget invariant. Ungoverned CRDT (spend against last
   known global total) vs escrow-CRDT (pre-allocated quotas, rebalanced by
   gossip inside a partition; this is the escrow-crdt crate's semantics).
   Measures overspend (invariant violation) vs unmet demand (utilisation
   loss) across a network partition that later heals.
C: Deadband/snap state sync. Nodes hold estimates of a shared vector that
   drifts with writes; a node syncs only when its estimated divergence
   from the last synced state reaches deadband delta. Sweeps delta and
   reports the bytes-vs-staleness Pareto the original package never drew
   (its merge traffic was 'configurable' but unmeasured).
D: E-process monitoring of the merge-conflict stream. Anytime-valid
   e-value detector vs a fixed-window z-test peeked every step, on honest
   streams (false alarms) and on streams where one Byzantine node starts
   equivocating at t* (detection delay). The Dec-27 fleet result says
   peeked z false-alarms ~0.53 at nominal 0.05; here it is applied to
   CRDT merge conflicts specifically.
"""
import json, time
import numpy as np

# ---------------- B: escrow vs ungoverned under partition ----------------
def sim_b(seed=11, N=256, B=10000, rounds=400, partition_at=100, heal_at=300):
    rng = np.random.default_rng(seed)
    demand_rate = 1.0 / np.arange(1, N + 1) ** 0.9      # zipf-ish skew
    demand_rate = demand_rate / demand_rate.sum()
    half = N // 2
    part = np.zeros(N, dtype=int); part[half:] = 1
    # ungoverned: each node tracks only its partition's spend during partition
    spent_local_view = np.zeros(2)   # what each partition believes total is
    spent_true = 0.0
    unmet_escrow = 0.0
    quota = np.full(N, B / N)        # escrow: static equal quotas
    escrow_spent = np.zeros(N)
    for rd in range(rounds):
        partitioned = partition_at <= rd < heal_at
        want = rng.poisson(demand_rate * B / rounds * 8)  # demand this round
        for side in (0, 1):
            idx = part == side
            # ungoverned: side spends while its *view* of total < B
            view_total = spent_true if not partitioned else spent_local_view[side]
            room = max(B - view_total, 0)
            w = want[idx].sum()
            take = min(w, room + (0 if partitioned else 0))
            if partitioned:
                take = w  # each side thinks it has the whole budget room
                spent_local_view[side] += take
            spent_true += take if partitioned else min(w, max(B - spent_true, 0))
            if not partitioned:
                spent_local_view[:] = spent_true
        # escrow: spend only from own quota; gossip rebalance within partition
        w = want
        can = np.minimum(w, quota - escrow_spent)
        unmet_escrow += float((w - can).sum())
        escrow_spent += can
        if rd % 10 == 9:  # rebalance: equalise remaining quota within reach
            groups = [np.arange(N)] if not partitioned else [np.where(part == 0)[0], np.where(part == 1)[0]]
            for g in groups:
                rem = (quota[g] - escrow_spent[g])
                quota[g] = escrow_spent[g] + rem.mean()
    return {
        "seed": seed, "N": N, "B": B,
        "ungoverned_total_spent": float(spent_true),
        "ungoverned_overspend": float(max(spent_true - B, 0)),
        "ungoverned_overspend_pct": float(100 * max(spent_true - B, 0) / B),
        "escrow_total_spent": float(escrow_spent.sum()),
        "escrow_overspend": float(max(escrow_spent.sum() - B, 0)),
        "escrow_unmet_demand": float(unmet_escrow),
        "escrow_unmet_pct_of_B": float(100 * unmet_escrow / B),
    }

# ---------------- C: deadband sync Pareto ----------------
def sim_c(seed=11, N=512, K=256, rounds=2000, delta=4.0):
    rng = np.random.default_rng(seed)
    truth = np.zeros(K)
    synced = np.zeros((N, K))          # last synced state per node
    est = np.zeros((N, K))             # node's local estimate (drifts with own writes)
    bytes_total, syncs = 0, 0
    stale_samples = []
    for rd in range(rounds):
        w = rng.integers(0, N, size=8)             # 8 writers per round
        k = rng.integers(0, K, size=8)
        dv = rng.normal(0, 1, size=8)
        truth[k] += dv
        est[w, k] += dv                            # writers know their own writes
        div = np.abs(est - synced).max(axis=1)     # per-node divergence estimate
        due = div >= delta
        if due.any():
            idx = np.where(due)[0]
            changed = (synced[idx] != truth).sum(axis=1)
            bytes_total += int((changed * 16 + 64).sum())  # deltas + header
            syncs += int(due.sum())
            synced[idx] = truth
            est[idx] = truth
        if rd % 50 == 0:
            stale_samples.append(float(np.abs(est - truth).max()))
    return {"seed": seed, "delta": delta, "bytes_total": int(bytes_total),
            "syncs": int(syncs), "mean_max_staleness": float(np.mean(stale_samples)),
            "p95_max_staleness": float(np.percentile(stale_samples, 95))}

# ---------------- D: e-process vs peeked z on conflict stream ----------------
def sim_d(seed=11, p0=0.05, p_bad=0.30, T=5000, t_star=2500, alpha=0.05, trials=60):
    rng = np.random.default_rng(seed)
    lam = 0.9  # betting fraction toward p_bad
    def run(inject):
        x = (rng.random(T) < p0).astype(float)
        if inject:
            x[t_star:] = (rng.random(T - t_star) < p_bad).astype(float)
        # e-process: E = prod (1 + lam*(x - p0)/ (p0*(1-p0))**0.5 ) style betting on Bernoulli
        alt = p_bad
        lr = np.where(x > 0, alt / p0, (1 - alt) / (1 - p0))
        E = np.cumprod(lr)
        e_alarm = np.argmax(E >= 1 / alpha) if (E >= 1 / alpha).any() else -1
        # peeked z: window 200, test every step at nominal alpha
        w = 200
        csum = np.concatenate([[0], np.cumsum(x)])
        win_sum = csum[w:] - csum[:-w]
        phat = win_sum / w
        z = (phat - p0) / np.sqrt(p0 * (1 - p0) / w)
        z_alarm = (np.argmax(z >= 1.645) + w) if (z >= 1.645).any() else -1
        return e_alarm, z_alarm
    e_fa = z_fa = 0; e_delays, z_delays = [], []
    for _ in range(trials):
        ea, za = run(False)
        e_fa += ea >= 0; z_fa += za >= 0
    for _ in range(trials):
        ea, za = run(True)
        if ea >= 0: e_delays.append(ea - t_star)
        if za >= 0: z_delays.append(za - t_star)
    return {"seed": seed, "trials": trials, "alpha": alpha,
            "eprocess_false_alarm_rate": e_fa / trials,
            "peeked_z_false_alarm_rate": z_fa / trials,
            "eprocess_median_delay": float(np.median(e_delays)) if e_delays else None,
            "peeked_z_median_delay": float(np.median(z_delays)) if z_delays else None,
            "eprocess_detect_rate": len(e_delays) / trials,
            "peeked_z_detect_rate": len(z_delays) / trials}

if __name__ == "__main__":
    t0 = time.time()
    out = {"B": [sim_b(seed=s) for s in (11, 23, 37)],
           "C": [sim_c(delta=d) for d in (0.0, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0)],
           "D": [sim_d(seed=s) for s in (11, 23)]}
    out["wall_s"] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
    with open("sim_bcd_results.json", "w") as f:
        json.dump(out, f, indent=1)
