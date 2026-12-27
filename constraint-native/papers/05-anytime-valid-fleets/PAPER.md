# Anytime-valid monitoring for agent fleets: peek continuously, stay valid, carry the proof

Paper 05, constraint-native papers programme. Draft 2026-12-27.
Near-misses: 04 (constraint-native models — decides; this monitors),
06 (greenhorn bootstrapping — grows agents; this watches them).
All numbers re-derived from `experiments/` (seeded, checksummed,
`python3 experiments/run_all.py`, ~2 min, numpy only). Brief claims that
did not re-derive are reported as negatives, not smoothed over.

## Abstract

Operators of agent fleets peek continuously and stop agents when worried;
that behaviour destroys fixed-horizon error guarantees. We evaluate an
e-process (betting test-supermartingale) monitor as a fleet instrument:
a shared family false-alarm budget α that survives arbitrary peeking and
optional stopping (Ville's inequality), budget-typed stopping (observation
budget exhausted without crossing = counted refusal, never silent pass),
and proof-carrying alerts (wealth path + λ rule + outcome-log hash;
specified here, verifier not yet implemented — Q3).
Single-stream: at α=0.05, peeking every step to n=1000, naive repeated
|z|>1.96 rejects a true null 43.7% of the time (53.5% by n=5000; brief
claim 0.531 re-derives at the longer horizon), while the plug-in betting
e-process rejects 3.3% (brief range 0.026–0.037 ✓). Power at p=0.6 is
0.9997 with median stop 177 (brief: 0.999, median 234 — power ✓, median
is λ-rule-dependent; oracle-Kelly λ gives 117). Betting confidence
sequence width at n=1000 is 0.102 (brief 0.107 ✓) vs 0.062 fixed-n CI —
the price of anytime validity with a non-hedged CS. Fleet (M=50 agents,
baseline success 0.90, family α=0.05, horizon 2000): e-process family
false-alarm 0.035 under continuous peeking, naive peeked window test
0.934, exact fixed-horizon batching 0.035; median step-fault
(0.90→0.75) detection delay 122 obs vs 500 for batching (4.1×), drift
delay 673 vs 1000. **Negative:** the brief's multi-hypothesis guard claim
(e-BH 2–10× Holm discoveries under weak-many signal) did **not**
re-derive — e-BH found 0.58× (m=100) and 0.25× (m=500) Holm's true
discoveries, tying under sparse-strong (≈1.0×); its validity and the
600/600 shortcut=brute-force identity did re-derive. Betting-wealth
e-values are too conservative to power e-BH at these settings.

## 1. Frame: declare the budget

Constraint-native monitoring declares three budgets up front: the
false-alarm budget α (family-wise, over the whole fleet and all peeking),
the observation budget per agent (cost), and the delay budget (how long a
fault may run). A monitor that cannot state all three is a dashboard, not
an instrument. E-processes are the natural carrier for the first: wealth
W_t ≥ 0 with E[W_t | past] ≤ W_{t−1} under the null gives, by Ville,
P(sup_t W_t ≥ 1/α) ≤ α — validity at every stopping time, including
"the operator got nervous at 3 a.m." (Vovk & Wang 2021; Ramdas et al.
2023). Bonferroni over agents (threshold M/α) needs no independence
assumption for the family bound. Predictability check (review round 1):
λ_s is a function of X_1..X_{s−1} and s only — shrinkage (s−1)/(s−1+10)
is deterministic in s, clipping and trailing-window means are functions
of the past — so E[1+λ_s(X_s−μ)|past]=1 under the null and W is an exact
test martingale, not an approximation. The alert artefact is the wealth path
plus the λ rule plus a hash of the outcome log: a third party recomputes
W and checks the crossing without trusting the monitor — a proof-carrying
alert, the monitoring analogue of paper 04's proof-carrying decisions.

Prior art and negative space are in PROPOSAL.md (Waudby-Smith & Ramdas
2024 hedged WSR CS; Howard et al. 2021 empirical-Bernstein CS; Wang &
Ramdas 2022 e-BH; Wald SPRT; Lan–DeMets alpha-spending; SRE burn-rate
alerts and CUSUM as practice baselines without peeking guarantees).
Nobody in that literature treats the fleet — many streams, shared budget,
drift vs step faults, auditable alerts — as the unit. That is the claim
here, and it is an engineering claim, not a new theorem.

## 2. Method

Betting e-process for bounded outcomes X∈{0,1}, null mean μ:
W_t = Π (1 + λ_s (X_s − μ)), λ_s predictable (past data only).
Single-stream λ_s = clip((mean_{s−1}−μ)/(μ(1−μ)), ±0.9)·(s−1)/(s−1+10)
(plug-in Kelly direction with shrinkage). Fleet λ uses the trailing-100
mean (predictability is all validity needs; trailing window keeps λ
responsive after a long healthy history that would dilute a cumulative
mean) and is one-sided (detect drops from μ=0.90), clipped to [−3,0],
which keeps every factor positive. CS by grid inversion of the same
wealth over μ (predictable λ(μ) per grid point). Multi-hypothesis guard:
per-agent final wealth as e-value, e-BH at q=0.10 vs Holm at α=0.10.
Fleet baselines at equal *nominal* family α=0.05: naive trailing-200
window test peeked every step (exact binomial threshold at α/M — see §4
for why exact matters), and fixed-horizon batching (same window test at
t∈{500,1000,1500,2000}, α/(4M) each). Budget-typed stopping: detection
and refusal rates also reported truncated at observation budget 1200.

## 3. Results

### E1 single stream (R=6000, α=0.05, peek every step from t=20, n=1000)

| Monitor | Type-I (p=0.5) | Power (p=0.6) | Median stop (p=0.6) |
|---|---|---|---|
| Naive \|z\|>1.96 peeked | 0.437 ± 0.006 | 1.000 | — |
| Naive z>1.645 peeked | 0.348 | 1.000 | — |
| E-process plug-in shrunk | 0.033 ± 0.002 | 0.9997 | 177 [IQR 98–291] |
| E-process plug-in unshrunk | 0.039 | 0.999 | — |
| E-process oracle λ=0.4 | 0.047 | 0.999 | 117 |

Horizon sensitivity (R=3000): naive type-I 0.430 / 0.535 / 0.605 at
n=1000/5000/20000 — inflation grows with log horizon, unbounded; e-process
0.036 / 0.044 / 0.044, inside α at every horizon. The brief's 0.531 is
the n≈5000 naive number, not n=1000; stated plainly so nobody cites it
without its horizon. CS width at n=1000: betting inversion 0.102,
Hoeffding-mixture 0.120, fixed-n 95% CI 0.062. Anytime validity costs
≈1.65× width with this CS; hedged WSR (Waudby-Smith & Ramdas) would
narrow it — our CS is deliberately the simple one, and the gap is a
listed limitation, not hidden. Ablation: shrinkage buys type-I
conservatism (0.033 vs 0.039) at median-stop cost vs oracle (177 vs 117);
λ-rule choice moves median stop by ±50%, so any quoted median without
its λ rule (brief: 234) is not comparable.

### E2 guard: e-BH vs Holm — the negative

Shortcut (sorted) e-BH = brute-force definition on 600/600 random
e-vectors ✓. Null validity: e-BH any-false rate 0.001 at q=0.10
(brief validity 0.0253 at α=0.05 — same direction, far more conservative
here). Discoveries (true, mean over R=1000, m=100, n=300): weak-many
(40 agents p=0.58) e-BH 8.9 vs Holm 15.5 (0.58×); sparse-strong (3 at
p=0.80) 3.0 vs 3.0. At m=500 (R=400): weak-many (200 at p=0.56) 3.7 vs
14.4 (0.25×); sparse-strong (3 at p=0.70) 2.99 vs 3.00. **The brief's
"2–10× Holm under weak signal, loses sparse-strong" pattern is inverted
or absent at every setting we ran.** Mechanism (diagnosed, added after review round 1): at n=300, p=0.58,
median log-wealth is 2.39 against an e-BH bar of log(m/(qk))=4.71
(m=100,q=0.10,k=9); only 21% of weak-alternative e-values clear it,
while Holm's per-test bar is cleared by 39% (15.5/40). Mean e-value is
astronomical (heavy right tail) — validity E[E]≤1 under the null holds
(simulated mean 0.76 at p=0.5) but the *median* e-value is weak, and
e-BH spends on order statistics, not means. Holm spends its budget on
the smallest p-values directly. E-BH's advantage in the literature comes
with stronger e-values (likelihood-ratio / stopped e-processes) or
dependence structures where p-value FDR fails; neither held here.
Falsification criterion F4 (PROPOSAL.md) fires: H4 is not re-derived,
and the fleet monitor therefore uses Bonferroni-e (FWER), not e-BH.

### E3 fleet (M=50, μ=0.90, T=2000, family α=0.05)

| Scenario | E-process | Naive peek | Fixed-horizon |
|---|---|---|---|
| Null family false-alarm (R=1000) | 0.035 ± 0.006 | 0.934 | 0.035 ± 0.006 |
| Step fault 0.90→0.75 @500: detection / median delay | 1.000 / 122 [93–160] | 0.988 / 94 | 1.000 / 500 |
| Drift 0.90→0.75 over 500–1500: detection / median delay | 0.9996 / 673 [591–760] | 0.990 / 493 | 0.9996 / 1000 |
| Budget-1200 refusal, step / drift (faulty agents) | 0.000 / 0.421 | 0.012 / 0.069 | 0.010 / 0.817 |

H5 holds for step faults (delay 4.1× better than batching at equal
nominal budget and equal realised FWER 0.035) and shrinks under drift
(1.5×), as predicted. Naive peeking is fastest and worthless: 93% family
false-alarm, 2.7 false alerts per null fleet. Budget-typed reading:
under drift with a 1200-observation budget, the e-process refuses
(inconclusive) on 42% of faulty agents vs batching's 82% — refusals are
counted and priced, not silently passed. Healthy-agent false-alert rate
per agent: e-process 0.0007, batching 0.0007–0.001, naive 0.056.

## 4. Process note: the baseline that lied first

First fleet run used normal-approximation window thresholds; fixed-horizon
FWER came out 0.147 at nominal 0.05 — the Gaussian tail at p=0.90,
window 200, level 0.00025 is anti-conservative by ≈3× (skewed binomial
tail). Switching both window baselines to exact binomial thresholds
restored batching to 0.035 and left naive peeking at 0.934 (its inflation
is peeking, not approximation). Lesson recorded for the programme: at
fleet multiplicity, per-test levels are far-tail levels, and
normal-approximation alerting thresholds are a false-alarm source
independent of peeking. Any SRE-style burn-rate threshold calibrated by
z-score at these levels inherits this.

## 5. Limitations (honest)

- Bounded [0,1] outcomes only. Latency/cost are unbounded; truncation or
  sub-exponential CS needed (OPEN-QUESTIONS Q6).
- CS wider than hedged WSR; plug-in λ not growth-optimal early
  (median stop 177 vs oracle 117).
- Equal *nominal* budget ≠ equal *actual* false-alarm: e-process and
  batching both realised 0.035 here (coincidence of settings), naive
  realised 0.934 — its delay advantage is bought with false alarms.
  Calibrated-budget comparison is Q1, the top open question.
- Synthetic independent Bernoulli agents. Union bound keeps family
  validity under correlation; delay numbers will not transfer literally.
  Correlated-failure delay is Q5.
- CS grid inversion is O(n·grid) per evaluation, O(n²) if recomputed
  from scratch every step; incremental wealth is O(1)/step. Peek cadence
  trade-off is Q10.
- E-BH negative is for betting-wealth e-values at q=α=0.10; stronger
  e-values could reverse it. That is a claim about our construction,
  stated as such.

## 6. Falsification status

F1 (validity) not triggered. F2 not triggered (inflation 8.7×α at
n=1000). F3 not triggered (step delay ratio 4.1×). **F4 triggered**:
guard discovery claim not re-derived; paper narrowed accordingly.
F5 not triggered (CS 1.65× fixed-n width).

## 7. Open problems for a minimal agent

See OPEN-QUESTIONS.md — ranked, falsifiable, smallest settling test each.
Top: Q1 calibrated-budget delay comparison; Q3 proof-carrying alert
verifier (<1 s at n=10⁴, tamper-evident); Q4 joint
observation/false-alarm/delay budget frontier (cross-topic 01/02/05).

## References

- Waudby-Smith & Ramdas (2024). Estimating means of bounded random
  variables by betting. JRSS-B 86(1).
- Vovk & Wang (2021). E-values: calibration, combination, and
  applications. Ann. Statist. 49(3).
- Ramdas, Grünwald, Vovk & Shafer (2023). Game-theoretic statistics and
  safe anytime-valid inference. Statist. Sci. 38(4).
- Howard, Ramdas, McAuliffe & Sekhon (2021). Time-uniform, nonparametric,
  nonasymptotic confidence sequences. Ann. Statist. 49(2).
- Wang & Ramdas (2022). False discovery rate control with e-values.
  JRSS-B 84(3).
- Wald (1945). Sequential tests of statistical hypotheses. Ann. Math.
  Statist. 16(2). Page (1954). Continuous inspection schemes. Biometrika.
- Google SRE Workbook, alerting on SLOs (burn-rate practice baseline).

## Review log

See reviews/ — comments and author responses as files, ≥3 distinct models.
