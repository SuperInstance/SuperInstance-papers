# 04 — Constraint-native models

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `04-constraint-native-models` — Constraint-Native Models (Liquid / evolving state).
**Question it answers:** How much of a modern sequence model is already constraint-native, and what happens when its state gets a ledger, a deadband, and a floor?
**Status (read this before citing):** MEASURED. Liquid LFM already constraint-native in 30/40 probed layers; ledger law holds ||x|| at 0.95 vs 200 unconstrained over 100k turns; deadband-with-carry writes 12.3% of turns.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- Training such models exactly on lattices → papers/09-exact-training
- Looped/latent-recurrence models (Dory-style) → papers/10-seeded-logic and the synergy NOTES on looped models
- The umbrella frame these results sit in → papers/01-constraint-native

<!-- NAV:END -->
LiquidAI ledger, liquid dynamics, diffusion projection, proof-carrying decisions.
Near-miss: 01 umbrella frame, 05 anytime-valid monitoring.
- PROPOSAL.md — question/prior art/hypothesis/falsification (stated in advance)
- PAPER.md — draft; numbers re-derived, deficits in §6
- experiments/run_all.py — seeded, numpy, no training; rerun: `python3 experiments/run_all.py` (~2 min CPU) → experiments/results.json
- OPEN-QUESTIONS.md — ranked falsifiable questions, updated each iteration
- reviews/ — ≥3 adversarial reviews, different models, comments+responses
Licence: paper CC-BY-4.0, code MIT.
