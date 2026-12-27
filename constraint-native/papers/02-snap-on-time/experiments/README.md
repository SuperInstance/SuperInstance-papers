# Experiments — snap-on-time timing simulator

Rerun: `./run.sh` (Python 3.10+ stdlib only, ~70 s on 1.5 CPU, no network).
Deterministic: seeds fixed in `sim.py` (signal seeds 1000+, strategy RNG
5000+, 30 paired seeds/regime). Outputs `results.json` + `SHA256SUMS`;
`run.log` is the captured stdout of the run reported in PAPER.md.

Strategies: fixed, snap (edge tell), snap_deadline, snap_level
(level-triggered tell, post-pilot), snap_paced (paced deadline,
post-pilot), adaptive (rate), adaptive_aimd (budget-paced), oracle_snap
(upper bound). Regimes: bursty, uniform, smooth, chirp, miss30/70,
cuts_dead_tell, false_tells. Ablations: deadline/δ/latency/miss sweeps,
budget sweep (bursty+uniform).

Known limits: 1-D synthetic signals, exact δ tell detector, tell cost
not charged (break-even analysis in PAPER.md §3).
