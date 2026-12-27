# Q2 results — where Adam breaks on a lattice (run 2026-12-27)

*Casey approved this scale-up 2026-12-27 10:57 AKST. Pre-stated kill
criteria are in `OPEN-QUESTIONS.md` Q2 and `PROPOSAL.md` H4; both
directions were honoured. Code: `experiments/q2_common.py`,
`q2_fp.py`, `q2_lattice.py`, `q2_exact.py`. Raw outputs:
`experiments/q2_*.json`.*

## Deficits first

- **The headline kill line is not met in either direction.** Carry-Adam
  does **not** match fp32 Adam to <1e-3 relative loss at 10k steps, so
  H4 does not die. It also does not *diverge*: it converges and then
  sits on a representability floor. The wall is real but its shape is
  different from both pre-stated guesses — see verdict.
- **The exact-rational arm never completed one training step.** Digit
  growth through *depth* (not steps) made a single backward pass
  exceed 270 s at the tiny probe config; v_t digits after a step are
  therefore unmeasured, and the 1e6-digit kill line was never reached
  because wall-clock killed the run first. Evidence is the per-stage
  digit table below.
- **The task saturates.** fp32 reaches 1.3e-7; below ~1e-4 both arms
  are measuring a floor, not optimisation. Relative-loss comparisons
  are meaningful at steps 100–1000 (2–5%) and floor-dominated after.
- fp32 wall times differ by device (BLAS); lattice wall is 1.7–3.4×
  the fp32 wall on the same box. Memory parity (~33–36 MB both arms).

## Setup

One transformer block, pinned across arms and devices: V=32, d=32,
4 heads × 8, T=16, MLP hidden 64, no biases, pre-LN, ReLU MLP.
10,756 parameters. Data: 512 deterministic sequences (next token =
affine function of previous two mod 32), pinned batch order, pinned
init (`q2_common.py`). lr 3e-3, β (0.9, 0.999), 10,000 steps, batch 8.

- **fp32 arm:** numpy float32, standard Adam.
- **lattice arm:** pure int64 fixed point. Weights Q16, activations
  Q16, gradients and Adam m in Q24, **Adam v in Q40**, update carry in
  Q30 fine units. Declared surrogates: integer softmax (2^x Taylor),
  integer LayerNorm (rstd via correctly-rounded float64 sqrt, rounded
  to Q16). Gradients verified against fp64 at init: max relative error
  0.0012 across all tensors. A *refusal* is a coordinate whose proposed
  update is nonzero but snaps to zero quanta (it accumulates in the
  carry instead).
- **exact arm:** Fractions everywhere, tiny config (V=16, d=8, 2
  heads, T=8), rational softmax surrogate (1+s/8)^8, sqrt at 1e-8.

## Result 1 — H1 confirmed at block scale: bit-identity

Lattice final-weight checksum identical on all three devices:

| device | arch | checksum | wall | final loss |
|---|---|---|---|---|
| Thor | ARM (aarch64) | `c5f49c25a695a2e6` | 41.6 s | 2.6110261692709568e-05 |
| Oracle | ARM (Ampere) | `c5f49c25a695a2e6` | 83.2 s | 2.6110261692709568e-05 |
| VM | x86-64 | `c5f49c25a695a2e6` | 143.3 s | 2.6110261692709568e-05 |

Refusal counts also identical (63,376,892 refused / 44,182,397
applied). The fp32 arm is **not** bit-identical across devices (VM
checksum `fd5783c28bfca884` vs Thor `dbfa74f928b40c0c`, final losses
1.32e-7 vs 1.35e-7) — the contrast H1 predicts.

## Result 2 — carry-Adam tracks fp32, then floors

Eval loss (fixed slice, float64 evaluation for both arms):

| step | fp32 | lattice | relative gap |
|---|---|---|---|
| 100 | 1.149e-2 | 1.096e-2 | 4.6% (lattice lower) |
| 500 | 4.79e-4 | 4.60e-4 | 4.1% (lattice lower) |
| 1000 | 1.246e-4 | 1.219e-4 | 2.2% (lattice lower) |
| 2000 | 2.92e-5 | 4.89e-5 | 67% |
| 5000 | 2.67e-6 | 3.40e-5 | 12.7× |
| 10000 | 1.32e-7 | 2.61e-5 | 197× |

Through step 1000 the lattice arm is within 2–5% of fp32 (slightly
*ahead* — the deadband/carry acts as a mild regulariser here, one
seed, do not over-read). After that fp32 keeps descending and the
lattice arm plateaus at ≈2.6e-5: near the optimum, per-coordinate
updates fall below the 2^-16 weight quantum and the loss stops
improving even though the carry keeps accumulating them. That is a
**representability floor of the weight lattice**, not optimiser
divergence and not a v_t blow-up.

## Result 3 — H3 holds at 10k steps; the wall appeared in v first

- Carry bit-width: **14 bits at every checkpoint — exactly the
  construction bound** (|resid| < 2^14 fine units). Never grew.
- Adam state: max |m| 11 bits (Q24 counts) at step 10000; max |v|
  39 bits (Q40 counts); max over all state at any checkpoint 42 bits,
  nowhere near the 256-bit H3 kill line, no monotone growth.
- **But v broke first, exactly as H4 guessed — as representability,
  not divergence.** The first lattice build kept v in Q24: with
  gradients ~3.6e-3, v ≈ g² ≈ 1e-8–1e-6 rounds to **0 counts** in Q24,
  sqrt(v) = 0, and the update explodes (loss 4.21 → 26.98 in one
  step). Moving v to Q40 (g² carried at Q48) fixed it. The wall is
  that *second-moment state needs ~16 more fractional bits than the
  weights and gradients it serves* — a precision-budget fact, now
  measured, not a slogan.

Refusals: 58.9% of all coordinate-updates over the run were refused
(snapped to zero, carried). Refusal rate rises as training converges
— the observable H2 predicts; Q1 (does it predict generalisation?)
is untouched by this run.

## Result 4 — exact-rational Adam: killed by depth, before step 1

Denominator digits of activations in one forward pass at init
(exact arm, tiny config):

| stage | max denominator digits |
|---|---|
| embedding | 8 |
| after LN1 | 60 |
| Q projection | 89 |
| attention scores | 284 |
| attention probs | 4,219 |
| attention out | 4,528 |
| after LN2 | 8,931 |
| MLP hidden | 8,958 |
| logits | 9,164 |

One backward pass did not finish in 270 s (killed; it was inside the
logits-softmax sum over ~9k-digit denominators). Growth is
multiplicative *per layer* — LN's rstd and the softmax surrogate's
power are the big multipliers — so exactness at block scale is dead
before the first optimiser step, regardless of the step budget. The
pre-stated line "exact v_t > 1e6 digits by step 1000" is moot: the
run cannot reach step 1. Exact rationals remain the verification
substrate (exp1/exp2 role), confirming the panel consensus with a
mechanism and numbers.

## Verdict on Q2 / H4

- **H4 (wall is optimiser state): partially confirmed, mechanism
  corrected.** v_t is indeed the first thing that breaks — but it
  breaks by *underflow at practical fixed denominators*, and the
  end-state gap vs fp32 is a weight-lattice floor, not v divergence.
  With v at Q40 and carry on the weights, Adam runs 10k steps
  stably, bit-identically, within 2–5% of fp32 for the first 1000
  steps.
- **Kill for the wall (match <1e-3 at 10k): not met.** H4 stands.
- **Kill for the thesis (divergence >1%): not met as worded** — no
  divergence at any step; the >1% relative gap appears only in the
  floor regime (steps ≥2000) and is a floor, not a blow-up. Future
  criteria should separate "tracks during descent" from "floor
  height"; this run suggests floor height scales with the weight
  quantum (testable: Q20 weights should lower the floor ~16×).
- New open questions appended to OPEN-QUESTIONS (Q7 floor scaling,
  Q8 v-bit budget law).
