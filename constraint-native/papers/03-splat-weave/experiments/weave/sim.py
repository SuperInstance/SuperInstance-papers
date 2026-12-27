#!/usr/bin/env python3
"""Weave ablation: mass pruning + origin-relative storage + hybrid
snap-trigger + error-weighted t-minus scheduling, one dynamic pipeline.

Equal bytes: every variant stores K splats, 4 B attribute payload +
12 position bits/splat. Origin variants pay 16 origins x 12 B overhead
deducted from position bits (implicit sorted assignment, ~112 splats/
origin, offset range = 0.25 cell width). Update packet = 4 B fixed.
Equal updates: same allowance u/frame; banking variants may save and
spend later (actual totals reported).

Scene: N0=2400 2D additive splats (sigma lognormal median 0.02,
amp=0.4*opacity), keep K=1800, 64x64 render (stamp
radius 5 px, same renderer for reference), T=220 frames, bursty motion
(0.4x baseline, 4.5x / 5.5x bursts; median speed 0.0007/frame),
reflecting bounds. Snap delta=0.008, u=90 updates/frame allowance.
T-minus score (amp*sigma)^2*(1-exp(-d^2/4sigma^2)), theta = median
score at d=delta, token bank cap 3u, overflow must spend. Reference =
all N0 splats at true positions. PSNR pooled MSE, data range 3.0.
Deterministic seeds. numpy, CPU.
"""
import argparse, json
import numpy as np

N0, K, T, IMG, R = 2400, 1800, 220, 64, 5
U = 90                 # update allowance / frame
DELTA = 0.008           # snap lattice spacing
PAYLOAD_B = 4.0
POS_BITS = 12.0        # per splat, both axes
N_ORIG, ORIG_B, CELL_W = 16, 12.0, 0.25
DR = 3.0

def burst_mult(t):
    if 70 <= t < 100: return 4.5
    if 160 <= t < 185: return 5.5
    return 0.4

def make_scene(rng):
    centers = np.array([(x, y) for x in (0.125, 0.375, 0.625, 0.875)
                        for y in (0.125, 0.375, 0.625, 0.875)])
    clustered = rng.random(N0) < 0.7
    pos = rng.random((N0, 2))
    idx = rng.integers(0, 16, N0)
    pos[clustered] = centers[idx[clustered]] + rng.normal(0, 0.04, (clustered.sum(), 2))
    pos = np.clip(pos, 0.01, 0.99)
    opacity = rng.uniform(0.15, 1.0, N0)
    scale = np.clip(np.exp(rng.normal(np.log(0.02), 0.4, N0)), 0.007, 0.04)
    speed = np.exp(rng.normal(np.log(0.0007), 0.6, N0))   # median /frame at mult 1
    ang = rng.uniform(0, 2 * np.pi, N0)
    vel = np.stack([np.cos(ang), np.sin(ang)], 1) * speed[:, None]
    traj = np.empty((T, N0, 2)); p = pos.copy(); v = vel.copy()
    for t in range(T):
        traj[t] = p
        p = p + v * burst_mult(t)
        for a in range(2):  # reflect
            lo, hi = p[:, a] < 0.005, p[:, a] > 0.995
            p[lo, a] = 0.01 - p[lo, a]; v[lo, a] *= -1
            p[hi, a] = 1.99 - p[hi, a]; v[hi, a] *= -1
    return traj, opacity, scale

OFF = np.arange(-R, R + 1)
OX, OY = np.meshgrid(OFF, OFF)

def render(pos, amp, scale):
    base = np.floor(pos * IMG).astype(int)          # (n,2) center pixel
    px = base[:, 0][:, None, None] + OX[None]       # (n,S,S)
    py = base[:, 1][:, None, None] + OY[None]
    dx = (px + 0.5) / IMG - pos[:, 0][:, None, None]
    dy = (py + 0.5) / IMG - pos[:, 1][:, None, None]
    w = amp[:, None, None] * np.exp(-(dx**2 + dy**2) / (2 * scale[:, None, None]**2))
    valid = (px >= 0) & (px < IMG) & (py >= 0) & (py < IMG)
    idx = np.where(valid, py * IMG + px, IMG * IMG)
    img = np.bincount(idx.ravel(), w.ravel(), minlength=IMG * IMG + 1)[:IMG * IMG]
    return img

def quantizer(origin):
    if origin:
        bits_axis = (POS_BITS - N_ORIG * ORIG_B * 8 / K) / 2
        step = CELL_W / 2**bits_axis
    else:
        step = 1.0 / 2**(POS_BITS / 2)
    return lambda p: np.clip(np.round(p / step) * step, 0, 1), step

VARIANTS = {  # mass, origin, snap, tminus
    "full":       (1, 1, 1, 1),
    "-mass":      (0, 1, 1, 1),   # opacity ranking instead
    "-origin":    (1, 0, 1, 1),   # global position grid
    "-snap":      (1, 1, 0, 1),   # all splats eligible every frame
    "-tminus":    (1, 1, 1, 0),   # FIFO spend-or-lose quota
    "mass-only":  (1, 0, 0, 0),
    "baseline":   (0, 0, 0, 0),   # opacity + global + fixed round-robin
}

def run_variant(name, flags, traj, opacity, scale, refs):
    mass_f, origin_f, snap_f, tminus_f = flags
    score0 = opacity * scale**2 if mass_f else opacity
    keep = np.sort(np.argsort(-score0)[:K])
    amp, sc = 0.4 * opacity[keep], scale[keep]
    quant, step = quantizer(origin_f)
    held = quant(traj[0][keep]); sent = traj[0][keep].copy()
    age = np.zeros(K, int); cross_since = np.full(K, -1, int)
    tokens, rr, updates = 0.0, 0, 0
    theta = np.median((amp * sc)**2) * (1 - np.exp(-DELTA**2 / (4 * np.median(sc)**2)))
    mse_sum, age_sum, err_max, err_p999 = 0.0, 0.0, 0.0, []
    for t in range(T):
        true = traj[t][keep]
        if snap_f:
            cand = np.any(np.floor(true / DELTA) != np.floor(sent / DELTA), 1)
            newly = cand & (cross_since < 0); cross_since[newly] = t
            cross_since[~cand] = -1
        else:
            cand = np.ones(K, bool)
        if tminus_f:
            tokens += U
            forced = max(0.0, tokens - 3 * U)  # overflow must spend (anti-starvation)
            d2 = ((true - held)**2).sum(1)
            # MSE of displaced Gaussian ~ amp^2 * sigma^2 * (1-exp(-d^2/4sigma^2));
            # prior lane had constant sigma, so sigma^2 factor was invisible there
            err_score = (amp * sc)**2 * (1 - np.exp(-d2 / (4 * sc**2)))
            elig = np.where(cand & (err_score > theta))[0]
            n = int(min(tokens, len(elig)))
            if forced > n:  # spend overflow on best remaining candidates
                elig = np.where(cand)[0]
                n = int(min(tokens, max(n, forced), len(elig)))
            sel = elig[np.argsort(-err_score[elig])[:n]] if n else elig[:0]
            tokens -= n
        elif snap_f:  # FIFO by crossing time, spend-or-lose
            elig = np.where(cand)[0]
            sel = elig[np.argsort(cross_since[elig], kind="stable")[:U]]
        else:         # fixed round-robin
            sel = (rr + np.arange(U)) % K; rr = (rr + U) % K
        if len(sel):
            held[sel] = quant(true[sel]); sent[sel] = true[sel]
            age[sel] = 0; cross_since[sel] = -1; updates += len(sel)
        img = render(held, amp, sc)
        mse_sum += np.mean((img - refs[t])**2)
        age_sum += age.mean(); age += 1
        err = np.sqrt(((true - held)**2).sum(1))
        err_max = max(err_max, err.max()); err_p999.append(np.quantile(err, 0.999))
    psnr = 10 * np.log10(DR**2 / (mse_sum / T))
    storage_b = K * PAYLOAD_B + K * POS_BITS / 8   # origin overhead inside pos bits
    return dict(variant=name, psnr=round(float(psnr), 2), step=round(float(step), 5),
                updates=int(updates), storage_B=int(storage_b),
                update_B=int(4 * updates), mean_age=round(float(age_sum / T), 1), max_age=int(age.max()),
                starved_frac=round(float(np.mean(age > 100)), 4),
                max_err=round(float(err_max), 4),
                p999_err=round(float(np.mean(err_p999)), 4))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seeds", type=int, default=3)
    args = ap.parse_args()
    rows = {n: [] for n in VARIANTS}
    for s in range(args.seeds):
        rng = np.random.default_rng(20261227 + s)
        traj, opacity, scale = make_scene(rng)
        refs = [render(traj[t], 0.4 * opacity, scale) for t in range(T)]
        for name, flags in VARIANTS.items():
            r = run_variant(name, flags, traj, opacity, scale, refs)
            rows[name].append(r); print(s, r, flush=True)
    agg = {}
    for name, rs in rows.items():
        agg[name] = {k: (round(float(np.mean([r[k] for r in rs])), 3)
                         if isinstance(rs[0][k], (int, float)) else rs[0][k])
                     for k in rs[0] if k != "variant"}
    print(json.dumps(agg, indent=1))
    with open("results.json", "w") as f:
        json.dump(dict(per_seed=rows, mean=agg), f, indent=1)

if __name__ == "__main__":
    main()
