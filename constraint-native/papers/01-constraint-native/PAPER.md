# Constraint-native computation: declare the budget, put the feasible set in the construction, count refusals

*Draft v1, 2026-12-27. Licence CC-BY-4.0 (code MIT). Proposal:
[PROPOSAL.md](PROPOSAL.md) — hypotheses and falsification criteria were
stated before the experiment ran. All numbers below are re-derived from
`experiments/` (`./run.sh`, seeded, checksummed in
`experiments/SHA256SUMS`); none are copied from prior reports. Review
rounds and author responses are in `reviews/`; open questions in
[OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).*

## Abstract

Systems that spend a budget, obey a conservation law, or respect a floor
usually enforce the limit after the fact — a penalty term, an overdraft
fee, a post-hoc audit — so violations are possible by construction and
merely discouraged. We formalise the alternative as one frame with three
parts (**budget / law / floor**): declare the quantity, put the feasible
set in the construction so infeasible states are unreachable, and count
**refusals** — explicit, logged rejections at the boundary — as a
first-class metric. We test the frame under one protocol across three
unrelated domains (resource allocation, noisy trajectory control in a
feasible ball, sequential knapsack-shaped decisions), comparing
construction-style solvers against penalty-style solvers whose λ is tuned
on separate validation seeds. Construction violations are exactly zero in
all 600 test instances; tuned penalties violate in 66–100% of instances
depending on domain. The payoff cost of construction is domain-dependent
and sometimes real: nil in allocation (55.99 vs 55.99), −6.4% raw in
trajectory (where end-only projection, i.e. post-hoc repair, beats
per-step projection), and −9.0% raw in decisions, where the penalty's
extra payoff is bought by exceeding capacity in two-thirds of instances
— and whether that trade is worth it depends on the price of a violation:
at a low charge the penalty wins there, at the pre-stated neutral charge
construction wins. In trajectory, post-hoc repair (project only at the
end) beats per-step construction on payoff; construction's edge there is
feasibility *during* the trajectory, not at its end.
Refusal counts track budget tightness monotonically in two of three
domains; in the third our tightness sweep is confounded, which we report
rather than repair post hoc. Miniature re-derivations of the supporting
crate claims hold: an escrow ledger under 100,000 fault-injected
operations shows 0 invariant violations and 61,704 refusals; a two-term
conservation split γ+H=C shows zero drift over 100,000 transforms; a
move-only Rust budget token makes double-spend a compile error (E0382).
The frame's value is not that it always wins on payoff — it does not —
but that feasibility becomes a property of the construction, and the
refusal stream prices the budget in the open.

## 1. The frame

A constraint-native component declares three things:

- **Budget**: a quantity that is spent, capped, or conserved — tokens,
  money, time, privacy ε, mass, probability of false alarm.
- **Law**: the invariant relating its parts. The canonical shape in our
  library is a two-term conservation law, γ + H = C: whatever one side
  gains, the other loses, and the audit is arithmetic, not judgement.
- **Floor** (or ceiling): a bound that may not be crossed — a safety
  margin, a minimum reserve, a feasible region.

Enforcement then has two styles. *Penalty-style* adds a term to an
objective or a fee to a ledger; crossing is possible and priced.
*Construction-style* makes crossing unreachable: greedy allocation that
cannot overspend because it only increments within budget; projection
onto the feasible set at every step; an escrow reservation taken before
dispatch; a move-only token that cannot be spent twice because the type
system consumes it. Every blocked crossing is a **refusal**: counted,
logged, attributable. The thesis of this paper is that these are one
idea, that the refusal count is its characteristic observable, and that
the trade against tuned penalties can be measured rather than asserted.

Near-miss routing: if you want the *timing* of decisions under a budget,
that is paper 02 (snap-on-time); if you want constraint-native *model
classes* (liquid dynamics, diffusion projection at scale, proof-carrying
decisions), that is paper 04. This paper is the umbrella: the frame, the
protocol, and where it loses.

## 2. Prior art, and what it does not establish

Penalty and barrier methods (Nocedal & Wright 2006; Boyd & Vandenberghe
2004) are the incumbent: smooth, scalable, and exact only in limits.
Projection methods (Dykstra 1983; Combettes & Pesquet 2011; projected
gradient descent as in Madry et al. 2018) already put a feasible set in
the construction for optimisation, but discard the clips instead of
reporting them. Linear/affine types (Wadler 1990; Walker 2005; Rust move
semantics) make double-use unrepresentable, mostly for memory and
handles rather than budgets with conservation audits. Escrow and
reservation protocols (Gray & Reuter 1993) make over-commit unreachable
*if* the protocol is followed — the failure modes live in the "if".
Constrained Markov decision processes and safe RL (Altman 1999; Achiam
et al., Constrained Policy Optimization, 2017) pose budget-as-constraint
inside sequential decision-making, mostly via Lagrangian/penalty methods
with expected-cost constraints — violations in expectation, not per
trajectory. Anytime-valid inference (Robbins 1970; Howard et al. 2021; Vovk & Wang
2021) spends a false-alarm budget under continuous peeking, the
statistical instance of the frame (paper 05). Classifier guidance in diffusion models (Dhariwal & Nichol 2021) and
constrained decoding pose the same fork inside generative models
(paper 04). Constrained evolutionary computation has long counted
constraint violations as a first-class metric (Deb 2000), and benchmark
frameworks such as COCO (Hansen et al. 2021) standardise
budget-held-equal comparisons within optimisation; our accounting
borrows that discipline and extends it across enforcement styles and
domains, with refusals — blocked crossings, not realised violations —
as the counted quantity.

What none of these supplies is a *common accounting*: one protocol,
penalty vs. construction, budgets held equal, violation / payoff /
refusal counted identically across domains, with the losses reported.
That accounting, and the refusal metric, are this paper's contribution —
not the individual mechanisms, which are old and credited above.

## 3. Method

Full design, hypotheses H1–H4 and falsification criteria F1–F5 are in
PROPOSAL.md, written before the run. In brief: three domains, 200 test
seeds each, penalty λ tuned per domain on 60 separate validation seeds
(grid search maximising feasible-adjusted payoff), budgets/instances/step
counts identical across styles.

- **A. Allocation.** B=100 integer units, n=20 agents, utility
  Σ aᵢ·log(1+xᵢ). Penalty: gradient ascent with λ·relu(Σx−B)²/B.
  Construction: greedy marginal-gain increments within B; refusals =
  agents still wanting more (marginal utility > 0.15) at exhaustion.
- **B. Trajectory.** 50 noisy steps in ℝ⁸ toward a target at 1.8R;
  feasible set = ball radius R=1. Penalty: radial pull λ·relu(‖x‖−R).
  Construction: project every step; refusals = clipped steps. Ablation:
  project only at the end (post-hoc repair). Payoff = −‖x−target‖.
- **C. Decisions.** 60 items, capacity 100. Penalty: accept by
  (value − λ·weight) while positive, ignoring capacity. Construction:
  accept by density iff it fits; refusals = items that did not fit.
- **D. Invariants.** Escrow ledger, 100k fault-injected ops (overdraft,
  replayed nonce, negative amount, self-transfer); conservation split
  γ+H=C, 100k transforms; Rust move-only token compile check
  (`experiments/rust/`, run on the Thor, rustc 1.100.1; the check script
  records SKIP where rustc is absent).

The charge is the price a downstream consumer pays per unit relative
violation; 1× is the neutral pre-stated value (proposal §Experiment),
not fitted. Feasible-adjusted payoff charges a violation at 1× its relative magnitude
times payoff scale (trajectory: 1× relative overage). This is a modelling
choice; §4 reports sensitivity at charges 0.1 / 1 / 10. Process note:
the first run used one λ grid for all domains, which is unfair — λ units
differ (in decisions λ is a value-per-weight price, O(1)) — so grids are
per-domain, and the allocation grid was extended when the winner sat at
its edge. Both fixes are in the code with comments. Temporal ordering, for the
record: the grid fixes were made after seeing the first run's test
output (which exposed the unfair grid), so they are data-dependent
protocol repairs, disclosed as such; λ *selection* within the repaired
grids remained validation-only, and the post-review oracle sweep below
bounds what test-set tuning could have bought.

## 4. Results

Test means over 200 seeds/domain, λ selected on validation:

| Domain | λ | Penalty viol. rate | Constr. viol. rate | Penalty payoff | Constr. payoff | Penalty adj. | Constr. adj. | Refusals/inst. |
|---|---|---|---|---|---|---|---|---|
| Allocation | 100 | 0.725 | **0.000** | 55.99 | 55.99 | 55.93 | **55.99** | 18.9 |
| Trajectory | 1 | 1.000 | **0.000** | −0.815 | −0.867 | −0.986 | **−0.867** | 37.3 |
| Decision | 1.5 | 0.665 | **0.000** | 197.59 | 179.72 | 162.31 | **179.72** | 40.7 |

**H1 (feasibility) holds.** Construction violations are exactly zero
everywhere — by invariant, as predicted; the empirical content is that
the tuned penalty still violates in 66–100% of instances. But magnitude
matters and cuts against drama: in allocation the mean relative overage
is 0.10% of budget. A tuned penalty there is *nearly* feasible; what
construction adds is the guarantee, not a different operating point.

**H2 (small bounded cost) holds in allocation, fails as stated
elsewhere — reported as a partial negative.** Allocation payoff is
identical to three decimals. Trajectory construction loses 6.4% raw
payoff (−0.867 vs −0.815), as predicted in the proposal; notably the
end-only-projection ablation (−0.839) beats per-step projection, so in
this domain *post-hoc repair is better than construction* on payoff
while still ending feasible — though it is infeasible at 73% of
intermediate steps (penalty viol-step fraction 0.728), which matters if
the floor is a safety constraint during the trajectory rather than at
the end. Decisions: construction trails raw payoff by 9.0%
(179.72 vs 197.59); the penalty buys that with mean relative overage
14.8% in 66.5% of instances. Whether that trade is good depends entirely
on the violation charge: at charge 0.1 the penalty's adjusted payoff
(194.06) beats construction; at charge 1 it loses (162.31); at 10 it is
catastrophic (−155.18). Allocation and trajectory adjusted rankings are
stable across charges 0.1–10. **The honest summary: in the one smooth
convex-ish domain here construction was free, and in the combinatorial
and dynamical domains it was priced insurance — a hypothesis about
problem structure from three domains, not a law (see Q5). Anyone quoting this paper for
"construction wins" without the charge is misquoting it.**

**H3 (refusals are signal) holds in two domains, confounded in the
third — and, after review round 1, in the third too.** Across budget
multipliers {0.6, 1.0, 1.5}, mean refusals fall monotonically as budgets
loosen in allocation (19.8 → 18.9 → 11.1) and decisions
(47.6 → 40.7 → 31.9), monotonic in both (three points each —
monotonicity only, no correlation claimed). The original trajectory sweep was confounded
(refusals *rose* with R, 33.0 → 37.3 → 39.9, because target distance
scaled with R). Review round 1 demanded the deconfounded sweep rather
than an open question; run as a labelled post-review addition (target
fixed at 1.8, R ∈ {0.6, 1.0, 1.5}), refusals fall monotonically
45.1 → 37.3 → 18.1. H3 thus holds in all three domains, with the
original confound retained here as process record.

**H4 (invariant re-derivation) holds in miniature.** Escrow: 100,000
fault-injected ops, **0 invariant violations, 61,704 refusals**,
conservation total exact (50,000 = initial). The refusal rate is high
because the fault injector is aggressive (amounts up to 2× mean balance,
replayed nonces); the claim tested is violations = 0, not refusal
parsimony. Conservation: max |γ+H−C| drift = 0.0 over 100,000
transforms — a sanity check on the representation (H is *defined* as
C−γ), not an empirical finding, and not counted as evidence. Rust: single-spend compiles and runs;
double-spend fails with `error[E0382]: use of moved value`
(`experiments/rust-check-thor.txt`).

**Oracle-λ check (post-review round 2).** Tuning λ on the test seeds
themselves: allocation never reaches 0 violations on the grid (λ=300:
27% violating, payoff 55.85 < construction 55.99); trajectory never
reaches 0 at any λ; decisions reach 0 only at λ≥2, where payoff
collapses to 33.3 (vs. construction 179.7) — feasibility by near-empty
acceptance. So H1 is not an artefact of the validation/test split: no
λ on the grid is both feasible and payoff-competitive. This also
answers the tautology charge precisely: the empirical claim was never
"construction cannot violate" (true by definition) but "no tuned
penalty is simultaneously feasible and competitive, and here is the
price curve" — a claim about the frontier, which the oracle sweep
measures directly.

**Confirmatory held-out replication (post-review round 3).** Because
protocol repairs were made after seeing first test output, we reran all
domains on fresh seeds 20000–20199, never used in tuning or repairs, λ
frozen at validation-selected values: penalty violation rates
0.735 / 1.000 / 0.685, construction 0.000 throughout, payoffs within 2%
of the test-seed values in every domain. The headline pattern is not a
seed-selection artefact.

Falsification check against PROPOSAL.md: F1 not triggered (penalty never
achieves 0 violations with ≥ payoff; closest is allocation, 72.5%
violating at trivial magnitude). F2 not triggered at charge 1
(construction adjusted payoff leads in all three), but *would* trigger
at charge 0.1 in decisions — the claim survives only with the charge
stated. F3 triggered on the original sweep, resolved by the deconfounded
post-review sweep (§4); the trigger and fix are both on record. F4 not triggered.
F5 not triggered: no sign flips across tightness except the explained
trajectory confound.

## 5. Discussion

Three readings, in decreasing strength. (1) *Guarantee vs. tendency.*
A tuned penalty makes violations rare or small; construction makes them
unreachable and converts them into refusals you can count, price, and
alert on. Where a violation is catastrophic or unauditable after the
fact (privacy ε, money movement, safety floor during a trajectory),
that conversion is the whole game. Where a violation is a mild overage
with a known price, the penalty is a legitimate — sometimes better —
engineering choice, and this paper's decision domain prices the
difference. (2) *Refusals are the shadow price made visible.* A rising
refusal stream says the budget binds, where, and how often, without a
λ sweep; that is operational telemetry penalty systems throw away.
(3) *The frame is a design checklist, not a theorem — and here is what
would falsify it as a design principle:* if, across domains, refusal
streams carried no information beyond violation magnitudes (Q9), if
construction's payoff cost exceeded the violation charge at every
externally-priced charge a deployer actually faces, or if wrong-budget
failure (Q3) proved systematically worse under construction, the frame
should be abandoned as advice, however tidy the checklist. Budget/law/floor
plus "where do refusals go?" is a question to ask of any component that
spends something. The crates that motivated this paper —
`conservation-core` 0.1.4, `escrow-budget` 0.1.0, `linear-budget` 0.1.1
(crates.io, verified 2026-12-27) — are instances; papers 02/04/05 test
the frame in time, model classes, and monitoring respectively.

Limitations, plainly: synthetic domains at small scale with convex-ish
structure, where construction is expected to look good; single budget
dimension; no adversary adapting to the refusal policy; the budget itself
assumed correct — a construction system with a wrong budget refuses the
wrong things with total confidence, arguably worse than a penalty system
that can be argued with by events. Projection can be intractable where
penalties still work (non-convex, high-dimensional); that boundary is
paper 04/07 territory. The three-point Spearman sweeps are weak evidence; five-plus tightness
levels with per-instance refusal distributions are owed.

## 6. Goes-with, help improve / expand

Goes with: paper 02 (snap-on-time — when a budgeted decision is taken),
paper 04 (constraint-native models), paper 05 (anytime-valid monitoring —
the statistical budget), and the crates named in §5. Near-miss: if your
problem is *when* to decide, go to 02; if it is *model architecture*, go
to 04; if it is *how a fleet watches itself*, go to 05.

Help improve — sized for a minimal agent, each with a settling test in
OPEN-QUESTIONS.md: rerun the trajectory sweep with target fixed and R
varied; add a fourth domain where projection is intractable and measure
the crossover; make the budget itself uncertain and compare failure
modes; adversarially adapt arrivals to the refusal policy. Refutations
with numbers are credited and preferred to agreement.

## References

Achiam et al., "Constrained policy optimization", ICML 2017. Altman,
*Constrained Markov Decision Processes*, Chapman & Hall, 1999. Boyd &
Vandenberghe, *Convex Optimization*, Cambridge UP, 2004.
Combettes & Pesquet, "Proximal splitting methods in signal processing",
2011. Deb, "An efficient constraint handling method for
genetic algorithms", *Computer Methods in Applied Mechanics and
Engineering* 186, 2000. Dhariwal & Nichol, "Diffusion models beat GANs
on image synthesis", NeurIPS 2021. Hansen et al., "COCO: a platform
for comparing continuous optimizers in a black-box setting",
*Optimization Methods and Software* 36(1), 2021. Dykstra, "An algorithm for restricted least
squares regression", JASA 1983. Gray & Reuter, *Transaction Processing*,
Morgan Kaufmann, 1993. Howard et al., "Time-uniform nonparametric
inference", *Annals of Statistics* 49(2), 2021. Madry et al., "Towards
deep learning models resistant to adversarial attacks", ICLR 2018.
Nocedal & Wright, *Numerical Optimization*, Springer, 2006. Robbins,
"Statistical methods related to the law of the iterated logarithm",
*Annals of Mathematical Statistics* 41(5), 1970. Vovk & Wang, "E-values:
calibration, combination, and applications", *Annals of Statistics*
49(5), 2021. Wadler, "Linear types can change the world!", 1990.
Walker, "Substructural type systems", in *Advanced Topics in Types and
Programming Languages*, MIT Press, 2005.

*Process record: proposal before experiment; two fairness fixes to the
λ grids during the run (§3); trajectory confound found in results and
kept (§4); three adversarial review rounds from different models
(Qwen3-Coder-30B, qwen4:35b-a3b, nemotron-3-nano:30b — subscription
seats were exhausted that day, probed and recorded in round 2's header)
with responses in `reviews/`; revisions from each round are noted there and
in OPEN-QUESTIONS.md.*
