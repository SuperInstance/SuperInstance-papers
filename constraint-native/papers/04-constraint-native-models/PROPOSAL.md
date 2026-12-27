# Proposal — 04 Constraint-native models

Status: proposal written 2026-12-27 before re-derivation results were read;
falsification criteria below are stated in advance. Prior lane numbers are
treated as claims to re-derive, not as results.

## Question
Four model classes — (1) external evolving state beside a hybrid model
(LiquidAI LFM ledger), (2) liquid/LTC continuous-time dynamics,
(3) diffusion-style iterative refinement, (4) proof-carrying decisions —
each has a budget or feasible set that penalty/clipping approaches enforce
only approximately. Does putting the feasible set in the construction
(projection onto a declared set, tangent fields + invariant integrators,
feasible-by-construction allocators + certificates) buy a *guarantee*
(zero violation, bounded state, conserved budget) at a score cost small
enough to matter, and where does a tuned penalty (λ=1) nearly match it —
i.e. is the difference guarantee-vs-score rather than score-vs-score?

## Prior art
- **LiquidAI LFM / LNN / LTC** (Hasani et al., liquid time-constant networks;
  LiquidAI LFM2/LFM2.5 hybrid gated-conv + GQA releases): constant-size conv
  state for most layers; establishes internal state need not grow with
  context. Does not govern *external* agent state (field/cell/memory writes)
  or the KV layers that do grow.
- **Projected / constrained diffusion** (projected Langevin, DDPM variants
  with manifold projection, e.g. projection onto simplex/sphere per step;
  alternating projections / Dykstra for intersections): establishes
  feasibility per step for convex sets. Does not establish that naive
  iterate-projection onto nonconvex intersections (e.g. sparsity) is safe —
  alternating projections can cycle.
- **Constrained decoding** (grammar/FSM-constrained generation, e.g.
  constrained beam search): feasibility by construction for token sets;
  analogous guarantee, different object (discrete symbols vs continuous state).
- **Decision certificates / proof-carrying code** (Necula; checkable
  certificates, interval bounds, partial identification): verification
  cheaper than production. Does not prove the law/intervals were right.
- Negative space: nobody in the above asks the unified question across
  state/dynamics/generation/decision: *what is the measured price, in score,
  of converting a penalty into a construction, class by class, at equal
  budget — and in which class is that price ~0 (so the guarantee is free)
  vs real?* That comparison, with honest negatives, is this paper.

## Hypothesis
H1 (ledger): over 100k turns with small biased updates, unconstrained
external state grows ~linearly (norm ≈200 for bias 0.002/turn); a budgeted
ledger (ball radius √(C−floor), carry-deadband) bounds norm ≤0.95 at
direction cosine ≥0.98 vs unconstrained. Dropping sub-deadband deltas
destroys fidelity (cos ≪0.9); carrying preserves it.
H2 (liquid): tangent field + explicit Euler inflates budget by orders of
magnitude over 100k steps (prior claim 429×); Cayley midpoint holds drift
≤1e-9. RK4+projection may beat Cayley on accuracy (honest negative expected).
H3 (diffusion): per-step simplex projection takes violation 100%→0 and
mass drift →0 at small endpoint-error cost; penalty λ=1 reduces but does
not eliminate violation; naive iterate-projection onto a nonconvex
intersection is catastrophic/non-convergent (do-not-use).
H4 (decision): feasible-by-construction allocator: violation 0, regret
≈0.9 vs feasible oracle (prior 0.88); penalty λ=1 nearly matches payoff
(regret within ~0.05) but still violates in a large fraction of rounds —
guarantee vs score. Certificate verify ≪ production cost (prior Rust
0.16 µs at n=8; re-measured in Python here, Rust figure flagged as
crate-bench claim, not re-derived — see deficits).
H5 (unified): in ≥3 of 4 classes the construction's score cost is ≤ the
penalty's, while only construction gives zero violation.

## Experiment design
- `experiments/run_all.py`, numpy only, no training, seeded
  (ledger seeds 7/8/9; liquid 20261227; diffusion 11; decision 20261227).
  Synthetic streams matching the lane sims' stated parameters; this tests
  the *mechanisms*, not a live LFM/diffusion model (none run — stated limit).
- Baselines: unconstrained, penalty λ∈{0.1,1}, drop-vs-carry deadband,
  Euler/RK4/projected-RK4/Cayley at equal steps, iterate-projection.
- Metrics: final norm/cosine/writes; budget drift/inflation; violation
  rate/mass drift/endpoint error; payoff/regret/violation/verify time.
- Variance: ledger 3 seeds; others single-seed long-horizon (100k steps /
  4000 rounds / 200 trials) — seed sensitivity is an open question, not hidden.

## Falsification criteria (in advance)
- H1 falls if ledger cosine <0.95 or norm exceeds radius at any seed, or
  drop-deadband cosine ≥0.95 (carry not load-bearing).
- H2 falls if Euler inflation <2× or Cayley drift >1e-9 over 100k steps.
- H3 falls if projection endpoint error >2× unconstrained, or penalty λ=1
  reaches violation 0, or iterate-projection converges cleanly.
- H4 falls if construction regret exceeds penalty-λ1 regret by >0.2, or
  construction violates at all, or verify ≥ production cost.
- H5 falls if ≤2 classes show construction score ≤ penalty score.

## Artefacts
Crates (lane sources read 2026-12-27; registry versions NOT verified —
crates.io API returned empty from this seat, flagged): evolving-state-ledger
(quilt/exoj integration via take_dirty), invariant-flow, constraint-diffusion
(source not located locally — diffusion class re-derived from mechanism, not
crate code; deficit), proof-carrying-decision 0.1 (README).
Experiment: `experiments/run_all.py` → `results.json`; rerun
`python3 experiments/run_all.py`; checksums in `experiments/SHA256SUMS`.
Expected runtime: minutes, CPU only.

## Risks / limitations known in advance
Synthetic streams, no live LFM weights, no trained diffusion model, no
training at all (by instruction). Euclidean-ball/simplex budgets bound mass,
not semantics. Projection changes equilibria. Conservation ≠ correctness.
Advisor-only: decision class never gates. Scale: n≤256, d≤64, 8 arms.

## Review log
| Round | Reviewer (model/seat) | Date | Verdict | File |
|---|---|---|---|---|
| 1 | DeepSeek-V4.1-Flash (DeepInfra; Thor Qwen timed out ×2, claude limit, zcode balance) | 2026-12-27 | adversarial, 14 comments | reviews/01-deepseek.md |
| 2 | qwen2.5-coder:7b (ProArt thor-ask --local) | 2026-12-27 | adversarial | reviews/02-proart-qwen25coder.md |
| 3 | llama-3.3-70b (cf-ask) | 2026-12-27 | adversarial | reviews/03-cf-llama33.md |
