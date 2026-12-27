# Open questions — 04 Constraint-native models

Ranked by (expected information)/(cost). Updated each iteration.
Format: question · why · smallest settling test (minimal-agent sized) ·
touches · status. Falsifiable phrasing throughout.

## Q1. Does the ledger survive a real LFM delta stream?
Why: all ledger numbers are synthetic; real external-state writes may be
heavy-tailed/correlated, breaking cosine≥0.98.
Test: capture 10k external-state deltas from one live agent session, replay
through `run_all.py` ledger fn, report cosine/writes/projected fraction.
Falsified if cosine <0.95. Touches: 01 umbrella, quilt/exoj. Status: open,
blocked on live stream capture (no training needed).

## Q2. Where exactly does penalty λ=1 stop nearly matching?
Why: guarantee-vs-score claim needs its boundary; payoff-scale changes
force λ retuning, construction has no λ.
Test: sweep payoff scale ×{0.1,1,10,100} at fixed λ=1 in decision sim;
predict violation magnitude scales, construction unchanged. 1 script edit.
Touches: 01, 05 (monitoring a penalty's silent drift). Status: open.

## Q3. [cross-topic negative space] Can a certificate carry a *learned* law?
Why: proof-carrying decision verifies a declared law, not its rightness;
nobody asks what a checker should do when floors/caps themselves were
estimated from data (law uncertainty ≠ value uncertainty).
Test: perturb floors by ±20% post-hoc; measure regret/violation of
certificates issued under the wrong law vs oracle-law. Touches: 05
(anytime-valid law estimation), 06 (recipes carrying laws). Status: open.

## Q4. [cross-topic negative space] Is deadband-carry the same object as
## snap-on-time sampling?
Why: ledger carry, liquid deadband gate, and paper 02's snap timing all
accumulate sub-threshold motion and act at crossings; if one theorem covers
all three, 01/02/04 collapse into one mechanism with three costumes.
Test: formalise accumulated-motion bound δ for each; check bound tightness
numerically in ledger + liquid sims at matched δ. Touches: 01, 02.
Status: open.

## Q5. Iterate-projection: which nonconvex intersections cycle vs converge?
Why: do-not-use verdict currently rests on sparsity∩simplex; boundary
(k, step size, damping/Dykstra) unknown.
Test: sweep k∈{4,8,16,32}, damping∈{0,0.5}, report non-convergence rate.
Touches: 03 (splat budgets are also nonconvex sets). Status: open.

## Q6. Cayley vs projected-RK4 accuracy at equal *evals*, stiff fields?
Why: projected RK4 won accuracy in lane sim; Cayley's case is drift-ledger
honesty. Stiffness may flip it.
Test: tau ratio 100:1, equal-eval comparison, endpoint error + drift.
Touches: 07 (GPU integrators). Status: open.

## Q7. Seed sensitivity of H2–H4 (single-seed long horizons)?
Why: variance reported only for ledger; a lucky seed could carry a claim.
Test: rerun liquid/diffusion/decision at 5 seeds, report spread. Pure
rerun, minimal agent. Touches: all. Status: open.

## Q8. Does saturation rate predict ledger mis-sizing before fidelity drops?
Why: projected-write fraction as a *tell* (98.9% at decay .9995) could be
an anytime-valid alarm (05) rather than a post-hoc observation.
Test: sweep decay, plot projected fraction vs cosine; find threshold where
fraction leads cosine loss. Touches: 05. Status: open.

## Iteration log
- 2026-12-27: created with proposal; after 3 adversarial reviews, Q2/Q5/Q7
  promoted by reviewer consensus (tuned-λ + Dykstra/AL baselines, multi-seed CIs).
