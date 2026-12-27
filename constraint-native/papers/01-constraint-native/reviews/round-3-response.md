# Author response — round 3 (nemotron-3-nano:30b, Thor)

- **Leakage charge (grids expanded post-hoc)**: the strongest point in
  this round, and partly fair — repairs followed first test output, as
  disclosed in §3. Answered empirically rather than argumentatively:
  confirmatory replication on fresh seeds 20000–20199 (never used in
  tuning/repairs), λ frozen: violation rates 0.735/1.000/0.685 penalty,
  0 construction, payoffs within 2%. Added to §4 and `experiments/`.
  Note the grid expansion *helped the penalty baseline* (λ=100 allocation
  is far more feasible than λ≤30), so the repair's direction was against
  our thesis, not for it.
- **"Mechanisms treated as novel"**: rejected — §2 credits Dykstra,
  Wadler, Altman etc. explicitly and claims only the common accounting
  + refusal metric. Reviewer cites our own citations as if missing.
- **H2/H3/H4 "repaired falsifications"**: H2 partial negative stands as
  reported (not repaired); H3's deconfounded sweep is a labelled
  post-review addition with the confound retained — that is the process
  working, and round 1 demanded it; H4 conservation already demoted to
  sanity check after round 2.
- **Overstated generalisation**: abstract/discussion already state
  charge-dependence and the end-only-projection reversal (round-2
  revisions, which this reviewer may have weighted lightly). No further
  softening without new evidence either way.
- **Missing baselines (projection-only, safe-RL)**: projection-only *is*
  the construction arm in trajectory; a CPO-style baseline is real future
  work, bounded in §5 limitations, not claimed.
- **Scale/adversarial**: accepted as limitations; Q5/Q6/Q3 are the
  settling tests. Reviewer's adversarial benchmark design is adopted
  into Q6's test description in spirit (adaptive adversary, hybrid arm,
  charge sweep 0.01–10 as primary metric).
- **Reviewer questions**: both duplicate our Q9 (refusal information)
  and Q3 (wrong budget) — credited there; their sharper formalisation
  of Q9 (rank-order prediction) is noted in Q9.
- **Escrow refusal cost unquantified**: accepted; refusal *cost* (lost
  legitimate throughput) belongs in Q10's deployment test.
