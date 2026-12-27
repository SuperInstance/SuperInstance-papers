# 05 — Anytime-valid / e-process monitoring for agent fleets

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `05-anytime-valid-fleets` — Anytime-Valid Fleets (e-processes).
**Question it answers:** Can a fleet of agents be monitored continuously — peeking at any time — without the false-alarm rate exploding?
**Status (read this before citing):** MEASURED, ONE CLAIM REFUTED. E-process type-I error 0.026–0.037 under continuous peeking vs 0.53 for peeked z-tests; but the e-BH superiority claim was REFUTED (0.58× Holm) and the paper is narrowed accordingly.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- E-values spent as an allocation currency → the constraint-governor / e-currency crates (see synergy-brainstorming)
- Refusal counting as the fleet signal → papers/01-constraint-native
- Decision heads that abstain (ternary) → papers/11-tiny-companions

<!-- NAV:END -->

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
