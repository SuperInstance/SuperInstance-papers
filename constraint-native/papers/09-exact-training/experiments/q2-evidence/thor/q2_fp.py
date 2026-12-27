#!/usr/bin/env python3
"""Q2 fp32 arm: one transformer block, standard Adam, numpy float32.

Reference arm. Same pinned init/data/order as the lattice arm
(q2_common). Loss reported on a fixed eval slice in float64.
"""
import argparse, hashlib, json, resource, time
import numpy as np
from q2_common import V, D, H, HD, T, HID, BATCH, make_data, make_init, batch

LR, B1, B2, EPS = 3e-3, 0.9, 0.999, 1e-8

def ln_fwd(x, g):
    mu = x.mean(-1, keepdims=True)
    xc = x - mu
    var = (xc * xc).mean(-1, keepdims=True)
    rstd = 1.0 / np.sqrt(var + 1e-5)
    xh = xc * rstd
    return xh * g, (xh, rstd, g)

def ln_bwd(dy, cache):
    xh, rstd, g = cache
    dg = (dy * xh).sum(axis=(0, 1))
    dxh = dy * g
    d = dy.shape[-1]
    dx = (rstd / d) * (d * dxh - dxh.sum(-1, keepdims=True)
                        - xh * (dxh * xh).sum(-1, keepdims=True))
    return dx.astype(dy.dtype), dg

def softmax(z):
    z = z - z.max(-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(-1, keepdims=True)

def forward(P, x):
    B = x.shape[0]
    a = P['E'][x] + P['P']
    h1, c1 = ln_fwd(a, P['g1'])
    q = (h1 @ P['Wq']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    k = (h1 @ P['Wk']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    v = (h1 @ P['Wv']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    sc = q @ k.transpose(0, 1, 3, 2) / np.sqrt(HD)
    mask = np.triu(np.ones((T, T), dtype=bool), 1)
    sc = np.where(mask, -1e30, sc)
    pr = softmax(sc)
    o = (pr @ v).transpose(0, 2, 1, 3).reshape(B, T, D)
    a = a + o @ P['Wo']
    h2, c2 = ln_fwd(a, P['g2'])
    hid = np.maximum(h2 @ P['W1'], 0)
    a = a + hid @ P['W2']
    logits = a @ P['Wh']
    cache = (a.shape, c1, c2, h1, q, k, v, pr, o, h2, hid, a, x)
    return logits, cache

def loss_of(P, x, y):
    logits, _ = forward(P, x)
    p = softmax(logits)
    return float(-np.log(p[np.arange(x.shape[0])[:, None],
                            np.arange(T)[None, :], y] + 1e-12).mean())

def grads(P, x, y):
    B = x.shape[0]
    logits, (shape, c1, c2, h1, q, k, v, pr, o, h2, hid, a3, xin) = forward(P, x)
    p = softmax(logits)
    p[np.arange(B)[:, None], np.arange(T)[None, :], y] -= 1.0
    dl = (p / (B * T)).astype(logits.dtype)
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
    dsc = pr * (dpr - (dpr * pr).sum(-1, keepdims=True)) / np.sqrt(HD)
    mask = np.triu(np.ones((T, T), dtype=bool), 1)
    dsc = np.where(mask, 0.0, dsc)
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
    G['E'] = np.zeros_like(P['E'])
    np.add.at(G['E'], xin.reshape(-1), da.reshape(-1, D))
    return {k: g.astype(np.float32) for k, g in G.items()}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--steps', type=int, default=10000)
    ap.add_argument('--out', default='q2_fp.json')
    ap.add_argument('--gradcheck', action='store_true')
    a = ap.parse_args()
    seqs = make_data()
    init = make_init()
    P = {k: v.astype(np.float32) for k, v in init.items()}
    ex, ey = batch(seqs, 999999)  # fixed eval slice (wraps deterministically)
    if a.gradcheck:
        P = {k: v.astype(np.float64) for k, v in init.items()}
        x, y = batch(seqs, 0)
        G = grads(P, x, y)
        key, idx = 'Wq', (3, 5)
        eps = 1e-3
        old = P[key][idx]
        P[key][idx] = old + eps; lp = loss_of(P, x, y)
        P[key][idx] = old - eps; lm = loss_of(P, x, y)
        P[key][idx] = old
        print(json.dumps({'analytic': float(G[key][idx]),
                          'numeric': (lp - lm) / (2 * eps)}))
        return
    M = {k: np.zeros_like(v) for k, v in P.items()}
    Vv = {k: np.zeros_like(v) for k, v in P.items()}
    curve = []
    t0 = time.time()
    for step in range(1, a.steps + 1):
        x, y = batch(seqs, step - 1)
        G = grads(P, x, y)
        bc1, bc2 = 1 - B1 ** step, 1 - B2 ** step
        for k in P:
            M[k] = B1 * M[k] + (1 - B1) * G[k]
            Vv[k] = B2 * Vv[k] + (1 - B2) * G[k] * G[k]
            upd = LR * (M[k] / bc1) / (np.sqrt(Vv[k] / bc2) + EPS)
            P[k] -= upd.astype(np.float32)
        if step % 100 == 0 or step == 1:
            curve.append([step, loss_of(P, ex, ey)])
    dt = time.time() - t0
    h = hashlib.sha256(b''.join(P[k].tobytes() for k in sorted(P))).hexdigest()[:16]
    out = {'arm': 'fp32', 'steps': a.steps, 'wall_s': round(dt, 2),
           'peak_rss_mb': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
           'init_loss': curve[0][1], 'final_loss': curve[-1][1],
           'curve': curve, 'checksum': h}
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('arm', 'wall_s', 'init_loss', 'final_loss', 'checksum')}))

if __name__ == '__main__':
    main()
