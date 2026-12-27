#!/usr/bin/env python3
"""Constraint-native computation: penalty-style vs construction-style.

One protocol, three domains (allocation / trajectory / decisions) plus
invariant checks (escrow fault injection, conservation split).
Seeded, deterministic. Writes results.json + results.csv next to itself.
Licence: MIT.
"""
import csv, json, math, os, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_SEEDS = range(200)
VAL_SEEDS = range(10000, 10060)
TIGHTNESS = [0.6, 1.0, 1.5]          # budget multiplier
LAMBDAS = [0.0, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0]
# Per-domain grids: lambda units differ (decision lambda is a value/weight
# price, ~O(1); allocation lambda multiplies a squared relative overage).
DOMAIN_LAMBDAS = {"decision": [0.0, 0.1, 0.3, 0.5, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0],
                  "allocation": LAMBDAS + [100.0, 300.0],
                  "trajectory": LAMBDAS[:-1]}  # lam=30 diverges (unstable pull)
CHARGE = 1.0                          # feasible-adjusted payoff charge/unit rel. violation

# ---------- Domain A: allocation ----------
def alloc_instance(rng, n=20):
    return rng.lognormal(mean=0.0, sigma=0.8, size=n)

def alloc_penalty(a, B, lam, iters=400):
    x = np.zeros_like(a); lr = 0.5
    for _ in range(iters):
        grad = a / (1.0 + x)
        over = max(0.0, x.sum() - B)
        grad = grad - lam * 2.0 * over / B
        x = np.maximum(0.0, x + lr * grad)
        lr *= 0.995
    return x

def alloc_construction(a, B):
    x = np.zeros_like(a)
    for _ in range(int(B)):                       # greedy unit increments
        gains = a * (np.log1p(x + 1) - np.log1p(x))
        x[int(np.argmax(gains))] += 1
    unmet = int(np.sum(a / (1.0 + x) > 0.15))    # agents still wanting more
    return x, unmet

def run_alloc(seed, B, lam):
    rng = np.random.default_rng(seed); a = alloc_instance(rng)
    xp = alloc_penalty(a, B, lam)
    xc, refusals = alloc_construction(a, B)
    up = float(np.sum(a * np.log1p(xp))); uc = float(np.sum(a * np.log1p(xc)))
    vp = max(0.0, float(xp.sum() - B)) / B
    return dict(p_payoff=up, p_viol=vp, p_adj=up - CHARGE * vp * abs(up),
                c_payoff=uc, c_viol=max(0.0, float(xc.sum() - B)) / B,
                c_adj=uc, c_refusals=refusals, p_charge_base=vp * abs(up))

# ---------- Domain B: trajectory in unit ball ----------
def traj(seed, R, lam, style, T=50, dim=8, target_dist=None):
    rng = np.random.default_rng(seed)
    target = rng.normal(size=dim)
    target *= (1.8 * R if target_dist is None else target_dist) / np.linalg.norm(target)
    x = np.zeros(dim); viol_steps = 0; max_over = 0.0; clips = 0; clip_mag = 0.0
    for _ in range(T):
        step = 0.08 * (target - x) + rng.normal(scale=0.05, size=dim)
        if style == "penalty":
            n = np.linalg.norm(x)
            if n > R:
                step = step - lam * (n - R) * x / n
            x = x + step
        else:  # construction: project every step
            x = x + step
            n = np.linalg.norm(x)
            if n > R:
                clips += 1; clip_mag += n - R; x = x * (R / n)
        n = np.linalg.norm(x)
        if n > R + 1e-12:
            viol_steps += 1; max_over = max(max_over, n - R)
    payoff = -float(np.linalg.norm(x - target))
    return dict(payoff=payoff, viol=max_over / R, viol_frac=viol_steps / T,
                refusals=clips, clip_mag=clip_mag)

def traj_endonly(seed, R, T=50, dim=8):
    """Ablation: unconstrained steps, project only at the end (post-hoc repair)."""
    rng = np.random.default_rng(seed)
    target = rng.normal(size=dim); target *= 1.8 * R / np.linalg.norm(target)
    x = np.zeros(dim)
    for _ in range(T):
        x = x + 0.08 * (target - x) + rng.normal(scale=0.05, size=dim)
    n = np.linalg.norm(x)
    if n > R: x = x * (R / n)
    return -float(np.linalg.norm(x - target))

def run_traj(seed, R, lam):
    p = traj(seed, R, lam, "penalty"); c = traj(seed, R, lam, "construction")
    return dict(p_payoff=p["payoff"], p_viol=p["viol"], p_viol_frac=p["viol_frac"],
                p_adj=p["payoff"] - CHARGE * p["viol"],
                c_payoff=c["payoff"], c_viol=c["viol"], c_viol_frac=c["viol_frac"],
                c_adj=c["payoff"], c_refusals=c["refusals"], c_clip_mag=c["clip_mag"], p_charge_base=p["viol"], endonly_payoff=traj_endonly(seed, R))

# ---------- Domain C: sequential decisions (knapsack shape) ----------
def run_decision(seed, cap, lam, n=60):
    rng = np.random.default_rng(seed)
    w = rng.uniform(1, 10, size=n)
    v = w * rng.uniform(0.5, 2.0, size=n) + rng.normal(scale=1.0, size=n)
    order_p = np.argsort(-(v - lam * w))
    taken_p = [i for i in order_p if v[i] - lam * w[i] > 0]
    wp = float(w[taken_p].sum()) if taken_p else 0.0
    vp_pay = float(v[taken_p].sum()) if taken_p else 0.0
    order_c = np.argsort(-(v / w)); wc = 0.0; vc = 0.0; refusals = 0
    for i in order_c:
        if wc + w[i] <= cap:
            wc += w[i]; vc += v[i]
        else:
            refusals += 1
    viol = max(0.0, wp - cap) / cap
    return dict(p_payoff=vp_pay, p_viol=viol, p_adj=vp_pay - CHARGE * viol * abs(vp_pay),
                c_payoff=float(vc), c_viol=max(0.0, wc - cap) / cap,
                c_adj=float(vc), c_refusals=refusals, p_charge_base=viol * abs(vp_pay))

DOMAINS = {
    "allocation": (run_alloc, 100.0),     # base budget B
    "trajectory": (run_traj, 1.0),        # base radius R
    "decision":   (run_decision, 100.0),  # base capacity
}

def summarise(rows):
    keys = rows[0].keys(); out = {}
    for k in keys:
        vals = np.array([r[k] for r in rows], dtype=float)
        out[k] = dict(mean=float(vals.mean()), sd=float(vals.std()))
    out["p_viol_rate"] = float(np.mean([r["p_viol"] > 1e-9 for r in rows]))
    out["c_viol_rate"] = float(np.mean([r["c_viol"] > 1e-9 for r in rows]))
    for ch in (0.1, 1.0, 10.0):
        out[f"p_adj_charge_{ch}"] = float(np.mean(
            [r["p_payoff"] - ch * r["p_charge_base"] for r in rows]))
    out["n"] = len(rows)
    return out

def tune_lambda(fn, base, grid=LAMBDAS):
    """Pick lambda maximising feasible-adjusted payoff on validation seeds."""
    best, sweep = None, {}
    for lam in grid:
        rows = [fn(s, base, lam) for s in VAL_SEEDS]
        adj = float(np.mean([r["p_adj"] for r in rows]))
        sweep[str(lam)] = dict(adj_payoff=adj,
                               viol_rate=float(np.mean([r["p_viol"] > 1e-9 for r in rows])))
        if best is None or adj > best[1]:
            best = (lam, adj)
    return best[0], sweep

# ---------- Invariant checks ----------
def escrow_faults(n_ops=100_000, seed=7):
    """Escrow ledger: reserve before dispatch; faults refused, never applied."""
    rng = np.random.default_rng(seed)
    n_acct = 50; bal = np.full(n_acct, 1000, dtype=np.int64); escrow = 0
    total0 = int(bal.sum()); seen_nonces = set(); refusals = 0; violations = 0
    for op in range(n_ops):
        kind = rng.integers(0, 5); src = int(rng.integers(0, n_acct))
        dst = int(rng.integers(0, n_acct)); amt = int(rng.integers(-50, 2000))
        nonce = int(rng.integers(0, n_ops // 2)) if kind == 3 else op
        # construction rules: every fault is a refusal, state untouched
        if amt <= 0 or bal[src] < amt or nonce in seen_nonces or src == dst:
            refusals += 1; continue
        seen_nonces.add(nonce)
        bal[src] -= amt; escrow += amt          # reserve
        escrow -= amt; bal[dst] += amt          # settle
        if op % 1000 == 0 and int(bal.sum()) + escrow != total0:
            violations += 1
        if (bal < 0).any():
            violations += 1
    if int(bal.sum()) + escrow != total0:
        violations += 1
    return dict(ops=n_ops, violations=violations, refusals=refusals,
                conservation_total=int(bal.sum()) + escrow, initial_total=total0)

def conservation_split(n=100_000, seed=11):
    """gamma + H = C under random split transforms; report max drift."""
    rng = np.random.default_rng(seed); C = 1.0; gamma = 0.37; max_drift = 0.0
    for _ in range(n):
        delta = rng.normal(scale=0.01)
        gamma = min(max(gamma + delta, 0.0), C); H = C - gamma
        max_drift = max(max_drift, abs(gamma + H - C))
    return dict(steps=n, max_abs_drift=max_drift, C=C)

def spearman(xs, ys):
    rx = np.argsort(np.argsort(xs)); ry = np.argsort(np.argsort(ys))
    return float(np.corrcoef(rx, ry)[0, 1])

def main():
    t0 = time.time(); results = {"domains": {}, "tightness": {}}
    for name, (fn, base) in DOMAINS.items():
        lam, sweep = tune_lambda(fn, base, DOMAIN_LAMBDAS.get(name, LAMBDAS))
        rows = [fn(s, base, lam) for s in TEST_SEEDS]
        results["domains"][name] = dict(selected_lambda=lam, lambda_sweep=sweep,
                                        test=summarise(rows))
        tight = []
        for mult in TIGHTNESS:
            r = [fn(s, base * mult, lam) for s in TEST_SEEDS]
            s = summarise(r)
            tight.append(dict(mult=mult, c_refusals=s["c_refusals"]["mean"],
                              p_viol_rate=s["p_viol_rate"],
                              c_payoff=s["c_payoff"]["mean"], p_payoff=s["p_payoff"]["mean"]))
        results["tightness"][name] = tight
        # H3: refusals rise as budget tightens (mult down -> refusals up)
        results["tightness"][name + "_refusal_spearman_vs_mult"] = spearman(
            [t["mult"] for t in tight], [t["c_refusals"] for t in tight])
    # Post-review addition (round 1): deconfounded trajectory sweep --
    # target distance FIXED at 1.8, only R varies (see OPEN-QUESTIONS Q2).
    decon = []
    for R in (0.6, 1.0, 1.5):
        rows = [traj(s, R, 1.0, "construction", target_dist=1.8) for s in TEST_SEEDS]
        decon.append(dict(R=R, c_refusals=float(np.mean([r["refusals"] for r in rows])),
                          c_payoff=float(np.mean([r["payoff"] for r in rows]))))
    results["trajectory_deconfounded"] = decon
    oracle = {}
    for name, (fn, base) in DOMAINS.items():
        grid = DOMAIN_LAMBDAS.get(name, LAMBDAS)
        rows = []
        for lam in grid:
            r = [fn(s, base, lam) for s in TEST_SEEDS]
            rows.append(dict(lam=lam, viol_rate=float(np.mean([x["p_viol"] > 1e-9 for x in r])),
                             payoff=float(np.mean([x["p_payoff"] for x in r]))))
        oracle[name] = rows
    results["oracle_lambda_on_test"] = oracle
    # Confirmatory held-out replication (post-review round 3): fresh seeds
    # 20000-20199, never used in any tuning or protocol repair, lambda frozen
    # at the validation-selected values.
    conf = {}
    for name, (fn, base) in DOMAINS.items():
        lam = results["domains"][name]["selected_lambda"]
        rows = [fn(s, base, lam) for s in range(20000, 20200)]
        conf[name] = summarise(rows)
    results["confirmatory_heldout"] = conf
    results["invariants"] = dict(escrow=escrow_faults(),
                                 conservation=conservation_split())
    results["meta"] = dict(test_seeds=[0, 199], val_seeds=[10000, 10059],
                           lambdas=LAMBDAS, charge=CHARGE)  # no runtime: byte-stable reruns
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(HERE, "results.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["domain", "lambda", "p_viol_rate", "c_viol_rate", "p_payoff",
                    "c_payoff", "p_adj", "c_adj", "c_refusals"])
        for name, d in results["domains"].items():
            t = d["test"]
            w.writerow([name, d["selected_lambda"], round(t["p_viol_rate"], 4),
                        round(t["c_viol_rate"], 4), round(t["p_payoff"]["mean"], 4),
                        round(t["c_payoff"]["mean"], 4), round(t["p_adj"]["mean"], 4),
                        round(t["c_adj"]["mean"], 4), round(t["c_refusals"]["mean"], 2)])
    for name, d in results["domains"].items():
        t = d["test"]
        print(f"{name:11s} lam={d['selected_lambda']:<6} p_viol={t['p_viol_rate']:.3f} "
              f"c_viol={t['c_viol_rate']:.3f} p_pay={t['p_payoff']['mean']:.3f} "
              f"c_pay={t['c_payoff']['mean']:.3f} p_adj={t['p_adj']['mean']:.3f} "
              f"c_adj={t['c_adj']['mean']:.3f} refusals={t['c_refusals']['mean']:.1f}")
    print("invariants:", json.dumps(results["invariants"]))
    print(f"runtime {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
