# Review 3 — thor-ask --local (ProArt qwen2.5-coder:7b), 2026-12-27

Substituted after ProArt claude -p hit weekly limit (resets 2027-01-01) and zcode reported insufficient balance. Verbatim output:

[thor-ask: qwen2.5-coder:7b @ 127.0.0.1, eval 557 tok]
### Verdict: Narrow Claim

### Strongest Objections:
1. **Overfitting and Generalization**: The paper demonstrates strong performance on the 9B+recipe and Qwen4+recipe models on the held-out test set, but it does not provide evidence that this generalizes to other unseen data or other types of tasks. Evidence would be strong if the models achieved comparable performance on a diverse range of tasks or datasets.

2. **Lack of Generalization Across Model Sizes**: The paper compares 0.6B, 9B, and 43B models but does not provide evidence that the architecture and training process generalize well beyond these specific model sizes. Evidence would be strong if the models achieved comparable performance on smaller or larger model sizes, or if there is a clear theoretical justification for why the architecture should generalize well.

3. **Confounding Factors in the Contract Tier**: The paper mentions that the contract tier is confounded, with 8/24 missing CONTRACT.md files. This confounding factor could significantly affect the results and the validity of the findings. Evidence would be strong if the authors provide a detailed analysis of how this confounding factor affects the results, or if they re-run the experiment with a more robust contract tier.

4. **Threshold Tuning and Paraphrase Scorer**: The paper mentions that the REJECTED scorer is tuned on paraphrases and that the threshold is tuned on the 24-brick catalog. This could introduce bias into the results. Evidence would be strong if the authors provide a detailed analysis of how these factors affect the results, or if they re-run the experiment with a more robust threshold tuning process.

5. **Task Author = System Author**: The paper mentions that the task author is the same as the system author, which could introduce bias into the results. Evidence would be strong if the authors provide a detailed analysis of how this bias affects the results, or if they re-run the experiment with a different set of tasks or system authors.

### Inconsistencies:
1. **Narrow Claim vs. Results**: The thesis states that progressive disclosure works only with assembly recipes, but the results show that PARTS alone, contracts, and near-miss catalog fields also performed well. This creates a significant inconsistency between the thesis and the results.

### Experiment:
The authors should have run a more comprehensive set of experiments to evaluate the generalization of their models. Specifically, they should have tested their models on a diverse range of tasks and datasets, and they should have evaluated the performance of their models on smaller or larger model sizes. They should also have re-run the experiment with a more robust contract tier, a more robust threshold tuning process, and a different set of tasks or system authors.
