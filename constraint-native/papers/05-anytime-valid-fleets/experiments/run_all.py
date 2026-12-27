#!/usr/bin/env python3
"""Paper 05 experiments. Numpy only, seeded, chunked.
E1 single-stream validity/power/CS. E2 e-BH guard vs Holm.
E3 fleet monitoring at equal nominal family budget.
Writes results.json next to this file. Rerun: python3 run_all.py
"""
import json, math, os, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ALPHA = 0.05

def rate_se(k, n):
    p = k / n
    return p, math.sqrt(p * (1 - p) / n)

def betting_logwealth(X, mu, shrink=10.0, lam_clip=0.9, one_sided=False):
    """Plug-in predictable lambda: lam_t = clip(2*(mean_{t-1}-mu)) * (t-1)/(t-1+shrink).
    For mu=0.5, 2*(mean-mu) is (mean-mu)/var. X: (R,N) float."""
    R, N = X.shape
    S = np.cumsum(X, axis=1)
    n = np.arange(1, N + 1)
    prev_mean = np.empty_like(X); prev_mean[:, 0] = mu
    prev_mean[:, 1:] = S[:, :-1] / n[:-1]
    prev_n = np.maximum(n - 1, 0)
    lam = np.clip((prev_mean - mu) / (mu * (1 - mu)), -lam_clip, lam_clip)
    if one_sided:
        lam = np.clip(lam, 0, lam_clip)
    lam = lam * (prev_n / (prev_n + shrink)) if shrink else lam
    lam[:, 0] = 0.0
    return np.cumsum(np.log1p(lam * (X - mu)), axis=1)

# ---------------- E1 ----------------
def e1():
    rng = np.random.default_rng(20261227)
    N, R, t0 = 1000, 6000, 20
    out = {}
    for label, p in [("null_p50", 0.5), ("alt_p60", 0.6)]:
        naive2 = naive1 = e_hit = e_unshrunk = fixed_hit = 0
        stops, stops_fixed = [], []
        cs_widths = []
        done = 0
        while done < R:
            r = min(1000, R - done)
            X = (rng.random((r, N)) < p).astype(float)
            S = np.cumsum(X, axis=1); n = np.arange(1, N + 1)
            z = (S / n - 0.5) / np.sqrt(0.25 / n)
            naive2 += int((np.abs(z[:, t0-1:]) > 1.959964).any(1).sum())
            naive1 += int((z[:, t0-1:] > 1.644854).any(1).sum())
            for shrink, counter in [(10.0, "e"), (0.0, "u")]:
                lw = betting_logwealth(X, 0.5, shrink=shrink)
                hit = lw >= math.log(1 / ALPHA)
                if counter == "e":
                    e_hit += int(hit.any(1).sum())
                    stops += list(np.where(hit.any(1), hit.argmax(1) + 1, -1))
                else:
                    e_unshrunk += int(hit.any(1).sum())
            lwf = np.cumsum(np.log1p(0.4 * (X - 0.5)), axis=1)  # oracle Kelly for p=.6
            hitf = lwf >= math.log(1 / ALPHA)
            fixed_hit += int(hitf.any(1).sum())
            stops_fixed += list(np.where(hitf.any(1), hitf.argmax(1) + 1, -1))
            if label == "null_p50" and done == 0:
                cs_widths = cs_width_betting(X[:500], ALPHA)
            done += r
        stops = np.array(stops); stops_fixed = np.array(stops_fixed)
        rec = {}
        for name, k in [("naive_peeked_z_two_sided", naive2), ("naive_peeked_z_one_sided", naive1),
                        ("e_process_plugin_shrunk", e_hit), ("e_process_plugin_unshrunk", e_unshrunk),
                        ("e_process_oracle_fixed_lambda", fixed_hit)]:
            pr, se = rate_se(k, R); rec[name] = {"rate": pr, "se": se, "k": k, "R": R}
        for name, st in [("e_process", stops), ("oracle_fixed", stops_fixed)]:
            hit_st = st[st > 0]
            rec[f"median_stop_{name}"] = float(np.median(hit_st)) if len(hit_st) else None
            rec[f"iqr_stop_{name}"] = [float(np.percentile(hit_st, 25)), float(np.percentile(hit_st, 75))] if len(hit_st) else None
        if cs_widths:
            rec["cs_width_betting_n1000"] = {"mean": float(np.mean(cs_widths)),
                "se": float(np.std(cs_widths) / math.sqrt(len(cs_widths))), "R": len(cs_widths)}
            rec["cs_width_hoeffding_mixture_n1000"] = float(
                2 * math.sqrt((math.log(2 / ALPHA) + 0.5 * math.log(N + 1)) / (2 * N)))
            rec["fixed_n_ci_width_n1000"] = float(2 * 1.959964 * 0.5 / math.sqrt(N))
        out[label] = rec
    # Sensitivity: larger fleet m=500 (e-BH threshold scales with m/k)
    for label, ps, n2, R2 in [
        ("weak_many_m500", np.array([0.56]*200 + [0.5]*300), 300, 400),
        ("sparse_strong_m500", np.array([0.70]*3 + [0.5]*497), 300, 400)]:
        m2 = len(ps); is_alt = ps > 0.5
        agg = {k: [] for k in ["ebh_true","holm_true","ebh_fdp","holm_fdp","ebh_any_false","holm_any_false"]}
        for rep in range(R2):
            X = (rng.random((m2, n2)) < ps[:, None]).astype(float)
            lw = betting_logwealth(X, 0.5, shrink=10.0, one_sided=True)
            e = np.exp(np.minimum(lw[:, -1], 700))
            z = (X.mean(1) - 0.5) / math.sqrt(0.25 / n2)
            pv = np.array([0.5*math.erfc(v/math.sqrt(2)) for v in z])
            for name, rej in [("ebh", ebh(e,0.10)), ("holm", holm(pv,0.10))]:
                rej = np.array(sorted(rej), dtype=int)
                td = int(is_alt[rej].sum()) if len(rej) else 0
                fd = int((~is_alt[rej]).sum()) if len(rej) else 0
                agg[f"{name}_true"].append(td)
                agg[f"{name}_fdp"].append(fd/len(rej) if len(rej) else 0.0)
                agg[f"{name}_any_false"].append(int(fd>0))
        rec = {k: {"mean": float(np.mean(v)), "se": float(np.std(v,ddof=1)/math.sqrt(R2))} for k,v in agg.items()}
        if rec["holm_true"]["mean"]>0:
            rec["discovery_ratio_ebh_over_holm"] = rec["ebh_true"]["mean"]/rec["holm_true"]["mean"]
        out[label] = rec
    return out

def cs_width_betting(X, alpha):
    """Invert predictable-lambda betting wealth over mu grid at final n.
    lam_t(mu) from past mean only -> each wealth is a test supermartingale."""
    R, N = X.shape
    grid = np.arange(0.30, 0.7001, 0.001)          # (G,)
    G = len(grid)
    logW = np.zeros((R, G))
    S = np.zeros(R)
    for t in range(N):
        if t == 0:
            lam = np.zeros((R, G))
        else:
            prev_mean = (S / t)[:, None]
            lam = (prev_mean - grid[None, :]) / (grid * (1 - grid))[None, :]
            lo = -0.9 / (1 - grid); hi = 0.9 / grid   # keep 1+lam*(x-mu)>0
            lam = np.clip(lam, lo[None, :], hi[None, :]) * (t / (t + 10.0))
        logW += np.log1p(lam * (X[:, t][:, None] - grid[None, :]))
        S += X[:, t]
    inside = logW < math.log(1 / alpha)
    widths = []
    for r in range(R):
        idx = np.where(inside[r])[0]
        widths.append(grid[idx.max()] - grid[idx.min()] if len(idx) else 0.0)
    return widths

def e1b():
    """Horizon sensitivity, null only: naive peeking inflation grows with log horizon."""
    rng = np.random.default_rng(20261230)
    out = {}
    for N in [1000, 5000, 20000]:
        R = 3000; naive2 = e_hit = 0; done = 0
        while done < R:
            r = min(500, R-done)
            X = (rng.random((r, N)) < 0.5).astype(float)
            S = np.cumsum(X, axis=1); n = np.arange(1, N+1)
            z = (S/n - 0.5)/np.sqrt(0.25/n)
            naive2 += int((np.abs(z[:, 19:]) > 1.959964).any(1).sum())
            lw = betting_logwealth(X, 0.5, shrink=10.0)
            e_hit += int((lw >= math.log(20)).any(1).sum())
            done += r
        out[f"N{N}"] = {"naive_peeked_z_two_sided": rate_se(naive2, R)[0],
                        "e_process": rate_se(e_hit, R)[0], "R": R}
    return out

# ---------------- E2 ----------------
def ebh(e, q):
    """e-BH (Wang-Ramdas): sorted shortcut. Returns rejected index set."""
    m = len(e); order = np.argsort(-e); es = e[order]
    ks = [k for k in range(1, m + 1) if es[k - 1] >= m / (q * k)]
    kstar = max(ks) if ks else 0
    return set(order[:kstar].tolist())

def ebh_brute(e, q):
    """Brute definition: largest k such that at least k e-values >= m/(q k);
    reject all e_i >= m/(q k*) (ties included by threshold)."""
    m = len(e); best = 0
    for k in range(1, m + 1):
        if int((e >= m / (q * k)).sum()) >= k:
            best = k
    if best == 0:
        return set()
    return set(np.where(e >= m / (q * best))[0].tolist())

def holm(pv, alpha):
    m = len(pv); order = np.argsort(pv); rej = set()
    for i, idx in enumerate(order):
        if pv[idx] <= alpha / (m - i):
            rej.add(int(idx))
        else:
            break
    return rej

def e2():
    rng = np.random.default_rng(20261228)
    # shortcut vs brute on 600 random e-vectors (ties avoided a.s.)
    agree = 0
    for _ in range(600):
        m = int(rng.integers(5, 200))
        e = np.exp(rng.normal(-0.5, 1.5, m)) * rng.choice([1, 1, 1, 20], m)
        agree += int(ebh(e, 0.10) == ebh_brute(e, 0.10))
    out = {"shortcut_vs_brute_agree": agree, "shortcut_vs_brute_total": 600}
    m, n, R = 100, 300, 1000
    scenarios = {"null": np.full(m, 0.5),
                 "weak_many": np.array([0.58] * 40 + [0.5] * 60),
                 "sparse_strong": np.array([0.80] * 3 + [0.5] * 97)}
    for label, ps in scenarios.items():
        is_alt = ps > 0.5
        agg = {k: [] for k in ["ebh_true", "holm_true", "ebh_fdp", "holm_fdp",
                                "ebh_any_false", "holm_any_false"]}
        for rep in range(R):
            X = (rng.random((m, n)) < ps[:, None]).astype(float)
            lw = betting_logwealth(X, 0.5, shrink=10.0, one_sided=True)
            e = np.exp(np.minimum(lw[:, -1], 700))
            z = (X.mean(1) - 0.5) / math.sqrt(0.25 / n)
            pv = np.array([0.5 * math.erfc(v / math.sqrt(2)) for v in z])
            for name, rej in [("ebh", ebh(e, 0.10)), ("holm", holm(pv, 0.10))]:
                rej = np.array(sorted(rej), dtype=int)
                true_d = int(is_alt[rej].sum()) if len(rej) else 0
                false_d = int((~is_alt[rej]).sum()) if len(rej) else 0
                agg[f"{name}_true"].append(true_d)
                agg[f"{name}_fdp"].append(false_d / len(rej) if len(rej) else 0.0)
                agg[f"{name}_any_false"].append(int(false_d > 0))
        rec = {}
        for k, v in agg.items():
            v = np.array(v, dtype=float)
            rec[k] = {"mean": float(v.mean()), "se": float(v.std(ddof=1) / math.sqrt(R))}
        if rec["holm_true"]["mean"] > 0:
            rec["discovery_ratio_ebh_over_holm"] = rec["ebh_true"]["mean"] / rec["holm_true"]["mean"]
        out[label] = rec
    # Sensitivity: larger fleet m=500 (e-BH threshold scales with m/k)
    for label, ps, n2, R2 in [
        ("weak_many_m500", np.array([0.56]*200 + [0.5]*300), 300, 400),
        ("sparse_strong_m500", np.array([0.70]*3 + [0.5]*497), 300, 400)]:
        m2 = len(ps); is_alt = ps > 0.5
        agg = {k: [] for k in ["ebh_true","holm_true","ebh_fdp","holm_fdp","ebh_any_false","holm_any_false"]}
        for rep in range(R2):
            X = (rng.random((m2, n2)) < ps[:, None]).astype(float)
            lw = betting_logwealth(X, 0.5, shrink=10.0, one_sided=True)
            e = np.exp(np.minimum(lw[:, -1], 700))
            z = (X.mean(1) - 0.5) / math.sqrt(0.25 / n2)
            pv = np.array([0.5*math.erfc(v/math.sqrt(2)) for v in z])
            for name, rej in [("ebh", ebh(e,0.10)), ("holm", holm(pv,0.10))]:
                rej = np.array(sorted(rej), dtype=int)
                td = int(is_alt[rej].sum()) if len(rej) else 0
                fd = int((~is_alt[rej]).sum()) if len(rej) else 0
                agg[f"{name}_true"].append(td)
                agg[f"{name}_fdp"].append(fd/len(rej) if len(rej) else 0.0)
                agg[f"{name}_any_false"].append(int(fd>0))
        rec = {k: {"mean": float(np.mean(v)), "se": float(np.std(v,ddof=1)/math.sqrt(R2))} for k,v in agg.items()}
        if rec["holm_true"]["mean"]>0:
            rec["discovery_ratio_ebh_over_holm"] = rec["ebh_true"]["mean"]/rec["holm_true"]["mean"]
        out[label] = rec
    return out

# ---------------- E3 fleet ----------------
def binom_tail_k(n, p_fail, level):
    """Smallest k with P(Bin(n,p_fail) >= k) <= level, by recurrence."""
    # pmf recurrence from k=0
    pmf = (1-p_fail)**n; cdf = pmf; k = 0
    while 1 - cdf > level and k < n:
        k += 1
        pmf *= (n-k+1)/k * p_fail/(1-p_fail)
        cdf += pmf
    return k+1  # reject failures >= k+1 gives tail <= level... verify below

def fleet_run(rng, scenario, R, M=50, T=2000, onset=500, n_fault=5):
    """Monitors at nominal family alpha=0.05. Baseline success .90.
    e-process: lam from trailing-100 mean (predictable), threshold M/alpha.
    naive: trailing-200 window z peeked every step, Bonferroni level.
    fixed: trailing-200 window z at t in {500,1000,1500,2000}, alpha/(M*4).
    Returns per-monitor alert times (R,M), -1 = none."""
    from statistics import NormalDist
    nd = NormalDist()
    # Exact binomial window thresholds (normal approx is anti-conservative
    # in the far tail at p=0.9: first run gave fixed-horizon FWER 0.147).
    k_naive = binom_tail_k(200, 0.10, ALPHA / M)       # failures in window
    k_fixed = binom_tail_k(200, 0.10, ALPHA / (M * 4))
    looks = [500, 1000, 1500, 2000]
    alerts = {k: np.full((R, M), -1) for k in ["e_process", "naive_peek", "fixed_horizon"]}
    done = 0
    while done < R:
        r = min(50, R - done)
        P = np.full((r, M, T), 0.90)
        if scenario == "step":
            P[:, :n_fault, onset:] = 0.75
        elif scenario == "drift":
            ramp = np.linspace(0.90, 0.75, 1000)
            P[:, :n_fault, onset:onset + 1000] = ramp[None, None, :]
            P[:, :n_fault, onset + 1000:] = 0.75
        X = (rng.random((r, M, T)) < P).astype(float)
        C = np.cumsum(X, axis=2)
        # trailing window means
        def trail(w):
            out = np.empty_like(X)
            out[:, :, :w] = C[:, :, :w] / np.arange(1, w + 1)
            out[:, :, w:] = (C[:, :, w:] - C[:, :, :-w]) / w
            return out
        mean100_prev = np.empty_like(X); mean100_prev[:, :, 0] = 0.90
        mean100_prev[:, :, 1:] = trail(100)[:, :, :-1]
        lam = np.clip((mean100_prev - 0.90) / 0.09, -3.0, 0.0)  # one-sided down
        # validity: 1+lam*(x-.9)>0 needs lam>-10 (x=1) ; lam<=0<1.11 (x=0). OK.
        logW = np.cumsum(np.log1p(lam * (X - 0.90)), axis=2)
        hit = logW >= math.log(M / ALPHA)
        mean200 = trail(200)
        failures200 = np.round((1 - mean200) * 200)
        naive_hit = failures200 >= k_naive
        naive_hit[:, :, :200] = False
        fixed_hit = np.zeros_like(naive_hit)
        for L in looks:
            fixed_hit[:, :, L - 1] = failures200[:, :, L - 1] >= k_fixed
        for name, h in [("e_process", hit), ("naive_peek", naive_hit), ("fixed_horizon", fixed_hit)]:
            first = np.where(h.any(2), h.argmax(2) + 1, -1)
            alerts[name][done:done + r] = first
        done += r
    return alerts

def e3():
    rng = np.random.default_rng(20261229)
    out = {}
    for scenario, R in [("null", 1000), ("step", 500), ("drift", 500)]:
        alerts = fleet_run(rng, scenario, R)
        rec = {}
        for name, A in alerts.items():
            if scenario == "null":
                k = int((A > 0).any(1).sum())
                pr, se = rate_se(k, R)
                rec[name] = {"family_false_alarm_rate": pr, "se": se, "k": k, "R": R,
                             "mean_false_alerts_per_fleet": float((A > 0).sum(1).mean())}
            else:
                faulty = A[:, :5]; healthy = A[:, 5:]
                detected = (faulty >= 500)
                delays = faulty[detected] - 500
                rec[name] = {
                    "fault_detection_rate_by_T": float(detected.mean()),
                    "median_delay": float(np.median(delays)) if len(delays) else None,
                    "iqr_delay": [float(np.percentile(delays, 25)), float(np.percentile(delays, 75))] if len(delays) else None,
                    "healthy_false_alert_rate_per_agent": float((healthy > 0).mean()),
                    "pre_onset_alert_rate_faulty": float(((faulty > 0) & (faulty < 500)).mean()),
                    "budget1200_detection_rate": float(((faulty >= 500) & (faulty <= 1200)).mean()),
                    "budget1200_refusal_rate_faulty": float((~((faulty >= 500) & (faulty <= 1200))).mean()),
                }
        out[scenario] = rec
    return out

if __name__ == "__main__":
    t0 = time.time()
    results = {"alpha": ALPHA, "E1_single_stream": e1(), "E1b_horizon": e1b(), "E2_guard": e2(), "E3_fleet": e3(),
               "runtime_s": None}
    results["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))
