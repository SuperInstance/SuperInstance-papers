# Proposal 05 — Anytime-valid / e-process monitoring for agent fleets

Written before running this lane's experiments (2026-12-27). Prior numbers
quoted in the brief are treated as claims to re-derive, not as results.

## Question

An operator running a fleet of agents peeks continuously: dashboards,
alerts, "is this agent degrading?" checks at arbitrary times, for many
agents at once, and stops/restarts agents when worried. Fixed-horizon
tests are invalid under that peeking, and naive repeated z-tests inflate
false alarms severalfold. Can an e-process (test supermartingale) monitor
give (a) a family false-alarm budget that survives arbitrary peeking and
optional stopping, (b) detection delay close to the information-theoretic
floor, and (c) alerts that carry their own proof (the wealth path), at a
compute cost a fleet can pay — and where does it lose to boring
fixed-horizon batching or to Holm-style multiplicity control?

## Prior art

- **Waudby-Smith & Ramdas (2024), "Estimating means of bounded random
  variables by betting"** (JRSS-B): hedged-capital confidence sequences
  (WSR) for bounded means; near-optimal width. Establishes the CS
  machinery; does not address fleets, multiplicity across agents, drift
  onset, or budget-typed stopping.
- **Vovk & Wang (2021), "E-values: calibration, combination, and
  applications"** (Ann. Statist.); **Ramdas, Grünwald, Vovk & Shafer
  (2023), "Game-theoretic statistics and safe anytime-valid inference"**
  (Statist. Sci.): e-values/e-processes, Ville's inequality
  P(sup_t W_t ≥ 1/α) ≤ α, merging. Establishes validity; not fleet
  operations.
- **Howard, Ramdas, McAuliffe & Sekhon (2021)**, time-uniform empirical
  Bernstein / sub-Gaussian confidence sequences (Ann. Statist.).
- **Wang & Ramdas (2022)**, e-BH: FDR control from e-values under
  arbitrary dependence. Relevant to many-agent discovery; controls FDR,
  not family-wise false alarm — the distinction matters operationally.
- **Sequential testing classics**: Wald SPRT (optimal for simple vs
  simple, fixed error rates, no peeking-proof CS), group-sequential /
  alpha-spending (Lan–DeMets) — valid only at pre-planned looks.
- **Observability practice** (SLO burn-rate alerts, Google SRE workbook;
  CUSUM/EWMA control charts, Page 1954): multi-window burn-rate alerts
  are heuristic thresholds with no false-alarm guarantee under continuous
  evaluation; CUSUM is delay-optimal for known shift size but its
  threshold calibration is simulation-based and per-stream.
- **Negative space**: nobody in the above treats the *fleet* as the unit:
  many streams, a shared false-alarm budget typed as a resource, agents
  entering/leaving, drift vs step faults, and an alert artefact a third
  party can re-verify from the logged wealth path alone (proof-carrying
  alert). That is this paper's angle. Near-misses: paper 04
  (constraint-native models / proof-carrying decisions — decides; this
  paper monitors) and paper 06 (greenhorn bootstrapping — grows agents;
  this paper watches them).

## Hypothesis (quantitative, in advance)

- H1. Single stream, Bernoulli null p=0.5, α=0.05, peeking every step to
  n=1000: naive repeated |z|>1.96 type-I ≥ 0.25 (brief claims 0.531 at
  some horizon); plug-in betting e-process type-I ≤ 0.05 (brief:
  0.026–0.037).
- H2. Power at p=0.6 by n=1000 ≥ 0.99, median stopping time in
  [120, 300] (brief: 0.999, median 234).
- H3. A simple (non-hedged) confidence sequence at n=1000, α=0.05 has
  mean width ≈ 0.08–0.13 (brief: 0.107), i.e. materially wider than the
  fixed-n 95% CI width ≈ 0.062 and wider than hedged WSR would give.
- H4. Multi-hypothesis guard (e-BH on per-agent e-values): FDR/FWER
  validity at nominal level (brief validity 0.0253 at α=0.05), sorting
  shortcut identical to brute-force definition on random instances
  (brief: 600/600), 2–10× Holm discoveries under weak-many-signal, and
  *fewer* discoveries than Holm under sparse-strong signal.
- H5 (new, fleet). M=50 agents, shared family budget α=0.05, horizon
  2000 obs/agent: e-process monitor family false-alarm ≤ 0.05 under
  continuous peeking; naive peeked-z at same nominal per-agent threshold
  ≥ 3× that; fixed-horizon batching also ≤ 0.05 but median detection
  delay for a step fault ≥ 1.5× the e-process delay. Under gradual
  drift the e-process advantage shrinks (predicted: delay ratio < 1.5).

## Experiment design

- `experiments/run_all.py`, numpy only, seeded (`numpy.random.default_rng`
  with fixed seeds per experiment), one command, writes
  `experiments/results.json`; `experiments/verify.py` re-checks headline
  inequalities from results.json; SHA256SUMS over code+results.
- E1 single-stream validity/power/CS width (R≥4000 null, R≥4000 alt).
- E2 multi-hypothesis guard: m=100, weak-many (40% at p=0.58) vs
  sparse-strong (3% at p=0.8), n=300/agent; e-BH q=0.10 vs Holm α=0.10
  on exact-ish binomial p-values; shortcut-vs-brute on 600 random
  e-value vectors; null validity R≥2000.
- E3 fleet: M=50, baseline success 0.90; scenarios: null fleet,
  step fault (5 agents drop to 0.75 at t=500), drift (5 agents linear
  0.90→0.75 over t=500..1500). Monitors at equal nominal family budget
  α=0.05: (i) per-agent betting e-process, threshold M/α (Bonferroni
  over Ville), peek every step; (ii) naive peeked z, Bonferroni
  per-agent level α/M, peek every step; (iii) fixed-horizon: z-test
  only at t=500,1000,1500,2000 with α split over agents×looks.
  Metrics: family false-alarm rate, per-fault detection rate, median
  detection delay, alerts emitted. Budget-typed stopping: each agent
  also has an observation budget; exhausting it without crossing =
  counted refusal (inconclusive), never a silent pass.
- Baselines include the strongest boring alternative: fixed-horizon
  Bonferroni batching (valid, simple) — not only the naive strawman.
- Variance: binomial SEs reported with every rate; medians with IQR.
- Ablations: plug-in λ shrinkage on/off (E1); Bonferroni-e vs e-BH
  alerting (E3, if time); peek cadence (every step vs every 10).

## Falsification criteria (in advance)

- F1. If e-process type-I (E1 or E3 null) exceeds α + 3·SE, the validity
  claim as implemented is abandoned (bug or theory misuse), not tuned.
- F2. If naive peeking inflation at n=1000 is < 2× α, H1's framing is
  narrowed to longer horizons and said so.
- F3. If fixed-horizon median delay ≤ e-process delay in the step-fault
  scenario, the fleet claim collapses to "validity only, no speed" and
  the paper leads with that negative.
- F4. If e-BH does not beat Holm under weak-many, or does not lose under
  sparse-strong, H4 is reported as not re-derived.
- F5. If CS width at n=1000 ≤ fixed-n CI width × 1.2, H3's "price of
  anytime validity" framing is wrong and must be rewritten.

## Artefacts

- This directory; experiment package `experiments/` (seeded, checksummed,
  `python3 experiments/run_all.py` rerun, target < 5 min on 1 CPU).
- Prior crates named in the brief (seqe-guard etc.) are *not* re-verified
  here unless their code is in-tree; claims about them are labelled
  "brief claim, re-derived in simulation" vs "registry-verified".
- No git push from this lane (per brief).

## Risks / limitations known in advance

- Bounded data only ([0,1] success indicators); unbounded metrics
  (latency, cost) need truncation/sub-exponential CS — out of scope,
  listed in OPEN-QUESTIONS.md.
- Simple CS wider than hedged WSR; plug-in λ not growth-optimal early.
- Naive recompute of CS by grid inversion is O(n·grid); O(n²) if done
  every step from scratch — incremental wealth is O(1)/step, CS
  inversion is the expensive part.
- Synthetic Bernoulli fleets: real agent outcomes are correlated,
  non-stationary, heavy-tailed in cost; independence across agents is
  assumed for Bonferroni-e validity of the *family* bound only via union
  bound (which needs no independence) but detection-delay numbers will
  not transfer literally.
- Equal *nominal* budget ≠ equal *actual* false-alarm rate: e-process
  is conservative (actual ≪ α), so delay comparisons favour the
  less conservative monitor; a calibrated-budget comparison is an open
  question, not hidden.

## Review log

| Round | Reviewer (model/seat) | Date | Verdict | File |
|-------|----------------------|------|---------|------|
| 1 | Thor qwen4:35b-a3b | 2026-12-27 | Reject | reviews/review-1-thor-qwen4.md + RESPONSES.md |
| 2 | Thor qwen3-coder | 2026-12-27 | Revise | reviews/review-2-thor-qwen3-coder.md + RESPONSES.md |
| 3 | Thor llama3.2:3b | 2026-12-27 | Revise (language) | reviews/review-3-thor-llama32.md + RESPONSES.md |

Seat deficit: ProArt claude (weekly limit), zcode (429), Thor kimi
(quota), nemotron/qwen3.5 (timeouts), cf-ask route not found — see
reviews/RESPONSES.md. Re-review on Claude/GLM seats when quotas reset.
