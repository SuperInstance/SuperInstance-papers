# Review 1 — cf-ask (Workers AI llama-3.3-70b), 2026-12-27

Brief: adversarial review of condensed paper summary (incl. authors' stated deficits — see response on independence). Verbatim output:

(1) Reject

(2) The 5 strongest objections, each with what evidence would settle it, are:
* **Lack of variance in results**: The authors only ran a single greedy run per cell, which does not provide any information about the reliability or robustness of the results. Evidence that would settle this: Running multiple iterations of the experiment with different random seeds and reporting the mean and standard deviation of the results.
* **Narrow scorer**: The scorer only credits naming and order, but not wiring semantics or working code, which may not accurately reflect the agent's performance. Evidence that would settle this: Using a more comprehensive scorer that evaluates the agent's performance based on multiple aspects, such as functionality, efficiency, and correctness.
* **Limited catalog**: The 24-brick catalog used in the experiment is not representative of the full 781-part library, which may limit the generalizability of the results. Evidence that would settle this: Running the experiment with a larger and more diverse catalog that covers a significant portion of the 781-part library.
* **Confounding variables**: The contract tier is confounded with the presence or absence of CONTRACT.md files, which may affect the results. Evidence that would settle this: Controlling for the presence or absence of CONTRACT.md files and reporting the results separately for each condition.
* **Lack of independence**: The task author is the same as the system author, which may introduce bias into the experiment. Evidence that would settle this: Having an independent task author or using a task authoring process that minimizes bias.

(3) The number that looks internally inconsistent is the REJECT threshold of 0.12, which resulted in false-withholds of 2/15 correct scores (0.0945/0.1116 vs no-match max 0.0926). This suggests that the threshold may be too low, and a more appropriate threshold may be needed to accurately distinguish between correct and incorrect scores.

(4) One experiment the authors clearly should have run is a **ablation study** to investigate the contribution of each tier (PARTS, contracts, and assembly recipes) to the agent's performance. This would involve running the experiment with each tier individually and in combination, and reporting the results to determine which tier has the most significant impact on the agent's performance. For example, the authors could run the experiment with only the PARTS tier, only the contracts tier, and only the assembly recipes tier, and compare the results to determine which tier is most essential for the agent's success.
