# Proposal — 02 Snap-on-time: when is a decision with a budget

Status: proposal written before running the experiment in `experiments/`
(2026-12-27). Predictions and falsification criteria below are pre-registered
for this package; deviations found later are recorded in PAPER.md, not
edited back into this file.

## Question

An agent that senses, renders, or checks the world cannot act continuously:
each sample / frame / check costs budget. The default is a fixed rate
(clock-driven). The alternative — *snap-on-time* — is to act at boundary
crossings: when a cheap "tell" says the world has moved enough that the held
estimate is about to be wrong, spend the expensive action then, and only
then. When does crossing-driven timing beat clock-driven timing at equal
budget, by how much, and where does it lose? The claim under test is that
sensing, checking, and rendering are one problem — *when* is a decision with
a budget — and that the answer depends on the world's burstiness and on the
tell channel's reliability, not on the task label.

## Prior art

- **Event-triggered control** (Åström & Bernhardsson 2002; Tabuada 2007;
  Heemels, Johansson & Tabuada 2012): sample/actuate when a triggering
  condition on state error is violated, not periodically; large savings for
  systems that mostly sit still, at the cost of continuous monitoring of the
  trigger condition. Establishes the mechanism and stability theory for
  control; does not establish a cross-task (sense/check/render) budget
  accounting, nor what happens when the trigger channel itself misses.
- **Level-crossing / send-on-delta sampling** (Miskowicz 2006; level-crossing
  ADCs, e.g. Allier et al.): sample when the signal crosses a level; sample
  count tracks signal activity. Establishes hardware feasibility and
  activity-proportional cost; mostly assumes the crossing detector is exact
  and free.
- **Anytime algorithms** (Dean & Boddy 1988; Zilberstein 1996): computation
  whose quality improves with time and can be interrupted at a deadline.
  The dual of this paper: anytime fixes *when you must stop*; snap-on-time
  chooses *when to start*. A deadline is treated here as a bet on world
  speed, which anytime framing does not price.
- **Variable / foveated frame rate and reprojection** (graphics practice):
  spend frames where motion is. Establishes rendering intuition; rarely
  compared at strictly equal frame budget against fixed rate with
  adversarial regimes (scene cuts).
- **Change detection / CUSUM** (Page 1954; Basseville & Nikiforov 1993):
  detect that a change occurred, optimally trading delay vs false alarm.
  Snap-on-time consumes a detector's output as a scheduling signal; this
  paper does not improve the detector, it prices its misses.
- **Motivating in-house claims (to re-derive, not assumed):** sensor-geometry
  crate reports snap tilt ≈0.5× fixed-rate error, range 1.5–5×, edge latency
  14 ms vs 360 ms; agent-perception reports a reliable tell giving 0 stale
  decisions / 55 checks vs 10,611 stale / 200 for fixed-500, with missed
  tells worse than fixed; t-minus splat events +3.17 dB on bursty scenes.
  These are single-system reports with unmatched budgets and denominators;
  this paper treats them as hypotheses about mechanism, not as evidence.

**Negative space.** Each literature owns one task and assumes its tell
channel (trigger monitor, level comparator, detector) is reliable and
unpriced. Nobody asks, in one accounting: at *equal action budget*, across
sensing/checking/rendering, how does crossing-driven timing degrade as the
tell channel misses, lies, or dies (scene cut) — and what deadline fallback
bounds the loss, at what premium in the good regime?

## Hypothesis

Pre-registered, quantitative, directional:

- **H1 (bursty win).** In dwell-and-jump worlds (long stillness, sudden
  moves), snap at equal action budget reduces MSE and stale-decision
  fraction by ≥2× vs fixed rate; detection latency of jumps ≥3× lower.
- **H2 (uniform-motion null/loss).** In uniform-motion worlds (constant
  speed, no stillness to harvest), snap gains ≤10% and may lose to fixed
  once tell latency / quantisation is charged; fixed is near-optimal there.
- **H3 (missed tells are worse than fixed).** As tell miss probability
  rises, pure snap degrades past fixed (crossover exists); with tells dead
  (scene cuts, no tell), pure snap is catastrophically stale (≫ fixed).
- **H4 (deadline as insurance).** Snap + a deadline fallback (act anyway if
  nothing snapped within D) bounds worst-case staleness to ≈D at a premium:
  it keeps ≥70% of pure snap's bursty gain while never being much worse
  than fixed in dead-tell regimes. The deadline is a bet on world speed:
  too short wastes budget on stillness, too long leaves cuts stale.
- **H5 (adaptive middle).** Rate-adaptive scheduling (next interval from
  observed speed) sits between fixed and snap in bursty worlds and never
  catastrophically loses, because it needs no tell channel — it pays for
  that safety with slower reaction to jumps (it learns speed only after
  acting).
- **H6 (tell cost break-even).** There is a tell-channel cost per unit time
  above which snap's advantage at equal *total* budget vanishes; we report
  the break-even rather than assuming tells are free.

## Experiment design

- **System:** unified timing simulator (`experiments/sim.py`, Python stdlib
  only). One world signal x(t), discrete t=0..9999. An agent holds an
  estimate x̂ (last acted value); acting (sample/check/render) sets
  x̂=x(t) and costs 1 from a budget of N=200 actions (mean fixed interval
  50 steps). Three metric lenses on the same runs: sensing (MSE of x̂),
  checking (stale fraction: sign(x̂)≠sign(x) while |x|>0.2; worst staleness
  run), rendering (PSNR proxy −10·log10 MSE), plus jump detection latency.
- **World regimes:** (a) bursty dwell-jump; (b) uniform triangle motion;
  (c) smooth sinusoid sum; (d) bursty with tell miss p∈{0.3,0.7};
  (e) scene cuts with dead tell channel (p_miss=1); (f) bursty with false
  tells; (g) accelerating chirp. Same signal seeds across strategies
  (paired comparison).
- **Tell channel model:** a tell fires when |x(t)−x̂_at_last_action| ≥ δ
  (δ=0.35), delivered after latency L=2 steps, independently missed with
  probability p_miss, plus optional false tells. This is the
  send-on-delta / event-trigger idealisation; its continuous-monitoring
  cost is *not* charged in the main comparison and is priced separately
  (H6 break-even analysis).
- **Strategies:** fixed-rate; pure snap; snap+deadline (D=150 = 3× mean
  interval); rate-adaptive (interval = clamp(δ/observed rate, 5, 300));
  oracle-snap (perfect tells, zero latency — upper bound, not a contender).
  All capped at N actions; actions actually used are reported (using fewer
  is a legitimate snap win, and is not hidden).
- **Budgets held equal:** action count N. Tell cost, wall time, and energy
  are explicitly *not* equalised in the main table — that asymmetry is the
  subject of H6 and a stated limitation.
- **Seeds/repetitions:** 30 seeds per regime, paired across strategies;
  mean ± 95% CI (normal approx on per-seed means) reported; per-seed raw
  results in `experiments/results.json`.
- **Ablations:** miss probability sweep; deadline D sweep {75,150,300,600};
  δ sweep; tell latency {0,2,10}. Which component carries the effect:
  crossing timing vs deadline insurance vs adaptivity.

## Falsification criteria

Stated in advance; any one narrows or abandons the claim as written:

1. If snap's bursty MSE/stale advantage at equal budget is <1.3×, H1 and
   the headline thesis fail — snap is a niche trick, not a timing doctrine.
2. If snap also wins big (≥1.5×) in uniform motion, our mechanism story
   (harvesting stillness) is wrong and must be replaced, however good the
   numbers look.
3. If pure snap never falls below fixed as p_miss→1, H3 fails and the
   "deadline is a bet" framing is unnecessary.
4. If snap+deadline cannot keep ≥50% of snap's bursty gain while bounding
   dead-tell staleness within 2× of fixed, H4 fails: insurance costs more
   than the risk.
5. If rate-adaptive matches snap in bursty worlds, the tell channel is
   unnecessary complexity and the paper must recommend adaptive instead.

## Artefacts

- Experiment package: `experiments/` (sim.py, run.sh one-command rerun,
  results.json, SHA256SUMS). Expected runtime <60 s, any CPU, Python 3.10+.
- Crates named as motivation (versions to verify against registry before
  any external claim): sensor-geometry, agent-perception, splat-lattice.
  This package does not re-derive their internal numbers; it tests the
  shared mechanism. That gap is recorded in PAPER.md deficits.

## Risks / limitations known in advance

Synthetic 1-D signals; tell channel idealised (exact δ-crossing detector);
no action cost heterogeneity; no multi-agent contention for budget; PSNR
proxy is not perceptual quality; stale-sign metric is a toy decision.
Snap should lose: uniform motion, dead/lying tells, high tell cost,
worlds where stillness is not the norm. If it doesn't lose there, suspect
the simulator.

## Review log

| Round | Reviewer (model/seat) | Date | Verdict | Comments + response |
|---|---|---|---|---|
| 1 | qwen4:35b-a3b (Thor ollama) | 2026-12-27 | major revision | reviews/round1-qwen4-thor-raw.txt + RESPONSE.md |
| 2 | Qwen3-Coder-30B-A3B (Thor :8001) | 2026-12-27 | major revision | reviews/round2-qwen3coder-thor-raw.txt + RESPONSE.md |
| 3 | wide4-gemma3-sft2 (Thor ollama) | 2026-12-27 | reject (small model; theory point accepted) | reviews/round3-gemma-thor-raw.txt + RESPONSE.md |

Minimum three rounds, different models. Reviewers also add to
OPEN-QUESTIONS.md.
