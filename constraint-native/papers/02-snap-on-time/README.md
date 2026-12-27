# 02 — Snap-on-time: when is a decision with a budget

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `02-snap-on-time` — Snap-on-Time (sensor geometry).
**Question it answers:** When should a sensor/system snap its state to a lattice instead of reporting continuously — and what does the snap buy at equal budget?
**Status (read this before citing):** MEASURED (simulation). Snap beats fixed reporting at equal budget on bursty/tilt workloads, loses on uniform/smooth. No live sensor stream yet.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- Snapping inside rendered scenes (splat quantisation) → papers/03-splat-weave
- Snap as a training substrate (lattice training) → papers/09-exact-training
- Snap on ESP32 CSI streams → papers/08-esp32-constraint

<!-- NAV:END -->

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
