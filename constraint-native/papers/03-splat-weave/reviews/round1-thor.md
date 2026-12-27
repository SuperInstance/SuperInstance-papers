# Round 1 — Thor local model (qwen3-coder:latest via thor-ask, ProArt→Thor)

2026-12-27. Adversarial prompt: weakest claims/confounds/fairness/rigor/portability, verdict + settling experiment. Verbatim output below (raw: round1-thor-raw.txt).

**Peer Review: Adversarial Critique**

**Weakest Claims:**
- "Near-additivity" of ablation losses: The claim that minus-one losses sum exactly to full gain is **statistically implausible** given the non-linear interactions in a dynamic splatting system with 19,000+ updates/frame. With 3 seeds and 90/frame budget, variance across runs should be substantial—yet no error bars or standard deviations are reported. **Quantitative evidence**: If each loss component has ±0.2dB variance, summing them should yield ±0.6dB error, not the near-zero residual claimed.

- **"Snap-triggered update eligibility"** is tested only with **delta=0.008**—a very small threshold—yet the system still uses 19,000+ updates/frame. **Confounding**: The update frequency is 2x that of baseline, making direct comparison invalid unless equal-budget fairness is enforced. No equivalent update rate baseline is provided, and “equal storage” does not equate to “equal compute.”

**Confounds:**
- **Update budget equivalence** is not enforced—baseline gets 90/frame, but full system gets ~19,500 updates. The headline 2400→1800 splat reduction is **inflated by update inefficiency** in the baseline. The actual performance gain is likely much smaller than 2.37dB if budgets were properly balanced.

- **Synthetic 2D scenes with CPU Numpy** lack real-world portability: **No GPU, no camera motion, no real-world occlusion**. The 9900B storage metric is **inflated by synthetic simplicity**—a 100x larger scene would not fit the same storage scheme, and the system would fail.

**Equal-Budget Fairness:**
- The system is **not tested under equal update budget**, despite claiming equal update allowance. The baseline uses 90/frame; actual system uses 19,500/frame. To be fair, the baseline must be **re-run with 19,500/frame updates**, or both must be **tested with fixed update count**.

**Statistical Rigor:**
- No p-values or statistical significance tests. The “-0.00 dB” claim for snap is statistically meaningless—**no confidence intervals or variance estimates**. For a small effect like 0.00 dB, sample size must be at least **1000 runs** to detect, not 3 seeds.

**Portability:**
- **Zero real-world validation**. The proposed Mip-NeRF360 test is **post-hoc and not part of the original experiment**—not even a controlled test. The authors’ admission that “magnitudes not portable” is a **red flag** for any synthetic work claiming generalizability.

**Verdict: Revisions required.**

**Single Experiment That Would Change My Mind:**
- Run the full system and baseline with **equal update budgets (e.g., 10,000 updates/frame)**, **3 seeds**, and report **p-values** for dB gains, with **error bars**. This would **validate true performance gain** and ensure **no confounding from update rate**.

**Bottom Line:**
Not ready for acceptance due to **statistical and methodological flaws**, but with **revisions** (especially equal-budget testing and statistical validation), it could become a strong contribution.

**Verdict: Revise**.
[thor-ask: qwen3-coder:latest @ 192.168.0.78, eval 746 tok]
