# 05 — Anytime-valid / e-process monitoring for agent fleets

Peek continuously, stay valid, carry the proof. E-process fleet monitor
with a shared family false-alarm budget, budget-typed stopping (refusals
counted), and proof-carrying alerts.

- `PROPOSAL.md` — question, prior art, hypotheses, falsification criteria
  stated before results.
- `PAPER.md` — draft; numbers re-derived from `experiments/`, negatives
  included (e-BH guard claim did not re-derive).
- `OPEN-QUESTIONS.md` — ranked falsifiable questions, smallest settling
  test each, incl. cross-topic negative-space Q3 (04×05) and Q4 (01×02×05).
- `experiments/` — `python3 experiments/run_all.py` (seeded, numpy only,
  ~2 min) → `results.json`; `python3 experiments/verify.py` checks
  headline inequalities; `SHA256SUMS` over code + results.
- `reviews/` — ≥3 adversarial reviews from distinct models, comments +
  author responses as files.

Near-miss: if this isn't it, look at 04 (constraint-native models —
decides) or 06 (greenhorn bootstrapping — grows agents).
Licence: paper CC-BY-4.0, code MIT. No git push from this lane.
