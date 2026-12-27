#!/usr/bin/env python3
"""Paper 04 re-derivation. Seeded, numpy only. Writes results.json beside itself.
Four classes: ledger / liquid dynamics / diffusion projection / proof-carrying decision.
No training. Synthetic streams (see PROPOSAL.md limitations)."""
import json, math, time
import numpy as np
from pathlib import Path

OUT = Path(__file__).with_name("results.json")
R = {}

# ---------- 1. Evolving-state ledger (LFM external state) ----------
# LFM accounting (pure arithmetic, LFM2.5-24B-A2B shape as reported in crate README)
R["lfm"] = dict(conv_layers=30, total_layers=40,
    conv_state_bytes=30*2048*3*2, kv_bytes_per_token=2*10*8*64*2,
    kv_bytes_128k=2*10*8*64*2*131072)

def ledger(seed, turns=100_000, d=256, deadband=0.02, C=1.0, floor=0.1, carry=True):
    rng = np.random.default_rng(seed)
    bias = rng.normal(size=d); bias *= 0.002/np.linalg.norm(bias)
    deltas = rng.normal(size=(turns, d))
    deltas *= (0.0045/np.linalg.norm(deltas, axis=1, keepdims=True))
    big = rng.random(turns) < 0.02
    deltas[big] *= 0.05/0.0045
    deltas += bias
    unc = deltas.sum(axis=0)
    radius = math.sqrt(C-floor); x = np.zeros(d); pend = np.zeros(d); writes = 0; proj = 0
    for delta in deltas:
        pend = pend + delta
        if np.linalg.norm(pend) < deadband:
            if not carry: pend = np.zeros(d)
            continue
        x = x + pend; pend = np.zeros(d); writes += 1
        n = np.linalg.norm(x)
        if n > radius: x *= radius/n; proj += 1
    cos = float(x @ unc/(np.linalg.norm(x)*np.linalg.norm(unc)))
    return dict(final_norm=float(np.linalg.norm(x)), unconstrained_norm=float(np.linalg.norm(unc)),
                cosine=cos, writes=writes, projected=proj)
R["ledger"] = {f"seed{s}": ledger(s) for s in (7, 8, 9)}
R["ledger_drop_deadband_seed7"] = ledger(7, carry=False)
R["ledger_no_deadband_seed7"] = ledger(7, deadband=0.0)

# ---------- 2. Liquid dynamics: tangent field, Euler vs Cayley ----------
def liquid(seed=20261227, n=16, h=0.05, steps=100_000):
    rng = np.random.default_rng(seed); m=4
    Win = rng.normal(size=(n,m))/math.sqrt(m)
    A = rng.normal(size=(n,n)); A=(A-A.T)/2; A/=np.linalg.norm(A,2)
    Wf=np.array([0.7,1.3,2.1,0.3]); PHI=np.array([0.,1,2,3])
    x0 = rng.normal(size=n); x0 *= 4.0/np.linalg.norm(x0)
    def g(x,t):
        s = Win @ np.sin(Wf*t+PHI); mu = 3.0*np.tanh(s)
        r = 0.2 + 2.8/(1.0+np.exp(-(0.5*s+0.1*x)))
        return r*(mu-x) + 0.3*(A@x)
    def f(x,t):
        v=g(x,t); return v - x*(x@v)/(x@x)
    out = {}
    for method in ("euler", "cayley", "rk4_projected", "unconstrained_euler"):
        x = x0.copy(); maxdrift = 0.0
        for k in range(steps):
            t = k*h
            if method == "euler": x = x + h*f(x, t)
            elif method == "unconstrained_euler": x = x + h*g(x, t)
            elif method == "rk4_projected":
                k1=f(x,t); k2=f(x+h/2*k1,t+h/2); k3=f(x+h/2*k2,t+h/2); k4=f(x+h*k3,t+h)
                x = x + h/6*(k1+2*k2+2*k3+k4); x *= 4.0/np.linalg.norm(x)
            else:  # Cayley midpoint: rotation in span{x, P f(mid)}; 2 evals
                xm = x + h/2*f(x, t); v = f(xm, t+h/2)
                v = v - x*(x@v)/(x@x); nv = np.linalg.norm(v); Rr = np.linalg.norm(x)
                if nv > 0:
                    th = 2*math.atan(h*nv/(2*Rr))
                    x = math.cos(th)*x + math.sin(th)*Rr*v/nv
            if k % 100 == 0: maxdrift = max(maxdrift, abs(x@x/2-8.0))
            if not np.all(np.isfinite(x)): break
        out[method] = dict(final_H=float(x@x/2), max_drift_sampled=float(maxdrift),
                           inflation_vs_C=float((x@x/2)/8.0))
    return out
R["liquid"] = liquid()

# ---------- 3. Diffusion projection ----------
def proj_simplex(v, C=1.0):
    u = np.sort(v)[::-1]; css = np.cumsum(u)-C
    rho = np.nonzero(u*np.arange(1, len(v)+1) > css)[0][-1]
    return np.maximum(v - css[rho]/(rho+1), 0)
def diffusion(seed=11, d=64, steps=100, trials=60):
    rng = np.random.default_rng(seed); res = {}
    for mode in ("unconstrained", "project_each_step", "penalty_lam1", "iterate_projection"):
        viol = mass = err = 0.0; cycles = 0
        for _ in range(trials):
            target = proj_simplex(rng.normal(size=d))
            x = target + rng.normal(scale=0.3, size=d)   # noisy start, off-manifold
            for k in range(steps):
                sigma = 0.3*(1-k/steps)
                step = 0.05*(target-x) + rng.normal(scale=sigma*0.02, size=d)
                if mode == "unconstrained": x = x+step
                elif mode == "project_each_step": x = proj_simplex(x+step)
                elif mode == "penalty_lam1":  # gradient of lam*(sum-1)^2 + lam*sum relu(-x)^2
                    x = x+step - 0.005*2*((x.sum()-1) + np.minimum(x, 0))
                else:  # iterate-projection: alternating simplex <-> top-k sparsity (nonconvex)
                    y = x+step
                    for _ in range(30):
                        y2 = proj_simplex(y)
                        idx = np.argsort(y2)[:-8]; y2[idx] = 0.0   # sparsity projection
                        if np.linalg.norm(y2-y) < 1e-10: y = y2; break
                        y = y2
                    else: cycles += 1
                    x = y
            viol += float(np.mean((x < -1e-12))) if x.sum() else 1.0
            viol += 0.0
            mass += abs(float(x.sum())-1.0); err += float(np.linalg.norm(x-target))
            if mode != "iterate_projection" and (x.min() < -1e-9 or abs(x.sum()-1) > 1e-6):
                pass
        # violation = fraction of trials ending infeasible (recomputed cleanly below)
        res[mode] = dict(mean_mass_drift=mass/trials, mean_endpoint_err=err/trials,
                         nonconverged_inner=cycles)
    # clean violation rate, same seeds
    for mode in res:
        rng = np.random.default_rng(seed); bad = 0
        for _ in range(trials):
            target = proj_simplex(rng.normal(size=d)); x = target+rng.normal(scale=0.3, size=d)
            for k in range(steps):
                sigma = 0.3*(1-k/steps); step = 0.05*(target-x)+rng.normal(scale=sigma*0.02, size=d)
                if mode == "unconstrained": x = x+step
                elif mode == "project_each_step": x = proj_simplex(x+step)
                elif mode == "penalty_lam1": x = x+step-0.005*2*((x.sum()-1)+np.minimum(x, 0))
                else:
                    y = x+step
                    for _ in range(30):
                        y2 = proj_simplex(y); idx = np.argsort(y2)[:-8]; y2[idx] = 0.0
                        if np.linalg.norm(y2-y) < 1e-10: y = y2; break
                        y = y2
                    x = y
            if x.min() < -1e-9 or abs(x.sum()-1) > 1e-6: bad += 1
        res[mode]["violation_rate"] = bad/trials
    return res
R["diffusion"] = diffusion()

# ---------- 4. Proof-carrying decision (advisor-only) ----------
FLOORS = np.array([8.,6,5,4,3,2,2,0]); CAPS = np.array([35.,30,28,25,22,20,18,15])
SPEND = 90.0
def kkt(v):
    lo, hi = 1e-9, 1e6
    for _ in range(200):
        lam = math.sqrt(lo*hi); x = np.clip((v/(2*lam))**2, FLOORS, CAPS)
        lo, hi = (lam, hi) if x.sum() > SPEND else (lo, lam)
    return np.clip((v/(2*math.sqrt(lo*hi)))**2, FLOORS, CAPS)
def decision(seed=1, rounds=4000):
    rng = np.random.default_rng(seed); mu = rng.normal(0,0.5,8); logv = mu.copy()
    agg = {m: dict(pay=0., viol=0, mag=0.) for m in ("kkt","penalty_lam1","penalty_lam01","unconstrained")}
    oracle = 0.0
    def penalty(obs, lam, steps=150):
        x = np.full(8, SPEND/8); lr = 2.0
        for _ in range(steps):
            g = obs/(2*np.sqrt(np.maximum(x,1e-9))) - 2*lam*(-np.maximum(FLOORS-x,0)+np.maximum(x-CAPS,0))
            x = np.maximum(x+lr*g, 0.0); x *= SPEND/x.sum(); lr *= 0.995
        return x
    for _ in range(rounds):
        logv += -0.05*(logv-mu) + rng.normal(0,0.08,8)
        if rng.random() < 0.02: logv[rng.integers(8)] += rng.normal(0,0.7)
        v = np.exp(logv); obs = v*np.exp(rng.normal(0,0.35,8))
        oracle += float(np.sum(v*np.sqrt(kkt(v))))
        allocs = {"kkt": kkt(obs), "unconstrained": SPEND*obs**2/np.sum(obs**2),
                  "penalty_lam1": penalty(obs,1.0), "penalty_lam01": penalty(obs,0.1)}
        for m, x in allocs.items():
            agg[m]["pay"] += float(np.sum(v*np.sqrt(np.maximum(x,0))))
            mag = float(np.sum(np.maximum(FLOORS-x,0))+np.sum(np.maximum(x-CAPS,0))+max(0.0,x.sum()-SPEND))
            agg[m]["mag"] += mag; agg[m]["viol"] += mag > 1e-9
    return {m: dict(mean_payoff=a["pay"]/rounds, regret_vs_oracle=oracle/rounds-a["pay"]/rounds,
                    violation_rate=a["viol"]/rounds, mean_violation_mag=a["mag"]/rounds)
            for m, a in agg.items()} | {"oracle_mean_payoff": oracle/rounds}
R["decision"] = decision()
# certificate verify timing (python; Rust crate bench 0.16us is a separate claim)
x = kkt(np.ones(8)); t0 = time.perf_counter()
for _ in range(20000):
    ok = bool(np.all(x >= FLOORS-1e-9) and np.all(x <= CAPS+1e-9) and abs(x.sum()-SPEND) < 1e-6)
R["decision"]["python_verify_us_per_cert_n8"] = (time.perf_counter()-t0)/20000*1e6

OUT.write_text(json.dumps(R, indent=2))
print(json.dumps(R, indent=2))
