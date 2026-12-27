# Author responses to review rounds

Reviewers received a condensed brief (claims + numbers), not full text;
points already answered in PAPER.md/PROPOSAL.md are marked as such rather
than counted as revisions. Raw reviews: `round*-raw.txt`. Seat failures
recorded at bottom — process is part of the record.

## Round 1 — qwen4:35b-a3b (Thor ollama), verdict: major revision
1. Bursty regime uncharacterised / no phase diagram → **Accepted, done:**
   `experiments/phase.py` dwell×amplitude grid added to PAPER.md §3.
   Snap wins 14/15 cells; losing cell dwell800×amp0.5 (jumps below δ)
   identifies jump-size-vs-δ as the boundary. Regime parameters were in
   code/proposal; now also explicit in results.
2. Pacing rule not formalised → Partially brief artefact (formula was in
   PAPER.md §2); contract §4 now the recommended configuration. Pseudocode
   deferred — sim.py is the executable spec, named as such.
3. Tell cost excluded, break-even misread as cost → **Clarified in text:**
   0.13 action-equiv/step is headroom; comparator-plausible,
   model-call-implausible. Full total-cost table across regimes remains
   open (OPEN-QUESTIONS Q3) — conceded, not done.
4. Latency×regime interaction missing → Conceded, not run; latency sweep
   is bursty-only. Added to Q3 scope. (Uniform snap already loses at
   latency 2; more latency only widens it — direction known, magnitude not.)
5. Fault tolerance threshold → Answered in data, now stated plainly:
   edge tells tolerate ~no misses (crossover p≈0.05–0.1); level tells
   tolerate 30% and match deadline at 70%. That asymmetry is the finding.
Minor: CIs/paired stats added to §3 (30/30 seeds bursty, 0/30 uniform);
PSNR proxy defined in abstract/proposal; pre-registration scope clarified
in §2 (hypotheses locked, two strategies post-pilot, disclosed).
Reviewer questions added: Q11 adversarial signals, Q12 random/minimax
(random baseline run in revision: fixed dominates random everywhere).

## Round 2 — Qwen3-Coder-30B-A3B (Thor :8001), verdict: major revision
1. 6.7× not robust / no noise-latency-miss costs → Partly brief artefact:
   latency and miss sweeps exist and *do* erase the win (reported).
   Detector noise genuinely unmodelled → Q10 added.
2. Level vs edge not compared → Brief artefact: miss30 edge .699 vs
   level .058 is the comparison; table in PAPER.md §3. Overhead: level
   retry is tell-channel traffic, unpriced — conceded under Q3.
3. Paced deadline one case, no significance → Brief artefact: 30 paired
   seeds; paired CIs now in §3. N-sweep exists (25/50/100/200/400).
4. Adaptive claim unclear → Text tightened: AIMD bursty .211 vs fixed
   .114 (worse), uniform .033 vs .028 (worse), smooth .022 vs .011
   (worse); "never beats fixed" stands with numbers.
5. False-tell gain negligible → Agreed as stated in paper: cheap *while
   budget slack*; tight-budget interaction is Q4, untested.
Reviewer questions added: Q9 hybrid switcher, Q10 detector noise.

## Round 3 — wide4-gemma3-sft2 (Thor ollama), verdict: reject
Mostly brief-compression artefacts (baselines, definitions, algorithm
parameters are in PAPER.md/sim.py; "budget slack" now defined where used:
actions unused because tells fired fewer times than N). One substantive
point accepted: **no theoretical justification** — added the staleness
bound sketch to PAPER.md §4 (level: L + R/(1−p); fixed: T/N; edge:
unbounded in dwell) and Q13 to formalise it. Reviewer is a small local
SFT model; verdict weighted accordingly, point taken anyway.

## Seat failures (recorded, not hidden)
- ProArt Claude Code headless: weekly limit hit, resets 2027-01-01.
- ProArt zcode (GLM): insufficient balance / no resource package.
- Thor nemotron-3-nano:30b: no response in ~10 min, broken pipe.
- Thor kimi: monthly quota exhausted (429).
- thor-ask / cf-ask: not found on PATH on Thor or locally in this lane;
  used Thor ollama + :8001 endpoints directly instead.
