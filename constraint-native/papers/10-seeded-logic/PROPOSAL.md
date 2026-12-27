# Paper 10 — Seeded logic: the seed as a constraint object, and seed-picking as a learned skill

*Seed, 2026-12-27. Origin: Casey's direction — "think about our SMP
papers and other work we've done in the area of seeds and think about
how geometric constraints could actually create a way that picking
seeds could be part of what agents learn how to do better and
better." Lane note: `synergy-brainstorming/SEEDED-LOGIC.md`. Status:
seed — hypotheses and falsification criteria stated before the
settling experiments. No training beyond the already-approved Q2.*

## Question

If behaviour is fully determined by seed + law (`B = L(s)`), the seed
is a point in a geometric constraint space, and certificates bound a
seed's behaviour from its coordinates alone — can agents *learn to
pick seeds*, measurably, season over season, in a way that is more
than hyperparameter search renamed?

## Prior record (ours)

Seed family of agent repos (seed/harbor/bottle/lighthouse/forge/
garden, 2026-10): seed = distilled pattern, not clone; acid test =
the grown thing exceeds the planted idea. Ecological judging:
populations over seasons, never single hooks. Foundry: seed+params
ARE the asset, geometry is a cache, regen from seed alone. ESP32 box
league: fixed hull, frozen seeded crews, headline metric =
season-over-season improvement delta; predicted arc Underfill →
Pruning → Craft. Constraint-traces: seeds make experiments
repeatable/auditable. SMP papers (ByteDance Seed-Mini/Seed-Pro in
AI-Writings): shells safe by default; every claim is a test.

## Hypotheses (pre-stated)

- **H1 (continuity).** In a geometry-respecting embedding,
  behavioural distance is predicted by seed-space distance:
  adjacent lattice points diverge less than non-adjacent pairs, out
  of sample. *Micro-status: CONFIRMED at micro scale (2026-12-27) —
  continuity Pearson r = 0.706 geometry world vs 0.024
  hash-scrambled control; learned picker ~25–30% closer to target
  than random at equal budget by seasons 4–6 in the geometry world,
  no season trend in the control. See experiments/exp_seedpicker.py
  + results.json and the lane note §4. Real-family version owed
  (open question 1).*
- **H2 (learnable picking).** A picker whose only cross-season state
  is its refusal/certificate trace improves certified-success-per-
  budget season over season, at equal budget, on held-out tasks.
- **H3 (geometry is load-bearing, not decorative).** Geometric
  coordinates (ternary/Eisenstein distance) predict behavioural
  distance strictly better than Euclidean distance in the raw
  parameter vector, out of sample (coordinate-vs-parameter ablation,
  panel-mandated co-primary endpoint).
- **H4 (covering).** Refusal-region covering predicts population
  performance better than best-single-seed score: a season judged
  by covering beats a season judged by hooks.

## Falsification criteria (panel-stated kill numbers)

- Learnability dies if the learned picker is not ≥1.5× random's
  certified-success-per-budget (lower e-process bound > 1.0) after
  two seasons (DeepSeek), or if held-out regret does not fall ≥45%
  vs random after 12 seasons (Seed-Pro).
- Continuity dies if ≥30% of lattice-adjacent pairs diverge more
  than the median non-adjacent pair (DeepSeek), or ≥25% of
  distance-1 pairs breach the certified bound with ≤0 median season
  gain (Hy4).
- The whole thesis is trivial (renamed HPO) if certificates from
  coordinates alone are not strictly tighter than the population
  prior, or if seeds do not refuse on uncertified inputs (all three
  panellists, independently).

## Known limits (stated up front)

- Micro-experiment is a synthetic smooth world; continuity there is
  necessary, nowhere near sufficient. Real seed families (ESP32
  crews, splat scenes, lattice-training runs) are the settling
  tests and are stated as open questions, not results.
- "Seed" in the repo-family sense (pattern/DNA for agents) is only
  partly a point in a metric space; the paper claims the geometric
  form only where an embedding is declared and measured.
