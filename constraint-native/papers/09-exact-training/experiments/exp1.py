#!/usr/bin/env python3
"""Exact-training micro-experiments. Pure stdlib, deterministic LCG data.
Run identically on any machine; exact-rational results must be bit-identical."""
import hashlib, json, struct, sys, time
sys.set_int_max_str_digits(1000000)
from fractions import Fraction as F

def lcg(seed):
    s = seed
    while True:
        s = (1103515245 * s + 12345) % (2**31)
        yield s / 2**31

# ---------- data: 64 samples, 8 features, exact rational ----------
g = lcg(20261227)
X = [[F(int(next(g)*2000)-1000, 1000) for _ in range(8)] for _ in range(64)]
wt = [F(v, 10) for v in (3, -2, 5, 1, -4, 2, -1, 4)]
y = [sum(x*w for x, w in zip(row, wt)) + F(int(next(g)*200)-100, 500) for row in X]
N, D = 64, 8
LR = F(1, 20)
STEPS = 300

def loss_exact(w):
    tot = F(0)
    for row, yi in zip(X, y):
        r = sum(x*wi for x, wi in zip(row, w)) - yi
        tot += r*r
    return tot / N

def grad_exact(w):
    gr = [F(0)]*D
    for row, yi in zip(X, y):
        r = sum(x*wi for x, wi in zip(row, w)) - yi
        for j in range(D):
            gr[j] += 2*r*row[j]
    return [v/N for v in gr]

def f32(x): return struct.unpack('f', struct.pack('f', x))[0]
def f16(x): return struct.unpack('e', struct.pack('e', x))[0]

def run(mode):
    t0 = time.time()
    applied = refused = 0
    if mode == 'exact':
        w = [F(0)]*D
        for _ in range(STEPS):
            gr = grad_exact(w)
            w = [wi - LR*gi for wi, gi in zip(w, gr)]
    elif mode in ('fp32', 'fp16'):
        rnd = f32 if mode == 'fp32' else f16
        Xf = [[float(x) for x in row] for row in X]; yf = [float(v) for v in y]
        w = [0.0]*D
        for _ in range(STEPS):
            gr = [0.0]*D
            for row, yi in zip(Xf, yf):
                r = rnd(sum(x*wi for x, wi in zip(row, w)) - yi)
                for j in range(D):
                    gr[j] = rnd(gr[j] + rnd(2*r*row[j]))
            w = [rnd(wi - rnd(float(LR)*rnd(gi/N))) for wi, gi in zip(w, gr)]
        w = [F(v).limit_denominator(10**12) for v in w]
    elif mode == 'snap':
        # deadband-gradient: exact pending carry; apply only when |pending| >= q
        q = F(1, 100)
        w = [F(0)]*D; pend = [F(0)]*D
        for _ in range(STEPS):
            gr = grad_exact(w)
            for j in range(D):
                pend[j] -= LR*gr[j]
                if abs(pend[j]) >= q:
                    w[j] += pend[j]; pend[j] = F(0); applied += 1
                else:
                    refused += 1
        for j in range(D):  # final flush for fair loss eval
            w[j] += pend[j]
    elif mode == 'ternary':
        # ternary weights {-s,0,s}, exact shadow accumulator
        s = F(1, 2)
        shadow = [F(0)]*D
        def tern(v):
            if v > s/2: return s
            if v < -s/2: return -s
            return F(0)
        w = [F(0)]*D
        for _ in range(STEPS):
            gr = grad_exact(w)
            shadow = [sh - LR*gi for sh, gi in zip(shadow, gr)]
            w = [tern(v) for v in shadow]
    dt = time.time() - t0
    return w, dt, applied, refused

out = {}
w_exact, t_exact, _, _ = run('exact')
h_exact = hashlib.sha256(','.join(str(v) for v in w_exact).encode()).hexdigest()[:16]
out['exact'] = {'sec': round(t_exact, 3), 'loss': float(loss_exact(w_exact)), 'weight_digits': max(len(str(v.numerator))+len(str(v.denominator)) for v in w_exact), 'checksum': h_exact}
for mode in ('fp32', 'fp16', 'snap', 'ternary'):
    w, dt, ap, rf = run(mode)
    dist = sum((a-b)**2 for a, b in zip(w, w_exact))
    row = {'sec': round(dt, 3), 'loss': float(loss_exact(w)), 'dist2_to_exact': float(dist)}
    if mode == 'snap': row['applied'] = ap; row['refused'] = rf
    out[mode] = row

# ---------- accumulation drift: 200k tiny gradient-like increments ----------
vals = []
g2 = lcg(777)
for _ in range(200000):
    vals.append(F(int(next(g2)*2000)-1000, 10**9))  # ~1e-6 scale, signed
exact_sum = sum(vals)
s32 = 0.0
for v in vals: s32 = f32(s32 + f32(float(v)))
kahan = 0.0; c = 0.0
for v in vals:
    yy = float(v) - c; t = kahan + yy; c = (t - kahan) - yy; kahan = t
out['accum'] = {'exact_float': float(exact_sum), 'fp32_err': float(abs(F(s32).limit_denominator(10**12) - exact_sum)), 'kahan_err': float(abs(F(kahan).limit_denominator(10**12) - exact_sum))}
print(json.dumps(out, indent=1))
