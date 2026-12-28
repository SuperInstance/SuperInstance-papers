# Open questions — master index

Casey, 2026-12-27: "build lists of open questions for future development
as you go."

Every paper carries its own `OPEN-QUESTIONS.md`: ranked, falsifiable,
sized for a minimal agent to pick up (one bounded experiment, one missing
baseline, one stronger test). This index aggregates across topics and is
updated each iteration.

**Negative-space rule:** questions found in the gaps *between* topics
count double — combining elements reveals dimensions; the unasked question
is approximated by the shadows of others' wiggle room. Each paper must
contribute at least two cross-topic questions naming the other paper(s)
it touches.

## Format per question

- **Q** — the question, one sentence.
- **Why it matters** — what changes if answered either way.
- **Falsifiable test** — the smallest experiment that could settle or
  narrow it, with budget (time/compute) sized for a minimal agent.
- **Touches** — papers/crates it connects.
- **Status** — open / claimed / answered (link to result + checksum).

## Index

| Paper | Questions | Top question | Cross-topic |
|-------|-----------|--------------|-------------|
| 01 constraint-native | 10 | Does the refusal stream predict tuned λ out of sample? | wrong-budget 01×05; refusal timing 01×02 |
| 02 snap-on-time | 13 | Does burstiness predict the winner on a real stream? | watcher budget; irreversible-decision timing |
| 03 splat weave | 10 | Does mass + corrected t-minus survive a real scene? | budget-in-renderer-units law 02/03/04; token-bank monitoring 05/06 |
| 04 constraint-native models | 8 | Does the ledger survive a real LFM delta stream? | Q3/Q4 cross-topic negative space |
| 05 anytime-valid fleets | 11 | Calibrated-budget comparison still open | proof-carrying alerts 04×05; joint budget frontier 01×02×05 |
| 06 greenhorn | 12 | Does selector ranking survive external authorship? | recipe-of-recipes; e-process pricing disclosure failure |
| 07 freecps GPU | 11 | Does I4′ hold in the Rust simulate path? | wrong-exponent audit 01–06; removable Haar rotations |
| 09 exact training | 6 | Does refusal rate predict the generalization gap? | greenhorn-verified runs 06×09; ESP32 micro-training 07×09 |
| 08 esp32 constraint (seed, 2026-12-27) | 10 | Does the preliminary byte saving survive a proper rerun? | watcher power in milliamps 02×08; ledger vs 80 B MTU 04×08; refusals on a silent node 01×05×08 |
| 10 seeded logic (seed, 2026-12-27) | 7 | Does geometric distance predict behavioural distance better than parameter distance on a real seed family? | covering 01×10; picker transfer 09×10; arc-as-law 06×08×10 |

**Iteration 1 total: 75 ranked falsifiable questions** (+6 from paper 09 seed, 2026-12-27), each with a
smallest settling test sized for a minimal agent. Cross-topic questions
count double in re-ranking. Settled/refuted entries stay listed with
their result — a falsified claim is a result, not a deletion.

**Paper 08 (seeded 2026-12-27, proposal stage only)** adds 10 more
(85 total): constraint-native edge sensing and linking on ESP32-class
hardware — RuView (WiFi-CSI sensing, ESP32-S3) as sensing prior art,
NoModem (software LTE, 80 B MTU) as linking prior art, snap + deadband
+ conservation budgets as the claimed discipline. Top question: does
the preliminary host-sim byte saving (11,750 B vs 134,400 B, synthetic
CSI, crude latency detector — preliminary, rerun owed) survive the
seeded E1 rerun? Full list: `papers/08-esp32-constraint/OPEN-QUESTIONS.md`.
Fit analysis: synergy NOTES `2026-12-27-ruview-nomodem-fit.md`.
Standing rule recorded there: no outreach to either upstream author
without Casey's word.

---

## Seeds — Casey's muse1/muse2/muse3 (2026-12-27, NOT started)

Casey placed three exploration files in his Downloads folder on
2026-12-27 (`muse1.md` 62,347 B, `muse2.md` 43,996 B, `muse3.md`
117,258 B; copies archived at `~/workspace/user/muse-seeds-2026-12-27/`
on the Muse VM, md5 9b2eadf8… / 513ed247… / ceced36a…). Casey: "topics
for future research when your current lanes land and we have fleshed out
our other work." Seeds only — no research started.

### S1 — Claim Audit Engine / Millennium Claim Audit Service (muse1)
Navier–Stokes-first auditor returning a calibrated verdict on what was
actually proved, under which hypotheses, and whether it answers the Clay
problem. Components: `canonical-pde`, `lean-audit-worker`,
`residual-audit-worker`, `finite-check-worker`, `interval-cert-worker`,
`verdict-engine`, `audit-api` + `audit-ledger`. Milestones M0 canonical
NS spec → M4 regression test on OpenAI's September claim (expected
verdict `forced_only` or `statement_mismatch`, not `clay_proven`) → M5
public audit API/ledger. Products: ClaimGate API, ClaimGate CI/GitHub
Action, Claim Registry; Claim Certification (pre-publication, residual
certification for CFD/CAE, adversarial audit). Thesis: the bottleneck is
adjudication, not verification; the durable asset is a registry of what
a claim's definitions mean that preserves expert adjudication.
- Q: Does statement-diff + kernel replay + residual audit catch
  forced-only / statement-mismatch claims end-to-end (M4 regression)?
  Touches: papers 01/05/07; Lean pipeline, cfd-rs, sat-solver.
- Q: Does the canonical-statement + proof-audit + witness-audit +
  verdict pattern generalise from Navier–Stokes to Beal / BSD?
- Q: Can expert adjudications be preserved as a reusable registry so the
  next claim costs less expert attention than the last — measurably?

### S2 — Calculation-free adjudication primitives from the early papers (muse2)
Early SuperInstance papers (exact arithmetic, Eisenstein norm
multiplicativity, Kan-extension molting identity, D₆ symmetry) as an
epistemic strategy that attacks representational fidelity, the scarce
layer (corpus: 20.6 MB kernel-checked proofs vs 55.6 KB statements,
218 bespoke definitions). Concrete revisit: extract Quilt's reusable
computation record as a governed primitive (schema, amortisation model,
governance rules, PLATO-tile / adjudication-ledger integration). Seven
science-ready, technology-unrealised tools: Semantic Distance Regulator,
Molt Safety Auditor, Conservation-Law ROI Calculator, Neuromorphic
Sparsity Compiler, Bytecode Hot-Path Optimizer, Exact Geometry
Quantizer, Wigner-D Equivariant Layer Library. Latent tools: exact SO(3)
rotation engine (P04+P09), rate-first anomaly detector (P05),
thermal-aware GPU scheduler (P11+P37). Four candidates: drift-free
navigation (sharpest wedge), deterministic equivariant inference,
lead-time degradation detection, thermal-energy co-scheduling. Product:
self-correcting attitude-address kernel — build the 2D address-jump
kernel first; claim is "the address makes drift legible," not "we never
drift."
- Q: Does rule-mismatch in a 2D Penrose address-jump kernel predict
  injected drift better than a float filter?
- Q: What break-even reuse count makes a governed computation record
  pay, under stated construction/storage/validation/governance costs?
- Q: Which of the seven tools is genuinely universally useful, and what
  product surface (not paper) proves it?

### S3 — Drift as holonomy; encodings, retrieval language, thermal semantics (muse3)
Reframe: in the cut-and-project picture (Penrose / Fibonacci / PGT),
drift is a topological invariant of the path — a cohomology class
H¹(tiling, E_perp) — not float accumulation. Consequences: drift is not
monotonic in step count; it can be cancelled by path choice (inverse
homotopy class); matching rules are a local holonomy detector. Tool:
homotopy-aware state kernel (icosian-ring state, phason norm as
observable error signal, Fibonacci renormalisation contracts phason by
φ⁻¹, Diophantine stability map over SO(3)). Seven novel encoding
families: phason-residue, homotopy-address, substitution-address
(Zeckendorf/Rauzy), associator (octonionic), tiling-program (Wang/
Penrose CA), holographic lattice (exact VSA), window-filter. Plus a
retrieval language (HoTT-for-retrieval; "the type error is the drift";
retrieve-completeness replaces halting) and thermal-address semantics
(calculation as heat diffusion; phantom process as thermal holonomy).
Eight Thor-lab experiments, verbatim: (1) Does exact rational
composition actually beat float over a long chain? (2) Is the holonomy
residue a leading indicator of float drift? (3) Does the quasicrystal
holonomy quantum reproduce on a real lattice walk? (4) Is the thermal
trace correlated with holonomy class? (5) Can a phantom process be
detected by thermal parity before software failure detection? (6) Does
the octonionic associator have a thermal signature? (7) Does the
Fibonacci renormalization contract residue like φ^(−k)? (8) Does
depth-bounded retrieval beat a hash index on the Thor? File's own
sequencing: four load-bearing claims tested first, cheapest falsifiers
earliest; Experiments 6 and 7 abandoned early if null.
- Q: Experiments 1–8 above, each as stated in muse3.md §"Experiment N".
  Touches: papers 02/03/07; PGT, Penrose, Thor thermal rig.
- Q: Is real IMU drift better fit by a continued-fraction (topological)
  model or Van Ness fBm (stochastic) — i.e. is drift correctable by path
  choice or only by filtering?
- Status (all S1–S3): open, unclaimed, seeded 2026-12-27.

## Panel round 2 + polyformalism — added 2026-12-27

Source: synergy NOTES `2026-12-27-deepinfra-panel-r2.md`,
`2026-12-27-polyformalism.md`, `2026-12-27-undeclared-failure-counter.md`.
Raw outputs + costs ($0.2043 for the day) in `~/workspace/deepinfra-panel-r2/`.

- Q: Is refusal inter-arrival CV a usable predictor of the snap-vs-fixed winner?
  Status: **answered — no, as specified.** Local sim (seed 20261227): CV is
  undefined in ~99% of snap-winning traces (selection effect); ρ = −0.31 on the
  refusal-bearing subset. Refusal *count* predicts at AUC 0.999 but is
  near-tautological in-sim. Re-test on the Oracle governor sim still owed.
  Touches: papers 01×02.
- Q: Does snap's advantage fall with coincidence number k at fixed crossing rate?
  Status: **answered — direction yes, magnitudes no.** Monotone decline
  (advantage −1557 @ k=1 → −4706 @ k=16, local sim); snap lost at every k
  under the sim's costs, so the crossover point is cost-regime-dependent.
  Settling test: Oracle governor sim. Touches: papers 02×03.
- Q: Can an undeclared-failure counter (residual clusters + anomalous silence +
  retroactive refusal + unnamed-state actuations) flag an injected hidden
  constraint within 5,000 ticks at ≥0.8 precision and <5 false clusters/100k?
  Status: open, design filed. Touches: papers 01×05; constraint-governor crate.
- Q: Does zhengming gating (no actuation in an unnamed state) convert enough
  silent wrongness into counted refusals to be worth its refusal overhead?
  Status: open. Smallest test: governor A/B with one injected unnamed state
  class; kill if gated arm actuates unnamed >0/100 or loses >1% utility.
  Touches: papers 01×06.
- Q: Do per-class ledgers (γ_c + H_c = C_c, no cross-class compensation) catch
  failures a scalar ledger misses? Status: open. Smallest test: two-class sim,
  100 injected cross-class compensations; kill if detectors tie. Touches: 01×04.
- Q: Does refusal-accretion (each refusal raises the floor by a fixed quantum)
  beat a static floor under probing at equal harm? Status: open. Kill: >1%
  utility loss vs static. Touches: papers 01×02.
- Q: Are constraints that have never refused anything in a paper's experiments
  uncertified? Status: open as an audit practice — apply the polyformal review
  lens (`POLYFORMAL-REVIEW-LENS.md`, 12 questions) once per paper per iteration
  and record which constraints have zero refusals. Touches: all papers.
- Q: Does prompt language change research output materially? Status: open,
  first evidence filed — Chinese prompts independently produced active probing
  (manufactured refusals) from 2 models where English produced passive
  inference; Rust-signature framing produced an inexpressibility claim settled
  by compile failure. Needs a blinded, larger-n replication. Touches: 06×all.

## Deeper-Wonder round — added 2026-12-27

Source: `DEEPER-WONDER.md` (this programme) + synergy NOTES
`2026-12-27-deeper-wonder.md`. DeepInfra panel round 3 (8 calls,
$0.0767, raw in `~/workspace/deepinfra-wonder/out/`) + Qwen4 (Thor) +
mcode-M4 (ProArt) + Muse failure-record curriculum F1–F10.
Convergence: the declared feasible set diverges from the real one by
cumulative consumption, drift/decay, verifier bias, and workaround
loops; memory itself is the least audited constraint, its failures
monotone in T and invisible to the system's own metrics.

- W1: Does a feasible-set trajectory ledger (refusals, set measure, φ̂
  per class) beat static-set prediction? Test: 4-week governor run;
  kill if drift-corrected prediction gain <20%. Touches: 01×04×05.
- W2: Does the corrected refusal count R̂ = Σ_c R_c / (1 − φ̂_c)
  (≈ R + Σ_c φ̂_c·R_c for small φ̂) beat raw R? (Formula corrected
  2026-12-27: false accepts hide refusals, so the correction inflates
  the count, not deflates it — sign error caught by Duet P1, verified
  locally.)
  Test at T=10/100/1000; kill if error improvement never >2% of true
  count or φ̂ ≈ 0. Touches: 01×05.
- W3: Do declared constraints have measurable decay half-lives, and
  does a scheduled stateless re-read (dumb control) beat memory?
  Test: 42 days, orchestrator vs 12 stateless planners, legal-work
  metric; kill the long-horizon direction if gain <12%. Touches: 01×06.
- W4: Does commit-log re-derivation stop cumulative overspend that
  declared-constant checks miss? Test: 40×14-day workflows, injected
  slack-eaters; kill if late infeasible approvals ≥8% absolute or
  treatment/control >0.40. Touches: 01×04.
- W5: What fraction of refusals are worked around (rephrase/split/
  reroute) within 72h? Test: intent-tracking audit; kill the ≥55%
  claim if treatment overspend <35% below control. Touches: 01×05.
- W6: Should memory/failure-record entries carry their own e-value +
  decay half-life instead of inherited trust? Test: corrupt 5% of
  entries; kill if entry-level e-values flag <80%. Touches: 05×06.
- W7: Can an anytime-valid self-e-process on the orchestrator's own
  claim accuracy stay honest? Test: 4 weeks; falsified if the monitor
  stays green through a week containing a known claimed-but-not-done
  or stale-packet event. Touches: 05×06×all.
- W8: Does bounding verification/erratum chains at k=3 (rest
  hash-committed) preserve deadline performance? Kill if bounded
  chains miss a deadline class unbounded chains catch, equal compute.
  Touches: 02×05.
- W9: Is the lagged refusal prior Δ_ℓ real (extinction of an illegal
  proposal only after delayed evidence lands)? Test: N=400, T=200,
  injected claim; kill if net re-proposal drop ≤4.83pp at α=0.01.
  Touches: 01×05.
- W10: Can a full M×T failure-correlation monitor detect a collusive
  subfleet no single-step view can see? Test: synthetic collusion
  5/100 agents, T=10⁴; kill if orchestrator E_T <100 at α=0.01.
  Touches: 05×06.
- W11: Is the binding constraint predictable across episodes (binder
  as path property)? Test: 200 episodes, pre-registered predictions;
  kill if cross-episode e-value <3 by ep.150 or snap-miss gain <10pp.
  Touches: 01×02.
- W12: Is any claimed memory advantage actually memory? Test:
  memory-wipe (k=20) control; kill the claim if wiping erases <70%
  of the advantage. Touches: 06×all. (Negative-space: applies to
  every other W-question's memory arm.)

## Relam-boundary questions (2026-12-27, RELAM-BOUNDARIES lane)

- R1: Is hysteresis general? Paired up/down soundings on 10 live
  constraints, 14 days. Kill the direction programme if median band
  <2% of declared on 9/10, or band width adds <0.05 AUC over refusal
  count for predicting 72h workarounds. Touches: 01×02.
- R2: What is the sounding back-action bound? Probes must not actuate;
  measure drift induced per probe class. Kill a probe design if its
  own back-action exceeds 10% of the band it reports. Touches: 02.
- R3: Does boundary rotation exist in the wild? Monument-mesh resurvey
  on one class, 4 weekly surveys. Kill if displacement never exceeds
  bootstrap noise, or rotation component is always <10% of translation.
  Touches: 01×06.
- R4: Is there a succession index threshold that predicts incidents?
  Native-vs-foreign differential, 50 tasks × 3 classes, quarterly.
  Kill the controlled-burn programme if post-burn drift is not ≥20%
  lower over 30 days at equal task success. Touches: 05×06.
- R5: Census vs counter — which finds undeclared leakage first?
  Green-lane seizure census (3% random inspection of the waved-through)
  vs the passive undeclared-failure counter, same lane, 14 days.
  Kill the loser as primary instrument; keep as cross-check. Touches: 05.
- R6: Is a RelAM exploitation witness (ACES, arXiv:2612.26905) the same
  object as a hysteresis sign-crossing, seen from the other side?
  Formalise both over one constraint model. Kill if no shared
  construction emerges — the two boundary literatures stay separate.
  Touches: 01×03.
