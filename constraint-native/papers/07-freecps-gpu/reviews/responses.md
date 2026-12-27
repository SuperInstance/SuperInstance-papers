# Author responses — iteration 1 (2026-12-27)

## Review 2 (cf-ask, llama-3.3-70b) — REJECT
- "Rotation may not preserve higher moments/nonlinear eigenvalue functions":
  REBUTTED. Unitary similarity preserves the spectrum exactly; all spectral
  observables are preserved pathwise. Clarification added to PAPER.md.
- "Wick formulas not justified / no proof of no-1/N": PARTLY CONCEDED on
  exposition, rebutted on substance — the enumeration is exact rational
  arithmetic over all words/pairings k≤8 (code + checksummed output in
  experiments/), and genus-expansion citations (Parraud, Collins–Nagatsu,
  arXiv:2510.22308) cover the general statement. Paper §2 now decomposes m₄.
- "Bias-vs-noise comparison misleading": REBUTTED — SEs are from the recorded
  I3 cells and measured sd·N; SNR arithmetic is in §2 with T≈3.5M derived.
- "Speedup attribution": CONCEDED in part — memory/launch effects not
  separated; paper attributes gap to QR+conjugations+draws jointly, not QR
  alone, and reports s/trial not GFLOP/s. Finer breakdown = open question.
Verdict stands as recorded; we disagree for the reasons above.

## Review 3 (ProArt qwen2.5-coder:7b) — REVISE
- "Extra w² term in E[m4]": REBUTTED — 2w² is the semicircle's own m₄
  (Catalan), 4a²w is the mixed term the reviewer asked for; both present.
  Limits a=0 / w=0 check against known values (added to PAPER.md).
- "z-scores unconvincing": CONCEDED as far as it goes — MC is validation of
  ensemble identity, not the proof; paper says so (§3). N≥32 cells are
  labelled consistent-but-uninformative.
- "Derivation missing": CONCEDED on exposition; §2 + exact_wick.py docstring
  carry the component-counting argument; a worked k=4 example is future work.
- "Benchmark resources": CONCEDED — device/dtype/trials/contention are in
  §4 and gpu outputs; power/clock not recorded. Noted as limitation.

## Review 1 (ProArt gemma2:2b; thor-ask timed out 280s empty) — REJECT
- "Non-sequitur / unproven distributional equality": REBUTTED — proof is two
  lines (unitary similarity + GUE invariance), in PAPER §2 and clarifications.
- "Wick enumeration not shown": CONCEDED exposition — code+output are the
  enumeration; worked k=4 example owed (open question, iteration 2).
- "SNR derivation missing": REBUTTED — §2 derives T=(sigma1 N/c)^2 with
  measured sigma1; reviewer saw claims summary, not full paper (method flaw
  in our review packet, noted: reviewers got claims, not PAPER.md).
- "Speedups limited samples": CONCEDED in part — single run per cell;
  repetitions with variance owed before external claim.
- "Simulation sd missing": REBUTTED — sds/SEs in mc_validate.out.json, z in §3.
