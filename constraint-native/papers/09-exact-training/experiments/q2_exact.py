#!/usr/bin/env python3
"""Q2 exact-rational Adam probe: where does exactness break, in digits?

Tiny transformer block (V=16, D=8, H=2, HD=4, T=8, HID=16, B=2), every
weight/activation/gradient/Adam state a Fraction. Declared surrogates:
softmax exp via (1 + s/16)^16 on clipped shifted scores (exact rational
derivative (1 + s/16)^15), sqrt via integer sqrt at 1e-12 (returns a
Fraction; v_t itself stays exact -- only its root is approximated, the
same concession the lattice arm makes in Q16).

Measurement: max denominator digits of v_t, m_t, weights per step.
Pre-stated kill (OPEN-QUESTIONS Q2): exact v_t > 1e6 digits by step
1000 kills exactness as a training substrate at this scale. Also stops
if a single step exceeds the step-wall (reported as infeasibility).
"""
import argparse, hashlib, json, resource, time
from fractions import Fraction as F
from math import isqrt
import numpy as np

V, D, H, HD, T, HID, B = 16, 8, 2, 4, 8, 16, 2
LR, B1, B2 = F(3, 1000), F(9, 10), F(999, 1000)
K = 8   # softmax surrogate pieces (16 in v1: digit growth per forward
        # pass made a single step take minutes -- see RESULTS-Q2)

def _sqrt_one(fr, digits=8):
    scale = 10 ** digits
    return F(isqrt((fr.numerator * scale * scale) // fr.denominator), scale)

def sqrt_frac(fr, digits=8):
    if isinstance(fr, np.ndarray):
        return np.array([_sqrt_one(v, digits) for v in fr.ravel()],
                        dtype=object).reshape(fr.shape)
    return _sqrt_one(fr, digits)

def make_data():
    s = 20261227
    def nxt():
        nonlocal s
        s = (1103515245 * s + 12345) % (2**31)
        return s
    seqs = np.zeros((64, T + 1), dtype=np.int64)
    for i in range(64):
        seqs[i, 0], seqs[i, 1] = nxt() % V, nxt() % V
        for t in range(2, T + 1):
            seqs[i, t] = (3 * seqs[i, t - 1] + 5 * seqs[i, t - 2] + 7) % V
    return seqs

def make_init():
    rs = np.random.RandomState(20261227)
    def m(shape, scale):
        return np.array([[F(float(v)).limit_denominator(10**4)
                          for v in row] for row in rs.normal(0, scale, shape)],
                        dtype=object)
    return {'E': m((V, D), 0.5), 'P': m((T, D), 0.1),
            'Wq': m((D, D), D ** -0.5), 'Wk': m((D, D), D ** -0.5),
            'Wv': m((D, D), D ** -0.5), 'Wo': m((D, D), D ** -0.5),
            'W1': m((D, HID), D ** -0.5), 'W2': m((HID, D), HID ** -0.5),
            'Wh': m((D, V), D ** -0.5),
            'g1': np.array([F(1)] * D, dtype=object),
            'g2': np.array([F(1)] * D, dtype=object)}

def smax(s):
    """Rational-surrogate softmax over last axis; returns probs, cache."""
    mx = s.max(-1, keepdims=True)
    sh = np.clip(s - mx, F(-8), F(0))
    base = 1 + sh / K
    e = base ** K
    p = e / e.sum(-1, keepdims=True)
    return p, (e, base, p)

def smax_bwd(dp, cache):
    """dL/ds given dL/dp for the surrogate softmax (exact quotient rule).
    p_i = e_i/S, e_i' = base_i^(K-1); dL/de_i = (dp_i - <dp, p>) / S."""
    e, base, p = cache
    S = e.sum(-1, keepdims=True)
    dle = (dp - (dp * p).sum(-1, keepdims=True)) / S
    return dle * (base ** (K - 1))

def ln_fwd(x, g):
    d = x.shape[-1]
    mu = x.sum(-1, keepdims=True) / d
    diff = x - mu
    var = (diff * diff).sum(-1, keepdims=True) / d
    rstd = 1 / sqrt_frac(var + F(1, 100000))
    xh = diff * rstd
    return xh * g, (xh, rstd, g)

def ln_bwd(dy, cache):
    xh, rstd, g = cache
    d = dy.shape[-1]
    dg = (dy * xh).sum(axis=(0, 1))
    dxh = dy * g
    dx = (rstd / d) * (d * dxh - dxh.sum(-1, keepdims=True)
                       - xh * (dxh * xh).sum(-1, keepdims=True))
    return dx, dg

def forward(P, x):
    a = P['E'][x] + P['P']
    h1, c1 = ln_fwd(a, P['g1'])
    q = (h1 @ P['Wq']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    k = (h1 @ P['Wk']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    v = (h1 @ P['Wv']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    sc = (q @ k.transpose(0, 1, 3, 2)) / 2  # 1/sqrt(HD)=1/2 exactly
    mask = np.triu(np.ones((T, T), dtype=bool), 1)
    sc = np.where(mask, F(-8), sc)
    pr, smc = smax(sc)
    o = (pr @ v).transpose(0, 2, 1, 3).reshape(B, T, D)
    a = a + o @ P['Wo']
    h2, c2 = ln_fwd(a, P['g2'])
    hid = np.maximum(h2 @ P['W1'], F(0))
    a = a + hid @ P['W2']
    logits = a @ P['Wh']
    return logits, (c1, c2, h1, q, k, v, pr, smc, o, h2, hid, a, x)

def grads(P, x, y):
    logits, (c1, c2, h1, q, k, v, pr, smc, o, h2, hid, a3, xin) = forward(P, x)
    p, lcache = smax(logits)
    dp = np.zeros(p.shape, dtype=object)
    dp[:] = F(0)
    for b in range(B):
        for t in range(T):
            dp[b, t, y[b, t]] = -1 / (p[b, t, y[b, t]] * (B * T))
    dl = smax_bwd(dp, lcache)
    G = {}
    G['Wh'] = a3.reshape(-1, D).T @ dl.reshape(-1, V)
    da = dl @ P['Wh'].T
    G['W2'] = hid.reshape(-1, HID).T @ da.reshape(-1, D)
    dhid = (da @ P['W2'].T) * (hid > 0)
    G['W1'] = h2.reshape(-1, D).T @ dhid.reshape(-1, HID)
    dh2 = dhid @ P['W1'].T
    da2, G['g2'] = ln_bwd(dh2, c2)
    da = da + da2
    G['Wo'] = o.reshape(-1, D).T @ da.reshape(-1, D)
    do = (da @ P['Wo'].T).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    dpr = do @ v.transpose(0, 1, 3, 2)
    dv = pr.transpose(0, 1, 3, 2) @ do
    dsc = smax_bwd(dpr, smc) * 2  # undo the /2 score scale
    mask = np.triu(np.ones((T, T), dtype=bool), 1)
    dsc = np.where(mask, F(0), dsc)
    dq = dsc @ k
    dk = dsc.transpose(0, 1, 3, 2) @ q
    dq = dq.transpose(0, 2, 1, 3).reshape(B, T, D)
    dk = dk.transpose(0, 2, 1, 3).reshape(B, T, D)
    dv = dv.transpose(0, 2, 1, 3).reshape(B, T, D)
    G['Wq'] = h1.reshape(-1, D).T @ dq.reshape(-1, D)
    G['Wk'] = h1.reshape(-1, D).T @ dk.reshape(-1, D)
    G['Wv'] = h1.reshape(-1, D).T @ dv.reshape(-1, D)
    dh1 = dq @ P['Wq'].T + dk @ P['Wk'].T + dv @ P['Wv'].T
    da1, G['g1'] = ln_bwd(dh1, c1)
    da = da + da1
    G['P'] = da.sum(0)
    G['E'] = np.zeros(P['E'].shape, dtype=object)
    for b in range(B):
        for t in range(T):
            G['E'][xin[b, t]] = G['E'][xin[b, t]] + da[b, t]
    return G

def digits(fr):
    # decimal digits via bit_length (str() has a 4300-digit default cap --
    # hit in practice, see RESULTS-Q2 stage table)
    return int(abs(fr.denominator).bit_length() * 0.30103) + 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--steps', type=int, default=1000)
    ap.add_argument('--out', default='q2_exact.json')
    ap.add_argument('--step-wall', type=float, default=120.0)
    a = ap.parse_args()
    seqs = make_data()
    P = make_init()
    M = {k: np.zeros(v.shape, dtype=object) for k, v in P.items()}
    Vv = {k: np.zeros(v.shape, dtype=object) for k, v in P.items()}
    for k in M:
        M[k][:] = F(0); Vv[k][:] = F(0)
    pow1, pow2 = F(1), F(1)
    log, stop = [], None
    t0 = time.time()
    for step in range(1, a.steps + 1):
        ts = time.time()
        idx = [((step - 1) * B + j) % 64 for j in range(B)]
        s = seqs[idx]
        x, y = s[:, :T], s[:, 1:T + 1]
        G = grads(P, x, y)
        pow1 *= B1; pow2 *= B2
        bc1, bc2 = 1 - pow1, 1 - pow2
        for k in P:
            M[k] = B1 * M[k] + (1 - B1) * G[k]
            Vv[k] = B2 * Vv[k] + (1 - B2) * G[k] * G[k]
            mhat = M[k] / bc1
            vhat = Vv[k] / bc2
            root = np.array([sqrt_frac(v) for v in vhat.ravel()],
                            dtype=object).reshape(vhat.shape)
            P[k] = P[k] - LR * mhat / (root + F(1, 10**8))
        dv = max(digits(v) for k in Vv for v in Vv[k].ravel())
        if step % 10 == 0 or step <= 20:
            dm = max(digits(v) for k in M for v in M[k].ravel())
            dw = max(digits(v) for k in P for v in P[k].ravel())
            log.append([step, dv, dm, dw, round(time.time() - ts, 2)])
            print(json.dumps({'step': step, 'v_digits': dv, 'm_digits': dm,
                              'w_digits': dw, 'step_s': log[-1][4]}), flush=True)
        if dv > 10**6:
            stop = f'v_digits>{10**6} at step {step}'
            break
        if time.time() - ts > a.step_wall:
            stop = f'step wall {a.step_wall}s exceeded at step {step}'
            break
    out = {'arm': 'exact-rational-adam-probe', 'steps_done': step,
           'wall_s': round(time.time() - t0, 1), 'stop': stop,
           'peak_rss_mb': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
           'digit_log': log}
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('arm', 'steps_done', 'wall_s', 'stop')}))

if __name__ == '__main__':
    main()
