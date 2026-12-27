# freecps on GPU: the I4 negative is a wrong exponent, and the QR was never needed

*Draft, paper 07 of the constraint-native programme. Near-miss: 01 (umbrella),
04 (models). All numbers re-derived from `experiments/` (checksummed) or cited
to the recorded Thor sweep; none copied from a summary.*

## Abstract
The freecps E10 experiment cross-validates free additive convolution
Bernoulli(a) ⊞ semicircle(w) against finite-N Monte Carlo,
H = U diag(±a) U* + V GUE(w) V* with Haar U,V, tracking moments
m_k = (1/N) tr H^k, k ≤ 6. Its invariant I2 (design-point accuracy) passes
by 27×, I3 (SE ∝ T^-1/2) passes within estimator noise, and I4 (bias ∝ N⁻¹)
was recorded as "not demonstrated": sign-flipping biases at the 1e-4 level
across 15+ rounds on a Jetson AGX Thor. We show I4 is not under-budgeted but
mis-specified. Exact Wick enumeration in rational arithmetic gives
E[m₂] = a²+w (bias identically zero), E[m₄] = a⁴+4a²w+2w² + w²/N², and
E[m₆] = a⁶+9a⁴w+15a²w²+5w³ + (15a²w²+10w³)/N²: the bias is Θ(N⁻²), as the
genus expansion for unitary ensembles predicts, and at the recorded budgets
it sits 10–40× below the Monte-Carlo noise floor — the recorded cells could
not have detected it, and "run it longer" at N=128 would need ≈3.5M trials
for SNR 1 in m₆. Seeded Monte Carlo at small N (where the bias is resolvable)
confirms the exact coefficients. We also show the GPU pipeline's dominant
cost — two Haar QR factorisations, 49% of trial time at the pinned N=512 on
Thor — is an artefact of representation: for spectral moments H is
distributionally identical to diag(±a) + GUE, no Haar factors at all.
Removing them measured 3.7×/3.1×/2.5× faster at N=256/512/1024 on an RTX 4050
(complex128), with moment means unchanged within MC error. The constraint
that binds this computation was never QR throughput; it was an invariant
stated with the wrong exponent and a representation carrying two unnecessary
random rotations. Declare the budget, put the feasible set in the
construction, count refusals — here, the refusal count is the finding.

## 1. Setup and what I2/I3/I4 precisely are
Definitions are taken from the harness that produced the record
(`thor_math_queue.py`, `exp_freecps`) and its results document, not paraphrased:
- Ensemble: signs ±a alternating; A = U diag(signs) U*, U Haar via Ginibre QR
  with Mezzadri phase fix; GUE scaled so E[G_ij G_kl] = (w/N)δ_ilδ_jk;
  H = A + V GUE V*, V Haar independent; moments k=1..6, complex128, batched.
- **I2**: a=1, w=0.2, N=512, T=64; max relative error of mean moments vs
  [0, 1.2, 0, 1.88, 0, 3.44] ≤ 3e-3. Recorded round 1: 1.11e-4 (pass, 27×
  margin); round 16: 5.38e-4 (pass).
- **I3**: SE of the mean over T trials ∝ T^-1/2; log-log slope over
  T∈{16,64,256,1024} in [-0.55,-0.45] for k=2..6. Round 1 slopes at N=256:
  [-0.512,-0.518,-0.534,-0.495,-0.547] (k=2..6, pass); N=512 similar (pass).
  Round 16 N=256: k=4,6 slopes -0.556,-0.563 — outside the band, pass flag
  false. §5 argues this is slope-estimator variance (R=32 seeds, 4 points),
  not a physics deviation: for iid trials SE(T)=σ/√T exactly.
- **I4**: bias = mean − theory ∝ N⁻¹ over N∈{128,256,512,1024} at
  T={2048,1024,512,128}, a=1, w=0.2; successive ratios ≈ 2. Recorded round 1
  m₂ biases +2.4e-4, -9.2e-5, +4.8e-5, -2.1e-5; round 15 m₆ biases
  -8.3e-5, -1.6e-3, +9.5e-4, +4.3e-4. Sign-flipping, ratios meaningless.
- Throughput record (Thor, full pipeline incl. GPU Haar QR, 93N³ flop model):
  N=256: 67.4 GFLOP/s, QR share 56.9%; N=512: 81.2, 48.7%; N=1024: 102.5,
  35.7%; N=2048: 112.0, 29.9%; N=4096: 116.3, 27.4%. The design risk R2
  (QR share ≤35%) fails at the pinned N=512 and passes only N≥2048.

## 2. Exact finite-N moments (the decisive test)
Rotate H by U*: U*HU = D + U*V GUE V*U, and U*V is Haar independent of
nothing that matters — GUE is unitarily invariant, so the second term is
GUE-distributed. Hence spectral moments of H equal those of **D + G**,
D = diag(±a). (Eigenvectors differ; joint laws with external probes differ.
Moments, eigenvalues, and every spectral observable do not.)
E[(1/N)tr(D+G)^k] is then a finite Wick sum: expand into words in {D,G},
pair the G factors (E[G_ijG_kl]=(w/N)δ_ilδ_jk), contract indices; each
index-equality component with t D-factors contributes Σᵢdᵢᵗ = Naᵗ (t even)
or 0 (t odd, N even). `experiments/exact_wick.py` enumerates this in exact
rational arithmetic (stdlib only; byte-identical output, sha256
d1260454…, on local, Thor, and ProArt). Results, k≤8 (odd k: exactly 0):
- m₂ = a² + w — **bias identically zero at every N**. The recorded m₂
  "biases" are pure noise by construction.
- m₄ = a⁴ + 4a²w + 2w² + **w²/N²**
- m₆ = a⁶ + 9a⁴w + 15a²w² + 5w³ + **(15a²w² + 10w³)/N²**
- m₈ = [a⁸+16a⁶w+56a⁴w²+56a²w³+14w⁴] + (70a⁴w²+196a²w³+70w⁴)/N² + 21w⁴/N⁴
No 1/N term appears at any k≤8, matching the orientable genus expansion:
GOE-type ensembles carry 1/N corrections; GUE/Haar-unitary ones start at
1/N² (Parraud; Collins–Nagatsu; ribbon-graph literature). **I4's exponent
was imported from the wrong symmetry class.** Corrected invariant I4′:
bias = c_k/N² with c₂=0, c₄=w², c₆=15a²w²+10w³; successive ratios → 4.

Why the recorded cells saw nothing: at a=1, w=0.2, c₆=0.68, so true m₆ bias
is 4.2e-5 at N=128 falling to 6.5e-7 at N=1024, while per-trial sd(m₆)≈10/N
(measured: sd·N≈125 at w=1; ≈10 at w=0.2 from the I3 cells) gives recorded
SEs of 1e-3–2e-3 — noise 25–40× the signal. SNR = c√T/(σ₁N) with σ₁=sd·N:
SNR 1 at N=128, w=0.2 needs T≈(10·128/0.68)²≈3.5M trials (≈23 GPU-hours at
the recorded 0.023 s/trial for N=256-class throughput, worse at larger N
where SNR falls as 1/N). The queue looping rounds indefinitely was never
going to decide I4; the design pointed the budget at the wrong N. Bias is
resolvable at *small* N, where it is large — the opposite of the recorded
sweep's instinct.

## 3. Monte-Carlo confirmation where confirmation is possible
Seeded (20261227), complex128, reduced model a=w=1 (c₆=25), Thor CPU,
`experiments/mc_validate.py` (sha256 fabf1659…):
| N | T | mean m₆ | exact m₆ | z | bias·N² (exact 25) |
|---:|---:|---:|---:|---:|---:|
| 8 | 60000 | 30.4309 | 30.3906 | +0.65 | 27.6 |
| 16 | 60000 | 30.0914 | 30.0977 | -0.20 | 23.4 |
| 32 | 30000 | 29.9865 | 30.0244 | -1.76 | -13.9 |
| 64 | 8000 | 30.0264 | 30.0061 | +0.98 | 108.0 |
m₂/m₄ z-scores vs exact within ±2.2 (12 cells; one |z|=2.2 is unremarkable
under multiple comparisons). Honest reading: MC confirms the exact mean at
N=8/16 where SNR>1 and is consistent-but-uninformative at N≥32 — exactly the
SNR arithmetic of §2. The exact enumeration is the proof; MC validates that
the simulated ensemble is the enumerated one (scaling, signs, GUE variance).
Full-vs-reduced equivalence at N=32, T=6000 each: mean-difference z =
[-0.38,-0.14,+0.03] for m₂/m₄/m₆; sds agree to <1%. H2's distributional
claim survives its falsification test.

## 4. GPU: removing the representation's bottleneck
`experiments/gpu_bench.py`, complex128, batched, seeded; full pipeline vs
reduced D+GUE, identical trial counts:
| device | N | full s/trial | reduced s/trial | speedup |
|---|---:|---:|---:|---:|
| RTX 4050 (idle) | 256 | 0.01368 | 0.00367 | **3.73×** |
| RTX 4050 | 512 | 0.09031 | 0.02886 | **3.13×** |
| RTX 4050 | 1024 | 0.56701 | 0.22839 | **2.48×** |
| Thor (98% contended) | 256 | 0.06994 | 0.01377 | 5.08× |
| Thor (contended) | 512 | 0.33562 | 0.10791 | 3.11× |
| Thor (contended) | 1024 | 2.12957 | 0.91587 | 2.33× |
Moment means agree across arms/devices within MC error (outputs checksummed).
Thor absolute times are ~2–5× the recorded uncontended sweep (the standing
97–98% loop was left untouched; we took a small slice and report ratios).
Interpretation: QR share was 49% at N=512, but conjugations and Ginibre
draws cost most of the rest of the gap; the reduced pipeline is two GEMMs
(H²,H³ via trace-of-powers) plus one Gaussian draw. The design's R2 risk
(QR ≤35%) and its proposed hand-written blocked-Householder kernel are moot
for spectral observables. They remain live only where eigenvectors or
Haar-conjugated probes are the observable (control experiments, Theorem-B
channels) — there the rotation is the physics, not overhead.
Precision note: nothing here is a precision effect. complex128 roundoff
(~1e-13 relative on these traces) is orders below both bias and noise;
complex64 would still sit below MC noise at recorded budgets but is
untested (open question Q5).

## 5. I3's band, and other honest negatives
- I3 slope failures (round 16) are consistent with estimator variance:
  slope from 4 log-points, each SE estimated from R=32 seeds (relative error
  ~1/√(2R)≈12% per point) gives slope sd ≈0.03–0.05, so excursions to
  -0.56 are expected. The invariant is true; its test statistic is weak.
  A decisive I3 test pools per-trial data (σ from T=1024 arm predicts all
  SE(T)) instead of fitting slopes of noisy SEs.
- The 4050's earlier "159.5 GFLOP/s" record was trace-only on a pre-generated
  instance; the Thor 116 GFLOP/s includes Haar generation. Cross-device
  GFLOP/s comparisons in the record mix quantities; s/trial at fixed N,T is
  the honest unit, used here.
- freecps-core/cli version: programme notes say 1.0.5; a crates.io snapshot
  on 2026-12-27 showed 1.0.4. Unresolved at draft time; no number in this
  paper depends on the crate version (the harness, not the crate, produced
  the record — itself a gap: the Rust `simulate` path is unbenchmarked here).

## 6. What this changes
1. Replace I4 with I4′ (bias = c_k/N², coefficients above) in freecps
   checkers; a transform preserving I2/I3 but tested against I4-as-stated
   would be refused for the wrong reason — in constraint-native terms, a
   feasible set drawn with the wrong exponent refuses feasible points.
2. Stop the I4 cells in the Thor queue (N≥128 bias hunt): they burn GPU at
   97% to measure noise. Reallocate to small-N bias confirmation or to
   observables where Haar rotation is real.
3. Default E10-class spectral work to the reduced pipeline (≥2.5×); keep the
   full pipeline as the equivalence oracle and for eigenvector observables.
4. I3 test: replace slope-band with pooled-σ prediction intervals.

## References (selected)
Voiculescu, free probability / asymptotic freeness. Mezzadri 2007,
math-ph/0609050 (Haar QR phase fix). Marcus–Spielman–Srivastava 2022,
finite free convolutions, Probab. Theory Relat. Fields 182:807–848.
Parraud, asymptotic expansion in 1/N² for GUE traces (Jekel 2025,
Alea 22:579–606, combinatorial proof). Collins–Nagatsu, multi-trace large-N
expansions (GUE: N⁻²; GOE: N⁻¹). Corrections to classical matrix ensemble
moments / ribbon graphs, arXiv:2510.22308. Programme record: thor-gpu-math
results document + results.jsonl rounds 1–16; synergy-brainstorming
CONSTRAINT-NATIVE-QWEN (I2/I3 cited by name); freecps-core/cli crate docs.

## Open problems
See OPEN-QUESTIONS.md — ranked, each with its smallest settling test.

## Review-driven clarifications (iteration 1)
- C1 scope, stated sharply after review: U*HU is a unitary similarity, so it
  preserves the full spectrum exactly, hence every spectral observable
  (all moments, eigenvalue nonlinearities, spectral density) pathwise; the
  remaining step (U*V GUE V*U =d GUE) is distributional. What C1 does NOT
  cover: eigenvectors, matrix entries, joint laws with a fixed external
  probe — the paper claims none of those.
- m₄ decomposition for sceptics: a⁴ (Bernoulli) + 4a²w (mixed, free
  cumulant κ₂) + 2w² (semicircle Catalan C₂=2) + w²/N² (genus-1). At a=0 it
  reduces to the known GUE value 2w²+w²/N²; at w=0 to a⁴. Both limits check.
