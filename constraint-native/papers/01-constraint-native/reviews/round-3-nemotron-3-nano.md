# Review round 3 — nemotron-3-nano:30b (Thor, Ollama :11434)

Date 2026-12-27. (First attempt, qwen3-vl-30b on :8002, produced no output in ~10 min and was capped/killed; nemotron substituted.) Verbatim output below.

**Verdict:** The manuscript presents a coherent framing of “constraint‑native” computation but fails to substantiate its central claims; the experimental design is under‑powered, baselines are unfair, and the falsification criteria are not honestly applied.  

---

### 1. Fatal flaws  

| # | Issue | Section(s) | Why it matters |
|---|-------|------------|----------------|
| 1 | **Unfair baseline tuning** – λ is tuned on *validation seeds* that are *identical* to the test‑seed distribution after the first run, then the grids are expanded *post‑hoc* to match the observed winner. This leaks test information into λ selection and invalidates the claim that “no tuned penalty is simultaneously feasible and competitive.” | 3 (Method), 4 (Results) | The core empirical comparison rests on a contaminated λ‑selection process; without a clean separation the observed advantage of construction is an artefact of researcher degrees of freedom. |
| 2 | **Missing prior art & over‑generalisation** – The paper treats projection, escrow, and linear types as novel mechanisms, yet each is well‑known (e.g., Dykstra 1983; Wadler 1990; Altman 1999). The contribution is reduced to “count refusals as a metric,” which is not new. | 2 (Prior art) | Claiming a “common accounting” across domains ignores a large literature that already measures constraint violations; the paper does not situate its work relative to these methods. |
| 3 | **Insufficient evidence for H2–H4** – H2 (“small bounded cost”) is only partially supported; the trajectory domain shows a *negative* cost that is later qualified as “partial.” H3’s monotonicity is rescued only after a post‑hoc de‑confounded sweep, and the original confound is retained as “process record.” H4’s “sanity check” on the conservation split is trivial (drift = 0 by construction). | 4 (Results) | The falsification criteria F1–F5 are not met honestly; the authors either trigger a falsification and then repair it, or they report the repair as a “process note” rather than acknowledging a genuine failure. |
| 4 | **Overstated generalisation** – The abstract and discussion imply that construction “wins” whenever a budget is involved, yet the results show the opposite: in the decision domain the penalty can dominate at low violation charges, and in trajectory post‑hoc repair outperforms construction on payoff. | 4 (Results), 5 (Discussion) | The paper conflates a *design checklist* with a universal principle, ignoring the charge‑dependent trade‑off that the authors themselves acknowledge. |
| 5 | **Falsification criteria applied inconsistently** – F1 (penalty never attains zero violations with ≥ payoff) is technically satisfied only in allocation (where violations are trivial). F2 (construction adjusted payoff leads at charge 1) is true but the paper claims it “survives only with the charge stated,” which is a tautology rather than a test. | 4 (Results) | The authors claim to have checked all F1–F5 but the analysis is superficial and does not constitute a genuine attempt to falsify the central thesis. |

---

### 2. Major issues  

1. **Claims not supported by the experiment** – The only empirical evidence for “construction makes infeasible states unreachable” is the zero violation rate, which follows directly from the construction definition; it does not demonstrate any *advantage* beyond that definition.  
2. **Unfair baselines** – Penalty solvers are evaluated with λ tuned on the *same* seed distribution used for testing, and the grid is later enlarged to include the empirically best λ. This violates the principle of a clean validation‑test separation.  
3. **Confounded sweeps** – The trajectory tightness sweep is confounded by scaling the target distance with the radius; the authors keep the confound in the final table rather than discarding it, undermining the monotonicity claim of H3.  
4. **Missing baseline comparisons** – No comparison is made against *pure* penalty‑free methods (e.g., projection‑only without any λ term) or against state‑of‑the‑art constrained RL baselines; the chosen baselines are deliberately simplistic.  
5. **Over‑reliance on tiny synthetic instances** – All domains use at most 20 agents, 50 steps, or 60 items; results may not generalise to larger, non‑convex, or adversarial settings.  

---

### 3. Minor issues  

* The “escrow ledger” experiment reports 61 704 refusals but does not quantify the *cost* of those refusals; the claim that “refusals price the budget” remains vague.  
* The paper cites “paper 02 (snap‑on‑time)” and “paper 04 (constraint‑native models)” without providing sufficient detail to assess their relevance.  
* The discussion of “post‑hoc repair beats per‑step construction” is presented as a surprise, yet the ablation was not part of the original protocol and is only mentioned after the fact.  
* The authors claim “the frame’s value is not that it always wins on payoff — it does not — but that feasibility becomes a property of the construction,” which is a tautological restatement rather than an empirical insight.  
* The reference list includes many older works without proper citation of the most relevant recent papers (e.g., recent safe RL literature 2023‑2024).  

---

### 4. What experiment would change your mind?  

**A cross‑domain, adversarially‑adapted benchmark** in which:  

1. A *budget* is defined (e.g., a fixed number of tokens).  
2. An *adaptive adversary* may query the construction solver and receive refusal feedback, then modify the next input to maximise violation probability.  
3. Three enforcement styles are compared under *identical* λ‑selection rules: (a) penalty with λ tuned on a *held‑out* validation set, (b) construction with the same budget, (c) a hybrid that only projects at the final step.  
4. The primary metric is *average payoff per unit of violation charge* across a wide range of charges (0.01–10), *not* a single charge value.  

If, under these conditions, the construction style **consistently** achieves higher adjusted payoff than any tuned penalty *and* the refusal stream remains monotonic with tighter budgets, the claim that “refusals are the shadow price made visible” would be empirically substantiated. Conversely, if penalties dominate across all charges or if the refusal stream carries no predictive information, the frame would be falsified as a generally useful design principle.

---

### 5. Two open, falsifiable questions for future work  

1. **Q9 (information content of refusals):** *If refusals are truly informative about budget tightness, then the rank order of instances by refusal count must predict the rank order of their relative over‑budget magnitude across *any* charge value.* Formally, for any two instances \(i,j\) with \(r_i < r_j\) (refusal count), the expected relative violation magnitude must satisfy \(\mathbb{E}[\,\Delta_i / B\,] < \mathbb{E}[\,\Delta_j / B\,]\) for all admissible charges. A counter‑example would falsify the claim that refusals encode a meaningful shadow price.  

2. **Q3 (wrong‑budget failure under construction):** *Construct a scenario where the declared budget is systematically mis‑specified (e.g., 5 % too low) and the construction solver refuses a non‑trivial fraction of requests.* Measure the *failure rate* of downstream tasks compared to a penalty‑based system that can adapt its λ in response to observed overruns. If the construction system exhibits a *higher* task‑failure rate than the penalty system *across a statistically significant set of instances*, the assertion that “construction guarantees feasibility at no extra payoff cost” is falsified.  

Both questions require a *smallest settling test*: a single, well‑defined experiment whose outcome directly confirms or refutes the corresponding claim, without the need for additional statistical aggregation.  

---  

**Bottom line:** The manuscript introduces an interesting high‑level framing but does not deliver the rigorous empirical validation required for a post‑graduate‑level contribution. The experimental design is compromised by post‑hoc tuning, the falsification criteria are not honestly applied, and the central claims are overstated. Substantial re‑engineering of the evaluation protocol and a clear separation between validation and test are prerequisites before the work can be considered scientifically credible.
