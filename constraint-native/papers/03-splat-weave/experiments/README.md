# Experiments — 03 Splat weave

Seeded, deterministic, CPU-only (numpy). No GPU, no training, no network.

Rerun everything (minutes): `bash run_all.sh`
Writes each lane's `results.json`, `run.log`, and SHA-256 checksums
(`SHA256SUMS.code`, `SHA256SUMS.results`). Verify: `sha256sum -c SHA256SUMS.results`.

| lane | script | scene | settles |
|---|---|---|---|
| weave | weave/sim.py | 2,400→1,800 splats, 64×64 additive, T=220, 3 seeds | headline 21.16 vs 18.79 dB, ablations, tail |
| mass | mass/proto_np.py | 8,000 splats, alpha compositing | conservation pruning +2.77 dB@50%, +3.32@25% |
| origin | origin/sim.py | 8,192 splats, 64 clusters | ~1.0 B/splat, √L vs ∝L chain, LOD 25.6 vs 14.0 dB |
| snap | snap/sim.py | 220 anisotropic splats, dynamic | δ/√2 certificate, −0.1…−1.0 dB mean cost |
| tminus | tminus/sim.py | 120 splats, 400 frames | (amp·σ)² countdown vs amp²/FIFO, scene cut −3.62 dB |

Synthetic scenes by design: mechanism isolation with exact ground truth
and budgets equal to the byte/update. Real-scene test designed in
PAPER.md §7, not yet run (OPEN-QUESTIONS #1).
