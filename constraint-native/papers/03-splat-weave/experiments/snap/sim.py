#!/usr/bin/env python3
"""Snapping Gaussian splats: synthetic dynamic-scene simulation.
Deterministic (seed 42). 2D splats rendered additively to 96x96 image,
domain [0,1]^2. No depth/occlusion (stated limitation).
"""
import numpy as np, json, math
rng = np.random.default_rng(42)
H = W = 96
ys, xs = np.mgrid[0:H, 0:W]
PX = np.stack([(xs+0.5)/W, (ys+0.5)/H], -1).reshape(-1, 2)  # (P,2)

def make_scene(n=220, seed=42):
    r = np.random.default_rng(seed)
    c = r.uniform(0.05, 0.95, (n, 2))
    log_s = r.normal(math.log(0.018), 0.45, (n, 2))     # scales ~0.018
    ang = r.uniform(0, math.pi, n)
    col = r.uniform(0.15, 1.0, (n, 3))
    opa = r.uniform(0.25, 0.8, n)
    return dict(c=c, log_s=log_s, ang=ang, col=col, opa=opa)

def render(s):
    img = np.zeros((PX.shape[0], 3))
    ca, sa = np.cos(s['ang']), np.sin(s['ang'])
    # inverse covariance per splat: R diag(1/s^2) R^T
    iv = np.exp(-2*s['log_s'])                            # (n,2)
    a = ca**2*iv[:,0] + sa**2*iv[:,1]
    b = ca*sa*(iv[:,0]-iv[:,1])
    d = sa**2*iv[:,0] + ca**2*iv[:,1]
    for i in range(len(s['c'])):
        dx = PX[:,0]-s['c'][i,0]; dy = PX[:,1]-s['c'][i,1]
        q = a[i]*dx*dx + 2*b[i]*dx*dy + d[i]*dy*dy
        w = s['opa'][i]*np.exp(-0.5*np.minimum(q, 60))
        img += w[:,None]*s['col'][i]
    return img

def psnr(ref, img):
    mse = np.mean((ref-img)**2)
    peak = max(ref.max(), 1e-9)
    return 10*math.log10(peak**2/max(mse,1e-15))

def snap_scene(s, delta, snap_cov=True):
    t = {k: v.copy() for k, v in s.items()}
    t['c'] = (np.floor(s['c']/delta)+0.5)*delta
    if snap_cov:
        # log-scale snapped to grid of log(1+delta/0.018) ~ relative step; angle to 16 bins
        step = math.log1p(delta/0.018)
        t['log_s'] = np.round(s['log_s']/step)*step
        t['ang'] = np.round(s['ang']/(math.pi/16))*(math.pi/16)
    return t

def bytes_per_splat(delta):
    # raw fp32: c2+log_s2+ang1+col3+opa1 = 9*4=36 B
    bits_c = 2*math.ceil(math.log2(1/delta))
    step = math.log1p(delta/0.018)
    bits_s = 2*math.ceil(math.log2( (math.log(0.08)-math.log(0.004))/step ))
    bits = bits_c + bits_s + 4 + 3*8 + 8   # ang 16 bins, col/opa 8b
    return 36, bits/8

results = {}

# ---------- Exp 1: static snap ----------
s = make_scene(); ref = render(s)
rows = []
for delta in [0.0025, 0.005, 0.01, 0.02, 0.04, 0.08]:
    for cov in [False, True]:
        p = psnr(ref, render(snap_scene(s, delta, cov)))
        raw, snapped = bytes_per_splat(delta)
        rows.append(dict(delta=delta, snap_cov=cov, psnr=round(p,2),
                         bytes_snapped=round(snapped,2), saving_pct=round(100*(1-snapped/raw),1)))
    print(rows[-2], rows[-1])
results['exp1'] = rows

# ---------- Exp 2: snap-timed updates vs periodic, equal mean updates ----------
def dynamic(delta, T=60, seed=7, vscale=1.0, strategy='snap', period=None, noise=0.0, hysteresis=0.0, confirm=1, budget=None):
    """Moving splats, reflecting bounds. Held centers = last transmitted.
    snap: transmit quantized cell center when observed cell changes
          (hysteresis: must be `hysteresis`*delta past boundary; confirm: k consecutive frames in new cell)
    periodic: transmit exact center every `period` frames (staggered phase).
    Returns mean PSNR over frames, mean updates/frame, max center error."""
    r = np.random.default_rng(seed)
    s = make_scene(seed=seed)
    vel = r.normal(0, 0.004*vscale, s['c'].shape)   # ~0.004/frame typical (0.38 px)
    pos = s['c'].copy()
    held = (np.floor(pos/delta)+0.5)*delta if strategy=='snap' else pos.copy()
    cell = np.floor(pos/delta).astype(int)
    pending = np.zeros(len(pos), int); pend_cell = cell.copy()
    phase = r.integers(0, period, len(pos)) if period else np.zeros(len(pos), int)
    ps, ups, maxerr = [], 0, 0.0
    for t in range(T):
        pos = pos + vel
        hit = (pos < 0.02) | (pos > 0.98)
        vel = np.where(hit, -vel, vel); pos = np.clip(pos, 0.02, 0.98)
        if strategy in ('snap','snap_exact'):
            obs = pos + (r.normal(0, noise, pos.shape) if noise else 0)
            newcell = np.floor(obs/delta).astype(int)
            changed = np.any(newcell != cell, axis=1)
            if hysteresis > 0:
                # only count change if obs is hysteresis*delta inside the new cell on changed axes
                frac = obs/delta - newcell
                deep = np.all((frac > hysteresis) | (frac < 1-hysteresis) | (newcell == cell), axis=1)
                # require past-boundary depth on at least the changed axis:
                deep = np.zeros(len(pos), bool)
                for ax in range(2):
                    ch = newcell[:,ax] != cell[:,ax]
                    d = np.where(newcell[:,ax] > cell[:,ax], frac[:,ax], 1-frac[:,ax])
                    deep |= ch & (d > hysteresis)
                changed &= deep
            if confirm > 1:
                if confirm == 99:  # same-cell confirm (starves fast movers; kept as failure demo)
                    same = changed & np.all(newcell == pend_cell, axis=1)
                    pending = np.where(same, pending+1, np.where(changed, 1, 0))
                else:
                    pending = np.where(changed, pending+1, 0)
                pend_cell = np.where(changed[:,None], newcell, pend_cell)
                fire = pending >= (2 if confirm==99 else confirm)
                pending = np.where(fire, 0, pending)
            else:
                fire = changed
            if fire.any():
                cell[fire] = newcell[fire]
                held[fire] = pos[fire] if strategy=='snap_exact' else (cell[fire]+0.5)*delta
                ups += int(fire.sum())
        elif strategy == 'budget':  # exact positions, exactly `budget` round-robin updates/frame
            idx = (np.arange(budget) + t*budget) % len(pos)
            held[idx] = pos[idx]; ups += budget
        else:  # periodic exact
            fire = ((t + phase) % period) == 0
            held[fire] = pos[fire]; ups += int(fire.sum())
        maxerr = max(maxerr, float(np.linalg.norm(pos-held, axis=1).max()))
        if t % 3 == 0:
            cur = dict(s); cur['c'] = pos; h = dict(s); h['c'] = held
            ps.append(psnr(render(cur), render(h)))
    return dict(psnr=round(float(np.mean(ps)),2), updates_per_frame=round(ups/T,2),
                max_center_err=round(maxerr,4), n=len(pos))

rows2 = []
for delta in [0.01, 0.02, 0.04]:
    snap = dynamic(delta)
    # period giving ~equal mean updates: n/period = snap ups
    period = max(1, round(snap['n']/max(snap['updates_per_frame'],0.01)))
    per = dynamic(delta, strategy='budget', budget=max(1,round(snap['updates_per_frame'])))
    # also periodic at exactly matched budget via fractional: report both, note mismatch
    se = dynamic(delta, strategy='snap_exact')
    se_per = dynamic(delta, strategy='budget', budget=max(1,round(se['updates_per_frame'])))
    print('snap_exact', delta, se, 'budget-periodic', se_per)
    rows2.append(dict(delta=delta, snap=snap, snap_exact=se, snap_exact_periodic=se_per, periodic=per, period=period,
                      err_bound_theory=round(delta/math.sqrt(2),4)))
    print(rows2[-1])
results['exp2'] = rows2

# ---------- Exp 3: failure modes ----------
rows3 = {}
# 3a noise sigma vs delta (delta=0.02), plain vs hysteresis 0.25 vs confirm-2
for sigma_frac in [0, 0.1, 0.25, 1/3, 0.5, 1.0]:
    sig = sigma_frac*0.02
    plain = dynamic(0.02, noise=sig)
    hyst  = dynamic(0.02, noise=sig, hysteresis=0.25)
    conf  = dynamic(0.02, noise=sig, confirm=2)
    rows3[f'noise_sigma_over_delta={sigma_frac:.2f}'] = dict(plain=plain, hysteresis025=hyst, confirm2=conf,
        confirm2_samecell=dynamic(0.02, noise=sig, confirm=99) if sigma_frac in (0,0.25) else None)
    print(sigma_frac, plain, hyst, conf)
# 3b fast movers
for vs in [1, 3, 10, 30]:
    snap = dynamic(0.02, vscale=vs)
    period = max(1, round(snap['n']/max(snap['updates_per_frame'],0.01)))
    per = dynamic(0.02, vscale=vs, strategy='budget', budget=max(1,round(snap['updates_per_frame'])))
    rows3[f'vscale={vs}'] = dict(snap=snap, periodic=per, period=period,
                                 mean_speed_per_frame=round(0.004*vs*math.sqrt(math.pi/2),4))
    print('v', vs, snap, per)
results['exp3'] = rows3

with open('results.json','w') as f: json.dump(results, f, indent=1)
print('DONE')
