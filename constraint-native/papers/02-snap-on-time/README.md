# 02 — Snap-on-time: when is a decision with a budget

Sampling / rendering / checking at boundary crossings instead of fixed
rate — when it wins (bursty worlds, level-triggered tells), when it
loses (uniform motion, edge tells that miss, unpaced deadlines, slow
tells), priced at equal budget.

- `PROPOSAL.md` — pre-registered question, prior art, hypotheses,
  falsification criteria (written before experiments).
- `PAPER.md` — draft with results, hypothesis verdicts, design contract,
  deficits stated in §1/§5.
- `experiments/` — seeded simulator, one-command rerun (`./run.sh`),
  `results.json`, `SHA256SUMS`. Python stdlib only, ~70 s.
- `reviews/` — adversarial review rounds (≥3 models), comments +
  author responses.
- `OPEN-QUESTIONS.md` — ranked falsifiable questions, smallest settling
  tests, incl. cross-topic negative-space questions. Reviewers add here.

Near-miss routing: umbrella frame → paper 01; splat rendering → paper 03.
Goes with: 01, 03, 05. Licence: paper CC-BY-4.0, code MIT.
