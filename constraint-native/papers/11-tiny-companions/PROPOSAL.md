# Paper 11 — Tiny Companion Models: constraint-holding, t-minus-native shadows for big models

Seed, 2026-12-27. Full design: synergy-brainstorming NOTES
`2026-12-27-tiny-companion-models.md`. Prototype: `SuperInstance/tiny-companion`.

## Thesis

A big model's failures in a constrained workspace are rarely generation
failures; they are *commit* failures — proposals that were fine as text and
wrong as actions. A tiny companion model, architecturally separate from the
generator, can hold the workspace's declared constraints as per-class ledgers
(γ_c + H_c = C_c, no cross-class compensation), verify each proposal before it
commits (proof-carrying-decision: refuse by certificate, never by vibe), and
maintain a t-minus estimate per trajectory that counts **error accumulation,
not elapsed motion** — the splat-weave ablation's central result, moved into
the architecture instead of the prompt.

## Architecture in one paragraph

State is fixed-size and declared: constraint set, per-class ledger,
distance-to-boundary per constraint, t-minus per active trajectory. Inputs are
proposals (actions/tool calls/token blocks) with proposer-annotated expected
consumption. Outputs are exactly four: silent allow, refuse-with-certificate,
t-minus warning at a stated horizon (deadband-with-carry, so speech stays
rare), snap correction with stated distance. Substrates map to organs: liquid
fixed-state layers estimate margins (ProArt 4050, always-on), looped
Dory-style recurrence deliberates on hard proposals with loop count as its own
compute deadband (Thor), a ternary decision head emits the verdict
(allow / refuse / abstain-and-escalate). Training signal is the refusal
stream — the companion's own refusals, the big model's workaround loops, and a
random seizure census of allowed proposals to keep the false-accept rate
measured.

## Pre-stated falsification

- **C1:** ≥80% fewer committed violations at equal big-model budget, ≤5%
  added latency. <50% reduction kills the design claim.
- **C2:** error-counting t-minus predicts contact within ±25% on ≥70% of
  trajectories and beats motion-counting by ≥1.5×.
- **C3:** speech (warnings + snap offers) ≤15% of steps while ≥90% of
  eventual violations are pre-warned.
- **C4:** companion state bounded by declared classes over 100k steps; any
  session-length growth term is a design defect.
- **C5:** the 4050 liquid margin estimator reaches ≥90% of the Thor looped
  deliberator's refusal precision on easy proposals, or the substrate split
  is wrong.

## First evidence (toy prototype, 2026-12-27)

Greedy proposer, 2 budget classes, 3,000 steps, equal budget per arm:
unshadowed 3,257 committed violations → companion **0**; speech 0.07% of
steps; error-counting t-minus median relative error 0.11 (100% within ±25%)
vs motion-counting 0.39 (0%) — C2 and C3 survived at toy scale, C1's
violation half survived, its latency half untested at toy scale, C4 holds by
construction (100k-step test owed), C5 awaits the real substrates.

## Open questions

- OQ1: what is the honest latency accounting when the companion shadows a
  real LLM — per-token, per-tool-call, or per-action-block granularity?
- OQ2: does the refusal-stream curriculum tighten learned boundaries without
  drifting them (learned estimates carry e-values + half-lives; may inform,
  never trigger, past threshold)?
- OQ3: is the seizure-census rate itself a class with a ledger, and who
  declares its budget?
