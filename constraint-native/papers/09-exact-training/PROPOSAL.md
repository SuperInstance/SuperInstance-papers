# Paper 09 — Exact training: training sessions when floating point is not the precision problem

*Seed, 2026-12-27. Origin: Casey's direction — "think how this
completely revolutionizes training sessions when floating points are
not the issue for precision." Lane note with measured micro-results:
`synergy-brainstorming/EXACT-TRAINING.md`. Status: seed — hypotheses
and falsification criteria stated before any scale experiment.
Scale-up beyond micro-experiments needs Casey's word (no-training
rule for production models stands).*

## Question

If precision is carried exactly (integer lattices with remainder
carry, balanced ternary, Eisenstein integers, exact accumulators) and
gradient noise is a declared deadband budget with counted refusals,
which properties of training change *qualitatively* — not just in
accuracy — and where is the wall?

## Hypotheses (pre-stated)

- **H1 (identity).** An integer-lattice training run is bit-identical
  across x86/ARM/GPU-class devices by construction.
  *Micro-status: confirmed at toy scale — checksums identical on VM,
  Thor, ProArt, Oracle (exp1 `47aaba1436ce1944`, exp2
  `bf90598496366e1a`).*
- **H2 (noise as budget).** Refusal rate under a declared deadband is
  a monotone, predictive knob for the noise/regularization trade —
  an observable float training cannot produce.
- **H3 (bounded state).** Fixed-denominator lattice + carry keeps
  weight state bounded (digits/step → constant) with loss within a
  declared factor of the exact-rational reference.
  *Micro-status: confirmed at toy scale (6-digit weights, 300 steps).*
- **H4 (the wall is optimizer state, not weights).** Adam-class
  second moments resist lattice snapping without semantic change;
  denominator growth or divergence appears in v_t before it appears
  in weights.
  *Q2 status (2026-12-27, RESULTS-Q2.md): partially confirmed,
  mechanism corrected — v_t broke first by underflow at Q24 (zero
  counts at g~1e-3), not by growth/divergence; at Q40 Adam runs
  10k steps stably and the residual gap is a weight-lattice floor.
  H4 does not die (no <1e-3 match at 10k) but its stated mechanism
  was wrong in detail.*

## Falsification criteria

- H1 dies with a single cross-device checksum mismatch under pinned
  data order.
- H2 dies if refusal rate vs test loss is non-monotone (Spearman
  ρ < 0.8, ≥5 seeds, δ sweep) — DeepInfra panel kill number.
- H3 dies if carry/accumulator bit-width grows monotonically past
  256 bits before 100k steps on one transformer block (Hy4's test).
- H4 dies if fixed-denominator+carry Adam matches fp32 Adam to <1e-3
  relative loss at 10k steps on a small transformer block — in which
  case the thesis is *stronger* than proposed and the paper widens.

## Known limits (stated up front)

- Softmax/exp is transcendental: exactness is per-layer unless
  attention is redesigned with a declared rational surrogate (model
  class change, must be argued as such).
- Unbounded rationals are a verification substrate (prove lattice
  runs correct), not a training substrate: 5,287-digit denominators
  after 300 toy SGD steps, measured.
- Micro-experiments are full-batch linear models; nothing here is
  evidence about deep nets yet. That is what the falsification tests
  are for.

## Experiment packages

`experiments/exp1.py` (exact/fp32/fp16/snap/ternary SGD + accumulation
drift), `experiments/exp2.py` (integer-lattice + deadband). Both pure
stdlib, deterministic LCG data, one-command rerun anywhere; exact
checksums are the cross-device test.
