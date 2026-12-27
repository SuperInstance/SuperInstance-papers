# Splat weave: mass budget, error countdown, origin frames, and snap in one dynamic Gaussian-splat pipeline

*Paper 03, Constraint-Native Papers programme. Synthetic scenes throughout —
mechanism proof, not product proof. Every number below is re-derived by
`experiments/run_all.sh` (seeded, checksummed); no number is copied from a
prior report. Crate: `splat-lattice` 0.2.1 (crates.io, MIT).
Near-miss routing: if this isn't it, paper 02 (snap-on-time) for event
timing, paper 01 for the budget frame.*

## Abstract
Four mechanisms attack four different error terms in a dynamic Gaussian
splat pipeline: conservation mass-budget pruning decides *which splats
exist*, origin-relative storage buys *position precision per byte*,
snap-triggering decides *update eligibility*, and error-weighted t-minus
scheduling decides *update priority* under a per-frame budget. Woven into
one pipeline at equal bytes (9,900 B storage, every variant) and equal
update allowance (90/frame), they compose near-additively: **21.16 dB vs
18.79 dB** for opacity+global+round-robin (**+2.37 dB**), and minus-one
ablation losses sum to the full gain. Mass carries most of it (−1.62 dB
when removed), t-minus −0.40, origin −0.35, snap −0.00. The price is
tail: mean held age 15.7 vs 9.2 frames, max position error 0.505 vs
0.408, and snap's δ/√2 worst-case certificate does not survive a hard
update budget. One mechanism finding fell out: the t-minus countdown must
count predicted error energy in renderer units, (amp·σ)²(1−exp(−d²/4σ²));
the constant-σ score amp²(…) loses to FIFO when σ varies.

## 1. Deficits first
1. **Mean up, tail down.** Full weave max error 0.505 vs baseline 0.408,
   p99.9 error 0.116 vs 0.085, mean age 15.7 vs 9.2 frames (~262 vs
   153 ms at 60 fps), max age 81 vs 20 frames. Every dB above mass-only
   is bought with age.
2. **The snap certificate does not survive weaving.** Standalone, snap
   gives max error = δ/√2 exactly, speed- and budget-independent
   (unbudgeted). Under a hard update budget crossed splats queue; the
   bound was a property of unbudgeted snap. Serving every crossing, or
   capping queue age and paying the watchdog price, are the only ways
   back (OPEN-QUESTIONS #4).
3. **Snap = 0.00 dB in the weave.** Fully redundant with t-minus scoring
   for mean quality; it remains as zero-state candidate generation. A
   mass + t-minus two-component pipeline keeps ~85% of the gain with no
   format constraints (no implicit-sort, no lattice).
4. **Mass magnitude is regime-made.** Additive peak-amplitude rendering
   makes splat energy ∝ opacity·σ², exactly what mass ranks. Direction
   is corroborated by the alpha-compositing lane (+2.77 dB at 50% kept);
   1.62 dB is not portable to real scenes.
5. **Origin is small and bounded** (+0.35 dB here; ~1.0 B/splat position
   saving is 22% of position bytes but 2.7% of a 36.5 B record) and
   imposes implicit-sorted storage, which fights depth-sort order.
6. **Inherited failure modes, untested in the weave:** scene cut
   (−3.62 dB post-cut vs fixed clock, t-minus lane), sensor noise
   σ≳δ/10 budget blow-up (snap lane), correlated-offset origin-chain
   error ∝L (origin lane), uniform motion (zero t-minus gain), low
   budget (t-minus loses, −0.56 dB at R=20). No occlusion, camera
   motion, SH/attribute coding, entropy coding, or real scenes anywhere.

## 2. Prior art and negative space
3DGS (Kerbl et al. 2023, ACM TOG, doi:10.1145/3592433) establishes the
representation; storage uncompressed, density control heuristic.
LightGaussian (Fan et al. 2024, arXiv:2311.17245) and the compression
survey (Bagdasarian et al. 2025, arXiv:2407.09510) establish pruning /
quantization / entropy coding for *static* rate–distortion at real-scene
scale; progressive variants (PRoGS contribution ordering; 4DGCPro
hierarchical streaming, arXiv:2509.17513) order transmission by
contribution. Deadline scheduling is classical in real-time systems.
Nobody asks: do the four budget axes (existence, precision, eligibility,
priority) compose at equal bytes *and* equal updates, what does
composition cost in tail error and latency, and does a worst-case
certificate survive the budget? That intersection is this paper.

## 3. Mechanisms
- **Mass budget.** Rank splats by mass = opacity × projected area
  (∝ opacity·σ² in 2D); prune to a conserved mass budget rather than a
  count/opacity threshold. Pruning is also what makes the byte budget
  feasible at all: keep-all at 9,900 B is impossible under a 4 B payload
  floor × 2,400 splats.
- **Origin frames.** Positions stored relative to one of 16 implicit
  origins (~112 splats/origin, offset range 0.25, 12 B/origin overhead
  charged against position bits): quantization step 0.00525 vs global
  0.01562 at equal bytes. Explicit per-splat cluster ids erase the gain;
  implicit sorted assignment is required.
- **Snap.** A splat becomes update-eligible when its true position
  crosses a δ=0.008 lattice cell (hybrid: exact value sent). Standalone
  certificate: max error δ/√2 exactly (square-lattice covering radius),
  while periodic updating's max error grows unboundedly (28× the bound
  at 30× speed). Standalone mean cost −0.1…−1.0 dB at equal update
  budget, −9.2 dB for fast movers; noise blow-up from σ≈δ/10, budget
  doubles by σ=δ/4; confirm-2 on consecutive *changed* frames is the
  budget fix. Covariance snapping is pure loss.
- **Error countdown (t-minus).** Each splat's score is predicted error
  energy if not updated, (amp·σ)²(1−exp(−d²/4σ²)) for displacement d —
  the MSE of a displaced Gaussian is ∝ amp²σ²(1−exp(−d²/4σ²)). A
  conservation token bank (cap 3u, overflow force-spend) lets quiet
  frames bank budget for bursts. Raw-displacement countdown loses to
  round-robin everywhere; amp² (constant-σ derivation) loses to FIFO by
  0.66 dB when σ varies — bright small splats over-served; restoring σ²
  flips t-minus to +0.40 dB over FIFO. **General form: the countdown
  must count predicted error energy in the units the renderer sums;
  every factor the scene holds constant is a factor the score can
  silently drop.** Banking adds +0.04…0.09 dB once the score is right,
  ~nothing before.

## 4. Lane results (synthetic, seeded, CPU numpy)
- **Mass / conservation pruning** (8,000 splats, alpha compositing):
  keep 50% by mass 31.92 dB vs 29.15 by opacity (**+2.77 dB**); keep
  25%: **+3.32 dB**. Deadband culls 16% at 44.7 dB. A₂ Eisenstein
  quantization: 3.77% MSE (0.167 dB) at equal density, theory-confirmed.
- **Origin** (8,192 splats, 64 clusters, exact compositing): ~1.0 B/splat
  saved at equal step; optimum 50–128 splats/origin (164 origins best
  clustered; 1,193 origins worse than global). Chain error √L for random
  offsets, ∝L for correlated offsets — snapping correlates quantization
  error, so chains + snapping is the dangerous combination; tree depth
  limits + re-anchoring required. LOD truncation: 0.89 B/splat position
  → **25.6 dB vs flat global 14.0 dB**, but position-only LOD barely
  moves total bytes unless count/attributes also LOD.
- **Snap** (220 anisotropic splats, dynamic): §3. Certificate exact,
  mean PSNR negative at equal budget in every regime tested.
- **T-minus** (120 splats, 400 frames): bursty motion, equal renders:
  +1.45 dB at R=40, +3.17 dB at R=80; −0.56 dB at R=20; exactly zero
  under uniform motion; mean age 14.3 vs 4.5 frames at R=40.
  Error-weighted countdown +0.47…0.75 dB over round-robin across splats.
  **Scene cut is the killer: −3.62 dB post-cut vs fixed clock**; watchdog
  fix costs +34% renders. Correlated change breaks t-minus; iid
  prediction noise mostly averages out.

## 5. The weave (headline experiment)
2,400 2D additive splats (σ lognormal median 0.02, amp=0.4·opacity, 70%
clustered), keep 1,800 (75%), 64×64 render, T=220 bursty frames, 3 seeds.
Equal bytes: 9,900 B storage every variant. Equal update allowance:
90/frame for every variant (19,800 total allowance over T=220); actual
total spend 19,530–19,800 (full spends 1.4% *less* than baseline — bank
unspent at horizon end; no variant exceeds allowance). PSNR pooled MSE,
data range 3.0. Per-seed PSNR sd ≤0.17 dB in every variant (full sd
0.05, baseline sd 0.17); ordering held on all 3 seeds. Near-additivity
holds per seed, not just in the mean: sum of minus-one losses vs
full−baseline gain = 2.60 vs 2.48, 2.27 vs 2.24, 2.23 vs 2.38 dB
(residual ≤0.15 dB/seed). Three seeds is thin — sd and per-seed values
are in `experiments/weave/results.json`; widening to ≥10 seeds is
OPEN-QUESTIONS-adjacent cheap CPU work, not yet done.

| variant | PSNR | Δ vs full | updates | mean age (f) | max age | max err | p99.9 err |
|---|---|---|---|---|---|---|---|
| **full weave** | **21.16** | — | 19,530 | 15.7 | 81 | 0.505 | 0.116 |
| −mass (opacity) | 19.54 | −1.62 | 19,530 | 15.4 | 40 | 0.509 | 0.111 |
| −origin (global) | 20.81 | −0.35 | 19,594 | 16.3 | 97 | 0.495 | 0.121 |
| −snap (all eligible) | 21.16 | −0.00 | 19,554 | 17.3 | 85 | 0.506 | 0.117 |
| −tminus (snap-FIFO) | 20.76 | −0.40 | 19,705 | 11.8 | 41 | 0.387 | 0.072 |
| mass-only | 20.29 | −0.87 | 19,800 | 9.2 | 20 | 0.404 | 0.086 |
| baseline (opacity+global+RR) | 18.79 | −2.37 | 19,800 | 9.2 | 20 | 0.408 | 0.085 |

Minus-one losses sum to 2.37 dB = full−baseline: near-additivity.
Composition order: mass (1.62) ≫ t-minus (0.40) ≈ origin (0.35) ≫ snap
(0.00). −tminus (FIFO under snap gate) is the tail-optimal budgeted
variant. Static ceiling (seed 1, t=0): mass+exact 25.0 dB; dynamic
staleness costs full ~3.9 dB — scheduling is where the remaining error
lives. At 50% kept (pilot) the pruning floor swamped all other
components (±0.15 dB): component visibility is regime-dependent.

## 6. Falsification criteria (stated in PROPOSAL.md, checked)
H1 composition ≥1.5 dB and near-additivity ±0.5 dB: **held** (+2.37,
sum exact). H2 ordering mass≫t-minus≈origin≫snap≈0: **held**. H3 tail
price + certificate loss: **held**. H4 (amp·σ)² > amp²/FIFO: **held**
(amp² −0.66 dB vs FIFO in pilot; corrected +0.40). H5 scene-cut/uniform/
low-budget losses: **held** in lanes. Portability beyond synthetic
scenes: **untested** — §7 is the settling test; <0.3 dB there abandons
the portability claim, keeping mechanism findings only.

## 7. The real-scene test that would settle it (designed, not yet run)
One Mip-NeRF 360 scene (e.g. bonsai) + one Tanks&Temples scene, gsplat,
published checkpoints (no training). Arms at equal total bytes and equal
updates/frame on a held-out camera path (200 frames, bursty angular
velocity profile + one injected scene cut): (a) opacity prune 75% +
global int16 positions + round-robin updates; (b) mass prune +
origin-relative (implicit cluster sort) + snap gate + (amp·σ)² countdown
+ token bank; (c) mass + t-minus only (the 85% pipeline); (d) LightGaussian-
style significance prune as the strong boring baseline. Metrics: PSNR/
SSIM/LPIPS mean, p99.9 per-pixel error, mean/max held age in ms, bytes
audited from the actual bitstream (entropy coding on, same codec all
arms). Pre-registered thresholds: weave−baseline ≥0.5 dB mean with tail
no worse than 1.5× baseline max age ⇒ portability holds; <0.3 dB ⇒
narrow to synthetic mechanism claim. GPU slice: rendering only, minutes
per arm; coordinate with fleet loops, cap concurrency.

## 8. Process record
Proposal first (PROPOSAL.md, hypotheses + falsification before results
were re-derived in this package). Lane sims were carried into
`experiments/` and re-run end-to-end for this paper; checksums in
`experiments/SHA256SUMS.*`. Adversarial reviews from three different
models/seats are in `reviews/` with author responses; open questions,
ranked and falsifiable, in `OPEN-QUESTIONS.md` (updated each iteration).
Licence: paper CC-BY-4.0, code MIT.

## References
- Kerbl, Kopanas, Leimkühler, Drettakis 2023. 3D Gaussian Splatting for
  Real-Time Radiance Field Rendering. ACM TOG 42(4). doi:10.1145/3592433
- Fan et al. 2024. LightGaussian. NeurIPS 37. arXiv:2311.17245
- Bagdasarian et al. 2025. 3DGS.zip: A survey on 3D Gaussian Splatting
  compression methods. Computer Graphics Forum. arXiv:2407.09510
- 4DGCPro 2025. Hierarchical 4D Gaussian compression for progressive
  volumetric video streaming. arXiv:2509.17513
- PRoGS: Progressive Rendering of Gaussian Splats (contribution ordering).
- Crate: splat-lattice 0.2.1, crates.io/crates/splat-lattice (MIT).
