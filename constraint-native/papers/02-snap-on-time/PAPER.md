# Snap-on-time: when is a decision with a budget

Paper 02, Constraint-Native Papers programme. Draft 2026-12-27.
Proposal (pre-registered): `PROPOSAL.md`. Experiment: `experiments/`
(one-command rerun `./run.sh`, seeded, checksummed). Open questions:
`OPEN-QUESTIONS.md`. Reviews: `reviews/`.

**Near-miss routing.** If you want the umbrella frame (budget/law/floor,
feasible set in the construction), that is paper **01**. If you want
rendering specifically — mass budget and error countdown in Gaussian
splatting — that is paper **03**; this paper supplies its timing rule.
**Goes with:** 01 (frame), 03 (splat timing), 05 (anytime-valid monitoring:
peeking continuously is the checking case of this paper, with validity
instead of staleness as the currency).

## Abstract

An agent that senses, checks, or renders cannot act continuously; each
action spends budget. Fixed-rate timing spends it by the clock.
Snap-on-time spends it at boundary crossings, when a cheap tell says the
held estimate is about to be wrong. In a unified seeded simulator
(30 paired seeds/regime, budget N=200 actions over T=10,000 steps, three
metric lenses — sensing MSE, checking stale-sign fraction, rendering PSNR
proxy — on the same runs), snap in dwell-and-jump worlds cuts MSE 6.7×
(0.017 vs 0.114) and stale decisions 6× (0.004 vs 0.024) while using
22 of 200 actions. It loses, predictably and measurably, where there is
no stillness to harvest: uniform motion (1.5× worse MSE), smooth motion
(2.9× worse), and it has an error floor set by the crossing threshold δ
that fixed rate undercuts as budget grows. The sharpest result is about
the tell channel, not the timing: an *edge-triggered* tell (fires once at
crossing) that misses 10% of crossings already makes snap worse than
fixed (MSE 0.20 vs 0.114), and dead tells are catastrophic (2.43, stale
44%). A *level-triggered* tell (condition persists, retries) degrades
gracefully — at 30% miss it still beats fixed 2× on 21 actions. A
deadline fallback bounds staleness but can bankrupt the budget at low N
or in accelerating worlds; pacing deadline spends against a reserve for
future tells fixes the bankruptcy (N=50 bursty: MSE 0.034 paced vs 0.84
unpaced vs 0.40 fixed). Tell latency is itself budget: 30 steps of tell
latency erases snap's entire bursty advantage. Conclusion: snap-on-time
is not "sample on events"; it is a contract — level-triggered tells,
latency priced, deadline paced — and outside that contract fixed rate is
the honest default.

## 1. The decision

Every sense/check/render loop answers *when* before it answers *what*.
Fixed rate answers with the clock: act every T/N steps regardless of the
world. That is optimal exactly when the world changes uniformly — and
wasteful exactly when it doesn't: it spends actions re-confirming
stillness and arrives late, by up to a full interval, at every jump.

Snap-on-time answers with the world: hold the estimate, watch a cheap
tell channel, and spend the expensive action when |x − x̂| crosses a
threshold δ. The budget question becomes a contract question: what does
the tell cost, how late is it, how often does it miss, and what happens
when it dies?

This unifies three literatures that rarely share accounting:
event-triggered control (act on state-error trigger), send-on-delta /
level-crossing sampling (sample on level crossing), and variable frame
rate (render where motion is) — with anytime algorithms as the dual
(fixing when you must stop vs choosing when to start). Prior art and
what each does not establish: PROPOSAL.md.

Motivating in-house reports (sensor-geometry snap tilt ≈0.5× error,
range 1.5–5×, edge latency 14 ms vs 360 ms; agent-perception reliable
tell 0 stale/55 vs fixed-500 10,611 stale/200, missed tells worse than
fixed; t-minus splat events +3.17 dB bursty) are treated as hypotheses
about mechanism. **Deficit:** this package does not re-derive those
crates' internal numbers (unmatched budgets/denominators in the reports);
it tests whether the shared mechanism survives equal-budget,
adversarial-regime comparison. Registry versions for those crates were
not verified in this lane and must be before external citation.

## 2. Method

Simulator, strategies, regimes, metrics, seeds: PROPOSAL.md §Experiment
design, implemented in `experiments/sim.py` (stdlib only). Two
**post-pilot additions, disclosed**: (i) `snap_level`, a level-triggered
tell that retries every 20 steps while |x−x̂|≥δ, added after the pilot
showed edge-tell misses were catastrophic — the edge/level distinction
became a finding, not a tuning knob; (ii) `snap_paced`, deadline spends
allowed only from budget surplus (`used < N·(0.3+0.7t/T)`), added after
unpaced deadline bankruptcy at low N; plus a budget-paced cap on the
AIMD adaptive baseline. Pre-registered strategies are unchanged and
reported alongside.

## 3. Results

Mean over 30 paired seeds; MSE 95% CI in `experiments/results.json`.
Paired per-seed differences (fixed − snap MSE): bursty +0.097 ± 0.015,
snap better in 30/30 seeds; uniform −0.0132 ± 0.0005, snap better in
0/30; bursty miss-30% level-tell +0.056 ± 0.010, 30/30. The headline
effects are not seed noise; regime choice is the whole variance.
N=200, T=10,000, δ=0.35, tell latency 2 unless stated.

| Regime | fixed MSE/stale/used | snap (edge) | snap+deadline | snap_level | snap_paced | adaptive-AIMD |
|---|---|---|---|---|---|---|
| bursty | .114 / .024 / 200 | **.017 / .004 / 22** | .011 / .003 / 78 | .017 / .004 / 22 | .011 / .003 / 78 | .211 / .046 / 112 |
| uniform | **.028 / .005 / 200** | .041 / .011 / 144 | .040 / .005 / 144 | .041 | .040 | .033 / .005 / 194 |
| smooth | **.011 / .003 / 200** | .034 / .006 / 66 | .030 / .009 / 99 | .034 | .030 | .022 / .005 / 154 |
| chirp (accelerating) | .128 / .062 / 200, worst-run 40 | .126 / .047 / 200, worst 120 | .198 / .066 / 200 | .129 | .198 | .508 |
| miss 30% (bursty) | .114 / .024 / 200 | .699 / .159 / 16 | .118 / .026 / 75 | **.058 / .013 / 21** | .118 | .211 |
| miss 70% | .114 | 1.42 / .328 / 7 | .237 / .053 / 70 | .239 / .050 / 19 | .237 | .211 |
| cuts, dead tell | .114 | 2.43 / .441 / 1 | .316 / .069 / 67 | 2.43 | .316 | .211 |
| false tells | .114 | .014 / .004 / 41 | .011 / .003 / 88 | .014 | .011 | .211 |

Reading the table as the three tasks: sensing = MSE column; checking =
stale column (bursty snap 0.4% stale vs fixed 2.4% at 1/9 the checks;
dead-tell snap 44% stale — a checker that trusts a dead tell is worse
than no checker); rendering = PSNR proxy, bursty snap +8.3 dB over fixed
(−10·log10 ratio), uniform snap −1.7 dB. The t-minus +3.17 dB bursty
report is the same sign and a plausible magnitude for a less extreme
burstiness; we do not claim it as re-derived.

**Where snap wins and why.** Bursty: 6.7× MSE, 6× stale, jump latency
10 vs 23 steps, on 22 actions. At matched spend (budget sweep, bursty
N=25) fixed MSE is 0.73 vs snap 0.11 — the win is timing, not budget.
Fixed MSE falls ~1/N; extrapolating, fixed needs ≈1,300 actions to match
snap's 22-action MSE, so the tell channel could cost up to ~0.13
action-equivalents per step before break-even *in this regime* (H6;
extrapolation, labelled as such). In uniform/smooth regimes break-even
tell cost is negative: snap loses even with free tells.

**Where snap loses, with mechanisms.**
1. *Error floor.* Snap tolerates error up to δ by construction; its MSE
   floors near the δ-scale (uniform 0.041 at N=200 and N=400 alike),
   while fixed keeps improving (0.028 → 0.007). Generous budget +
   continuous motion ⇒ fixed. δ sweep (bursty): δ=0.15 → MSE .010/25
   actions; δ=1.0 → .160/14, worse than fixed. δ is a budget dial, not
   a constant.
2. *Edge tells are fragile.* Miss sweep (edge): p=0 → .017; p=0.1 →
   .20 (already worse than fixed); p=0.3 → .70; p=1 → 2.43. A missed
   edge tell re-arms the reference, so the error persists until the
   *next* crossing — one miss buys a whole dwell of staleness (worst
   stale run 819 steps at p=0.3 vs fixed 44). Level tells self-heal:
   miss-30% MSE .058, miss-70% .239 on 19 actions (≈ deadline version's
   .237 on 70). **Design rule: tells must be level-triggered (a
   condition that persists), never edge-triggered (an event that
   passes), unless a deadline bounds the damage.**
3. *Deadline bankruptcy.* Unpaced snap+deadline at bursty N=50: MSE
   0.84 — worse than fixed (0.40) and pure snap (0.017) — because
   deadline spends during stillness exhaust the budget before jumps
   arrive. In the chirp, deadline variants exhaust early and finish
   blind (worst-run 124 vs fixed 40). Pacing deadline spends against a
   reserve fixes low-N bursty (N=50: .034; N=25: .58 vs fixed .73,
   though pure snap .11 still wins there — insurance premium at tiny
   budgets) but not the chirp, where tells themselves bankrupt.
   **The deadline is a bet on world speed, and an unpaced bet can lose
   the whole budget.**
4. *Latency is budget.* Tell latency sweep (bursty snap): 0 → .007;
   2 → .017; 10 → .056; 30 → .142 (worse than fixed). Each latency step
   is paid at full jump-error squared. The sensor-geometry 14 ms vs
   360 ms edge-latency report is, in this accounting, the whole game:
   a slow tell is a fixed-rate sampler with extra steps.
5. *False tells are cheap — while budget is slack* (slack = tells fire
   fewer times than the N-action budget, so spare actions exist).
   False-tell regime snap improves (.014, 41 actions): false alarms act
   as accidental deadline spends. Untested interaction: false tells × tight budget,
   where they should bankrupt like the chirp (OPEN-QUESTIONS Q4).
6. *Adaptive without tells is not the answer here.* Rate-adaptive was
   poor everywhere (bursty .54); budget-paced AIMD better (.21 bursty,
   .033 uniform, .022 smooth) but never beats fixed in bursty and
   collapses in the chirp (.51). It learns speed only after acting, so
   jumps always bill it one long interval. H5's "safe middle" is
   falsified for these adaptives; a predictive adaptive is an open
   question, not a result.

**Phase diagram (review round 1, `experiments/phase.py`, 15 seeds/cell).**
Snap/fixed MSE ratio over dwell mean {50…800} × jump amplitude
{0.5,1,2}: snap wins 14/15 cells (ratios 0.10–0.77); the losing cell is
dwell 800 × amplitude 0.5 (ratio 1.61), where most jumps are below δ and
snap is blind to them while fixed eventually notices. The regime boundary
is jump-size-vs-δ, not dwell alone — a δ mis-set for the world's jump
scale silently converts snap into dead-tell snap. Random-sampling
baseline (same N): MSE bursty .237 / uniform .136 / smooth .056, worse
than fixed everywhere tested; fixed is not dominated by random here
(jittered-fixed under adversarial phase remains open, Q12).

**Hypothesis verdicts (pre-registered).** H1 confirmed (≥2×, got 6.7×).
H2 confirmed (uniform/smooth loss). H3 confirmed, stronger than stated
(crossover at p_miss≈0.05–0.1 for edge tells). H4 **partially falsified**:
deadline bounds staleness (worst-run 131 vs 1840 dead-tell) but
unpaced it bankrupts; paced version meets the spirit at N≥50, not at
N=25 or in chirp. H5 falsified as stated. H6 answered as break-even
estimate above. Falsification criteria 1–3, 5: not triggered (snap
bursty gain ≫1.3×; no uniform win; snap does fall below fixed;
adaptive does not match snap). Criterion 4: triggered for unpaced
deadline — claim narrowed to paced deadline, recorded here rather than
edited into the proposal.

## 4. The contract (design rules that survive)

1. Snap only where stillness exists to harvest; measure burstiness
   (dwell fraction) before choosing timing, per stream.
2. Tells level-triggered with retry; edge tells only behind a deadline.
3. Price tell latency in the same units as actions; latency ≥ ~½ mean
   fixed interval erases the win (here 30 vs interval 50).
4. Deadline paced against a reserve for future tells; never let
   insurance spends starve the events they insure against.
5. δ set from budget and error floor tolerance, re-derived when either
   changes; snap with a stale δ is fixed-rate's worse cousin.
6. Fall back to fixed when tell health is unproven: fixed is the
   minimax timing — never best, never catastrophic (worst regime here:
   it is simply itself).

**Why level beats edge, in one bound (review round 3).** After a jump of
size ≥δ, a level tell retries every R steps with miss probability p, so
expected time-to-action ≤ L + R/(1−p) (L = tell latency), independent of
dwell length. Fixed rate bounds it by T/N worst-case, T/2N expected.
An edge tell that misses waits for the *next* crossing: staleness is
dwell-length, unbounded as dwell grows — which is why miss-10% already
loses. Snap's bursty win is exactly L + R/(1−p) ≪ T/2N with actions
spent only at jumps; uniform motion removes the dwell that makes the
inequality pay. Formalising/tightening: Q13.

## 5. Limitations

1-D synthetic signals; exact δ-crossing tell detector (real detectors
have their own error/latency/false-alarm tradeoff — CUSUM territory,
unmodelled); tell monitoring cost priced only as break-even, not
charged; single agent, no budget contention; stale-sign is a toy
decision; PSNR proxy is not perception; chirp/uniform amplitudes and
dwell distribution are chosen, not measured from a real stream. The
in-house crate numbers remain un-re-derived (see §1 deficit). Effect
sizes will move with regime parameters; the qualitative contract
(level>edge, latency pricing, pacing, error floor) is the claim.

## 6. Improve / expand invitations

Sized for a minimal agent; see OPEN-QUESTIONS.md for the ranked list.
Refutations credited: a regime where level-tell snap+pac­ing loses to a
well-tuned adaptive, or a real stream where burstiness doesn't predict
the winner, improves this paper more than agreement.

## References

Åström & Bernhardsson 2002, comparison of Riemann and Lebesgue sampling;
Tabuada 2007, event-triggered real-time scheduling; Heemels, Johansson &
Tabuada 2012, introduction to event-triggered control (CDC); Miskowicz
2006, send-on-delta concept; Dean & Boddy 1988, anytime algorithms;
Zilberstein 1996, using anytime algorithms in intelligent systems; Page
1954, continuous inspection schemes (CUSUM); Basseville & Nikiforov
1993, detection of abrupt changes. Full citations to be completed before
external submission — flagged, not faked.
