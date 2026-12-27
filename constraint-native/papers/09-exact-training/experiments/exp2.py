#!/usr/bin/env python3
"""Integer-lattice exact training v2. Weights W on lattice w = W/S, S = 1024000
(divisible by 1000 so all targets are integers). Every operation is exact
integer arithmetic with remainder carry — bounded digits, bit-identical on
any machine. Deadband variant applies a coordinate update only when the
carried step reaches >= 1 lattice quantum; refusals counted."""
import hashlib, json, time
from fractions import Fraction as F

def lcg(seed):
    s = seed
    while True:
        s = (1103515245 * s + 12345) % (2**31)
        yield s / 2**31

g = lcg(20261227)
Xi = [[int(next(g)*2000)-1000 for _ in range(8)] for _ in range(64)]   # x * 1000
wt = [300, -200, 500, 100, -400, 200, -100, 400]                      # w_true * 1000
yi = []
for row in Xi:
    yi.append(sum(x*w for x, w in zip(row, wt)) + (int(next(g)*200)-100)*10)  # y * 1e6
N, D = 64, 8
S = 1024000
Ti = [v * (S // 1000) for v in yi]          # target on P scale: P = sum(Xi*W)
STEP_DEN = 640 * 10**6                       # lr=1/20 folded: dW = -G / STEP_DEN

def run(deadband):
    W = [0]*D; carry = [0]*D
    applied = refused = 0
    t0 = time.time()
    for _ in range(300):
        G = [0]*D
        for row, T in zip(Xi, Ti):
            R = sum(x*wi for x, wi in zip(row, W)) - T
            for j in range(D):
                G[j] += R * row[j]
        for j in range(D):
            tot = carry[j] - G[j]
            step = tot // STEP_DEN if tot >= 0 else -((-tot) // STEP_DEN)
            carry[j] = tot - step * STEP_DEN
            if deadband and step == 0:
                refused += 1
            else:
                W[j] += step
                if deadband: applied += 1
    dt = time.time() - t0
    tot = F(0)
    for row, yv in zip(Xi, yi):
        r = F(sum(x*wi for x, wi in zip(row, W)), 1000*S) - F(yv, 10**6)
        tot += r*r
    h = hashlib.sha256(','.join(str(v) for v in W).encode()).hexdigest()[:16]
    return {'sec': round(dt, 3), 'loss': float(tot/N), 'checksum': h,
            'applied': applied, 'refused': refused,
            'max_digits': max(len(str(abs(v))) for v in W)}

print(json.dumps({'lattice': run(False), 'lattice_deadband': run(True)}, indent=1))
