# Review 1 — Thor qwen4:35b-a3b (ollama, think off), 2026-12-27

Full draft reviewed. Verdict in text: Reject.

## Adversarial Peer Review

### Major Issues

**1. The e-BH negative result is under-interrogated and possibly misdiagnosed.**
The paper reports that e-BH finds 0.58× and 0.25× of Holm's discoveries under weak-many signal, then attributes this to "conservative betting wealth." This is a post-hoc rationalisation, not a diagnosis. The paper never reports the distribution of e-values themselves (log-wealth under alternatives), never checks whether the e-values are calibrated (E[E] ≤ 1 under the null is necessary but far from sufficient for power), and never tries a different e-value construction (e.g., likelihood-ratio or mixture-SPRT e-values) before concluding the guard is dead. The claim "stronger e-values could reverse it" is stated as a limitation but never tested, making the negative result scientifically incomplete. If the paper's thesis is that e-processes are the natural fleet instrument, then showing they fail at the one place where multiplicity matters most — and not diagnosing why — undermines the entire contribution.

**2. Baseline fairness is deeply suspect.**
The naive peeked baseline is a strawman: it uses a fixed threshold (|z| > 1.96) applied at every step, which is guaranteed to inflate. Nobody in practice would deploy this. The paper acknowledges this ("fastest and worthless") but still uses it as a primary comparison to make the e-process look good. The fixed-horizon batching baseline is more honest but is compared at "equal nominal budget," which the authors themselves admit is not equal actual false-alarm rate. The paper needs a calibrated comparison — e.g., tune the batching threshold to achieve the same realised FWER as the e-process — but defers this to "Q1, the top open question." Publishing delay comparisons without calibrated budgets is meaningless; the 4.1× step-fault advantage could vanish or reverse.

**3. The fleet simulation is trivially unrealistic.**
M=50 independent Bernoulli(0.90) agents with a single step or linear drift is not a fleet. There is no correlation, no heterogeneity, no adaptive adversaries, no non-stationarity, no missing data, no agent churn. The paper acknowledges this ("synthetic independent Bernoulli") but then reports fleet-level numbers (family false-alarm 0.035, delay ratios) as if they generalise. They do not. Correlated failures are the norm in real fleets (shared infrastructure, cascading load), and the paper's own limitations section concedes "delay numbers will not transfer literally." If the numbers don't transfer, why report them as headline results?

**4. The "proof-carrying alert" claim is hand-waved.**
The paper asserts that the wealth path plus λ rule plus hash of the outcome log constitutes an auditable artefact, drawing an analogy to Paper 04's "proof-carrying decisions." But no verification protocol is specified, no computational cost is measured, and no tamper-evidence mechanism is described beyond "a hash." The open question Q3 ("verifier <1s at n=10⁴") confirms this is unimplemented. Calling something "proof-carrying" when the proof mechanism doesn't exist is marketing, not engineering.

**5. Statistical errors and loose reasoning.**
The paper reports the e-process Type-I error as 0.033 at α=0.05 and calls it "inside α." But Ville's inequality guarantees P(sup W_t ≥ 1/α) ≤ α only under the null with exact predictability. The plug-in λ rule uses a data-dependent shrinkage factor (s−1)/(s−1+10) that depends on the observed mean — this is predictable in the filtration sense, but the clipping at ±0.9 and the trailing-100 window introduce subtle dependencies that could break the supermartingale property. The paper never verifies the supermartingale condition empirically (e.g., by checking E[W_t | F_{t-1}] ≤ W_{t-1} on simulated paths). It assumes validity from Ville's theorem without checking that the construction satisfies the theorem's hypotheses.

**6. The "budget-typed stopping" framing is misleading.**
The paper introduces three budgets (false-alarm, observation, delay) as a novel "constraint-native" framing, but this is just standard sequential analysis with a fixed horizon. The observation budget is a stopping time; the delay budget is a power constraint; the false-alarm budget is α. None of these are new. The framing adds jargon without adding capability.

### Minor Issues

- The paper oscillates between "engineering claim" and statistical contribution without committing to either.
- The CS width comparison (0.102 vs 0.062) uses a "deliberately simple" betting CS; comparing it to a fixed-n CI is apples-to-oranges since the CS must cover all stopping times.
- The horizon sensitivity table (n=1000/5000/20000) uses different R (6000 vs 3000), making comparisons imprecise.
- "Nobody in that literature treats the fleet" is an overclaim; see any paper on multi-armed bandit monitoring or sequential FDR control over streams.
- The review log mentions "≥3 distinct models" but no actual review content is included.

### Verdict

**Reject.** The core contribution (e-process fleet monitoring) is sound in principle but the paper fails to demonstrate it convincingly: baselines are unfair, the simulation is toy-level, the negative result