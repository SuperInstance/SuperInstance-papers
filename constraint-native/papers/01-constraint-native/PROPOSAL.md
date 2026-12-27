# Proposal — Constraint-native computation: declare the budget, put the feasible set in the construction, count refusals

Status: proposal written before running the unifying experiment in
`experiments/` (2026-12-27). Prior crate-level results named in the brief are
treated as claims to re-derive in miniature, not as numbers to copy.

## Question

Many computational systems state a limit — a token/money/time/privacy budget,
a conservation law, a safety floor — and then enforce it *after the fact*:
a penalty term in a loss, a fee for overdraft, a post-hoc audit, a threshold
alarm. Violations are then possible by construction and merely discouraged.
The alternative is to put the feasible set *in the construction*: the
representation or the transition rules make an infeasible state
unrepresentable or unreachable, and every attempt to cross the boundary
becomes an explicit, countable **refusal** instead of a silent violation.

The question is whether this is one idea or several unrelated tricks. We
propose a unifying frame with three parts — **budget** (a declared conserved
or capped quantity), **law** (the invariant relating its parts, e.g.
γ + H = C), **floor** (a bound that may not be crossed) — and ask, across
unrelated domains run under one protocol: what does construction-style
enforcement buy, what does it cost in payoff, and what does the refusal count
tell you that a violation count cannot? This matters because agent fleets,
generative models, and resource-typed APIs all now spend real budgets
(tokens, money, ε, GPU-seconds) under exactly these three shapes of limit,
and the choice of enforcement style is usually made by habit, not evidence.

## Prior art

- **Constrained optimisation / penalty & barrier methods** (Nocedal &
  Wright, *Numerical Optimization*, 2nd ed., 2006; Boyd & Vandenberghe,
  *Convex Optimization*, 2004, ch. 11). Penalty methods trade feasibility
  for smoothness; exactness requires λ→∞ or exact-penalty conditions.
  They establish the baseline this paper must beat honestly: a *tuned*
  penalty is a strong, simple competitor, not a straw man.
- **Projection methods** (Dykstra 1983; Combettes & Pesquet, "Proximal
  splitting methods", 2011; projected gradient / PGD, e.g. Madry et al.
  2018 for adversarial robustness). Projection onto a convex feasible set
  after each step is construction-style enforcement in optimisation, long
  established. What it does not supply is a cross-domain accounting:
  refusals/clips are usually discarded, not reported as a signal.
- **Type-level resource tracking / linear & affine types** (Wadler,
  "Linear types can change the world!", 1990; Walker, "Substructural type
  systems", 2005; Rust ownership/move semantics). A move-only token makes
  double-spend a compile error. Established for memory/file handles;
  less explored as a *budget* discipline with conservation audits.
- **Conservation-law / invariant-based design** (escrow and two-phase
  commit in distributed systems, Gray & Reuter 1993; invariant checking in
  model checking). Escrow credits with pre-dispatch reservation make
  over-commit unreachable if the reservation protocol is respected — the
  assumption, and its failure modes, are the interesting part.
- **Anytime-valid inference** (Robbins 1970; Howard et al., "Time-uniform
  nonparametric inference", *Annals of Statistics* 2021; e-values, Vovk &
  Wang 2021). A budget of false-alarm probability spent under continuous
  peeking — the statistical instance of the same frame; developed in
  paper 05, cited here as a domain the frame must cover without strain.
- **Constrained generation / diffusion** (constrained decoding, e.g.
  grammar-constrained sampling; projection/guidance in diffusion models,
  Dhariwal & Nichol 2021). Feasibility during sampling vs. rejection after
  sampling is the same fork; paper 04 owns the model-class detail.

**Negative space.** Each literature above knows its own trick. Nobody, to
our knowledge, runs *one protocol* — same task family shape, penalty-style
vs. construction-style, budgets held equal, violation/payoff/refusal counted
the same way — across allocation, trajectory/diffusion-like dynamics, and
sequential decisions, and asks where the frame *loses*. The refusal count
as a first-class, comparable metric (the shadow price made visible) is the
gap this paper aims at.

## Hypothesis

H1 (feasibility). Construction-style solvers will show **exactly zero**
violations in every domain and seed, by invariant, while tuned penalty-style
solvers will violate in a nonzero fraction of instances at every finite λ
that keeps payoff competitive. Predicted penalty violation-instance rate:
>5% in at least two of three domains at the λ selected on validation data.

H2 (payoff cost is small and bounded). Construction-style raw payoff will be
within 5% of penalty-style raw payoff in allocation and decisions, and its
*feasible-adjusted* payoff (payoff counted only when feasible, else payoff
minus a stated violation charge) will be higher. In the trajectory domain
we predict construction may *lose* raw payoff (projection fights the
target) — a predicted honest negative.

H3 (refusals are informative). Refusal counts will rise monotonically as
budgets tighten, and will correlate with the penalty λ that validation
selects — i.e. the refusal stream estimates the shadow price of the budget
without a tuning sweep.

H4 (invariant re-derivation). Miniature re-implementations of the crate
claims will reproduce their shape: escrow ledger under 100k fault-injected
operations → 0 invariant violations with refusals > 0; conservation split
γ+H=C holds to floating-point tolerance; a move-only budget token in Rust
makes double-spend fail to compile while single-spend compiles and runs.

## Experiment design

One protocol, three domains plus invariant checks, in `experiments/run.py`
(pure Python + numpy, seeded, one-command rerun `./run.sh`):

- **A. Allocation** (budget): distribute B=100 integer units over n=20
  agents, utility Σ aᵢ·log(1+xᵢ), aᵢ lognormal. Penalty: gradient ascent on
  utility − λ·relu(Σx−B)²/B, x≥0. Construction: greedy unit increments by
  marginal gain, never exceeding B; refusals = agents left with positive
  marginal demand when the budget is exhausted (counted, with unmet demand).
- **B. Trajectory** (floor): 50 noisy steps in ℝ⁸ toward a target outside
  the unit ball; feasible set = unit ball. Penalty: step toward target
  minus λ·relu(‖x‖−1) radial pull. Construction: step, then project onto
  the ball; refusals = steps clipped, with clipped magnitude. Payoff =
  −‖x_final − target‖. This is the diffusion-projection shape in miniature.
- **C. Sequential decisions** (budget/law): 60 items, weight/value
  correlated, capacity 100. Penalty: accept in order of (value − λ·weight)
  while score > 0, ignoring capacity. Construction: accept in density
  order iff it fits; refusals = items refused for not fitting.
- **D. Invariant checks**: (i) escrow ledger, 100,000 fault-injected ops
  (overdraft, replayed nonce, negative amount, double-spend) — count
  invariant violations vs. refusals, conservation audited; (ii) two-term
  conservation split γ+H=C under random transforms; (iii) Rust move-only
  token double-spend compile check (run on a seat with rustc; script
  records SKIP honestly if rustc is absent).

- **Baselines.** Penalty λ is *tuned per domain on separate validation
  seeds* (grid, selecting the λ maximising feasible-adjusted payoff), then
  frozen for test seeds. This is the strongest boring alternative; an
  untuned λ would be a straw man and reviewers should reject it.
- **Metrics, budgets held equal.** Same instances, same B/capacity/radius,
  same step counts for both styles. Report per domain: violation-instance
  rate, mean violation magnitude, raw payoff, feasible-adjusted payoff
  (charge = 1× payoff scale per unit relative violation; stated in code),
  refusal count, wall time. Means ± SD over 200 test seeds/domain;
  tightness swept at three levels (budget × {0.6, 1.0, 1.5}) for H3.
- **Seeds/repetitions.** Validation seeds 10000+, test seeds 0–199, fixed
  in code; all randomness from `numpy.random.default_rng(seed)`.
- **Ablations.** (a) λ sweep reported in full, not just the winner, so the
  feasibility/payoff frontier is visible; (b) construction without refusal
  counting is identical in payoff — the ablation is informational: does
  H3's correlation survive? (c) projection every step vs. only at the end
  (post-hoc repair) in domain B.

## Falsification criteria

Stated in advance; any one narrows or kills the corresponding claim:

- F1. If tuned penalty solvers achieve 0 violations *and* ≥ construction
  payoff in ≥2 domains, H1/H2 are dead as stated: construction buys
  nothing a tuned penalty doesn't, at these scales.
- F2. If construction payoff trails penalty by >10% feasible-adjusted in
  ≥2 domains, the "small bounded cost" claim is dead; the paper must
  report construction as expensive insurance.
- F3. If refusal counts do not rise with tightening (Spearman ρ < 0.5
  across tightness levels) or do not correlate with selected λ, H3 is
  dead: refusals are bookkeeping, not signal.
- F4. If any invariant check shows a violation (escrow >0, conservation
  drift beyond 1e-9 relative, double-spend compiles), H4 is dead and the
  crate claims must be re-examined before citing them.
- F5. If results flip sign across the tightness sweep without a stated
  mechanism, the "unifying frame" claim narrows to "three separate
  observations".

## Artefacts

- Crates (registry versions verified on crates.io 2026-12-27):
  `conservation-core` 0.1.4, `escrow-budget` 0.1.0, `linear-budget` 0.1.1.
  This paper re-derives their claims in miniature; it does not republish.
- Experiment package: `experiments/` in this directory — `run.py`,
  `run.sh` (one command), `results.json`, `results.csv`, `SHA256SUMS`.
  Expected runtime < 2 min on one CPU core; no GPU, no network.
- Paper draft `PAPER.md`; reviews in `reviews/`; open questions in
  `OPEN-QUESTIONS.md`. Licence: paper CC-BY-4.0, code MIT. No git push
  until the programme gate clears (public-by-default intent).

## Risks / limitations known in advance

Synthetic domains, small scale, convex-ish structure — construction is
*expected* to look good here; the paper must not claim more than the
protocol shows. Real budgets are multi-dimensional, adversarial, and
estimated under uncertainty (the budget itself can be wrong — a refusal
system then refuses the wrong things confidently). Penalty methods scale
to non-convex/high-dimensional problems where projection is intractable;
that regime is paper 04/07 territory and a stated boundary here. The
feasible-adjusted payoff charge is a modelling choice; sensitivity to it
must be reported, not hidden.

## Review log

Minimum three rounds, different models. (Filled as rounds complete.)

| Round | Reviewer (model/seat) | Date | Verdict | Comments + response |
|-------|----------------------|------|---------|---------------------|
| 1 | Qwen3-Coder-30B-A3B (Thor :8001) | 2026-12-27 | major revision: deconfound trajectory sweep, constrained-RL prior art | reviews/round-1-qwen3-coder-30b.md + round-1-response.md |
| 2 | qwen4:35b-a3b (Thor Ollama) | 2026-12-27 | major revision: oracle-λ sweep, frame falsifiers, COCO/Deb prior art | reviews/round-2-qwen4-35b.md + round-2-response.md |
| 3 | nemotron-3-nano:30b (Thor Ollama) | 2026-12-27 | reject-leaning: leakage charge answered by held-out confirmatory replication | reviews/round-3-nemotron-3-nano.md + round-3-response.md |
