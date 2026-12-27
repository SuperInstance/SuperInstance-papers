# Review round 2 — qwen4:35b-a3b (Thor, Ollama :11434)

Date 2026-12-27. Note: subscription seats were exhausted this day (Claude Code weekly limit, ZCode/GLM insufficient balance, Kimi monthly limit — all probed), so rounds 2–3 use distinct Thor-local models. Verbatim output below.

# Adversarial Peer Review — Round 2

## (1) Verdict

**Major revision required.** The paper is honest about its limitations and the process record is admirably transparent, but several structural weaknesses — a tautological core result, a straw-man penalty baseline, missing prior art on the actual contribution, and unacknowledged triviality in one domain — prevent acceptance even after round-1 revisions.

---

## (2) Fatal Flaws

None rise to the level of "this paper is unsalvageable." The frame is coherent and the process discipline is real. However, the combination of issues below means the paper's central empirical claim — that the frame supplies something none of the prior art does — is not adequately supported.

---

## (3) Major Issues

### M1. The feasibility result is tautological and the paper knows it but does not face the consequence (§4, H1)

The paper states: "Construction violations are exactly zero everywhere — by invariant, as predicted; the empirical content is that the tuned penalty still violates in 66–100% of instances." This is correct, but the consequence is devastating and underexploited: **the comparison is between a method that cannot violate by definition and a method that can violate by definition.** Every result in the table follows from this asymmetry. The empirical content the authors claim — that the penalty violates — is not a discovery about the world; it is a discovery about the penalty method's design. The paper would need to show a scenario where the penalty method is *designed* to be feasible (e.g., a barrier method with exact penalty, or a penalty method with λ→∞) and still fails, or show that construction-style methods have a cost that penalty methods with tuned λ do not. The latter is attempted in the decisions domain but confounded by M2 below.

### M2. The penalty baseline is a straw man in the decisions domain (§3C, §4)

The penalty solver for decisions is described as: "accept by (value − λ·weight) while positive, ignoring capacity." This is not a tuned penalty method — it is a **deliberately mis-specified baseline that ignores the constraint entirely.** A competent penalty-style solver for the knapsack problem would use a Lagrangian relaxation with capacity as a soft constraint, or a penalty that scales with the overage relative to capacity. The paper's own λ tuning is described as a grid search "maximising feasible-adjusted payoff," but if the penalty solver's architecture cannot represent a feasible solution even at λ=∞ (because it accepts items "while positive, ignoring capacity"), then no λ can make it feasible. The 66.5% violation rate is not a property of penalty methods; it is a property of this particular straw-man implementation. The paper must either (a) use a penalty baseline that can achieve feasibility at large λ, or (b) acknowledge that the decisions domain comparison is penalty-vs-no-constraint, not penalty-vs-construction.

### M3. The trajectory domain result undermines the thesis and is not confronted (§4, H2)

The paper reports that end-only projection (post-hoc repair) beats per-step projection on payoff (−0.839 vs −0.867). This is a direct empirical demonstration that **the construction approach can be dominated by a simpler post-hoc method on the very metric the paper uses to evaluate construction.** The paper acknowledges this but frames it as "post-hoc repair is better on payoff while still ending feasible." But the paper's own framing in §1 and §5 is that construction-style methods make infeasibility "unreachable" — and the end-only projection ablation shows that you can get the same end-state feasibility with strictly better payoff by *not* using construction during the trajectory. The paper's defence — "it is infeasible at 73% of intermediate steps" — is a valid point but is never quantified against a concrete cost model. If intermediate infeasibility has a price, what is it? The paper charges violations at 1× relative magnitude for the final state but does not charge intermediate violations at all in the adjusted payoff column. This is an inconsistency in the evaluation protocol.

### M4. Missing prior art: the contribution is not as novel as claimed (§2)

The paper claims its contribution is "a common accounting: one protocol, penalty vs. construction, budgets held equal, violation/payoff/refusal counted identically across domains, with the losses reported." But this is essentially what constrained optimization benchmarks do (e.g., the COCO framework for black-box optimizers, Hansen et al. 2021; the MIPLIB benchmark for integer programming). The paper does not cite any benchmarking methodology literature. More critically, the "refusal count" as a metric is closely related to **constraint violation counts in constrained evolutionary computation** (e.g., the feasibility-preserving framework of Mezura-Murakawa & Sakamoto 2023, or the classic work of Deb 2000 on constrained optimization with GA). The paper's §2 does not cite any of this literature. The claim that "what none of these supplies is a common accounting" may be true within the specific set of papers cited, but the paper has not demonstrated that the broader optimization/constrained-reasoning community has not already done this.

### M5. The "frame" is not falsifiable as stated (§1, §5)

The paper defines the frame as a "design checklist" (§5, reading 3). Checklists are not falsifiable — they are heuristic frameworks. The paper's falsification criteria F1–F5 are applied to the *experimental results*, not to the *frame itself*. If all three domains had shown construction losing badly, the paper's response would presumably be "the frame is a checklist, not a theorem" (§5). This makes the frame unfalsifiable in principle. The paper should either (a) state what observations would constitute evidence *against* the frame as a design principle (not just against the experimental results), or (b) drop the claim that the frame is a general contribution and present it as a case study in three domains.

### M6. The charge sensitivity analysis is incomplete and undermines the headline (§4, §5)

The paper reports that at charge 0.1, the penalty's adjusted payoff in decisions (194.06) beats construction (179.72). This means the paper's central claim — that construction is preferable — depends on a specific charge value (1×) that the paper acknowledges is "a modelling choice" (§3). The paper states this charge is "pre-stated" in the proposal, but the proposal was written by the same authors who chose the charge. There is no external validation that 1× is the right charge. The paper should either (a) justify the charge from an external source (e.g., a real-world cost model), or (b) present all charge values symmetrically and let the reader decide, rather than highlighting the charge-1 result as the headline.

---

## (4) Minor Issues

1. **§3, process note.** The paper discloses that "the first run used one λ grid for all domains, which is unfair" and that grids were adjusted. This is honest but raises the question: were the grids adjusted *after seeing test results*? The paper says the proposal's protocol is "unchanged," but the adjustment happened during the run. If the test seeds were already generated, this is a form of data-dependent tuning. The paper should clarify the temporal ordering.

2. **§4, H3.** The paper reports Spearman ρ = −1 on three points. A Spearman correlation on three points is not meaningful as evidence — it is guaranteed to be ±1 or undefined for any monotonic sequence. The paper acknowledges this ("three points; weak evidence") but should not report the ρ value as if it carries information.

3. **§4, H4.** The conservation split test (γ+H=C, drift=0) is acknowledged as tautological ("H is defined as C−γ"). The paper should not include this as a "result" — it is a sanity check on arithmetic, not an empirical finding. Including it inflates the apparent evidence base.

4. **§2, prior art.** The citation "Dhariwal & Nichol, 'Diffusion models beat GANs on image synthesis', NeurIPS 2021" is cited for "constrained decoding and diffusion guidance." This paper is about unconditional image generation; it does not address constrained decoding. The citation is misleading.

5. **Abstract.** The abstract states "−6.4% raw in trajectory" and "−9.0% raw in decisions" but does not mention that the trajectory result is *reversed* by the end-only projection ablation. This selective reporting in the abstract is misleading.

6. **§5, limitations.** The paper lists "synthetic domains at small scale with convex-ish structure" as a limitation but does not quantify what "convex-ish" means for each domain. The allocation domain (Σ aᵢ·log(1+xᵢ)) is concave, hence convex optimization is trivially applicable; the decisions domain is combinatorial (integer knapsack), which is NP-hard. These are very different problem classes, and the paper's claim that they are "unrelated domains" tested "under one protocol" obscures this.

---

## (5) What Experiment Would Change My Mind

1. **A penalty baseline that can achieve feasibility.** If the paper showed that a properly tuned penalty method (e.g., an exact penalty method, or a Lagrangian dual with sufficient augmentation) achieves zero violations at comparable payoff, the entire empirical contribution collapses. The paper should run this baseline.

2. **A domain where construction is strictly dominated.** If the paper found a domain where construction-style methods have worse payoff, worse violation rate, *and* no refusal-count benefit, the frame would be empirically falsified. The paper should attempt to find such a domain.

3. **A real-world deployment.** The paper's evidence is entirely synthetic. A single real-world deployment (e.g., an escrow system, a budget-constrained API, a safety-constrained controller) where the frame's refusal stream provides actionable telemetry that a penalty system does not would be worth more than all three synthetic domains combined.

---

## (6) Open Questions for Future Development

**Q1.** *In the decisions domain, does a penalty method with λ tuned on the test distribution (not validation) achieve zero violations?* If yes, the paper's claim that penalty methods cannot achieve feasibility is an artifact of the validation/test split, not a property of penalty methods. **Smallest settling test:** Run the decisions domain with λ selected on the test seeds themselves (oracle tuning) and report the violation rate. If it reaches 0%, the paper's H1 is an artifact of the evaluation protocol.

**Q2.** *Does the refusal stream provide actionable information that is not recoverable from the penalty method's violation magnitude?* If the refusal count and the violation magnitude carry the same information, the refusal metric is redundant. **Smallest settling test:** Compute the mutual information between refusal count and violation magnitude across the budget multiplier sweep. If it is 1 bit (i.e., they are deterministic functions of each other), the refusal stream adds no information beyond what a penalty system already provides.
