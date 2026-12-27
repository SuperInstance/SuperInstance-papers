# Open questions — Paper 09 (exact training)

Ranked by expected value. Falsifiable, smallest settling test sized
for a minimal agent. Status: open / running / settled / refuted.

## Q1. Does refusal rate predict the generalization gap?
- **Why:** H2 — "gradient noise as chosen budget" is the claim float
  training cannot even express. If refusal rate is just a log, the
  revolution shrinks to reproducibility bookkeeping.
- **Test:** lattice MLP on MNIST subset, δ ∈ {0,1,2,4}, ≥5 seeds;
  Spearman ρ(refusal rate, test−train gap). Kill: ρ < 0.8.
  (DeepSeek panel proposal.) ~1 day, 1 GPU.
- **Touches:** 01 (refusals), 02 (snap), 04 (ledger). **Status:** open.

## Q2. Where exactly does Adam break on a lattice?
- **Why:** panel consensus names v_t as the wall. A precise break
  point (denominator digits vs step; loss divergence of carry-Adam)
  converts a slogan into a boundary the field can use.
- **Test:** small transformer block, 10k steps: exact-rational Adam,
  fixed-denominator+carry Adam, fp32 Adam. Kill (for the thesis):
  carry-Adam diverges >1% relative loss, or exact v_t > 10⁶ digits
  by step 1000. Kill (for the wall): carry-Adam within 1e-3.
- **Touches:** 04, cas-core. **Status: settled 2026-12-27** (Casey's
  word given 10:57 AKST; full numbers in RESULTS-Q2.md). Neither
  kill fired as worded. Carry-Adam: bit-identical on Thor/Oracle/VM
  (checksum `c5f49c25a695a2e6`), within 2–5% of fp32 through step
  1000, then plateaus at a weight-lattice floor ≈2.6e-5 vs fp32
  1.3e-7. v_t broke first as *underflow* (Q24 v rounds to 0 at
  g~1e-3; Q40 fixed it) — H4's mechanism corrected, not refuted.
  Carry stayed at its 14-bit construction bound; state ≤42 bits.
  Exact arm: digit growth is multiplicative through depth (logits
  at 9,164 denominator digits at init); one backward pass >270 s,
  so exact Adam never reached step 1 and v_t digits are unmeasured —
  the 1e6-digit line was moot, killed by wall-clock through depth.

## Q3. How fast does exact softmax state actually grow?
- **Why:** Seed-pro asserts the exact-softmax denominator's bit
  length doubles per forward pass (information-theoretic wall). The
  growth *rate* is unverified panel specificity; measuring it either
  founds or removes the strongest anti-thesis argument.
- **Test:** exact-rational attention, one block, synthetic logits;
  log denominator bits vs tokens/steps for 200 steps. Pure CPU,
  hours.
- **Touches:** 04. **Status:** open.

## Q4. Is there a sharp deadband train/no-train threshold?
- **Why:** Hy4 and Seed-pro independently predict phase-transition
  behaviour in the update law (sharp refusal jump / sharp loss
  collapse at a critical δ). Float has no analogue; a confirmed sharp
  threshold is a new training-dynamics object.
- **Test:** exp1-style lattice SGD, δ swept in fine steps near the
  transition; report refusal rate + loss vs δ. Kill: smooth/linear
  response across the sweep.
- **Touches:** 02 (snap-on-time — same mathematics, training domain).
  **Status:** open.

## Q5. [Cross-topic] Can a greenhorn *verify* a training run it did not run?
- **Why:** exact checkpoints + refusal ledgers would let a minimal
  agent audit a run by checksum and ledger replay (01×06×09) — the
  training analogue of proof-carrying decisions. Float runs offer it
  nothing to check against.
- **Test:** hand a 0.6B-class local model the exp2 ledger + final
  checksum; measure whether it can detect a deliberately corrupted
  step (inject 10 corrupted runs). Kill: detection ≤ chance.
- **Touches:** 01, 06. **Status:** open.

## Q7. Does the lattice loss floor scale with the weight quantum?
- **Why:** Q2's end-state gap is a floor at ≈2.6e-5 with Q16
  weights. If floor height ∝ quantum² (or ∝ quantum), the lattice
  design rule is "spend bits on weights until the floor is below
  your target loss" — a sizing law, not a defect.
- **Test:** rerun Q2 lattice arm at Q20 and Q12 weights, same seed;
  compare plateau losses. Kill: plateau does not move monotonically
  with the quantum. ~1 h, any device (bit-identical by construction).
- **Touches:** 04. **Status:** open.

## Q8. Is there a v-bit budget law?
- **Why:** Q2 measured v needing Q40 where weights/gradients live
  at Q16/Q24 — roughly "v needs the bits of g²". A general rule
  (v fractional bits ≥ 2 × gradient fractional bits + headroom)
  would size Adam state for any lattice design up front.
- **Test:** sweep gradient scale (lr/data scaling) × v scale in the
  Q2 arm; find the underflow boundary and check it tracks 2× the
  gradient scale. Kill: boundary independent of gradient scale.
- **Touches:** 04. **Status:** open.

## Q6. [Cross-topic] Exact micro-training on ESP32-class hardware: what fits?
- **Why:** lattice run beat the fp32 loop at toy scale with 6-digit
  state; if a useful micro-model trains exactly inside 520 KB SRAM,
  the tells/ESP-NOW tier gains local learning with provable identity
  (07×09, Ruview/nomodem lane).
- **Test:** port exp2 arithmetic to no_std Rust (sensor-geometry
  pattern), size/RAM audit vs ESP32 hull, host sim first.
- **Touches:** 07, sensor-geometry. **Status:** open.
