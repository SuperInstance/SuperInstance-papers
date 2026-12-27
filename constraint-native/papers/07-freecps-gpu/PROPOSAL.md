# Proposal — freecps on GPU incl. the I4 negative

*Chronology, honestly:* the exact finite-N derivation (§Hypothesis) was done
first, in the same session, before the MC and GPU arms were run. The
falsification criteria below were stated before those arms and before the
reviews; they are not retro-fitted to MC/GPU outcomes. The prior recorded
Thor sweep (rounds 1–16) predates this proposal and is treated as prior data.

## Question
freecps E10 cross-validates free-probability theory (Bernoulli(a) ⊞
semicircle(w) moments) against finite-N Monte Carlo:
H = U·diag(±a)·U* + V·GUE(w)·V*, U,V Haar, moments m_k = (1/N)tr H^k, k≤6.
Three named invariants are on record (thor-gpu-math results + docs):
- **I2** (design point): a=1, w=0.2, N=512, T=64 — mean moments within
  max rel. error 3e-3 of theory [0,1.2,0,1.88,0,3.44]. Recorded: PASS
  (1.11e-4 round 1; 5.38e-4 round 16).
- **I3**: standard error of the mean ∝ T^-1/2 (log-log slope in [-0.55,-0.45]
  for k=2..6). Recorded: PASS round 1 at N=256/512; later rounds straddle
  the band (round 16 N=256 slopes to -0.563, pass flag false) — the band is
  tight relative to slope-estimator variance at R=16–32 seeds.
- **I4**: bias (mean − theory) ∝ N⁻¹, successive-N ratios ≈ 2.
  Recorded: NOT demonstrated; biases ~1e-4, sign-flipping, ratios nowhere
  near 2 (rounds 1–15).
Is I4 a math error, a precision limit, or a scale/budget problem? And is the
GPU Haar-QR cost (57% of trial time at N=256, 49% at N=512, 27% at N=4096;
67–116 effective GFLOP/s at 93N³/trial on Thor) intrinsic to the computation?

## Prior art
- Voiculescu free probability; asymptotic freeness of unitarily invariant
  ensembles — gives the N→∞ moments, says nothing about the finite-N rate
  for this specific ensemble.
- Genus / 1/N² expansions for GUE and Haar observables (’t Hooft; Brézin et
  al.; Parraud's asymptotic expansion in powers of 1/N² for expected traces
  of GUE polynomials; Collins–Nagatsu multi-trace expansions; 2025
  ribbon-graph corrections: GOE has a 1/N term, GUE's first correction is
  1/N²). This predicts I4's exponent is wrong for a unitary (not orthogonal)
  ensemble — but the mixed deterministic-plus-GUE case with a two-point
  spectrum still needs its coefficients computed, which nobody in the
  programme had done.
- Mezzadri (2007), Haar generation via QR + phase fix — the pipeline's recipe.
- Marcus–Spielman–Srivastava finite free convolution: expected characteristic
  polynomial under Haar conjugation, exact at finite N — the polynomial-level
  analogue; moments of a GUE-perturbed matrix are not its object.
- GPU QR literature: batched Householder QR (cuSOLVER) achieves a small
  fraction of GEMM throughput at moderate N; panel factorisation is
  latency-bound. Consistent with QR time-share ≈ 2× its flop share at N≤512.
- Negative space: nobody asks whether the Haar factors are needed at all for
  the observable being measured. For spectral moments of H with a
  unitarily-invariant summand, they are not (see Hypothesis).

## Hypothesis
H1 (I4 is mis-specified): E[m₂]=a²+w exactly; E[m₄]=a⁴+4a²w+2w²+w²/N²;
E[m₆]=a⁶+9a⁴w+15a²w²+5w³+(15a²w²+10w³)/N². Bias ∝ N⁻² (ratios →4), and at
a=1,w=0.2 the m₆ bias at N=128 is 4.2e-5 vs recorded MC noise ~1e-3 — the
recorded I4 cells could not have seen it at any sign convention.
H2 (representation, not math): H's spectral moments equal those of D+GUE in
distribution (rotate by U*, absorb V into GUE invariance). Removing both
Haar QRs and both conjugations speeds the GPU pipeline ≥2× at N∈[256,1024].
H3 (I3 band): slope failures in later rounds are estimator variance, not
physics; SE(T) ∝ T^-1/2 exactly for iid trials.

## Experiment design
- Exact arm: Wick-pairing enumeration over words in {D,G}, rational
  arithmetic, k≤8, stdlib only (`experiments/exact_wick.py`). Cross-device
  checksum: local vs Thor vs ProArt must be byte-identical.
- MC arm (seeded, complex128): reduced model a=w=1 (bias coefficients largest:
  m₆ bias 25/N²), N∈{8,16,32,64}, T up to 60k — small N is where bias is
  resolvable; plus full-vs-reduced equivalence at N=32 (means/sds, z-scores).
  Baseline: the recorded Thor I4 cells themselves (the boring alternative —
  "just run more trials at N≥128" — is costed in the paper: SNR=1 needs
  T≈3.5M at N=128 for m₆, w=0.2).
- GPU arm: full vs reduced timing, N∈{256,512,1024}, ProArt RTX 4050 (idle)
  and a small Thor slice (GPU at 97–98% under the standing loop; contention
  labelled, ratios only). Budgets: same trials, same dtype, same seed family.
- Variance reported everywhere; z-scores vs exact, not vs theory alone.

## Falsification criteria (in advance)
- H1 falls if the enumeration disagrees with MC at N=8/16 beyond |z|>3.5
  (multiple-comparison aware), or if a 1/N term appears for any k≤8.
- H2 falls if full-vs-reduced moment means/sds differ beyond |z|>3.5, or GPU
  speedup <1.3× at all N on the idle 4050.
- The paper's headline flips to "I4 merely under-budgeted" if exact bias at
  recorded cells is within 3× of recorded noise. (It is not: 10–40× below.)

## Artefacts
Crates freecps-core/freecps-cli (see README version caveat);
`experiments/` with CHECKSUMS; rerun `experiments/run_all.sh`;
expected runtime <1 min CPU (quick) / ~8 s full MC on Thor CPU; GPU arm
<1 min on 4050. Operator-valued-free and finite-free-convolution crates are
programme neighbours, not dependencies of these numbers.

## Risks / limitations known in advance
Exact results are for this ensemble (two-point D, GUE, even N, k≤8); odd N
breaks the ±a balance and reintroduces O(1/N) terms. Equivalence is for
spectral observables, not eigenvectors or joint laws with external probes.
Thor GPU timings are contended; 4050 is a laptop part. complex64 untested.

## Review log
See `reviews/` (≥3 models) and responses; updated each iteration.

| Round | Reviewer (model/seat) | Date | Verdict | File |
|---|---|---|---|---|
| 1 | gemma2:2b (ProArt ollama; thor-ask timed out 280s) | 2026-12-27 | reject (rebutted) | reviews/review-1-proart-gemma2.md |
| 2 | llama-3.3-70b via cf-ask (fleet-brain) | 2026-12-27 | reject (rebutted) | reviews/review-2-cf-llama70b.md |
| 3 | qwen2.5-coder:7b (ProArt ollama; claude/zcode seats dead — limits) | 2026-12-27 | revise | reviews/review-3-proart-qwen25coder7b.md |
Responses: reviews/responses.md. Attempts log: reviews/attempts.log.
