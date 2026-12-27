# 08 — Exact training

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `09-exact-training` — Exact Training (lattices, rationals, bit-identity).
**Question it answers:** Can training run on exact integer lattices with counted refusals — bit-identical on every machine — and where exactly does it hit its wall?
**Status (read this before citing):** MEASURED incl. Q2 (settled 2026-12-27). Bit-identity CONFIRMED across Thor/Oracle/x86 (fp32 is not bit-identical); Carry-Adam tracks fp32 then hits a representability floor; exact rationals REFUTED as a substrate (verification tool only). See RESULTS-Q2.md. No PAPER.md yet — draft pending.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- Constraint-native model architectures to train → papers/04-constraint-native-models
- Seed spaces defined over lattices → papers/10-seeded-logic
- Snap quantisation at inference → papers/02-snap-on-time

<!-- NAV:END -->

Seed paper (2026-12-27): training when floating point is not the
precision problem — exact lattices, counted refusals, bit-identical
runs. Proposal + falsification criteria in [PROPOSAL.md](PROPOSAL.md);
open questions in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md); lane note
with all measured numbers in synergy-brainstorming `EXACT-TRAINING.md`;
micro-experiments in `experiments/` (rerun anywhere, checksums are
the cross-device test); panel review in `reviews/`.
No PAPER.md yet — by design: the proposal precedes the draft, and
scale experiments need Casey's word.
