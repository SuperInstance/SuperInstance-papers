# Experiment package — paper 07
- `exact_wick.py` stdlib-only exact finite-N moments (rational). Output
  `exact_wick.out.json`, sha256 d1260454… — byte-identical on local/Thor/ProArt.
- `mc_validate.py` seeded (20261227) numpy complex128 MC; `--quick` smoke,
  full run recorded in `mc_validate.out.json` (Thor CPU, 4 threads, 7.5 s).
- `gpu_bench.py` torch CUDA full-vs-reduced timing; outputs
  `gpu_proart4050.out.json` (idle RTX 4050), `gpu_thor_contended.out.json`
  (Thor at 98% under standing loop — ratios only, labelled).
- `run_all.sh` one-command rerun (exact + quick MC). `CHECKSUMS` sha256 of
  scripts + recorded outputs; verify with `sha256sum -c CHECKSUMS`.
Seeds fixed; no training; no deletions; GPU slices small and labelled.
