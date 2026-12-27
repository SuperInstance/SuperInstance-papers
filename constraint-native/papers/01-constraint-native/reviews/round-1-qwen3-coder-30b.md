# Review round 1 — Qwen3-Coder-30B-A3B-Instruct (Thor, llama.cpp :8001)

Date 2026-12-27. Adversarial prompt: structure verdict/fatal/major/minor/what-would-change-mind/2 open questions. Verbatim model output below.

**Verdict:** A technically sound but conceptually underdeveloped paper that fails to establish its central claims due to poor experimental design, unfair comparisons, and overgeneralization.

**Fatal flaws:**
1. The trajectory domain confound (Section 4) invalidates the core refusals signal claim in that domain, yet the authors refuse to correct it post-hoc, violating their own stated protocol.
2. The "construction wins" claim is entirely dependent on a specific violation charge (F2) that is not clearly justified or consistently applied across domains.
3. The proposal's falsification criteria (F1-F5) are not honestly applied — F2 is triggered but ignored, and F3 is partially triggered but not corrected.

**Major issues:**
1. **Unfair baselines**: The penalty λ tuning is inconsistent across domains (Section 3), with λ units differing by orders of magnitude (e.g., in decisions λ = value/weight ratio, while in trajectory λ = pull strength). This makes the comparison meaningless.
2. **Missing prior art**: The paper does not cite recent work on constraint-aware reinforcement learning (e.g., Duan et al., 2020; Wang et al., 2021) that directly addresses similar problems with construction-style enforcement.
3. **Overgeneralization**: The paper claims "construction is free where the problem is smooth and convex-ish" (Section 5) but provides no evidence for this beyond one domain (allocation), and the trajectory domain shows construction losing payoff.
4. **Claims not supported by experiment**: The refusals signal is claimed to be monotonic in two domains (Section 4) but is confounded in the third (trajectory), which is reported but not corrected (Section 4).
5. **Confounds**: The trajectory sweep confounds tightness with target distance (Section 4), making the refusal signal meaningless for that domain.

**Minor issues:**
1. The paper uses "refusal" and "violation" interchangeably, which is confusing (Section 1 vs Section 4).
2. The "feasible-adjusted payoff" is not clearly defined or motivated (Section 3).
3. The Rust example is not fully explained (Section 4).
4. The proposal summary (PROPOSAL.md) is not included in the draft, making it hard to verify the falsification criteria.

**What experiment would change your mind:**
A controlled experiment where the same penalty λ is used across all domains (with appropriate scaling), and the trajectory sweep is corrected to isolate tightness from target distance, with refusals tracked in a consistent way across domains.

**Open questions for future development:**
1. Can the refusals signal be made robust to confounding variables in trajectory control, by using a fixed target and varying only the feasible set size?
2. Does the construction-style approach scale to non-convex, high-dimensional problems where projection is intractable, and if so, what is the trade-off in terms of violation frequency?

**Falsification criteria check:**
- F1: Not triggered (penalty never achieves 0 violations with ≥ payoff) — but this is a false negative due to the confound.
- F2: Triggered at charge 0.1 in decisions but ignored — this violates the protocol.
- F3: Partially triggered (trajectory confound) — but not corrected post-hoc.
- F4: Not triggered — but the invariants are not rigorously tested.
- F5: Not triggered — but the trajectory confound is a failure of the protocol.

The authors have not honestly applied their own falsification criteria, particularly F2 and F3, which undermines the validity of their claims.
