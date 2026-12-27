# Open questions — 05 anytime-valid fleets

Ranked by (expected value of answer) / (cost of smallest settling test).
Updated each iteration; status ∈ {open, testing, settled, refuted}.
Each question is falsifiable and sized so a minimal agent can settle it.

| # | Question (falsifiable) | Why it matters | Smallest settling test | Touches | Status |
|---|------------------------|----------------|------------------------|---------|--------|
| Q1 | At *equal actual* (calibrated) false-alarm rate, not equal nominal α, does the e-process still beat fixed-horizon batching on median step-fault delay by ≥1.5×? | E-process conservatism (actual ≪ α) may be buying validity with delay; nominal-budget comparisons flatter batching or peeking unfairly. | Bisect each monitor's threshold on null fleets to actual FWER=0.05 (R=2000), then measure delay on step-fault fleets (R=500). ~1 script, <10 min. | 05, observability | open |
| Q2 | Does e-BH alerting (FDR) dominate Bonferroni-e (FWER) on delay at equal *operator cost* (false alerts/week), for M=500 agents with 1% faulty? | Fleet scale changes the right error criterion; FWER at M=500 may be unusably conservative. | E3 rerun with M=500, fault rate 1%, compare alerts/week vs delay Pareto. | 05, 06 (fleet size) | open |
| Q3 | **Cross-topic negative space:** paper 04's proof-carrying decisions assume a decision artefact; can a proof-carrying *alert* (wealth path + λ rule + data hash) be verified by a minimal agent in <1 s without trusting the monitor, and does that change operator behaviour vs a bare alert? | Nobody asks whether anytime-validity's real product is the *auditable alert*, not the bound. If verification is cheap, alerts become contracts. | Implement verifier (recompute wealth from logged outcomes), time it at n=10⁴; falsified if >1 s or if any tampered path passes. Behaviour half needs a human study — split it. | 04, 05, 06 | open |
| Q4 | **Cross-topic negative space:** paper 02 (snap-on-time) budgets decision *timing*; is there a joint budget where observation cost + false-alarm budget + delay cost trade on one frontier, i.e. does budget-typed stopping (stop when wealth×remaining-budget < threshold) beat wealth-only stopping on total cost? | Constraint-native frame (01) says declare the budget; monitoring currently declares only α. A typed triple budget is the unasked question between 02 and 05. | Simulate cost = c_obs·n + c_fa·1[false] + c_delay·delay; grid c ratios; compare wealth-only vs budget-typed rule. Falsified if budget-typed never wins on the grid. | 01, 02, 05 | open |
| Q5 | Under correlated agent outcomes (shared upstream outage, ρ=0.3), how badly does per-agent e-process detection delay degrade, and does a merged (averaged) e-process recover it? | Real fleets fail together; independence is the synthetic lie. Union bound keeps validity, delay may not survive. | E3 with common-shock Bernoulli (Gaussian copula ρ∈{0,0.3,0.6}); measure delay + FWER. | 05, fleet ops | open |
| Q6 | For unbounded metrics (latency/cost, lognormal), does truncation at a declared cap + betting CS keep validity and lose <20% delay vs oracle sub-exponential CS? | Bounded-data limit is the main scope hole; operators monitor latency first. | Lognormal shift sim, cap at 99th pct of baseline; check type-I and delay vs Hoeffding-on-truncated. | 05, 03 (budgets) | open |
| Q7 | Does hedged WSR CS actually deliver ≥20% narrower width than our simple CS at n=1000 in this Bernoulli setting, and at what compute multiple? | H3's "price of anytime validity" may be mostly price of a lazy CS. | Implement WSR hedged capital on same streams; compare width + wall time. | 05 | open |
| Q8 | Drift: is a two-sided / restarted e-process (reset wealth on a schedule, α-spending across restarts) delay-superior to a single e-process for slow drift 0.90→0.75 over 1000 steps? | Single e-process is tuned for step faults; drift is the common agent failure (prompt/model rot). | E3 drift scenario, restart periods {250,500,∞}, α split geometrically. | 05, 04 (liquid drift) | open |
| Q9 | Adversarial agent: can an agent that knows λ_t game its own wealth path (sandbag early, fail late) to delay detection ≥2× at equal total failures? | Monitored agents that optimise against the monitor is the fleet-specific threat model nobody in sequential testing states. | Construct worst-case schedule under failure budget; measure delay vs honest fault. | 05, 06, safety | open |
| Q10 | What peek cadence (every step vs every 10/100) preserves ≥90% of delay advantage at 10× less compute? | O(n·grid) CS inversion cost; cadence is the cheap knob. | E3 ablation cadence ∈ {1,10,100}. | 05 | open |

## Settled / refuted

- Iteration 1 (2026-12-27): E1–E3 run; F4 fired (e-BH discovery claim
  refuted at tested settings — see PAPER §E2). Review round 1 (3 models)
  added the log-wealth e-BH diagnosis and predictability proof; Q1–Q10
  all still open. New from reviews: Q11 — do likelihood-ratio / mixture-
  SPRT e-values (median-stronger) reverse the e-BH negative at m=100,
  weak-many? Smallest test: swap e-value construction in E2, same seeds.
  Touches 05. Status: open.
