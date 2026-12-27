#!/usr/bin/env python3
"""Seeded MC validation (numpy, complex128). Two arms:
 A) bias resolution where it is resolvable: reduced model H=D+G, a=w=1,
    N in {16,32,64}, exact bias m4=1/N^2, m6=25/N^2 (see exact_wick.py).
 B) full E10 pipeline (2 Haar QR + conjugations) vs reduced D+G at N=32:
    spectral-moment means/sds must agree within MC error (distributional
    identity, not pathwise). Moments via Frobenius: m2=||H||_F^2/N etc.
Deterministic given seed; prints JSON. Usage: mc_validate.py [--quick]
"""
import json, sys, time
import numpy as np

SEED = 20261227
quick = "--quick" in sys.argv

def gue(rng, b, n, w):
    ga = (rng.standard_normal((b, n, n)) + 1j * rng.standard_normal((b, n, n))) / np.sqrt(2)
    return (ga + ga.conj().transpose(0, 2, 1)) * (0.5 * np.sqrt(2 * w / n))

def moments(H):
    n = H.shape[-1]; H2 = H @ H; H3 = H2 @ H
    f = lambda X: np.sum(np.abs(X) ** 2, axis=(1, 2)) / n
    return np.stack([f(H), f(H2), f(H3)], 1)  # m2,m4,m6

def run_reduced(rng, n, trials, a=1.0, w=1.0):
    d = np.where(np.arange(n) % 2 == 0, a, -a); out = []
    for s in range(0, trials, 250):
        b = min(250, trials - s); H = gue(rng, b, n, w)
        H[:, range(n), range(n)] += d; out.append(moments(H))
    return np.vstack(out)

def haar(rng, b, n):
    z = rng.standard_normal((b, n, n)) + 1j * rng.standard_normal((b, n, n))
    q, r = np.linalg.qr(z)
    dg = np.diagonal(r, axis1=1, axis2=2)
    return q * (dg.conj() / np.abs(dg))[:, None, :]  # Mezzadri phase fix

def run_full(rng, n, trials, a=1.0, w=1.0):
    signs = np.where(np.arange(n) % 2 == 0, a, -a).astype(complex); out = []
    for s in range(0, trials, 125):
        b = min(125, trials - s)
        u, v = haar(rng, b, n), haar(rng, b, n)
        A = (u * signs) @ u.conj().transpose(0, 2, 1)
        H = A + v @ gue(rng, b, n, w) @ v.conj().transpose(0, 2, 1)
        out.append(moments(H))
    return np.vstack(out)

def summarise(m, theory, bias_c, n):
    mean, sd = m.mean(0), m.std(0, ddof=1); se = sd / np.sqrt(len(m))
    exact = theory + bias_c / n**2
    return {"n": n, "trials": len(m), "mean_m2_m4_m6": [round(x, 6) for x in mean],
            "sd": [round(x, 6) for x in sd], "se": [round(x, 6) for x in se],
            "exact_mean": [round(x, 6) for x in exact],
            "z_vs_exact": [round(float(x), 2) for x in (mean - exact) / se],
            "bias_times_N2": [round(float(x), 3) for x in (mean - theory) * n**2],
            "bias_c_exact": bias_c.tolist()}

if __name__ == "__main__":
    t0 = time.time(); rng = np.random.default_rng(SEED)
    theory = np.array([2.0, 7.0, 30.0]); c = np.array([0.0, 1.0, 25.0])
    sizes = [(16, 2000), (32, 2000), (64, 1000)] if quick else [(8, 60000), (16, 60000), (32, 30000), (64, 8000)]
    arm_a = [summarise(run_reduced(rng, n, t), theory, c, n) for n, t in sizes]
    t_eq = 1000 if quick else 6000
    full = run_full(rng, 32, t_eq); red = run_reduced(rng, 32, t_eq)
    z = (full.mean(0) - red.mean(0)) / np.sqrt(full.var(0, ddof=1) / t_eq + red.var(0, ddof=1) / t_eq)
    out = {"seed": SEED, "quick": quick, "numpy": np.__version__,
           "arm_A_reduced_a1_w1": arm_a,
           "arm_B_equivalence_N32": {"trials_each": t_eq,
               "full_mean": [round(x, 6) for x in full.mean(0)],
               "reduced_mean": [round(x, 6) for x in red.mean(0)],
               "full_sd": [round(x, 6) for x in full.std(0, ddof=1)],
               "reduced_sd": [round(x, 6) for x in red.std(0, ddof=1)],
               "z_mean_diff": [round(float(x), 2) for x in z]},
           "wall_s": round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1, sort_keys=True))
