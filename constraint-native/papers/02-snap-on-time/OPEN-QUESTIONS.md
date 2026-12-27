# Open questions — 02 Snap-on-time

Ranked by expected value to the programme. Each: falsifiable form,
why it matters, smallest settling test sized for a minimal agent,
touches (papers/crates), status. Reviewers add questions here (marked
with round). Updated each iteration.

## Q1. Does burstiness predict the winner on a real stream?
- Falsifiable: dwell fraction (share of time |dx/dt| below 10% of peak)
  predicts snap-vs-fixed MSE ratio monotonically across ≥5 real streams
  (sensor log, agent-check log, splat scene motion); if any high-dwell
  stream prefers fixed at equal budget, the contract rule 1 is wrong.
- Why: every number in PAPER.md is synthetic; this is the external-validity gate.
- Smallest test: replay one logged stream through `experiments/sim.py`
  strategies offline; report dwell fraction + MSE ratio. ~1 hour.
- Touches: 01, 03, sensor-geometry, agent-perception. Status: open.

## Q2. Edge vs level tells in the actual crates — which did we build?
- Falsifiable: agent-perception / sensor-geometry tell implementations
  are edge-triggered (fire once) or level-triggered (persist/retry);
  if edge, injecting 10% tell loss in their own harness degrades them
  below their fixed baseline (predicted by miss sweep).
- Why: if edge, the fleet is carrying the catastrophic failure mode
  this paper found, in production-shaped code.
- Smallest test: read the tell code path; classify; if edge, one
  fault-injection run. ~1 hour, read-only first.
- Touches: agent-perception, sensor-geometry, 05. Status: open.

## Q3. (cross-topic, negative space) Who prices the tell channel itself?
- Falsifiable: in a two-level system (cheap tell + expensive act), total
  cost at equal MSE is minimised at an interior tell quality, not at
  "best possible tell"; sweep tell latency/cost jointly and find the
  optimum or show monotonicity.
- Why: this paper prices latency and break-even separately; nobody in
  the programme budgets the *watcher*. Paper 05's e-process peeking is
  the same shape with validity currency — is there one watcher-budget
  theory for both?
- Smallest test: extend sim with tell cost c/step + latency L grid;
  contour MSE at equal total budget. ~2 hours.
- Touches: 05, 01, 04 (liquid watcher?). Status: open.

## Q4. False tells × tight budget: bankruptcy threshold?
- Falsifiable: false-tell rate f and budget N have a sharp boundary
  f·T ≈ N − (true tells) beyond which snap collapses below fixed;
  locate it in sim.
- Why: false tells looked free in PAPER.md only because budget was slack;
  adversarial/noisy environments live on the other side.
- Smallest test: grid f × N in existing sim. ~30 min.
- Touches: 03 (splat events), 05. Status: open.

## Q5. (cross-topic, negative space) Snap timing for *decisions*, not estimates?
- Falsifiable: when the action is an irreversible decision (publish,
  actuate, merge) rather than a refreshable estimate, optimal timing
  shifts from crossing-triggered to deadline-triggered as irreversibility
  cost rises; find crossover in a sim with asymmetric stale/early costs.
- Why: papers 04/06 are full of irreversible agent decisions timed by
  clock or by vibe; this paper only prices refreshable estimates. The
  negative space: nobody asks when *not* to snap.
- Smallest test: add early-action penalty to sim; sweep penalty × strategy. ~2 hours.
- Touches: 04, 06, 01. Status: open.

## Q6. Predictive adaptive: can forecasting close the gap without tells?
- Falsifiable: an adaptive scheduler with a dwell/jump forecaster
  (e.g. hazard-rate estimate) reaches ≥80% of snap's bursty gain with
  no tell channel; if not after honest tuning, tells are necessary, not
  merely convenient.
- Why: H5 falsified for naive adaptives; the strong version is untested
  and is the best boring alternative.
- Smallest test: hazard-adaptive variant in sim, same seeds. ~2 hours.
- Touches: 01. Status: open.

## Q7. Multi-stream budget contention: snap fairness/starvation?
- Falsifiable: K streams sharing one action budget, snap allocation
  starves the quietest stream's worst-case staleness beyond fixed
  allocation's bound; measure worst-stream stale run vs K.
- Why: fleet checking (05) and multi-camera sensing share budgets;
  per-stream contract may not compose.
- Smallest test: K=4 bursty streams, shared N, in sim. ~2 hours.
- Touches: 05, 03. Status: open.

## Q8. δ adaptation online: track budget, not a constant?
- Falsifiable: δ adjusted by remaining-budget pacing (raise δ when
  spending too fast) beats fixed-δ snap in chirp without losing bursty.
- Why: chirp bankruptcy is δ's fault as much as deadline's; rule 5
  currently says "re-derive δ" with no mechanism.
- Smallest test: pacing-δ variant, chirp+bursty seeds. ~1 hour.
- Touches: 03. Status: open.

## Q9. (review round 2) Hybrid switcher: fixed↔snap by recent dynamics?
- Falsifiable: a switcher estimating dwell fraction online and choosing
  fixed vs snap_level per window matches the better of the two within
  20% MSE in every regime (bursty/uniform/smooth/chirp); failure in any
  regime bounds how automatic the contract can be.
- Why: contract rule 1 currently needs a human to classify the stream.
- Smallest test: windowed dwell estimator + switch in sim, same seeds. ~2 hours.
- Touches: 01, 03, 05. Status: open.

## Q10. (review round 2) Detector noise: δ-crossing with measurement error?
- Falsifiable: adding Gaussian noise σ=0.3δ to the tell detector's view
  of x degrades snap_level bursty MSE by <2× (level retry absorbs noise)
  but edge snap by >5×; measure both.
- Why: exact-detector idealisation is the paper's biggest modelling debt;
  real tells (CUSUM, comparators) are noisy.
- Smallest test: noise parameter in tell generation, σ sweep. ~1 hour.
- Touches: sensor-geometry, 05. Status: open.

## Q11. (review round 1, cross-topic) Adversarial signals against snap?
- Falsifiable: an adversary who knows δ and the pacing rule can construct
  a signal (bounded amplitude/slew) where snap_paced MSE ≥5× fixed while
  fixed stays near its bursty value; construct it or prove a bound.
- Why: deadline bankruptcy shows snap has attack surface fixed lacks;
  agent-checking (05) faces adversarial worlds, not just bursty ones.
- Smallest test: hand-construct sub-δ oscillation + rare large jump;
  measure in sim. ~1 hour. Touches: 05, 01. Status: open.

## Q12. (review round 1) Is fixed really minimax, or dominated by random?
- Partially answered in revision: random sampling MSE bursty .237 /
  uniform .136 / smooth .056 vs fixed .114/.028/.011 — fixed dominates
  random in all tested regimes. Open remainder: jittered-fixed
  (interval ±50%) vs fixed under adversarial phase alignment.
- Smallest test: phase-aligned triangle wave vs jittered fixed. ~30 min.
- Touches: 01. Status: open (remainder).

## Q13. (review round 3) Formal bound: level-tell staleness vs fixed?
- Falsifiable: prove (or refute by counterexample in sim) that level-tell
  snap with retry R, latency L, miss p bounds expected post-jump
  staleness by L + R/(1-p), vs fixed's T/N worst case and edge-tell's
  unbounded (dwell-length) staleness; check bound tightness across p.
- Why: contract is currently empirical; a bound is what makes it a
  design rule other papers (03, 05) can cite.
- Smallest test: analytic derivation + sim check at p∈{0,.3,.7}. ~2 hours.
- Touches: 03, 05, 01. Status: open.
