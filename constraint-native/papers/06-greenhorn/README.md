# Paper 06 — Greenhorn bootstrapping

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
