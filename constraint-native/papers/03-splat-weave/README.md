# 03 — Splat weave

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `03-splat-weave` — The Splat Weave.
**Question it answers:** Which update rules make a woven splat scene converge fastest per byte — and which component actually carries the gain?
**Status (read this before citing):** MEASURED (simulation, synthetic scenes). Full weave +2.37 dB at equal bytes; t-minus must count error, not motion. Real captured scenes not yet tested.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- T-minus / countdown thinking in general → papers/11-tiny-companions (t-minus-native companions)
- Snap quantisation for sensors → papers/02-snap-on-time
- Scene-update budgets as constraints → papers/01-constraint-native

<!-- NAV:END -->

Mass budget + error countdown + origin frames + snap in one dynamic
Gaussian-splat pipeline. Synthetic scenes, equal bytes, equal updates:
**21.16 vs 18.79 dB (+2.37)**, near-additive ablations, paid in latency
and tail error; snap certificate does not survive the budget.

- `PROPOSAL.md` — question, prior art, hypotheses, falsification criteria
  (stated before re-derivation in this package).
- `PAPER.md` — the paper; deficits first; §7 designs the real-scene test.
- `experiments/` — five seeded CPU-numpy lanes (weave/origin/snap/tminus/
  mass). Rerun: `bash experiments/run_all.sh` (numpy only, ~10 min CPU, no GPU).
  Checksums: `experiments/SHA256SUMS.code`, `SHA256SUMS.results`.
- `reviews/` — ≥3 adversarial reviews, different models/seats, + responses.
- `OPEN-QUESTIONS.md` — ranked falsifiable questions for future
  development, incl. cross-topic negative space; updated each iteration.

Crate: `splat-lattice` 0.2.1 (crates.io, MIT).
Near-miss: paper 02 snap-on-time (event timing), paper 01 (budget frame).
Licence: paper CC-BY-4.0, code MIT.
