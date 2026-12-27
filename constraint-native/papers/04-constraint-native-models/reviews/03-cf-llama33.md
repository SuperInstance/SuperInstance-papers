# Adversarial review — llama-3.3-70b via cf-ask (Workers AI)
Date 2026-12-27. Prompt: harsh review, numbered, ≤600 words, on PAPER.md draft (short form).

## Comments
Here are my numbered comments on the draft paper:

1. **Lack of clear research question**: The paper jumps into technical details without clearly stating the research question or hypothesis. What is the main problem being addressed, and what is the expected outcome?

2. **Insufficient motivation**: The introduction does not provide sufficient motivation for why constraint-native models are important or necessary. What are the limitations of existing approaches that this work aims to address?

3. **Overemphasis on technical details**: The paper focuses too much on technical details and not enough on the underlying concepts and ideas. This makes it difficult to understand the broader implications and contributions of the work.

4. **Missing baselines**: Many of the experiments lack proper baselines for comparison. For example, in Section 2, the constrained Euler method is compared to the Cayley midpoint method, but there is no comparison to other existing methods.

5. **Statistical gaps**: The paper presents some statistical results, but there is no discussion of the statistical significance of these results. Are the differences between methods statistically significant, or are they due to random chance?

6. **Lack of clarity in notation**: The notation used throughout the paper is often unclear or undefined. For example, what does "LFM2.5-24B-A2B" refer to, and what are the units of the variables in the tables?

7. **Unsubstantiated claims**: The paper makes several claims that are not supported by evidence. For example, the claim that "penalty λ=1 nearly matches the score and never the guarantee" is not substantiated by the results presented.

8. **Inconsistent results**: Some of the results presented in the paper are inconsistent. For example, in Section 3, the project each step method has a violation rate of 0.00, but the penalty λ=1 method has a violation rate of 1.00. How can these results be reconciled?

9. **Lack of discussion of limitations**: The paper does not discuss the limitations of the proposed approach. What are the potential drawbacks or challenges of using constraint-native models, and how might they be addressed?

10. **Unclear conclusions**: The conclusions of the paper are unclear and do not follow logically from the results presented. What are the main takeaways from the paper, and what are the implications for future research?

11. **Overclaiming**: The paper makes some overly broad claims, such as "the construction gives an exact guarantee... at a score cost that is zero or negative". These claims are not supported by the results presented and may be misleading.

12. **Lack of comparison to existing work**: The paper does not provide a clear comparison to existing work in the field. How does the proposed approach relate to other methods, and what are the advantages and disadvantages of each approach?

13. **Inadequate evaluation metrics**: The paper uses some evaluation metrics that may not be adequate for assessing the performance of the proposed approach. For example, the use of violation rate as a metric may not capture all aspects of the method's performance.

14. **Lack of transparency in experimental setup**: The experimental setup is not clearly described, making it difficult to reproduce the results. What are the exact parameters used in the experiments, and how were the results obtained?

15. **Inconsistent formatting**: The formatting of the paper is inconsistent, with different sections and tables using different notation and formatting. This makes it difficult to read and understand the paper.

## Author response (2026-12-27)
Accepted & applied to PAPER.md: abstract softened to "in these four synthetic
classes" (commensurability caveat added); ledger saturation reclassified as
negative/mis-sizing, cosine named a proxy not a task score; feasible oracle
defined (knows true v, same law); diffusion violation CIs noted (0/60 vs 60/60);
§5 conclusion scoped to guarantee-as-product.
Accepted, not yet done (OPEN-QUESTIONS): tuned-lambda sweep + augmented-Lagrangian/
Dykstra baselines (Q2/Q5), multi-seed CIs (Q7), real-stream ledger (Q1),
Rust verify re-derivation, mass-drift 2.17 normalisation reconciliation.
Rejected with reason: "violation defined by construction's own law is circular"
— the law is the declared product spec (floors/caps/reserve); penalty winning
regret by 0.031 while violating 40% is the guarantee-vs-score point, not spin.
"Euler strawman" — constrained Euler is the naive implementation a practitioner
writes first; retained as warning, RK4-projected row already present.
