# Author responses — rounds 1–3 (2026-12-27)

All three reviewers (qwen3-coder/Thor, qwen2.5-coder:7b/ProArt-local,
llama-3.3-70b/Cloudflare) returned **Revise**. Convergent points and
responses:

1. **"Update budget not equal: 19,530 vs 90/frame" (all three).**
   Reviewer misread caused by our summary's ambiguity, now fixed in
   PAPER §5: allowance is 90/frame × 220 frames = 19,800 total for
   *every* variant; actual total spend 19,530–19,800, full weave spends
   1.4% *less* than baseline. Equal-budget fairness stands; wording was
   the bug. No re-run needed — spend is in results.json.
2. **Near-additivity "statistically implausible / no error bars"
   (all three).** Accepted in part. Added per-seed sd (≤0.17 dB;
   full 0.05) and per-seed additivity residuals (≤0.15 dB) to §5.
   The claim is now "near-additive within seed noise in this regime",
   not exact. Three seeds remains thin; ≥10-seed widening logged as
   cheap open work. Reviewer 1's ±0.6 dB propagation assumed ±0.2 dB
   independent component variance; measured component sd is smaller
   and seeds are paired across variants, so residuals are smaller.
3. **Snap −0.00 dB meaningless without CI (R1).** −snap vs full per
   seed: −0.03, +0.02, 0.00 dB — tied within noise on every seed.
   Claim restated as redundancy within noise, which is the finding.
4. **Portability / no real scenes (all three).** Conceded, already
   deficit #4/#6 and §7. Thresholds 0.5/0.3 dB (R3: "arbitrary") are
   pre-registered decision thresholds, stated before data — arbitrariness
   declared in advance beats post-hoc rationalization; they are sized
   to the synthetic t-minus+origin terms that must survive.
5. **Mass dominates; others "redundant or detrimental" (R3).** Half
   conceded in the paper itself: mass+t-minus keeps ~85%, snap is
   redundant for mean, origin is small/bounded. T-minus +0.40 and
   origin +0.35 exceed seed sd (0.15/0.08) and hold per-seed ordering,
   so "detrimental" is not supported; "small" is.
6. **Metrics beyond PSNR/age (R3).** Accepted for §7 (SSIM/LPIPS,
   p99.9 error, age in ms added). Synthetic lanes keep PSNR+tail.
7. **Single settling experiment:** R1/R2 asked for equal-budget +
   statistics (done, point 1–2); R3 asked for real scenes (§7,
   designed, not run — GPU/data slice still owed). That remains the
   paper's largest deficit and OPEN-QUESTIONS #1.

Changes made this iteration: §5 budget wording, sd + per-seed
additivity, seed-count honesty. No numbers changed; all re-derived by
`experiments/run_all.sh`.
