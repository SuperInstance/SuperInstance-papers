# Proposal — 03 Splat weave

## Question
Four constraint-geometry mechanisms have each been measured alone on
synthetic Gaussian-splat scenes: conservation mass-budget pruning (which
splats exist), origin-relative storage (position precision per byte),
snap-triggered updates (update eligibility), and error-weighted t-minus
scheduling (update priority). Do they compose in one dynamic pipeline at
equal bytes and equal update allowance — near-additively, redundantly, or
cannibalizing each other — and what is paid, in latency and worst-case
error, for whatever mean-PSNR gain survives? It matters because a splat
format/streamer is a budget-allocation problem on four axes at once; if the
axes are orthogonal, each can be engineered (and certified) separately.

## Prior art
- Kerbl et al. 2023, *3D Gaussian Splatting for Real-Time Radiance Field
  Rendering*, ACM TOG 42(4), doi:10.1145/3592433. Establishes the explicit
  Gaussian representation and real-time rasterization; storage is
  uncompressed, density control is heuristic (opacity threshold, gradient
  split/clone). Does not address byte budgets, update scheduling, or
  error certificates.
- Fan et al. 2024, *LightGaussian*, NeurIPS 37 (arXiv:2311.17245).
  Significance-based pruning + SH distillation + vector-tree quantization,
  >15× compression on Mip-NeRF 360 / Tanks&Temples. Establishes importance
  pruning at real-scene scale; importance is a learned/accumulated score,
  not a conserved mass, and the setting is static storage, not a dynamic
  update budget.
- Bagdasarian et al. 2025, *3DGS.zip: A survey on 3D Gaussian Splatting
  compression methods*, CGF (arXiv:2407.09510). Taxonomy: pruning,
  quantization, entropy coding, restructuring. The field optimizes
  rate–distortion of a static asset; progressive/streaming variants
  (e.g. PRoGS contribution ordering; 4DGCPro hierarchical progressive
  streaming, arXiv:2509.17513) order by contribution but do not schedule
  *updates* against a per-frame budget with a countdown.
- Event-driven rendering / t-minus: deadline scheduling (EDF and kin) is
  classical in real-time systems; in splatting, per-primitive "time until
  predicted error crosses threshold" scheduling with a conserved token
  bank is, to our knowledge, unasked.
- **Negative space:** nobody asks whether the four budget axes compose,
  what the composition costs in tail error/latency, or whether a
  worst-case certificate (snap δ/√2) survives a hard update budget.
  Compression papers report mean PSNR at a size; scheduling papers (in
  other fields) report deadlines; the intersection — mean *and* tail
  under equal bytes *and* equal updates — is this paper's question.

## Hypothesis
H1 (composition): full weave beats opacity+global+round-robin baseline by
≥1.5 dB mean PSNR at equal bytes/updates on bursty synthetic scenes, and
minus-one ablation losses sum to within ±0.5 dB of the full gain
(near-additivity), because the mechanisms attack disjoint error terms.
H2 (ordering): mass ≫ t-minus ≈ origin ≫ snap ≈ 0 for mean PSNR; snap's
value is a worst-case certificate, not mean quality.
H3 (price): the gain is paid in tail: mean/max held age and max position
error are worse for full weave than baseline, and the δ/√2 certificate
does **not** survive a hard update budget.
H4 (score form): the t-minus countdown must be predicted error energy,
(amp·σ)²(1−exp(−d²/4σ²)); dropping σ² (constant-σ derivation) loses to
FIFO when σ varies. amp² and raw-displacement countdowns lose to
(amp·σ)² at equal updates.
H5 (failure): scene cut is the killer for t-minus (−3 dB class post-cut
vs fixed clock without a watchdog); uniform motion gives zero t-minus
gain; low budget makes t-minus lose.

## Experiment design
- Five seeded CPU-numpy lanes in `experiments/` (one-command rerun
  `bash experiments/run_all.sh`, checksums in `experiments/SHA256SUMS.*`):
  mass (8,000-splat alpha compositing, keep 50%/25%), origin (8,192
  splats, 64 clusters, exact compositing, chain/LOD), snap (220
  anisotropic splats, dynamic), t-minus (120 splats, 400 frames), weave
  (2,400→1,800 splats, 64×64 additive, T=220 bursty frames, 3 seeds).
  Synthetic by design: mechanism isolation, exact ground truth, equal
  budgets enforceable to the byte/update. Not product proof.
- Baselines: opacity ranking (mass), global grid (origin), periodic/FIFO
  (snap/t-minus), round-robin (weave baseline), amp² and FIFO countdowns.
- Budgets held equal: weave storage 9,900 B every variant (origin
  overhead charged inside position bits), update allowance 90/frame
  every variant (actual spend reported). PSNR pooled MSE, data range 3.0.
- Seeds: weave 3 seeds, per-seed spread reported; lane seeds fixed in code.
- Ablations: minus-one for each of the four components + mass-only.

## Falsification criteria
- H1 falls if full−baseline < 0.5 dB, or ablation losses sum outside
  full gain ±0.5 dB (strong interaction either way).
- H2 falls if snap ablation loses >0.2 dB mean, or origin/mass ordering
  inverts on ≥2 of 3 seeds.
- H3 falls if full weave matches baseline tail (max err, max age) while
  keeping the mean gain — that would be a free lunch and would indict
  the simulator, not crown the method.
- H4 falls if amp² ≥ (amp·σ)² at equal updates in variable-σ scenes.
- The whole claim narrows to "synthetic only" until the real-scene test
  in PAPER.md §7 is run; a real-scene result <0.3 dB at equal bytes
  abandons the portability claim, keeping only the mechanism findings.

## Artefacts
Crate `splat-lattice` 0.2.1 on crates.io (MIT; Eisenstein A₂ lattice
quantization, conservation-budget pruning, origin-relative codec, snap
trigger, error-weighted event scheduling). Experiment package:
`experiments/` in this directory, seeded, SHA-256 checksummed, numpy-only,
CPU, ~10 min. No GPU required (deliberately: Thor GPU is contended).

## Risks / limitations known in advance
Synthetic 2D/additive scenes flatter mass (energy ∝ opacity·σ² is what
mass ranks); no occlusion, camera motion, SH/attribute or entropy coding,
no real scenes. Magnitudes are not portable; directions and the
composition/tail structure are the claim. Scene cut, sensor noise
σ≳δ/10, correlated chain offsets, uniform motion, low budget are known
losing regimes and are reported, not hidden.

## Review log
| Round | Reviewer (model/seat) | Date | Verdict | Link |
|---|---|---|---|---|
| 1 | Thor local model via thor-ask | 2026-12-27 | see file | reviews/round1-thor.md |
| 2 | ProArt seat via thor hub | 2026-12-27 | see file | reviews/round2-proart.md |
| 3 | Cloudflare Workers AI via cf-ask | 2026-12-27 | see file | reviews/round3-cf.md |
Responses: reviews/responses.md. Minimum three rounds, different models.
