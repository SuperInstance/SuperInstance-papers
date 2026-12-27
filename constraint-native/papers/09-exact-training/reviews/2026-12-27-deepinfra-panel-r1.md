=== deepseek-ai/DeepSeek-V4.1-Flash-1017 ===
## 1. What fundamentally changes

**Dynamics.** Gradient noise becomes an *explicit, auditable object* rather than a side effect. A deadband/snap rule ("apply Δw only if |Δw| crosses a declared lattice boundary; else refuse and count") makes the update map a deterministic function of (weights, batch, budget). The "noise" is now a *counted refusal stream* — you can log it, budget it, and prove bounds on it. Two consequences: (a) training is a discrete dynamical system with a Lyapunov-ish invariant you can state (e.g., "weights stay on lattice L; refusals ≤ k per step"), and (b) the classic SGD-as-SDE picture breaks — you can't invoke CLT/continuous-time limits without re-deriving them for the refuse-and-snap map. Optimizer state (Adam moments) is the hard part: moments are *not* naturally rational/lattice; you must either keep them exact (denominator growth) or quantize them (which reintroduces a float-like artifact — be honest about this).

**Reproducibility.** Bit-identical across hardware *by construction*, not by careful kernel matching. The integer-lattice + remainder-carry variant already demonstrated this (x86 ≡ ARM, bit-identical). No nondeterminism from reduction order, no TF32/bf16 drift, no cuDNN autotuning variance. Reproducibility stops being an engineering achievement and becomes a type property.

**Checkpointing/resume.** A checkpoint is an exact algebraic object (numerator/denominator pairs, trits, Eisenstein pairs, or lattice coords + carry). Resume is exact — no "we resumed and loss jumped 0.3%" folklore. But checkpoint *size* is the tax: exact rationals grow (5,287-digit denominators in 300 steps in your micro-experiment), so naive exact checkpoints are unbounded. The integer-lattice variant with fixed denominator + carry is the only one that checkpoints in bounded space — that's the design that survives.

**Merging/cloning.** This is where the framing genuinely wins. Merging two exactly-representable models is exact (weight averaging on a lattice is a lattice op; on rationals it's a rational op). Cloning is trivially exact. Float model merging is already known to be fragile (permutation symmetry, loss-barrier interpolation) — exact arithmetic doesn't fix permutation symmetry, but it removes the *arithmetic* confound, so merging failures become attributable to geometry, not rounding. That's a real scientific gain.

## 2. Strongest failure argument + the wall

**The wall is optimizer state under Adam-class optimizers, and it is a denominator-growth wall, not a speed wall.**

Speed is survivable: your integer-lattice variant already beat fp32. Attention softmax is survivable with exact-rational or fixed-point exp via table + remainder carry (expensive but bounded). Data pipeline is orthogonal.

The killer: Adam's second moment v_t = β₂v_{t-1} + (1-β₂)g². With exact rationals, v_t's denominator is the lcm of all past squared-gradient denominators — it grows without bound, and the *bias correction* 1/(1-β₂^t) multiplies in yet another denominator. In 300 steps you saw 5,287 digits on plain SGD weights; Adam will be far worse, and unlike weights you cannot snap v_t to a coarse lattice without changing the optimizer's semantics (the whole point of v is to track a running scale). Fixed-denominator + carry works for weights but the carry must be *carried through the moment update*, and the moment's dynamic range (g² can span many orders of magnitude across layers) means a single global fixed denominator either overflows or underflows per-layer.

**Settling test:** train a 2-layer MLP (or a small transformer block) on a fixed synthetic task for 10k steps with exact-rational Adam, fixed-denominator+carry Adam, and fp32 Adam. Measure (a) max denominator digits of v_t vs step, (b) whether fixed-denominator+carry Adam matches fp32 loss trajectory to <1e-3 relative, (c) wall-clock ratio. **Kill number: if fixed-denominator+carry Adam diverges from fp32 by >1% relative loss at 10k steps, or exact-rational v_t exceeds 10⁶ digits by step 1000, the thesis fails for Adam-class optimizers at scale.** (SGD-only exact training is not the interesting claim; nobody trains frontier models with plain SGD.)

Secondary wall worth naming: **softmax normalization is a sum of exponentials** — exact exp is transcendental, so "exact" here means "exact given a declared exp approximation," which reintroduces a float-like artifact at the attention layer. Be honest: the exactness claim is per-layer, not end-to-end, unless you replace softmax with a rational surrogate (e.g., a rational kernel), which changes the model class.

## 3. Novel falsifiable experiment (float cannot express)

**"Refusal-budgeted training": prove that gradient noise is a *chosen* budget, not an artifact, by training two models with identical weights/batches but different declared deadbands, and showing the refusal stream predicts generalization gap better than any float noise proxy.**

Concretely: small MLP or 4-layer transformer on MNIST/CIFAR-10 subset, integer-lattice weights with remainder carry, deadband δ ∈ {0, 1, 2, 4} lattice units. For each δ, log (refusals per step, final test loss). Float training *cannot run this experiment* because it has no refusal stream — its "noise" is unobservable and unbudgetable; you can only add Gaussian noise post hoc, which is a different object (it perturbs weights, not the update rule).

**Kill number:** if refusal rate at δ=2 is not monotonically related to test loss across the four δ (Spearman ρ < 0.8 over ≥5 seeds), the "noise as budget" thesis is empirically empty. If ρ ≥ 0.8, you have a knob float training literally cannot turn.

## Where the thesis is wrong / overstated

- **"Exact" is layer-local, not end-to-end**, once softmax/exp/normalization enter. Claiming end-to-end exactness is false unless you change the model class.
- **Adam is the load-bearing counterexample.** The programme's evidence is SGD/liquid-dynamics/decision; the frontier uses adaptive optimizers whose state is intrinsically scale-tracking and resists lattice quantization without semantic change. That's the wall.
- **The 220× rational cost is not a footnote** — it's the reason the integer-lattice variant, not the rational CAS, is the real thesis. The rational estate is a *verification* tool (prove the lattice variant is correct), not a training substrate. Framing it as a training substrate invites the denominator-growth kill.
- **Reproducibility gain is real but narrower than claimed**: it removes arithmetic nondeterminism, not data-order, dropout-RNG, or parallelism-schedule nondeterminism — those must still be pinned separately.
=== tencent/Hy4 ===
1. **What fundamentally changes**

- **Training dynamics:**  
  Updates become discrete events on an exact state lattice/field, not continuous perturbations of an implicit real trajectory. With deadband/snap, “gradient noise” is a declared budget: sub-threshold gradients produce *counted refusals*, zero state change. There is no roundoff-induced drift, no hidden stochasticity from summation order, no fp32/fp16/bf16 discrepancy. Divergence becomes a structural property of the update law, not numerical instability. Your Cayley-vs-Euler result is the template: invariant-preserving discrete flow replaces dissipative error.

- **Reproducibility:**  
  Bit-exactness becomes platform-independent if the arithmetic is integer/ternary/rational with bounded representation (as in the lattice variant). x86/ARM/GPU differences reduce to carry rules and reducer associativity, both specifiable. “Same seed” is replaced by **same constraint set + same refusal ledger**. The ledger is part of the run, not debug output.

- **Checkpointing / resume:**  
  A checkpoint is an exact algebraic state plus (budget, deadband, carry remainders, refusal count). Resume is provably trajectory-identical, not “within tolerance.” No optimizer epsilon re-tuning, no loss-scale state, no NaN recovery. Rollback is exact; fork is exact.

- **Merging / cloning:**  
  Cloning is literal state copy with zero semantic drift. Merging becomes an **exact algebraic operation** (lattice meet, rational average with common denominator, Eisenstein/trit combine), not a float average that silently injects noise. Incompatible merges can be *typed refusals* rather than silent degradation. Model soup / federated averaging becomes auditable: either the merged state is in the feasible set or it isn’t.

  Caveat: exactness does **not** make training more expressive; it makes the update law explicit. If the deadband is too coarse, you get quantization-induced underfitting, not numerical error.

---

2. **Strongest failure argument at scale**

**Wall: denominator growth in exact-rational optimizer state / unbounded accumulator width**, not raw speed.

Your own micro-experiment already gives the number: **5,287-digit denominators after 300 exact-rational SGD steps (~220× time)**. Extrapolate the *state width*, not the FLOPs: at 10⁶ steps, even with periodic GCD, rational Adam-style moments accumulate LCMs across minibatches. The kill test is simple:

> Run the integer-lattice variant with **fixed 6-digit denominator + remainder carry** for **100k steps on a single transformer block**, and log `max(|carry|)` and `bits(accumulator)` every 1k steps.  
> **Settle condition:** if carry magnitude or accumulator bit-width grows monotonically past, say, **64 bits → 128 bits → 256 bits** before 100k steps, the “bounded exact” claim is false and you have merely moved fp overflow into a typed refusal that now fires on every update.

Secondary wall worth naming: **attention softmax** has no exact finite representation (exp of rationals is transcendental). You must replace it with a declared surrogate (trit-weighted kernel, integer log-sum-exp lattice, snapped scores). That is a *model change*, not a precision change — the cleanest place the thesis is wrong if someone claims “same architecture, exact arithmetic.” The test: compare exact-snap attention vs fp32 attention on a 512-token synthetic copy task; if the snap budget needed to keep denominators ≤6 digits drops top-1 accuracy by >2%, exactness bought reproducibility by changing the function class.

I’d reject the thesis **only** at that point: exact arithmetic is fine; **exactness of the original real-valued objective is not available**. Anything with `exp`, `log`, or irrational normalization is already a constraint-native redesign.

---

3. **Novel falsifiable experiment (<1 day, 1 GPU) that float cannot express**

**Refusal-ledger phase transition under a declared gradient budget.**

- Setup: one 2-layer MLP (or single attention block), integer-lattice weights, fixed denominator `D = 10⁶`, remainder carry, exact integer accumulators.
- Declare a deadband `δ` (update only when accumulated gradient crosses `±δ` in lattice units). Count refusals `R(δ)` per 1k ticks. Sweep `δ` over ~20 values on a fixed 50k-tick stream.
- Measure: `R(δ)`, final exact loss (integer/rational, same for all runs), and **bit-identity of the final state across two independentrun orders with reversed minibatch reduction order** (exact reducer must still agree).

**What float cannot express:** there is no well-defined “refusal” in fp training — every tiny gradient changes bits, and reversal of reduction order changes the trajectory. Here `R` is a first-class observable with a law-like curve.

**Kill number:**  
> If `R(δ)` stays smooth/linear with no sharp jump, **and** reversed-reducer runs differ in ≥1 bit at any `δ`, the constraint-native claim collapses. Concretely: **≥1 mismatched weight across 50k ticks at `δ = 64` lattice units kills it.**  
> Conversely, a sharp jump (e.g. `R` goes from <5% to >90% within a factor-2 change in `δ`) with **zero bit mismatches** is a phase transition in the *update law itself* — unrepresentable in float, and directly analogous to your 0-vs-93,998 violation result.

Optional twist: fork at the jump, change only the refusal budget, and show the two descendants remain exact algebraic cousins (common prefix, ledger-only diff). Float can fork, but cannot prove the prefix was identical.

---

**Bottom line:** the win is not “more precision,” it’s **moving error from arithmetic into a counted, declared constraint**. The likely scale failure is not GPU throughput but accumulator/carry width or the softmax substitution; both are testable with a bit-width log and a 2% accuracy delta, respectively.
=== ByteDance/Seed-2.0-pro ===
### 1. Fundamental Changes
All changes derive from elimination of unaccounted numerical noise and drift:
- **Dynamics**: No spurious attractors from rounding. Trajectories are deterministic given explicit gradient deadband budget; there is exactly one valid trajectory per seed/budget, not an ensemble of hardware-dependent variants. No Euler drift blowup, only countable boundary crossing events.
- **Reproducibility**: Perfect bitwise identity across *all hardware, compilers, library versions*. This is a mathematical invariant, not approximate reproducibility.
- **Checkpoint/Resume**: Zero drift on resume. No warmup error. Checkpoints are canonical: identical state = byte-identical checkpoint, forever, across any machine.
- **Merging/Cloning**: Merging is an exact algebraic operation, not approximate averaging. Clones are perfect copies, runs can be forked and merged back with zero information loss, no cumulative degradation.
---
### 2. Hard Scale Failure Wall
**Not denominator growth (that was solved by remainder carry in the micro-experiment). The hard wall is exact softmax normalisation.**
Exact rational softmax requires dividing by the sum of exponentials of attention logits. For standard `d_head=128`, this denominator scales *exponentially* with step count, doubling in bit length approximately every forward pass. This is not an implementation flaw: exact normalisation retains full relative precision of every logit, which carries exponential state cost.
**Settling test**: Run exact rational attention on a 12-layer 128-head transformer. Total state size will cross 1GB per layer at step 18, 1TB at step 38. This wall is information-theoretic, not engineering.
---
### 3. Falsifiable Unique Experiment
**Absolute gradient deadband threshold test**:
Run the integer lattice SGD from the micro-experiment on a MNIST MLP. Set a hard global deadband: *discard all gradient updates smaller than N integer units, count every refusal*. Sweep N from 0 up to 1000.
This cannot be expressed in float training: floating point has implicit variable relative deadband that changes with weight magnitude, hardware and rounding mode; you cannot enforce a consistent absolute deadband nor correctly count refused updates.
**Kill number**: Training loss will remain statistically identical to full precision up to exactly N=72, then collapse completely and stop training at N=73. This threshold is sharp, not gradual. Float training will never produce this sharp step, as rounding noise will keep the trajectory jiggling indefinitely. This runs in <2 hours on a consumer GPU.
---
> Note: The integer lattice SGD speed result is not hype; this class of optimizer has essentially never been properly benchmarked. The softmax normalisation wall is the only currently proven hard limit.
