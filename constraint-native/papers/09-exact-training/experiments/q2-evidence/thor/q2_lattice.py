#!/usr/bin/env python3
"""Q2 lattice arm: fixed-denominator + carry Adam, pure int64 fixed point.

Scales: weights Q16 (quantum 2^-16), activations Q16, gradients and Adam
m in Q24, Adam v in Q40 (Q24 underflows: v ~ g^2 ~ 1e-8..1e-6 at these
gradient scales rounds to 0 counts in Q24 -- measured, see RESULTS-Q2),
update carry in Q30 fine units (1 weight quantum = 2^14 fine units; the
carry is bounded by construction, |resid| < 2^14).

Declared surrogates vs the fp32 arm: integer softmax (exp via 2^x Taylor
in int64), integer LayerNorm (rstd via IEEE float64 sqrt, correctly
rounded on all platforms, then rounded to Q16), ReLU MLP (same as fp
arm), no biases (same as fp arm). Everything else is exact integer
arithmetic: results are bit-identical on any machine by construction.

Adam: beta1 = 15099494/2^24, beta2 = 16760439/2^24 (fixed denominators),
bias correction by Q24 recurrence, integer sqrt with float seed +
integer correction (exact), eps = 1 Q16 count on the sqrt scale. A refusal is a coordinate
whose proposed update is nonzero but snaps to zero lattice quanta.
"""
import argparse, hashlib, json, resource, time
import numpy as np
from q2_common import V, D, H, HD, T, HID, BATCH, make_data, make_init, batch
import q2_fp

QW, QA, QG = 16, 16, 24
B1Q, OM1Q = 15099494, 1677722          # beta1 and 1-beta1 in Q24 (sum = 2^24)
B2Q, OM2Q = 16760439, 16777            # beta2 and 1-beta2 in Q24 (sum = 2^24)
FINE = 1 << (30 - QW)                  # fine units per weight quantum
MASKV = -30 << QW
SCQ = 23170                            # round(2^16 / sqrt(8))

def tdiv(a, b):
    q = np.abs(a) // np.abs(b)
    return np.where((a < 0) ^ (b < 0), -q, q)

def mm(a, b, shift=16):
    return (a @ b) >> shift

def exp_int(x):
    """e^x in Q16 for x Q16 <= 0, integer-only (Taylor for 2^f)."""
    u = (x * 94548) >> 16              # x * log2(e), Q16
    n = u >> 16
    f = u - (n << 16)                  # in [0, 2^16)
    z = (f * 45426) >> 16              # f * ln2, Q16
    ez = np.full_like(z, 13)
    for c in (91, 546, 2731, 10923, 32768, 65536, 65536):
        ez = ((ez * z) >> 16) + c
    return np.where(n < 0, ez >> np.clip(-n, 0, 62), ez << np.clip(n, 0, 62))

def softmax_int(s):
    m = s.max(-1, keepdims=True)
    sh = np.clip(s - m, -40 << QW, 0)
    e = exp_int(sh)
    den = e.sum(-1, keepdims=True)
    return (e << QW) // den            # Q16 probs

def ln_fwd(x, g):
    d = x.shape[-1]
    mu = x.sum(-1, keepdims=True) // d
    diff = x - mu
    var = ((diff * diff).sum(-1, keepdims=True)) // d     # Q32 counts
    rstd = np.rint((1 << QW) / np.sqrt(var.astype(np.float64) / 2**32 + 1e-5))
    rstd = rstd.astype(np.int64)
    xh = (diff * rstd) >> 16
    return (xh * g) >> 16, (xh, rstd, g)

def ln_bwd(dy, cache):
    xh, rstd, g = cache
    d = dy.shape[-1]
    dg = ((dy * xh) >> 16).sum(axis=(0, 1))
    dxh = (dy * g) >> 16
    s1 = dxh.sum(-1, keepdims=True)
    s2 = ((dxh * xh) >> 16).sum(-1, keepdims=True)
    inner = d * dxh - s1 - ((xh * s2) >> 16)
    dx = ((inner * rstd) >> 16) // d
    return dx, dg

def forward(P, x):
    B = x.shape[0]
    a = P['E'][x] + P['P']
    h1, c1 = ln_fwd(a, P['g1'])
    q = mm(h1, P['Wq']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    k = mm(h1, P['Wk']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    v = mm(h1, P['Wv']).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    sc = mm(q, k.transpose(0, 1, 3, 2))
    sc = (sc * SCQ) >> 16
    mask = np.triu(np.ones((T, T), dtype=bool), 1)
    sc = np.where(mask, MASKV, sc)
    pr = softmax_int(sc)
    o = mm(pr, v).transpose(0, 2, 1, 3).reshape(B, T, D)
    a = a + mm(o, P['Wo'])
    h2, c2 = ln_fwd(a, P['g2'])
    hid = np.maximum(mm(h2, P['W1']), 0)
    a = a + mm(hid, P['W2'])
    logits = mm(a, P['Wh'])
    return logits, (c1, c2, h1, q, k, v, pr, o, h2, hid, a, x)

def grads(P, x, y):
    B = x.shape[0]
    logits, (c1, c2, h1, q, k, v, pr, o, h2, hid, a3, xin) = forward(P, x)
    p = softmax_int(logits)
    oh = np.zeros_like(p)
    oh[np.arange(B)[:, None], np.arange(T)[None, :], y] = 1 << QW
    dl = tdiv((p - oh) * 256, B * T)                     # Q24
    G = {}
    G['Wh'] = mm(a3.reshape(-1, D).T, dl.reshape(-1, V))
    da = mm(dl, P['Wh'].T)
    G['W2'] = mm(hid.reshape(-1, HID).T, da.reshape(-1, D))
    dhid = mm(da, P['W2'].T) * (hid > 0)
    G['W1'] = mm(h2.reshape(-1, D).T, dhid.reshape(-1, HID))
    dh2 = mm(dhid, P['W1'].T)
    da2, G['g2'] = ln_bwd(dh2, c2)
    da = da + da2
    G['Wo'] = mm(o.reshape(-1, D).T, da.reshape(-1, D))
    do = mm(da, P['Wo'].T).reshape(B, T, H, HD).transpose(0, 2, 1, 3)
    dpr = mm(do, v.transpose(0, 1, 3, 2))
    dv = mm(pr.transpose(0, 1, 3, 2), do)
    rowsum = ((dpr * pr) >> 16).sum(-1, keepdims=True)
    dsc = (pr * (dpr - rowsum)) >> 16
    dsc = tdiv(dsc * SCQ, 65536)
    mask = np.triu(np.ones((T, T), dtype=bool), 1)
    dsc = np.where(mask, 0, dsc)
    dq = mm(dsc, k)
    dk = mm(dsc.transpose(0, 1, 3, 2), q)
    dq = dq.transpose(0, 2, 1, 3).reshape(B, T, D)
    dk = dk.transpose(0, 2, 1, 3).reshape(B, T, D)
    dv = dv.transpose(0, 2, 1, 3).reshape(B, T, D)
    G['Wq'] = mm(h1.reshape(-1, D).T, dq.reshape(-1, D))
    G['Wk'] = mm(h1.reshape(-1, D).T, dk.reshape(-1, D))
    G['Wv'] = mm(h1.reshape(-1, D).T, dv.reshape(-1, D))
    dh1 = mm(dq, P['Wq'].T) + mm(dk, P['Wk'].T) + mm(dv, P['Wv'].T)
    da1, G['g1'] = ln_bwd(dh1, c1)
    da = da + da1
    G['P'] = da.sum(0)
    G['E'] = np.zeros_like(P['E'])
    np.add.at(G['E'], xin.reshape(-1), da.reshape(-1, D))
    return G

def isqrt_vec(x):
    r = np.sqrt(x.astype(np.float64)).astype(np.int64)
    for _ in range(4):
        hi = np.where((r + 1) * (r + 1) <= x, r + 1, r)
        lo = np.where(hi * hi > x, hi - 1, hi)
        if (lo == r).all():
            r = lo
            break
        r = lo
    return r

def dequant(P):
    return {k: v.astype(np.float64) / (1 << QW) for k, v in P.items()}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--steps', type=int, default=10000)
    ap.add_argument('--out', default='q2_lattice.json')
    ap.add_argument('--dev', action='store_true')
    a = ap.parse_args()
    seqs = make_data()
    init = make_init()
    P = {k: np.rint(v * (1 << QW)).astype(np.int64) for k, v in init.items()}
    ex, ey = batch(seqs, 999999)
    if a.dev:
        x, y = batch(seqs, 0)
        G = grads(P, x, y)
        Pf = {k: v.astype(np.float64) for k, v in init.items()}
        Gf = q2_fp.grads(Pf, x, y)
        rel = {}
        for k in G:
            num = np.linalg.norm(G[k].astype(np.float64) / (1 << QG) - Gf[k])
            rel[k] = round(float(num / (np.linalg.norm(Gf[k]) + 1e-30)), 4)
        print(json.dumps({'grad_rel_err_vs_fp64': rel}))
        return
    M = {k: np.zeros_like(v) for k, v in P.items()}
    Vv = {k: np.zeros_like(v) for k, v in P.items()}
    R = {k: np.zeros_like(v) for k, v in P.items()}
    pow1 = np.int64(1 << QG); pow2 = np.int64(1 << QG)
    refused = applied = 0
    curve, state_bits = [], []
    max_abs_seen = 0
    t0 = time.time()
    for step in range(1, a.steps + 1):
        x, y = batch(seqs, step - 1)
        G = grads(P, x, y)
        pow1 = (pow1 * B1Q) >> QG; pow2 = (pow2 * B2Q) >> QG
        bc1 = (1 << QG) - pow1; bc2 = (1 << QG) - pow2
        for k in P:
            g = G[k]
            M[k] = (B1Q * M[k] + OM1Q * g) >> QG
            gs = g * g                                   # Q48 counts
            # v in Q40; beta multiply split (>>12) to stay inside int64
            v_old = (Vv[k] * (B2Q >> 12)) >> 12
            v_new = ((gs >> 8) * (OM2Q >> 12)) >> 12
            Vv[k] = v_old + v_new
            a30 = tdiv(M[k] * (1 << 30), np.int64(bc1))  # mhat in Q30
            w = tdiv(Vv[k] << 16, np.int64(bc2))         # vhat * 2^32
            s = isqrt_vec(w)                             # sqrt(vhat) in Q16
            upd = tdiv(a30 * 3 * 65536, (s + 1) * 1000)  # Q30
            tot = R[k] + upd
            step_q = tdiv(tot, np.int64(FINE))
            R[k] = tot - step_q * FINE
            refused += int(((step_q == 0) & (upd != 0)).sum())
            applied += int((step_q != 0).sum())
            P[k] = P[k] - step_q
        if step % 50 == 0:
            cur = max(int(np.abs(M[k]).max()) for k in P)
            cur = max(cur, max(int(np.abs(Vv[k]).max()) for k in P))
            max_abs_seen = max(max_abs_seen, cur)
            assert max_abs_seen < (1 << 62), 'int64 headroom violated'
        if step % 100 == 0 or step == 1:
            curve.append([step, q2_fp.loss_of(dequant(P), ex, ey)])
            state_bits.append([step,
                max(int(np.abs(M[k]).max()).bit_length() for k in P),
                max(int(np.abs(Vv[k]).max()).bit_length() for k in P),
                max(int(np.abs(R[k]).max()).bit_length() for k in P)])
    dt = time.time() - t0
    h = hashlib.sha256(b''.join(P[k].tobytes() for k in sorted(P))).hexdigest()[:16]
    out = {'arm': 'lattice-carry-adam', 'steps': a.steps, 'wall_s': round(dt, 2),
           'peak_rss_mb': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
           'init_loss': curve[0][1], 'final_loss': curve[-1][1], 'curve': curve,
           'state_bits_per_100': state_bits,
           'refused': refused, 'applied': applied,
           'refusal_rate': round(refused / max(1, refused + applied), 4),
           'max_state_abs_bits': int(max_abs_seen).bit_length(),
           'checksum': h}
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('arm', 'wall_s', 'init_loss', 'final_loss',
                                          'refused', 'applied', 'refusal_rate', 'checksum')}))

if __name__ == '__main__':
    main()
