# Paper 10 — Seeded logic

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `10-seeded-logic` — Seeded Logic (seeds as points in geometric constraint space).
**Question it answers:** Is choosing a seed a learnable skill — does a picker improve season over season only when the seed space has real geometry?
**Status (read this before citing):** MEASURED (pilot). Geometry world: continuity r=0.706 and picker improves ~25–30% over random across seasons; hash-scrambled control: r=0.024, no learning. H2 (certified-success-per-budget ≥1.5×) still OPEN; coordinate-vs-parameter ablation gates the crate.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- Looped models (Dory 2) as the picker substrate → the Dory seed-picker experiment package (SuperInstance, in progress 2026-12-27)
- Catalogue/recipe picking by agents → papers/06-greenhorn
- Exact lattice substrates for seed spaces → papers/09-exact-training

<!-- NAV:END -->

Seed as constraint object; seed-picking as a learned, budgeted,
refusal-counted skill. Seed paper (2026-12-27): PROPOSAL.md with
pre-stated hypotheses and panel kill numbers, OPEN-QUESTIONS.md
(7 ranked), experiments/ (micro-experiment + panel prompt),
reviews/ (DeepInfra panel round 1: DeepSeek / Hy4 / Seed-2.0-pro).
Lane note with full record recovery: `synergy-brainstorming/
SEEDED-LOGIC.md`.
