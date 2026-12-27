# Paper 06 — Greenhorn bootstrapping

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `06-greenhorn` — Greenhorn (agent-facing catalogues).
**Question it answers:** What documentation structure lets a minimal agent pick the right part/crate first try — parts list, contract, or worked recipe?
**Status (read this before citing):** MEASURED, THESIS NARROWED. Recipe tier is load-bearing (0.6B model: 3.79/10 parts-only → 8.20 with recipe); contract tier adds ~nothing over recipe at small scale; the deterministic TF-IDF selector beats model picking on paraphrases but its REJECT threshold false-withholds.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- The catalogue itself (PARTS.jsonl / CONTRACT cards) → the SuperInstance/superinstance flagship repo, not this papers repo
- Seed-picking as a learned skill → papers/10-seeded-logic
- How agents should be reviewed/adjudicated → papers/05-anytime-valid-fleets

<!-- NAV:END -->

**Thesis:** progressive disclosure works for minimal agents only when
the disclosed unit is an assembly recipe chosen by deterministic code;
catalog alone drowns them (0.6B: PARTS 3.79/10 → +recipe 8.20), and
self-directed pick-then-fetch disclosure anchors them (3.75).

- `PAPER.md` — the paper (deficits in §6, near-miss 05/01, goes-with,
  invitations sized for minimal agents).
- `PROPOSAL.md` — question, prior art, hypotheses, falsification
  criteria, review log.
- `OPEN-QUESTIONS.md` — ranked falsifiable questions, smallest
  settling tests, incl. cross-topic negative space (Q8 recipe
  composition, Q9 monitoring-priced disclosure).
- `experiments/` — seeded-by-construction package: selector, 15
  recipes, catalog snapshots (24-brick prompt + 781 PARTS), tuned +
  blind tasks (blind hashed pre-run), prompts, raw results with model
  outputs, `rerun.py` one-command re-derivation, `SHA256SUMS`.
- `reviews/` — ≥3 adversarial reviews from different models, comments
  + author responses as files.

Near-miss: Paper 05 if your problem is monitoring a greenhorn fleet;
Paper 01 if it's the constraint frame the recipes encode.
Goes with: `SuperInstance/superinstance` (PARTS/recipes/contracts),
`SuperInstance/synergy-brainstorming` (recipe source, standards).

Licence: paper CC-BY-4.0, code MIT.
