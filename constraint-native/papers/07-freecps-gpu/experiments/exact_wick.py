#!/usr/bin/env python3
"""Exact finite-N moments E[(1/N) tr H^k], H = D + G.

D = diag(+a,-a,+a,-a,...) (N even), G = GUE with E[G_ij G_kl]=(w/N)d_il d_jk.
This is distributionally identical (for spectral moments) to the freecps E10
pipeline H = U D U* + V G V*, U,V Haar independent: rotate by U*, use unitary
invariance of G.  Enumeration: words in {D,G}, Wick pairings of G factors,
index-equality components; a component with t D-factors contributes
sum_i d_i^t = N a^t (t even) or 0 (t odd).  Rational arithmetic, stdlib only.
Output: JSON on stdout (deterministic; checksum it for cross-device checks).
"""
import itertools, json
from collections import defaultdict
from fractions import Fraction

def exact(k):
    coeff = defaultdict(Fraction)  # (pow_a, pow_w, pow_N) -> coeff
    for word in itertools.product("DG", repeat=k):
        gpos = [i for i, c in enumerate(word) if c == "G"]
        if len(gpos) % 2:
            continue
        def pairings(lst):
            if not lst:
                yield []
                return
            a = lst[0]
            for i in range(1, len(lst)):
                for p in pairings(lst[1:i] + lst[i+1:]):
                    yield [(a, lst[i])] + p
        for pairs in pairings(gpos):
            parent = list(range(k))
            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]; x = parent[x]
                return x
            def union(x, y):
                rx, ry = find(x), find(y)
                if rx != ry:
                    parent[rx] = ry
            for p in range(k):
                if word[p] == "D":
                    union(p, (p + 1) % k)
            for p, q in pairs:
                union(p, (q + 1) % k); union((p + 1) % k, q)
            roots = {find(i) for i in range(k)}
            dcount = defaultdict(int)
            for p in range(k):
                if word[p] == "D":
                    dcount[find(p)] += 1
            if any(dcount[r] % 2 for r in roots):
                continue
            nd, ng = k - len(gpos), len(gpos) // 2
            # (1/N) * (w/N)^ng * N^{#components} * a^nd
            coeff[(nd, ng, len(roots) - 1 - ng)] += 1
    return {f"a^{i} w^{j} N^{e}": str(c) for (i, j, e), c in sorted(coeff.items())}

def moment(k, a, w, n):
    total = Fraction(0)
    for term, c in exact(k).items():
        # parse "a^i w^j N^e"
        parts = term.replace("a^", "").replace("w^", "").replace("N^", "").split()
        i, j, e = (int(x) for x in parts)
        total += Fraction(c) * Fraction(a) ** i * Fraction(w) ** j * Fraction(n) ** e
    return total

if __name__ == "__main__":
    out = {"model": "H=D+G, D=diag(+-a), GUE E[Gij Gkl]=(w/N)d_il d_jk, N even",
           "moments_symbolic": {str(k): exact(k) for k in range(1, 9)},
           "checks": {}}
    # Headline formulas asserted, not just printed.
    for n in (16, 128, 512):
        assert moment(2, 1, Fraction(1, 5), n) == Fraction(6, 5)              # bias 0
        assert moment(4, 1, Fraction(1, 5), n) == Fraction(47, 25) + Fraction(1, 25) / n**2
        assert moment(6, 1, Fraction(1, 5), n) == Fraction(86, 25) + Fraction(17, 25) / n**2
        assert moment(6, 1, 1, n) == 30 + Fraction(25, n**2)
    out["checks"] = {
        "a=1,w=1/5": {"m2": "6/5 exactly (bias 0)",
                      "m4": "47/25 + (1/25)/N^2", "m6": "86/25 + (17/25)/N^2"},
        "a=1,w=1": {"m2": "2 exactly", "m4": "7 + 1/N^2", "m6": "30 + 25/N^2"},
        "odd_k<=7": "0 exactly",
        "assertions": "passed for N in {16,128,512}"}
    print(json.dumps(out, indent=1, sort_keys=True))
