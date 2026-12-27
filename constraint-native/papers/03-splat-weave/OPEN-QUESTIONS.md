# Open questions — 03 Splat weave (ranked, falsifiable)

Updated each iteration. Each: why it matters, smallest settling test sized
for a minimal agent, what it touches, status.

1. **Does mass + corrected t-minus survive a real scene?** Falsifiable:
   <0.3 dB at equal bytes on one Mip-NeRF 360 scene (gsplat, trained
   checkpoint, prune 75% by mass vs opacity, stream updates under a
   per-frame budget on a held-out camera path) abandons portability.
   Why: every number here is synthetic; additive rendering flatters mass.
   Smallest test: one scene, one checkpoint, CPU/GPU-slice render of
   200 frames, PSNR + tail. Touches: PAPER §7, crate pruning API.
   Status: open, designed in PAPER §7, data not yet run.
2. **Latency-capped weave: price of an age ceiling in dB.** Falsifiable:
   capping max held age at 20 frames costs >0.4 dB (i.e. all of t-minus).
   Why: mean-up/tail-down is the main deficit; buyers need the price list.
   Smallest test: add age-cap parameter to `experiments/weave/sim.py`,
   sweep {10,20,40,∞}, 3 seeds. Touches: weave lane, H3. Status: open.
3. **Scene-cut watchdog inside the weave at equal budget.** Falsifiable:
   watchdog recovers ≥80% of the −3.62 dB cut loss for ≤10% extra updates
   (lane 3 paid +34% renders standalone). Why: cut is the named killer.
   Smallest test: inject cut at T/2 in weave sim, token-bank reset on
   global error spike. Touches: tminus+weave lanes. Status: open.
4. **Certificate under budget: queue-age cap ⇒ error bound?** Falsifiable:
   max err ≤ δ/√2 + v_max·A_max holds empirically for age cap A_max.
   Why: snap's only weave value was the certificate, and budget broke it.
   Smallest test: snap lane with budgeted queue + age cap, measure max err
   vs bound across speeds. Touches: snap lane, paper 02 (snap-on-time).
   Status: open.
5. **E₈ / A₂ lattice VQ on SH coefficients — where the bytes are.**
   Falsifiable: lattice VQ beats scalar quantization by ≥0.2 dB at equal
   bytes on SH bands 1–3 of a real checkpoint. Why: origin saved 2.7% of
   record; SH is the mass of the record. Smallest test: offline quantize
   one checkpoint's SH, render held-out views. Touches: crate lattice,
   origin lane conclusion. Status: open.
6. **Correlated-offset chain error ∝L: does snapping origins correlate
   enough to matter at L=3?** Falsifiable: RMS chain error exponent
   >0.75 (vs √L=0.5) with snapped origins. Why: chains+snapping named
   dangerous combination. Smallest test: origin lane chain sim, snapped
   vs unsnapped offsets, fit exponent. Touches: origin+snap lanes.
   Status: open.
7. **(cross-topic, negative space) Is "countdown = predicted error energy
   in renderer units" the same law as paper 02's snap-on-time and paper
   04's proof-carrying decisions — i.e. is there one "budget in the units
   the system sums" theorem across the programme?** Falsifiable: exhibit a
   lane where the correctly-united score loses to a mis-united one at
   equal budget. Why: if true, papers 02/03/04 are one paper. Smallest
   test: re-derive sensor-geometry amplitude weighting as the σ→const
   special case on paper; check one prediction numerically.
   Touches: 02, 04, sensor-geometry. Status: open.
8. **(cross-topic, negative space) Conservation banking for agent fleets
   (paper 05/06): does a token bank with overflow force-spend beat
   fixed-rate checking for anytime-valid monitoring at equal total
   checks?** Falsifiable: no gain under bursty change, or gain only by
   breaking validity. Why: t-minus bank is the same mechanism pointed at
   perception/fleets; nobody has priced it there. Smallest test: simulate
   bursty mean-shift stream, e-process with banked vs fixed check times,
   equal checks, measure detection delay at fixed false-alarm.
   Touches: 05, 06, agent-perception. Status: open.
9. **Implicit-sort vs depth-sort conflict cost.** Falsifiable: origin
   implicit assignment costs >0.1 dB or >5% frame time in a real
   rasterizer with per-frame depth sort. Why: origin's +0.35 dB may be
   eaten by format friction. Smallest test: gsplat render with
   cluster-sorted vs depth-sorted order, time + PSNR. Touches: origin
   lane, crate codec. Status: open.
10. **Uniform-motion / low-budget losing regimes: where exactly is the
    t-minus break-even surface (burstiness × budget)?** Falsifiable:
    break-even is monotone in both. Why: deployers need the map, not two
    anecdotes. Smallest test: tminus lane sweep, 5×5 grid, 3 seeds.
    Touches: tminus lane, H5. Status: open.
