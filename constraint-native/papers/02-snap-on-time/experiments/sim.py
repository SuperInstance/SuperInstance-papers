#!/usr/bin/env python3
"""Snap-on-time unified timing simulator. Stdlib only, seeded, paired.

One world x(t); agent holds xhat (last acted value); acting costs 1 of N.
Strategies: fixed, snap (send-on-delta tells, miss/false/latency),
snap_deadline, adaptive (rate-based), oracle_snap (perfect tells).
Metrics: MSE, PSNR proxy, stale-sign fraction, worst staleness run,
jump detection latency, actions used.
"""
import json, math, random, statistics, sys

T, N, DELTA, LAT = 10000, 200, 0.35, 2
SEEDS = list(range(30))

def signal(regime, rng):
    x = [0.0]*T; jumps = []
    if regime.startswith(("bursty","cuts","miss","false")):
        level, t = rng.gauss(0,1), 0
        while t < T:
            dwell = max(20, int(rng.expovariate(1/400)))
            for i in range(t, min(T, t+dwell)): x[i] = level
            t += dwell
            if t < T:
                new=rng.gauss(0,1); jumps.append((t,abs(new-level))); level=new
    elif regime == "uniform":
        ph = rng.uniform(0, 1000)
        for i in range(T):
            p = ((i+ph) % 1000)/1000
            x[i] = 2*(1-abs(2*p-1))-1  # triangle, |dx| const = 0.004/step... scaled below
        x = [v*1.5 for v in x]
    elif regime == "smooth":
        a,b = rng.uniform(0,6.28), rng.uniform(0,6.28)
        for i in range(T):
            x[i] = math.sin(2*math.pi*i/2000+a) + 0.5*math.sin(2*math.pi*i/733+b)
    elif regime == "chirp":
        a = rng.uniform(0,6.28); phase = a
        for i in range(T):
            freq = 1/3000 + (1/250-1/3000)*(i/T)  # accelerating
            phase += 2*math.pi*freq
            x[i] = 1.2*math.sin(phase)
    else: raise ValueError(regime)
    return x, jumps

def run(x, jumps, strategy, rng, p_miss=0.0, p_false=0.0, deadline=150,
        delta=DELTA, lat=LAT):
    xhat, last_act, used = x[0], 0, 1
    se, stale, stale_run, worst_run = 0.0, 0, 0, 0
    pending = []          # tell delivery times
    tell_armed_ref = x[0] # reference value tell channel compares against
    next_fixed = T//N; next_tell_try = 0
    next_adapt = T//N; aimd_interval = T//N
    act_times = [0]
    for t in range(T):
        # --- tell generation: crossing of delta from reference ---
        if strategy in ("snap","snap_deadline","oracle_snap","snap_level","snap_paced"):
            if strategy=="snap_level":
                # level-triggered tell: condition persists, retries every 20 steps
                if abs(x[t]-xhat) >= delta and t >= next_tell_try:
                    next_tell_try = t+20
                    if rng.random() >= p_miss: pending.append(t+lat)
            elif abs(x[t]-tell_armed_ref) >= delta:
                tell_armed_ref = x[t]  # channel re-arms on crossing, told or not
                miss = (strategy != "oracle_snap") and rng.random() < p_miss
                if not miss:
                    pending.append(t + (0 if strategy=="oracle_snap" else lat))
            if p_false and strategy!="oracle_snap" and rng.random() < p_false:
                pending.append(t + lat)
        # --- decide to act ---
        act = False
        if used < N and t > 0:
            if strategy == "fixed" and t >= next_fixed:
                act = True; next_fixed += T//N
            elif strategy in ("snap","snap_deadline","oracle_snap","snap_level","snap_paced"):
                due = [p for p in pending if p <= t]
                if due:
                    pending = [p for p in pending if p > t]
                    if t - last_act >= 3: act = True
                if strategy == "snap_deadline" and t - last_act >= deadline:
                    act = True
                if strategy == "snap_paced" and t - last_act >= deadline \
                        and used < N*(0.3+0.7*t/T):  # deadline only from surplus; reserve for future tells
                    act = True
            elif strategy in ("adaptive","adaptive_aimd") and t >= next_adapt:
                act = True
        if act:
            prev_xhat = xhat; rate = abs(x[t]-xhat)/max(1, t-last_act)
            xhat, last_act, used = x[t], t, used+1
            act_times.append(t)
            tell_armed_ref = x[t]
            if strategy == "adaptive":
                interval = delta/max(rate, 1e-5)
                next_adapt = t + max(5, min(300, int(interval)))
            if strategy == "adaptive_aimd":
                err_at_act = abs(x[t]-prev_xhat)
                if err_at_act > delta: aimd_interval = max(5, aimd_interval//2)
                elif err_at_act < delta/4: aimd_interval = min(2*T//N, aimd_interval*2)
                next_adapt = t + aimd_interval
        # --- metrics ---
        err = x[t]-xhat; se += err*err
        if abs(x[t]) > 0.2 and (x[t] > 0) != (xhat > 0):
            stale += 1; stale_run += 1; worst_run = max(worst_run, stale_run)
        else: stale_run = 0
    mse = se/T
    # jump detection latency: first act at/after jump with |x-xhat_before| captured
    lats = []
    for j,mag in jumps:
        if mag < delta: continue
        nxt = [a for a in act_times if a >= j]
        if nxt: lats.append(nxt[0]-j)
        else: lats.append(T-j)
    return dict(mse=mse, psnr=(-10*math.log10(mse) if mse > 0 else 99.0),
                stale_frac=stale/T, worst_run=worst_run, used=used,
                jump_lat=(statistics.mean(lats) if lats else None))

REGIMES = {  # name -> (signal regime, kwargs)
    "bursty":        ("bursty", {}),
    "uniform":       ("uniform", {}),
    "smooth":        ("smooth", {}),
    "chirp":         ("chirp", {}),
    "miss30":        ("bursty", dict(p_miss=0.3)),
    "miss70":        ("bursty", dict(p_miss=0.7)),
    "cuts_dead_tell":("bursty", dict(p_miss=1.0)),
    "false_tells":   ("bursty", dict(p_false=0.002)),
}
STRATS = ["fixed","snap","snap_deadline","snap_level","snap_paced","adaptive","adaptive_aimd","oracle_snap"]

def agg(rows):
    out = {}
    for k in rows[0]:
        vals = [r[k] for r in rows if r[k] is not None]
        if not vals: out[k]=dict(mean=None,ci95=None); continue
        m = statistics.mean(vals)
        ci = 1.96*statistics.stdev(vals)/math.sqrt(len(vals)) if len(vals) > 1 else 0
        out[k] = dict(mean=m, ci95=ci)
    return out

def main():
    global N
    results = {"config": dict(T=T,N=N,delta=DELTA,lat=LAT,seeds=len(SEEDS)),
               "regimes": {}, "ablations": {}}
    for name,(sig,kw) in REGIMES.items():
        per = {s: [] for s in STRATS}
        for seed in SEEDS:
            x, jumps = signal(sig, random.Random(1000+seed))
            for s in STRATS:
                per[s].append(run(x, jumps, s, random.Random(5000+seed), **kw))
        results["regimes"][name] = {s: agg(per[s]) for s in STRATS}
        print(f"== {name}")
        for s in STRATS:
            a = results["regimes"][name][s]
            print(f"  {s:14s} mse={a['mse']['mean']:.4f}±{a['mse']['ci95']:.4f} "
                  f"stale={a['stale_frac']['mean']:.3f} worst={a['worst_run']['mean']:.0f} "
                  f"used={a['used']['mean']:.0f} jlat={a['jump_lat']['mean'] if a['jump_lat']['mean'] is None else round(a['jump_lat']['mean'],1)}")
    # ablations on bursty
    for label, kw_list in [
        ("deadline_sweep", [dict(deadline=d) for d in (75,150,300,600)]),
        ("delta_sweep",    [dict(delta=d) for d in (0.15,0.25,0.35,0.6,1.0)]),
        ("latency_sweep",  [dict(lat=l) for l in (0,2,10,30)]),
        ("miss_sweep",     [dict(p_miss=p) for p in (0,0.1,0.3,0.5,0.7,0.9,1.0)]),
    ]:
        strat = "snap_deadline" if label=="deadline_sweep" else "snap"
        rows = []
        for kw in kw_list:
            per = []
            for seed in SEEDS:
                x, jumps = signal("bursty", random.Random(1000+seed))
                per.append(run(x, jumps, strat, random.Random(5000+seed), **kw))
            rows.append(dict(params=kw, **{k: v["mean"] for k,v in agg(per).items()}))
            print(f"abl {label} {kw}: mse={rows[-1]['mse']:.4f} stale={rows[-1]['stale_frac']:.3f} used={rows[-1]['used']:.0f}")
        results["ablations"][label] = rows
    # budget sweep: fixed vs snap vs snap_deadline as N varies (bursty+uniform)
    for regime in ("bursty","uniform"):
        rows=[]
        for n in (25,50,100,200,400):
            N=n; row=dict(params=dict(N=n))
            for strat in ("fixed","snap","snap_deadline","snap_paced","snap_level"):
                per=[]
                for seed in SEEDS:
                    x,jumps=signal(regime,random.Random(1000+seed))
                    per.append(run(x,jumps,strat,random.Random(5000+seed)))
                a=agg(per); row[strat]=dict(mse=a['mse']['mean'],stale=a['stale_frac']['mean'],used=a['used']['mean'])
            rows.append(row); print(f"budget {regime} N={n}: "+ " ".join(f"{s} mse={row[s]['mse']:.4f} used={row[s]['used']:.0f}" for s in row if s!='params'))
        results["ablations"][f"budget_sweep_{regime}"]=rows
    N=200
    with open("results.json","w") as f: json.dump(results, f, indent=1)
    print("wrote results.json")

if __name__ == "__main__": main()
