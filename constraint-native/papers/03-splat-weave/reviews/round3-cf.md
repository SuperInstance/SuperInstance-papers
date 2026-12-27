# Round 3 — Cloudflare Workers AI (llama-3.3-70b via cf-ask, fleet-brain)

2026-12-27. Verbatim output below (raw: round3-cf-raw.txt).

The paper presents a dynamic splat pipeline with four mechanisms woven together, demonstrating a 2.37 dB improvement over the baseline in synthetic 2D scenes. However, upon closer inspection, several weaknesses and confounds are evident.

Firstly, the near-additivity claim is based on the sum of minus-one losses, which may not accurately represent the interactions between the mechanisms. The ablation study shows that removing the mass-budget pruning mechanism results in a significant drop in performance (-1.62 dB), while removing the other mechanisms has a relatively minor impact. This suggests that the mass-budget pruning mechanism is the primary contributor to the improvement, and the other mechanisms may be redundant or even detrimental.

Secondly, the equal-budget fairness is compromised by the fact that the full weave pipeline has a higher update allowance (19530-19800) compared to the baseline (90/frame). This discrepancy may contribute to the improved performance of the full weave pipeline. A more rigorous evaluation would involve controlling for the update allowance across all variants.

Thirdly, the statistical rigor of the evaluation is limited by the small number of seeds (3) and the short bursty frame sequence (T=220). This may not be sufficient to capture the variability and robustness of the pipeline. Additionally, the evaluation metrics (PSNR and mean age) may not be comprehensive enough to capture the nuances of the pipeline's performance.

Fourthly, the portability of the pipeline to real scenes is uncertain, as the authors themselves admit that the magnitudes are not portable. The proposed real-scene test using Mip-NeRF360+gsplat is a good step, but the pre-registered thresholds (0.5/0.3 dB) seem arbitrary and may not be sufficiently rigorous.

Lastly, the conservation pruning experiment shows a significant improvement (+2.77 dB) when keeping 50% of the splats, but this comes at the cost of increased computational overhead. The origin-relative position storage mechanism saves ~1.0B/splat, but this is only 2.7% of the total storage.

Verdict: Revise.

The single experiment that would most change my mind is a comprehensive evaluation of the pipeline on real scenes, using a diverse set of datasets and metrics, with a focus on robustness and generalizability. Specifically, I would like to see an evaluation of the pipeline on a dataset with varying levels of occlusion, camera motion, and scene complexity, using metrics such as PSNR, SSIM, and visual information fidelity (VIF). This would help to establish the pipeline's portability and robustness in real-world scenarios.
