# Review 2 — Thor qwen3-coder:latest (ollama), 2026-12-27

Condensed draft (abstract+results) reviewed. Verdict: Revise.

**Major Issues**

1. **Misinterpretation of e-BH validity**: The paper claims e-BH is "too conservative" to power at given settings, but this is a mischaracterization. The e-BH procedure is valid by construction under the null, and the observed 0.001 false discovery rate at q=0.10 confirms this. The paper fails to explain why the conservative nature of e-BH (which is its strength) is problematic for the claim of "power" — the procedure should be conservative, not liberal. The negative result (0.25× discoveries) is not a bug but a feature of the method being correctly applied.

2. **Baseline unfairness in fleet simulation**: The fleet baseline comparison is deeply unfair. The "naive trailing-200 window test" is compared to an e-process that is explicitly designed to be more powerful (plug-in Kelly λ, shrinkage, etc.). The e-process is not just a monitor but a *designed* statistical procedure with optimized parameters. The comparison should be to a *fair* baseline, such as a Bonferroni-adjusted version of the naive test, or at least acknowledge that the e-process is not competing against a baseline with the same level of optimization.

3. **Invalid use of power as a metric**: The paper reports "power" in terms of median stop time, which is misleading. Power should be defined as the probability of detecting a true effect given a fixed sample size or stopping rule. The median stop time is a proxy for efficiency, not power. This misuses the term and confuses the reader about what the method actually achieves.

4. **False claim of "proof-carrying alerts"**: The paper states that "the wealth path is the audit artefact" and that "a third party recomputes W and checks the crossing without trusting the monitor." This is not true unless the λ rule is public and known, and even then, without a hash of the outcome log, there is no way to verify that the wealth path was computed correctly. The claim of "proof-carrying" is misleading and unverified.

5. **Statistical error in e-BH vs Holm interpretation**: The paper claims that e-BH finds fewer discoveries than Holm under weak-many signal, which is the *opposite* of what the brief claimed. This is a clear contradiction. The brief said e-BH would find 2–10× more discoveries, but the actual data shows it finds fewer. This is a fundamental error in interpretation and reporting.

---

**Minor Issues**

6. **Inconsistent use of confidence sequence width**: The paper reports confidence sequence width as 0.102 for betting inversion and 0.062 for fixed-n CI, but fails to clarify that the betting sequence is *not* a confidence interval — it is a *validity* sequence. The width comparison is misleading and not properly contextualized.

7. **Unjustified claim of "price of anytime validity"**: The paper claims that anytime validity costs ≈1.65× width, but this is only true for a specific CS and not a general rule. The claim is overstated and lacks justification.

8. **Lack of sensitivity analysis for λ rule**: The paper states that λ-rule choice moves median stop by ±50%, but this is not sufficiently explored. The sensitivity of the monitoring procedure to λ selection should be more thoroughly analyzed.

9. **Misleading use of "brief" claims**: The paper refers to "brief claims" that were re-derived, but this is misleading. The claims in the brief are not just "brief" — they are critical to the paper's argument and should be either fully supported or acknowledged as speculative.

---

**Verdict: Revise**

This paper contains several major statistical and interpretive flaws, particularly in its handling of e-B