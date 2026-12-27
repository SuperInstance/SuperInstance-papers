# 08 — Constraint-native edge sensing and linking on ESP32-class hardware

**Status: SEED — proposal stage only (2026-12-27).** No experiment
package yet, no results claimed beyond one preliminary host simulation
marked as such in `PROPOSAL.md`. This paper exists so the question,
hypotheses, and falsification criteria are on record *before* the
hardware work lands.

Sensing and linking under a hard envelope — ESP32-S3 class: 520 KB
SRAM, 240 MHz, battery or scavenged power, links that may be as thin as
a software LTE bearer at 80-byte MTU — by putting the budget in the
construction: snap-on-time sampling (02), deadband report-on-exception,
conservation byte/power budgets, and an evolving-state ledger, instead
of fixed-rate streaming with the savings argued afterwards.

- `PROPOSAL.md` — pre-registered question, prior art (RuView, NoModem,
  in-house sensor-geometry / agent-perception / tells), hypotheses with
  falsification criteria, experiment designs (host sim first, then
  ESP32-S3 envelopes), preliminary evidence (marked preliminary).
- `PAPER.md` — stub. There is no paper yet; this file records stage
  and what is owed before a draft is legitimate.
- `experiments/` — no package yet; see `experiments/README.md` for what
  the first package must contain.
- `reviews/` — no review rounds yet; minimum three, different models,
  before any external claim.
- `OPEN-QUESTIONS.md` — ranked falsifiable questions, smallest settling
  tests sized for a minimal agent, incl. cross-topic questions.

Near-miss routing: timing doctrine → paper 02; umbrella frame → paper
01; fleet monitoring → paper 05; minimal-agent bootstrapping → paper 06.
Goes with: 01, 02, 05, 06. Licence: paper CC-BY-4.0, code MIT.
