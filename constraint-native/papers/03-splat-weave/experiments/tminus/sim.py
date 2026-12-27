#!/usr/bin/env python3
"""T-minus event Gaussian splatting: synthetic dynamic-scene simulation.

Splats are events with countdowns: each splat's countdown to a boundary
crossing is (sigma/2)/|v_i| frames; urgency rate = sum_i 1/countdown_i.
Event-driven rendering fires when accumulated urgency crosses a threshold
Theta (tuned per condition to an exact render/update budget), instead of
on a fixed clock.

Deterministic seeds throughout. Pure numpy, CPU only.
Scene: 48x48 image, N=120 Gaussian splats (sigma=1.6 px), scalar channel,
additive compositing, reflecting boundaries. Source rate 60 fps.
PSNR: pooled MSE over all frames/pixels, data range 3.0.
"""
import json
import numpy as np

H = W = 48
N = 120
SIGMA = 1.6
T = 400
FPS = 60.0
RENDER_MS = 5.0          # assumed fixed cost of one full render
DATA_RANGE = 3.0
R_PATCH = 5
_oy, _ox = np.mgrid[-R_PATCH:R_PATCH + 1, -R_PATCH:R_PATCH + 1]
_OX = _ox.astype(np.float32)
_OY = _oy.astype(np.float32)
_INV = np.float32(1.0 / (2.0 * SIGMA ** 2))


def speed_profile(t, kind):
    if kind == "uniform":
        return 1.0
    # bursty: slow baseline, two fast bursts
    if 80 <= t < 130:
        return 4.0
    if 260 <= t < 300:
        return 5.0
    return 0.25


def make_scene(seed, profile="bursty", cut_at=None, flip_p=0.0,
               bright_slow=False):
    """Return pos[T,N,2], vel_eff[T,N,2] (px/frame, incl. profile), amp[N]."""
    rng = np.random.default_rng(seed)
    pos = rng.uniform(4, W - 4, size=(N, 2)).astype(np.float64)
    ang = rng.uniform(0, 2 * np.pi, N)
    spd = np.exp(rng.normal(np.log(0.10), 0.55, N))   # median 0.10 px/frame
    vel = np.stack([np.cos(ang) * spd, np.sin(ang) * spd], axis=1)
    amp = rng.uniform(0.5, 1.5, N)
    if bright_slow:
        idx = rng.choice(N, size=N // 10, replace=False)
        amp[idx] *= 4.0
        vel[idx] *= 0.2
    P = np.zeros((T, N, 2))
    V = np.zeros((T, N, 2))
    for t in range(T):
        if cut_at is not None and t == cut_at:
            pos = rng.uniform(4, W - 4, size=(N, 2))
            ang = rng.uniform(0, 2 * np.pi, N)
            spd = np.exp(rng.normal(np.log(0.10), 0.55, N))
            vel = np.stack([np.cos(ang) * spd, np.sin(ang) * spd], axis=1)
        if flip_p > 0:
            m = rng.random(N) < flip_p
            if m.any():
                a = rng.uniform(0, 2 * np.pi, m.sum())
                s = np.linalg.norm(vel[m], axis=1)
                vel[m] = np.stack([np.cos(a) * s, np.sin(a) * s], axis=1)
        s_t = speed_profile(t, profile)
        P[t] = pos
        V[t] = vel * s_t
        pos = pos + vel * s_t
        for d, lim in ((0, W), (1, H)):
            lo = pos[:, d] < 0
            hi = pos[:, d] > lim - 1
            pos[lo, d] = -pos[lo, d]
            vel[lo, d] = -vel[lo, d]
            pos[hi, d] = 2 * (lim - 1) - pos[hi, d]
            vel[hi, d] = -vel[hi, d]
    return P, V, amp


def render_frame(pos, amp):
    img = np.zeros((H, W), dtype=np.float32)
    for i in range(N):
        x, y = pos[i]
        cx, cy = int(round(x)), int(round(y))
        fx, fy = np.float32(x - cx), np.float32(y - cy)
        x0, x1 = max(0, cx - R_PATCH), min(W, cx + R_PATCH + 1)
        y0, y1 = max(0, cy - R_PATCH), min(H, cy + R_PATCH + 1)
        kx0, ky0 = x0 - (cx - R_PATCH), y0 - (cy - R_PATCH)
        kern = np.exp(-((_OX[ky0:ky0 + (y1 - y0), kx0:kx0 + (x1 - x0)] - fx) ** 2
                        + (_OY[ky0:ky0 + (y1 - y0), kx0:kx0 + (x1 - x0)] - fy) ** 2) * _INV)
        img[y0:y1, x0:x1] += np.float32(amp[i]) * kern
    return img


def render_all(P, amp):
    return np.stack([render_frame(P[t], amp) for t in range(T)])


def psnr_pooled(mse):
    return float(10 * np.log10(DATA_RANGE ** 2 / max(mse, 1e-12)))


def eval_schedule(gt, render_times):
    """Hold last rendered frame; pooled PSNR + frame-age stats."""
    times = sorted(set([0] + list(render_times)))
    total_se, ages = 0.0, []
    ti = 0
    for t in range(T):
        while ti + 1 < len(times) and times[ti + 1] <= t:
            ti += 1
        src = times[ti]
        ages.append(t - src)
        total_se += float(np.sum((gt[t] - gt[src]) ** 2))
    mse = total_se / (T * H * W)
    ages = np.array(ages, dtype=float)
    return dict(psnr=psnr_pooled(mse), renders=len(times),
                mean_age=float(ages.mean()), max_age=float(ages.max()),
                mean_latency_ms=float(ages.mean() * 1000 / FPS + RENDER_MS),
                renders_per_sec=len(times) / (T / FPS))


def event_schedule(V, theta, live=True, max_age=None):
    """Fire when accumulated urgency >= theta.
    urgency rate = mean_i |v_i|  (proportional to sum 1/countdown_i).
    live=True: rate from current velocities (sensor-fed countdowns).
    live=False: rate frozen at last render (countdown set once, t-minus
    prediction; no mid-interval sensing)."""
    speed = np.linalg.norm(V, axis=2).mean(axis=1)   # [T]
    times, acc, last = [0], 0.0, 0
    rate = speed[0]
    for t in range(1, T):
        acc += speed[t] if live else rate
        if acc >= theta or (max_age is not None and t - last >= max_age):
            times.append(t)
            acc, last, rate = 0.0, t, speed[t]
    return times


def tune_theta(V, target_renders, live=True, max_age=None):
    lo, hi = 1e-4, 1e4
    for _ in range(60):
        mid = np.sqrt(lo * hi)
        n = len(event_schedule(V, mid, live=live, max_age=max_age))
        if n > target_renders:
            lo = mid
        else:
            hi = mid
    # pick the side landing closest to target (prefer <= target+1)
    best = min((lo, hi), key=lambda th: abs(
        len(event_schedule(V, th, live=live, max_age=max_age)) - target_renders))
    return best


# ---------------------------------------------------------------- exp 1
def exp1():
    out = {}
    for profile in ("bursty", "uniform"):
        for budget in (20, 40, 80):
            rows = {"fixed": [], "event": []}
            for seed in range(5):
                P, V, amp = make_scene(1000 + seed, profile=profile)
                gt = render_all(P, amp)
                step = T // budget
                rows["fixed"].append(eval_schedule(
                    gt, list(range(0, T, step))[:budget]))
                th = tune_theta(V, budget, live=True)
                rows["event"].append(eval_schedule(
                    gt, event_schedule(V, th, live=True)))
            out[f"{profile}_R{budget}"] = {
                m: {k: float(np.mean([r[k] for r in rows[m]]))
                    for k in rows[m][0]} for m in rows}
    return out


# ---------------------------------------------------------------- exp 2
def partial_update_run(P, V, amp, gt, k, method, seed, thresh=None,
                       render=True):
    """Render every frame; only k splat-updates/frame on average.
    method: uniform (round-robin, spend-or-lose), urgency (top-k by
    integrated displacement since update, spend-or-lose), bank (tokens accrue
    k/frame, spent only on countdown-expired splats: predicted
    displacement > thresh; unspent budget conserved for bursts),
    amp_urgency (top-k by amp*displacement)."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(N)
    stale = P[0].copy()
    age = np.zeros(N)
    # Integrated path length since last update: the countdown integral.
    # (Current-speed x age misestimates displacement across speed-profile
    # changes -- measured worse than uniform; see RESULTS.md.)
    disp = np.zeros(N)
    counts = np.zeros(N, dtype=int)
    max_age_seen = np.zeros(N)
    tokens = 0.0
    spent = 0
    total_se = 0.0
    ptr = 0
    for t in range(T):
        if t > 0:
            age += 1
            disp += np.linalg.norm(V[t - 1], axis=1)
            pred_disp = disp
            if method == "uniform":
                idx = order[(ptr + np.arange(k)) % N]
                ptr = (ptr + k) % N
            elif method == "urgency":
                idx = np.argpartition(-pred_disp, k - 1)[:k]
            elif method == "amp_urgency":
                idx = np.argpartition(-(amp * pred_disp), k - 1)[:k]
            elif method == "err_urgency":
                # score = predicted MSE contribution, saturating in disp
                score = amp ** 2 * (1 - np.exp(-pred_disp ** 2
                                                / (4 * SIGMA ** 2)))
                idx = np.argpartition(-score, k - 1)[:k]
            elif method == "urgency_cap":
                # displacement urgency + hard deadline (watchdog)
                overdue = np.where(age > 2 * N // k)[0]
                overdue = overdue[np.argsort(-age[overdue])]
                rest = np.setdiff1d(np.argsort(-pred_disp), overdue)
                idx = np.concatenate([overdue, rest])[:k]
            elif method in ("bank", "bank_err"):
                tokens = min(tokens + k, 400 * k)  # ~uncapped: ideal bound
                if method == "bank":
                    score = pred_disp
                else:
                    score = amp ** 2 * (1 - np.exp(-pred_disp ** 2
                                                    / (4 * SIGMA ** 2)))
                cand = np.where(score > thresh)[0]
                cand = cand[np.argsort(-score[cand])]
                idx = cand[:int(tokens)]
                tokens -= len(idx)
            else:
                raise ValueError(method)
            stale[idx] = P[t][idx]
            age[idx] = 0
            disp[idx] = 0.0
            counts[idx] += 1
            spent += len(idx)
            max_age_seen = np.maximum(max_age_seen, age)
        if render:
            img = render_frame(stale, amp)
            total_se += float(np.sum((img - gt[t]) ** 2))
    res = dict(spent=int(spent), counts=counts, max_age_seen=max_age_seen)
    if render:
        res["psnr"] = psnr_pooled(total_se / (T * H * W))
    return res


def tune_bank_thresh(P, V, amp, k, target_spent, seed, method="bank"):
    """Largest expiry threshold that still spends >=99% of the budget.
    (Spent can never exceed accrual k*(T-1), so tuning to 'spent ==
    target' collapses the threshold to zero and bank degenerates to
    top-k urgency -- the first run's bug, kept in RESULTS.md.)"""
    lo, hi = 1e-3, 1e3
    for _ in range(40):
        mid = np.sqrt(lo * hi)
        spent = partial_update_run(P, V, amp, None, k, method, seed,
                                   thresh=mid, render=False)["spent"]
        if spent >= 0.99 * target_spent:
            lo = mid
        else:
            hi = mid
    return lo


def exp2():
    out = {}
    for k in (3, 6, 12):
        rows = {m: [] for m in ("uniform", "urgency", "bank")}
        spent = {m: [] for m in rows}
        for seed in range(3):
            P, V, amp = make_scene(2000 + seed, profile="bursty")
            gt = render_all(P, amp)
            target = k * (T - 1)
            for m in rows:
                th = (tune_bank_thresh(P, V, amp, k, target, seed)
                      if m == "bank" else None)
                r = partial_update_run(P, V, amp, gt, k, m, seed, thresh=th)
                rows[m].append(r["psnr"])
                spent[m].append(r["spent"])
        out[f"k{k}"] = {m: dict(psnr=float(np.mean(rows[m])),
                                spent=float(np.mean(spent[m])),
                                target=k * (T - 1)) for m in rows}
    return out


# ---------------------------------------------------------------- exp 3
def exp3_cut():
    """Scene cut during a slow phase; theta calibrated on the no-cut scene
    (the scheduler cannot know). Fixed clock vs event vs event+watchdog."""
    rows = {m: [] for m in ("fixed", "event", "event_cap15")}
    for seed in range(10):
        rng = np.random.default_rng(3000 + seed)
        cut = int(rng.integers(150, 245))          # slow phase
        P0, V0, amp = make_scene(3000 + seed, profile="bursty")
        th = tune_theta(V0, 40, live=True)
        P, V, amp = make_scene(3000 + seed, profile="bursty", cut_at=cut)
        gt = render_all(P, amp)
        scheds = {
            "fixed": list(range(0, T, 10)),
            "event": event_schedule(V, th, live=True),
            "event_cap15": event_schedule(V, th, live=True, max_age=15),
        }
        for m, times in scheds.items():
            times = sorted(set([0] + times))
            nxt = min([x for x in times if x >= cut], default=T)
            # pooled PSNR over 30 frames post-cut, held frame
            se, worst = 0.0, 1e9
            for t in range(cut, min(cut + 30, T)):
                src = max(x for x in times if x <= t)
                mse = float(np.mean((gt[t] - gt[src]) ** 2))
                se += mse
                worst = min(worst, psnr_pooled(mse))
            rows[m].append(dict(recovery_frames=nxt - cut,
                                psnr30=psnr_pooled(se / 30),
                                worst_psnr=worst, renders=len(times)))
    return {m: {k: float(np.mean([r[k] for r in rows[m]])) for k in rows[m][0]}
            | {"max_recovery": float(max(r["recovery_frames"] for r in rows[m]))}
            for m in rows}


def exp3_prediction():
    """Countdowns set at render time from then-current velocities
    (live=False) under random direction flips; vs fixed clock and vs
    live-sensed urgency. Equal budget R=40 (theta re-tuned per condition,
    which is generous to the event method)."""
    out = {}
    for flip_p in (0.0, 0.01, 0.03, 0.10):
        rows = {m: [] for m in ("fixed", "event_live", "event_pred")}
        for seed in range(3):
            P, V, amp = make_scene(4000 + seed, profile="bursty",
                                   flip_p=flip_p)
            gt = render_all(P, amp)
            rows["fixed"].append(eval_schedule(gt, list(range(0, T, 10)))["psnr"])
            th = tune_theta(V, 40, live=True)
            rows["event_live"].append(eval_schedule(
                gt, event_schedule(V, th, live=True))["psnr"])
            th = tune_theta(V, 40, live=False)
            rows["event_pred"].append(eval_schedule(
                gt, event_schedule(V, th, live=False))["psnr"])
        out[f"flip{flip_p}"] = {m: float(np.mean(v)) for m, v in rows.items()}
    return out


def exp3_starvation():
    """Bright-but-slow splats vs speed-only urgency (k=6/frame)."""
    rows = {m: [] for m in ("uniform", "urgency", "amp_urgency")}
    for seed in range(3):
        P, V, amp = make_scene(5000 + seed, profile="bursty",
                               bright_slow=True)
        gt = render_all(P, amp)
        bright = amp > 2.0
        for m in rows:
            r = partial_update_run(P, V, amp, gt, 6, m, seed)
            rows[m].append(dict(
                psnr=r["psnr"],
                bright_updates=float(r["counts"][bright].mean()),
                other_updates=float(r["counts"][~bright].mean()),
                bright_max_age=float(r["max_age_seen"][bright].mean()),
                frac_starved=float(np.mean(r["max_age_seen"] > 100)),
                min_updates=int(r["counts"].min())))
    return {m: {k: float(np.mean([r[k] for r in rows[m]])) for k in rows[m][0]}
            for m in rows}


if __name__ == "__main__":
    results = {}
    for name, fn in (("exp1_event_vs_fixed", exp1),
                     ("exp2_budget_conservation", exp2),
                     ("exp3a_scene_cut", exp3_cut),
                     ("exp3b_prediction_error", exp3_prediction),
                     ("exp3c_starvation", exp3_starvation)):
        print(f"== {name} ==", flush=True)
        results[name] = fn()
        print(json.dumps(results[name], indent=1), flush=True)
    with open("results.json", "w") as f:
        json.dump(results, f, indent=1)
    print("wrote results.json")
