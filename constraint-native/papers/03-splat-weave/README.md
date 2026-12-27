# 03 — Splat weave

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
