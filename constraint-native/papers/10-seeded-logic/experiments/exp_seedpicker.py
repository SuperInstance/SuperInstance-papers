#!/usr/bin/env python3
"""Seeded-logic micro-experiment, 2026-12-27.

Seed = point in a balanced-ternary lattice Z^6 (digits -1,0,1; 3^6=729 seeds).
Behaviour = smooth map from lattice coords (geometry-respecting world) or a
hash-scrambled map (control world, same seed set, no geometry).
Task = target behaviour vector; score = -||behaviour - target||.
Pickers at equal evaluation budget B=12 per task:
  random, grid (fixed coarse lattice subgrid, then neighbours of best),
  learned (kernel regression over accumulated (task,seed,score) experience
           + local lattice-neighbourhood refinement; experience persists
           across seasons -> season-over-season improvement is measurable).
Continuity: correlation between lattice distance and behaviour distance,
geometry world vs scrambled control.
Deterministic: fixed master seed; prints JSON summary.
"""
import json, math, random, hashlib

D = 6                 # lattice dimensions
LEVELS = (-1, 0, 1)   # balanced ternary digits
B = 12                # evaluation budget per task
SEASONS = 6
TASKS_PER_SEASON = 20

def all_seeds():
    out = []
    def rec(i, cur):
        if i == D:
            out.append(tuple(cur)); return
        for v in LEVELS:
            cur.append(v); rec(i + 1, cur); cur.pop()
    rec(0, [])
    return out

SEEDS = all_seeds()  # 729 lattice points

# smooth behaviour map: params = M @ coords, behaviour = tanh-ish squash
_rng = random.Random(20261227)
M = [[_rng.uniform(-1, 1) for _ in range(D)] for _ in range(D)]

def behaviour_geo(coords):
    raw = [sum(M[i][j] * coords[j] for j in range(D)) for i in range(D)]
    return tuple(math.tanh(0.7 * x) for x in raw)

def behaviour_scrambled(coords):
    h = hashlib.sha256(repr(coords).encode()).digest()
    return tuple(((h[i] / 255.0) * 2 - 1) for i in range(D))

def neighbours(coords):
    out = []
    for i in range(D):
        for dv in (-1, 1):
            c = list(coords); c[i] += dv
            if all(v in LEVELS for v in c):
                out.append(tuple(c))
    return out

def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def score(beh, target):
    return -dist(beh, target)

def make_tasks(rng, n):
    return [tuple(rng.uniform(-0.9, 0.9) for _ in range(D)) for _ in range(n)]

# ---------- pickers ----------
def pick_random(rng, beh, target):
    best, bs = None, -1e9
    for s in rng.sample(SEEDS, B):
        sc = score(beh(s), target)
        if sc > bs: best, bs = s, sc
    return bs

def pick_grid(rng, beh, target):
    grid = [s for s in SEEDS if all(v in (-1, 1) for v in s)]  # 64 corners
    evals, best, bs = 0, None, -1e9
    cand = rng.sample(grid, B // 2)
    for s in cand:
        sc = score(beh(s), target); evals += 1
        if sc > bs: best, bs = s, sc
    pool = neighbours(best)
    rng.shuffle(pool)
    for s in pool[: B - evals]:
        sc = score(beh(s), target)
        if sc > bs: best, bs = s, sc
    return bs

class LearnedPicker:
    """Kernel regression over experience: predicts score(task, seed) from
    past (task, seed, score); spends half budget on predicted-best seeds,
    half on neighbours of the best actually evaluated. Learns across tasks
    and seasons (experience is never reset)."""
    def __init__(self):
        self.exp = []  # (task, seed, score)
    def _predict(self, task, seed):
        num = den = 0.0
        for (t, s, sc) in self.exp:
            w = math.exp(-dist(t, task) ** 2 / 0.5) * math.exp(-dist(s, seed) ** 2 / 2.0)
            num += w * sc; den += w
        return num / den if den > 1e-12 else 0.0
    def pick(self, rng, beh, target):
        evals, best, bs = 0, None, -1e9
        def ev(s):
            nonlocal evals, best, bs
            sc = score(beh(s), target); evals += 1
            self.exp.append((target, s, sc))
            if sc > bs: best, bs = s, sc
        if len(self.exp) < 200:   # cold start: random until experience exists
            for s in rng.sample(SEEDS, B): ev(s)
            return bs
        ranked = sorted(SEEDS, key=lambda s: -self._predict(target, s))
        for s in ranked[: B // 2]: ev(s)
        pool = neighbours(best); rng.shuffle(pool)
        for s in pool[: B - evals]: ev(s)
        while evals < B: ev(rng.choice(SEEDS))
        return bs

def continuity(beh, rng, pairs=3000):
    xs, ys = [], []
    for _ in range(pairs):
        a, b = rng.choice(SEEDS), rng.choice(SEEDS)
        xs.append(dist(a, b)); ys.append(dist(beh(a), beh(b)))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs); vy = sum((y - my) ** 2 for y in ys)
    return cov / math.sqrt(vx * vy)

def run_world(name, beh):
    rng = random.Random(777)
    cont = continuity(beh, rng)
    learned = LearnedPicker()
    seasons = {"random": [], "grid": [], "learned": []}
    for season in range(SEASONS):
        tasks = make_tasks(rng, TASKS_PER_SEASON)
        for name_p, fn in (("random", lambda t: pick_random(rng, beh, t)),
                           ("grid", lambda t: pick_grid(rng, beh, t)),
                           ("learned", lambda t: learned.pick(rng, beh, t))):
            seasons[name_p].append(sum(fn(t) for t in tasks) / len(tasks))
    return {"world": name, "continuity_pearson": round(cont, 3),
            "season_mean_score": {k: [round(x, 3) for x in v] for k, v in seasons.items()},
            "learned_experience_evals": len(learned.exp)}

res = [run_world("geometry", behaviour_geo), run_world("scrambled-control", behaviour_scrambled)]
print(json.dumps(res, indent=1))
