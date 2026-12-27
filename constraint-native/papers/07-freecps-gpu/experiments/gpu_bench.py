#!/usr/bin/env python3
"""GPU timing: full E10 pipeline vs reduced D+G (same spectral moments in
distribution). complex128, batched, seeded. Small by design (shared GPU).
Usage: gpu_bench.py [trials_scale]  -- prints JSON."""
import json, math, sys, time
import torch
DEV = "cuda"; g = torch.Generator(device=DEV); g.manual_seed(20261227)
scale = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0

def haar(b, n):
    z = torch.randn(b, n, n, device=DEV, dtype=torch.float64, generator=g) \
        + 1j * torch.randn(b, n, n, device=DEV, dtype=torch.float64, generator=g)
    q, r = torch.linalg.qr(z)
    d = torch.diagonal(r, dim1=-2, dim2=-1)
    return q * (d.conj() / d.abs()).unsqueeze(-2)

def gue(b, n, w=1.0):
    s = math.sqrt(0.5)
    ga = s * (torch.randn(b, n, n, device=DEV, dtype=torch.float64, generator=g)
              + 1j * torch.randn(b, n, n, device=DEV, dtype=torch.float64, generator=g))
    return (ga + ga.conj().transpose(-1, -2)) * (0.5 * math.sqrt(2 * w / n))

def moments(h):
    n = h.shape[-1]; p = h; ms = []
    for k in range(1, 7):
        if k > 1: p = p @ h
        ms.append(torch.diagonal(p, dim1=-2, dim2=-1).sum(-1).real / n)
    return torch.stack(ms, -1)

def timed(fn):
    torch.cuda.synchronize(); t0 = time.time(); r = fn(); torch.cuda.synchronize()
    return r, time.time() - t0

def full(n, trials):
    signs = torch.where(torch.arange(n, device=DEV) % 2 == 0, 1.0, -1.0).to(torch.complex128)
    u, v = haar(trials, n), haar(trials, n)
    h = (u * signs) @ u.conj().transpose(-1, -2) + v @ gue(trials, n) @ v.conj().transpose(-1, -2)
    return moments(h)

def reduced(n, trials):
    h = gue(trials, n)
    idx = torch.arange(n, device=DEV)
    h[:, idx, idx] += torch.where(idx % 2 == 0, 1.0, -1.0).to(torch.complex128)
    return moments(h)

out = {"device": torch.cuda.get_device_name(0), "torch": torch.__version__, "rows": []}
for n, trials in [(256, 128), (512, 64), (1024, 16)]:
    trials = max(2, int(trials * scale))
    full(n, 2); reduced(n, 2)  # warmup, discarded
    mf, tf = timed(lambda: full(n, trials))
    mr, tr = timed(lambda: reduced(n, trials))
    out["rows"].append({"n": n, "trials": trials,
        "full_s_per_trial": round(tf / trials, 5), "reduced_s_per_trial": round(tr / trials, 5),
        "speedup_reduced": round(tf / tr, 2),
        "full_mean_m2_m4_m6": [round(float(mf[:, k].mean()), 5) for k in (1, 3, 5)],
        "reduced_mean_m2_m4_m6": [round(float(mr[:, k].mean()), 5) for k in (1, 3, 5)]})
print(json.dumps(out, indent=1, sort_keys=True))
