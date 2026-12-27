# Constraint-native models: the feasible set in the construction

Paper 04, constraint-native programme. Draft 2026-12-27. All numbers
re-derived 2026-12-27 by `experiments/run_all.py` (seeded, numpy, no
training; `experiments/results.json`, checksums `experiments/SHA256SUMS`,
rerun `python3 experiments/run_all.py`, ~2 min CPU). Prior lane claims are
compared, not copied. Near-miss routing: umbrella frame → paper 01;
anytime-valid monitoring of these systems → paper 05.

## Abstract
Across four model classes — external evolving state beside a hybrid model,
liquid continuous-time dynamics, diffusion-style refinement, and
proof-carrying decisions — we measure the price of converting a penalty
into a construction. In these four synthetic classes (not commensurable — no shared metric;
the pattern is qualitative) the construction gives an exact guarantee
(bounded state, conserved budget, zero violation) at a score cost that is
zero or negative against the penalty baselines tested (λ∈{0.1,1}, untuned),
while penalty λ=1 nearly matches the score and never the guarantee.
The difference is guarantee-vs-score, not score-vs-score. Two honest
negatives: projected RK4 beats Cayley on drift/accuracy here, and
naive iterate-projection onto a nonconvex intersection is catastrophic.

## 1. Ledger: external state beside LFM (evolving-state-ledger)
LFM hybrids already bound most internal state: in the LFM2.5-24B-A2B shape
reported by the crate, 30/40 layers are gated short convolutions with
constant state 368,640 B; only 10 GQA layers grow KV at 20,480 B/token
(2.68 GB at 128k; arithmetic re-derived exactly). The blow-up moves to
(a) those KV layers and (b) external agent state (quilt cells / exoj field
writes / memory), which usually has no law. Ledger law: budget C, headroom
floor, carry-deadband, snap checks, counted projections; `take_dirty()`
feeds quilt-style incremental recompute.

100k turns, 256-dim, bias 0.002/turn, C=1, floor 0.1, deadband 0.02:

| policy | final ‖x‖ | cos vs unconstrained | writes |
|---|---|---|---|
| unconstrained | 200.04–200.22 (3 seeds) | 1 | 100,000 |
| ledger carry-deadband | **0.9487** (=√0.9) | **0.992–0.994** | ~13,000 |
| drop sub-deadband | 0.9487 | **0.768** | 1,978 |
| ledger no deadband | 0.9487 | 0.992 | 100,000 |

Prior claim (0.95 vs 200, cos 0.991) re-derived. Carry is load-bearing:
dropping small deltas is cheaper and destroys direction. Saturation is a negative: ~99% of writes projected means budget/decay are
mis-sized for this stream; direction survives, magnitude information does
not, and cosine is a proxy, not a task score. Inside budget ≠ correct.

## 2. Liquid dynamics (invariant-flow)
Tangent-projected LTC field (n=16, R=4, C=8, τ∈[1/3,5] input/state-varying),
h=0.05, 100k steps, equal steps:

| method | final H | max drift (sampled) |
|---|---|---|
| constrained Euler | 3439.8 (**430× inflation**) | 3428 |
| Cayley midpoint | 8.000000000000 | **2.7e-13** |
| RK4+projection | 8.000000000000 | 5.3e-15 |
| unconstrained Euler | 8.80 | 14.2 |

Prior claims (429×, 2.4e-13) re-derived. Field design and integrator design
are one decision: a perfectly tangent field under Euler inflates monotone
(‖x+hf‖²=‖x‖²+h²‖f‖²). Honest negative: projected RK4 has smaller drift
here; Cayley's case is no correction step to mask a non-tangent field, at
half RK4's evals — not accuracy. Conservation ≠ correctness; projection
moves equilibria (radial g, not zero g).

## 3. Diffusion projection (constraint-diffusion)
Simplex-constrained refinement (d=64, 100 steps, 60 trials, seed 11).
Prior crate source was not located locally; this re-derives the mechanism,
not crate code (deficit, §6).

| mode | violation rate | mass drift | endpoint err |
|---|---|---|---|
| unconstrained | 1.00 | 0.0194 | 0.0265 |
| project each step | **0.00** | **2.3e-16** | **0.0178** |
| penalty λ=1 | 1.00 | 0.0010 | 0.0212 |
| iterate-projection (simplex∩top-8 sparsity) | 1.00 | 0.0001 | **0.0799** |

Violation 100%→0 (60/60 vs 0/60 trials; binomial CIs do not overlap) and
mass drift →0 re-derived; prior mass-drift magnitude
2.17 was not reproduced at this scale (different normalisation — flagged,
not hidden). Projection also *improved* endpoint error. Iterate-projection
is do-not-use: inner alternating projection failed to converge in
5,956/6,000 outer steps and endpoint error is 4.5× projection's — the
nonconvex intersection cycles, exactly where alternating-projection theory
(Bauschke–Borwein; Dykstra) withdraws its guarantees.

## 4. Proof-carrying decision (proof-carrying-decision)
Advisor-only, never a gate: recommends, a human/queue disposes. Feasible
oracle = KKT allocator knowing true values v, under the same declared law. Budget 100,
reserve 10, 8 arms, floors/caps, drifting values, σ_obs=0.35, 4,000 rounds:

| policy | payoff | regret vs feasible oracle | violation | mean mag |
|---|---|---|---|---|
| KKT construction | 33.30 | **0.884** | **0.000** | ~0 |
| penalty λ=1 | 33.33 | 0.853 | 0.400 | 0.015 |
| penalty λ=0.1 | 33.34 | 0.844 | 0.400 | 0.132 |
| unconstrained | 32.95 | 1.236 | 0.987 | 17.39 |

Prior claims (regret 0.88, violation 0) re-derived. Certificate verify:
19.6 µs in Python (n=8, this seat); the Rust crate's 0.16 µs bench is a
crate claim, not re-derived here (writing outside this directory was out
of scope) — flagged. Verification proves feasibility/accounting under the
declared law, not that the law or intervals were right.

## 5. Unified pattern; where λ=1 nearly matches
Declare budget → feasible set in construction → count refusals
(projections, deadband carries, certificate checks). Penalty λ=1 nearly
matches *score* in decision (regret 0.853 vs 0.884 — penalty even wins
slightly) and diffusion endpoint error (0.021 vs 0.018), and never matches
the guarantee (40% / 100% violation). λ must be retuned when payoff scale
changes; construction has no λ. Where the guarantee is the product
(state that must not blow up, budgets that must balance, decisions a
checker must audit), penalty is the wrong tool even when its score ties.
Where only score matters and violations are cheap, penalty is fine and
this paper says so.

## 6. Limitations / deficits
Synthetic streams; no live LFM, no trained diffusion model, no training.
constraint-diffusion source not located — mechanism re-derived only.
Registry versions unverified from this seat (crates.io API empty).
Rust verify timing not re-derived. Single-seed for classes 2–4
(seed sensitivity = OPEN-QUESTIONS Q7). Ball/simplex budgets bound mass,
not semantics. Scale small (n≤256, d≤64, 8 arms).

## 7. Falsification, revisited
Pre-stated criteria (PROPOSAL.md): H1–H4 all survived; H5 survived
(construction score ≤ penalty in ledger/diffusion/liquid; decision penalty
wins score by 0.03 regret — counted against H5 honestly, 3/4 classes).
What would still kill the thesis: real-stream ledger cosine <0.95 (Q1),
penalty reaching violation 0 at any λ without retuning across scales (Q2).

## Prior art
Liquid AI LFM2 technical report (arXiv:2511.23404) — hybrid gated-conv+GQA,
constant conv state; Hasani et al. LTC/LNN — input-dependent time constants
(note: LFM2 is not itself a continuous-time LTC; lineage, not identity).
Projected/constrained diffusion and alternating projections
(Bauschke–Borwein; Dykstra 1983) — convex guarantees, nonconvex silence.
Constrained decoding (grammar/FSM) — feasibility by construction for
discrete sets. Proof-carrying code (Necula 1997) and decision certificates
— cheap checking, law not wisdom. Negative space: the cross-class
price-of-guarantee comparison at equal budget (§5).

## Open problems
See OPEN-QUESTIONS.md (ranked, falsifiable, minimal-agent tests).
