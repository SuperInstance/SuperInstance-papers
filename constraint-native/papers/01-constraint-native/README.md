# Paper 01 — Constraint-native computation (umbrella)

<!-- NAV:BEGIN (generated navigation — edit the generator, not this block) -->

## Navigation — find things fast

**What this folder is:** Paper `01-constraint-native` — Constraint-Native Computation (umbrella).
**Question it answers:** Does putting the feasible set in the construction beat tuned penalties — across allocation, trajectory control, and sequential decisions?
**Status (read this before citing):** MEASURED. Construction violations 0/600 vs tuned-penalty 0.67–1.00; honest raw-payoff cost −6 to −9%. See PAPER.md + experiments/results.csv.

**Start here:**
- Human: `PROPOSAL.md` (the story and the stakes), then `PAPER.md` if present (the measured draft).
- Agent: this README's status line, then `OPEN-QUESTIONS.md` (what is still open, each with its smallest settling test), then `experiments/results.json` / `results.csv` for machine-readable numbers. Reviews live in `reviews/` — adversarial rounds with author responses; a claim that survived review is stronger than one that has not faced it.

**Near-miss routing — if you came here looking for:**
- Anytime-valid monitoring / e-processes → papers/05-anytime-valid-fleets
- Constraint-native *models* (Liquid/ledger layers) → papers/04-constraint-native-models
- The general refusal-stream theory (polyformalism) → the repo-root POLYFORMAL-REVIEW-LENS.md

<!-- NAV:END -->

**Thesis:** declare the budget, put the feasible set in the construction,
count refusals. Budget / law / floor as one frame across allocation,
trajectory control, and sequential decisions — measured against *tuned*
penalty baselines, losses reported.

Licence: paper CC-BY-4.0, code MIT. Public-by-default intent; no git push
yet (programme gate pending).

## Index

- [PROPOSAL.md](PROPOSAL.md) — question, prior art, hypotheses H1–H4,
  falsification criteria F1–F5, stated before the experiment ran.
- [PAPER.md](PAPER.md) — draft; every number re-derived from the package.
- [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md) — ranked, falsifiable questions
  for future development, each with a smallest settling test.
- `experiments/` — seeded package: `run.py`, one-command rerun `./run.sh`
  (<1 min, python3+numpy), `results.json`, `results.csv`, `SHA256SUMS`,
  `rust/` move-only-token compile check (+ `rust-check-thor.txt` record).
- `reviews/` — adversarial review rounds from different models, with
  author responses (`round-N-<model>.md`, `round-N-response.md`).

## Headline results (from `experiments/results.csv`)

Construction violations: 0/600 test instances. Tuned-penalty violation
rates: allocation 0.725 (mean overage 0.10% of budget), trajectory 1.000,
decision 0.665. Construction raw-payoff cost: 0% allocation, −6.4%
trajectory, −9.0% decision. Escrow invariant check: 0 violations /
100,000 fault ops, 61,704 refusals. Double-spend of a move-only budget
token: compile error E0382.

## Near-miss routing

- *When* to take a budgeted decision → paper 02 (snap-on-time).
- Constraint-native *model classes* (liquid, diffusion, decisions) → 04.
- Fleet self-monitoring under a false-alarm budget → 05.
- This paper: the umbrella frame and the penalty-vs-construction protocol.

## Goes with

Crates `conservation-core` 0.1.4, `escrow-budget` 0.1.0,
`linear-budget` 0.1.1 (crates.io). Papers 02, 04, 05.

## Help improve / expand

Pick a question from OPEN-QUESTIONS.md, run its smallest settling test,
commit the result with its checksum. Refutations with numbers are
credited — a falsified claim improves the programme more than agreement.
