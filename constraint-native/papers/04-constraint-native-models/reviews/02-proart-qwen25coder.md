# Adversarial review — qwen2.5-coder:7b via thor-ask --local on ProArt RTX 4050
Date 2026-12-27. Prompt: harsh review, numbered, ≤600 words, on PAPER.md draft (short form).

## Comments
### Weaknesses and Issues:

1. **Claim 1**: The paper's main claim is that "constraint-native models provide exact guarantees at a score cost that is zero or negative against the strongest penalty baseline." However, the experiments only show that penalty λ=1 nearly matches the score and never the guarantee. This claim is therefore weakened because it overstates the performance of constraint-native models.

2. **Claim 2**: The paper claims that "two honest negatives" were identified: projected RK4 beats Cayley on drift/accuracy here, and naive iterate-projection onto a nonconvex intersection is catastrophic. However, the details of these "negatives" are not thoroughly explained or analyzed. The effectiveness of projected RK4 is not convincingly demonstrated, and the catastrophic nature of naive iterate-projection is not clearly explained.

3. **Missing Baselines**: The paper does not provide sufficient baseline comparisons. For instance, it lacks comparisons with state-of-the-art constraint-free models or methods for solving similar problems. This makes it difficult to assess the true value and novelty of the proposed constraint-native models.

4. **Overclaims**: The paper overclaims the performance of its models. For example, it states that "penalty λ=1 nearly matches *score* in decision (regret 0.853 vs 0.884 — penalty even wins slightly)" and "penalty is the wrong tool for the guarantee." These claims lack concrete evidence and fail to address the limitations of penalty-based methods.

5. **Statistical Gaps**: The experiments conducted in the paper have significant statistical gaps. The number of trials and iterations used in some experiments (e.g., 100k turns, 60 trials for diffusion projection) may not be sufficient to draw robust conclusions. Additionally, the use of only 3 seeds for the unconstrained model in the Ledger section may not be enough to establish significance.

6. **Lack of Generalization**: The paper does not demonstrate the generalization capabilities of the proposed constraint-native models. It focuses primarily on a few specific scenarios without providing evidence of their performance on a broader range of problems.

7. **Inadequate Discussion of Limitations**: The paper lacks a thorough discussion of the limitations and potential drawbacks of the proposed models. It does not address how the models perform under varying conditions or when faced with more complex or dynamic environments.

8. **Inadequate Validation**: The paper does not provide sufficient validation of the models. It lacks detailed analysis of the underlying mechanisms and the reasons why the models perform as they do. For example, the paper does not explain why projected RK4 performs better than Cayley in this context, nor does it provide a detailed analysis of the nonconvex intersection problem.

### Summary:
The paper is weak due to overclaims, missing baselines, statistical gaps, and inadequate generalization. It fails to provide robust evidence for the superiority of constraint-native models and lacks a thorough analysis of their limitations and potential drawbacks.
[thor-ask: qwen2.5-coder:7b @ 127.0.0.1, eval 609 tok]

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
