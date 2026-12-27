# Review 2 — thor-ask (Thor qwen3-coder), 2026-12-27

Verbatim output:

[thor-ask: qwen3-coder:latest @ 192.168.0.78, eval 633 tok]
**Verdict:** Reject

**1. Strongest Objections:**

- **Claim overreach:** Authors claim "progressive disclosure works only with assembly recipes," but experiments show 9B+recipe still achieves 8.66 vs 8.80 Qwen4+recipe, suggesting recipe is *not* the only factor. Evidence: Compare Qwen4+recipe vs Qwen4+contract alone (if available) to isolate recipe’s unique contribution.

- **Overfitting to prompt catalog:** The 24-brick prompt is insufficient for generalization (781-part library), yet model performance is largely evaluated on this same prompt set. Evidence: Cross-validate results on held-out 15-brick prompts from a different catalog.

- **No proper baseline control for "minimal agent" claim:** Authors assert that Qwen3-0.6B fails without assembly recipes, but don’t compare against human or even simpler rule-based baselines that could also succeed with recipe guidance. Evidence: Run task with a simple TF-IDF + top-K prompt selection (not just recipe retrieval).

- **REJECTED scorer is too narrow and not robustly tuned:** The REJECTED score is a binary filter, which fails in blind test cases (2/15 false-withholds), and the threshold is optimized on paraphrased samples (not true test cases). Evidence: Retrain the REJECTED filter on real blind test cases and re-evaluate performance.

- **Self-directed disclosure not truly tested:** Authors claim self-directed disclosure anchors agents, but the “pick-then-fetch” setup still relies on the same deterministic recipe system — the “self” is merely selecting from a pre-defined set. Evidence: Run a true self-directed task with no recipe, only a sparse instruction and prompt catalog, with a multi-step agent that must discover its own assembly path.

**2. Internally Inconsistent Numbers:**

- 8.00 for "all tiers" vs. 8.66 for 9B + recipe — this implies that 8.00 is a lower bound, but it should be the same number if the “all tiers” includes the same recipe-based setup. This inconsistency suggests the authors are reporting results under different conditions without clear labeling.

**3. Experiment Authors Clearly Should Have Run:**

- A **multi-step agent test** where the agent must discover, select, and execute an assembly from scratch (i.e., without a recipe or prompt catalog, just minimal instruction). This would decisively test whether progressive disclosure is necessary for agent anchoring or if it’s just a lucky artifact of the setup. Without this, the conclusion that “minimal agents require assembly recipes” is not demonstrated, only assumed.

--- 

**Conclusion:** This paper makes bold claims about the necessity of assembly recipes for minimal agents, but lacks empirical support, suffers from severe overfitting, and provides no real test of true self-directed discovery. The setup is too contrived, the results too dependent on specific prompts and thresholds, and the core thesis is undermined by a lack of rigorous control and replication.
