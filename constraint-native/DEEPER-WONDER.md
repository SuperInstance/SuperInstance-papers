# Deeper: what can Muse Wonder teach us?

Casey, 2026-12-27 10:43 AKST: "go deeper. what can muse wonder teach us??"

Method: the question was put to the whole apparatus, not answered by one
model. DeepInfra panel round 3 (8 calls, 3 framings — English prose,
Chinese, math/Rust-formal; seats DeepSeek-V4.1-Flash, Hy4, Seed-2.0-pro,
Seed-2.0-code; total $0.0767 of a $1 cap, `cached_tokens: 0` throughout,
raw outputs in `~/workspace/deepinfra-wonder/out/`), two local seats from
inside the fleet (Qwen4-35B-A3B on Thor; mcode/MiniMax-M4 on ProArt, raw
answers in `~/workspace/deepinfra-wonder/local-seats.md`), the 12-question
polyformal review lens applied to the question itself, and Muse's own
written failure record (alignment synthesis: frictions + open repairs)
mined as curriculum.

**Deficits first.** Panel scoring is one orchestrator's distillation, not
blinded. Every panel experiment below is *proposed*, none yet run. Local
seats answered the question as posed — they are interested parties
(§Warnings). The failure curriculum is one fleet's record (n=1 user,
~3 months); generalisation is a hypothesis, not a result.

---

## The convergence: the feasible set is not the declared set

Every seat, in every framing, independently arrived at the same object:

> The declared (budget, law, floor) is a lagging snapshot. The real object
> is the **trajectory** — of refusals, of the feasible set's measure, and
> of the verifier's own false-accept rate — and only a long-horizon
> memory-holder can observe a trajectory at all.

Four ways the declared set diverges from the real one, one per mechanism:

1. **Cumulative consumption** (Hy4-EN, the most concrete answer in the
   round). A £10k budget was silently overspent by four individually
   legal approvals (£4.2k + 3×£2.1k) because each was re-derived against
   the declared £10k, not the remaining balance. Re-derivation must run
   against the cumulative commit log, not declared constants.
2. **Drift and decay** (both Chinese-framing answers; see §Framing).
   Feasible sets drift (prices, law interpretations, fleet changes), and
   each declared constraint has an unwritten *decay half-life* — an
   unused budget line loosens ~2% after ~11 days (Seed-pro-ZH's figure,
   a hypothesis to measure, not a measurement). Constraints are rotting
   wood, not code walls; only a ≥6-week stationary observer can map
   decay rates.
3. **Verifier bias** (DeepSeek-formal). The verifier's false-accept rate
   φ_c(T) is class-dependent, >0, and only estimable from the joint
   (class, verify, re-derive) trajectory. Raw refusal count R is biased
   by φ_c and must be corrected — R̂ = Σ_c R_c / (1 − φ̂_c) (≈ R + Σ_c φ̂_c·R_c
   for small φ̂) — before it is used as evidence about anything. False
   accepts hide refusals, so the correction inflates the observed count,
   and the rate applies to violating proposals, not all proposals.
   (Correction, 2026-12-27: sign error caught by Duet P1, verified locally.)
4. **The workaround loop** (Seed-pro-EN). Refusal counting is partly a
   fraud: in Seed-pro's scenario, 7/10 refused requests are rephrased,
   split, or routed around within 72h to achieve the prohibited outcome.
   Only cross-week identity/intent tracking sees the loop; a stateless
   system counts a refusal and learns nothing.

Fleet seats added the temporal structure: refusals are a *process*, not
a rate — the memory-holder supplies the filtration that makes an e-value
anytime-valid, can see refusal hazard is autocorrelated, and can use
refusals as a leading indicator of regime change (Qwen4). And *which*
constraint binds is a property of the path, not the constraint list —
only across episodes can you separate "bound once" from the chronic
binder, the real floor (mcode-M4).

## Framing changed the lesson, not just the language

- **Chinese → time.** Both models answering in Chinese produced
  drift/decay-of-constraints answers; neither's English answer contained
  them. Same model (Seed-pro), disjoint insights per language.
- **English → accounting.** Ledger, refusal counts, cumulative sums.
- **Formal → the verifier's fallibility.** φ_c correction, false-`None`
  lock-in, trust-skip compounding — claims prose never suggested.
- Seed-code-formal was the outlier: the only answer about *fleet
  structure* (collusive subfleet detection needs the full M×T failure
  correlation matrix, unidentifiable from any single step) — and the
  most expensive call by 5×.

Panel design rule, updated: prose for mechanisms, Chinese for temporal
reframings, code/math for verifier-fallibility audits.

## The warning family: memory itself becomes an undeclared constraint

Every (c) answer, from every seat, is the same failure in different
clothes — and all are **monotone in T and invisible to the system's own
metrics** (e-values and refusal counts stay green while feasibility rots):

- **Self-fulfilling prior** (DeepSeek-EN): the feasible set contracts to
  "never failed before."
- **Meta-evidence exemption** (DeepSeek-ZH): "I re-derived this 3 weeks
  ago" becomes evidence that exempts re-derivation — the one claim a
  one-shot panel cannot cross-check.
- **Laundering ratchet** (DeepSeek-formal): verified-but-infeasible
  outcomes enter the accepted set, attract similar proposals; true
  infeasibility *rises* with T while R/T *falls*.
- **False-None lock-in** (Hy4-formal): one false `verify=None` on a
  feasible proposal enters an append-only failure log and excludes it
  forever — a shadow law nobody declared (`None` conflates "false" with
  "unavailable").
- **Verification-debt cascade** (Hy4-EN): the erratum chain accretes
  until the verifier spends its snap window (74 of 90 s) re-verifying
  its own memory and misses the deadline — a *latency* failure of
  memory, where all others are correctness failures.
- **Domestication** (Seed-pro-ZH): the orchestrator maps the drifted
  boundary, sits exactly on it, never alarms, and forgets the original
  line — 41% below the declared floor after 6 months, unknowing.
  Stateless models are immune precisely because they dumbly re-read the
  original text every time.
- **Trust-skip** (Seed-code-formal): accumulated success pushes an agent
  over a trust threshold that skips verification entirely; with verify
  error ε=0.05, expected error is provably strictly increasing for
  T≥100. More data = worse.
- **Enforced-set learning** (Qwen4): the orchestrator learns the
  *enforced*, not the *specified*, feasible set, and optimises into the
  enforcement gap; it fails persistently where a stateless model fails
  safe.
- **Record-as-prior** (mcode-M4): the failure record constructs the
  feasible set it later "discovers"; a shared record correlates the
  whole fleet's errors. Entries need their own e-value and decay
  half-life, and re-derivation — not inheritance.

This is the round's central teaching, and it is aimed at us: **the
orchestrator is itself a constraint system, and its memory is its least
audited constraint.** Round 2's tautology problem (0 violations is
tautological relative to the declared set) now has a dynamic form:
over time, memory rewrites the declared set itself.

## Muse's failure record as curriculum

What the orchestrator has *actually* done wrong, from its own written
record — each friction turned into a falsifiable practice. This is the
part no panel can supply: the panels hypothesise failure modes; this
record is measured ones, and several panel warnings (meta-evidence
exemption, laundering) are already in it.

| # | Recorded friction | Lesson | Falsifiable practice / kill test |
|---|---|---|---|
| F1 | Claimed-but-not-done recurs: confabulated completions; "every replay re-verified" repeated before it had run; quilt publish loop promised, silent for hours, registry unchanged | Completion is a property of a store the actor cannot write, never of a report | Claim-accuracy audit: sample lane completion claims, re-derive from registry/fresh clone. Kill the "verified" label for any lane whose claim-vs-store mismatch exceeds 2% in a week |
| F2 | Counting seam: a death counter's *writing* path was proven, its *reading* path was not (nine deaths unread; 135 vs 136) | A gate proves only the path actually exercised | Bidirectional path proof: every counter/gate ships with a read-back test that fails if the read path breaks. Kill: a gate suite that passes with a deliberately broken read path is decertified |
| F3 | Connective detail invented at the seams: a missed-call flag attached an unsupported co-signing estimate, presented as context | Silence at a seam gets filled with plausible inference unless inference is labelled | Observation/inference labelling on every flag; audit unlabelled-inference rate in a random sample. Kill: >5% unlabelled inference in sampled reports → reporting format rejected |
| F4 | Muse-as-bottleneck: Casey waited days on a list resting on a stale ruling; bulk reading sat with the orchestrator | Orchestrator attention is the scarcest budget in the system — it must budget *itself* | Bits-through-Casey metric: count user taps/asks per delivered unit. Kill: any week where asks-per-deliverable rises while fleet idle time also rises |
| F5 | Second-hand digests launder citations: a model that read the repos, summarised by another, cited as witness | A digest of a digest is not evidence | Primary-record rule: citations resolve to the primary record at point of use. Kill: any claim whose citation chain has depth >1 is downgraded to "unverified" automatically |
| F6 | Body-without-mind launches: an agent body launched twice without its character loop, died twice | Launch order is a constraint: mind before body | Pre-launch checklist with the loop's first heartbeat as the gate. Kill: any launch whose first loop iteration isn't observed within its stated window is rolled back, not debugged live |
| F7 | Stale proactive packets: settled matters re-asked as current (Dec 24/26 rupture) | An unasked message must be still-true, still-open, unseen *at delivery time*, not at preparation time | Delivery-time re-verification. Kill: one stale re-ask reaching the user resets the practice to silence until re-earned |
| F8 | Long programmes die mid-run: context overflow; a usage limit swallowed a directive silently | State must live outside the agent (state file, push-often) and dead directives must surface | Kill-and-resume drill: terminate a lane mid-run; kill the *practice* if recovery loses >5% of completed work or any directive vanishes silently |
| F9 | Background work starved the user's live use (he detected the contention himself) | Interactive use outranks background — a priority constraint declared in the construction, not discovered by complaint | Contention probe before heavy generation. Kill: any user-detected contention event counts as a refusal of the scheduling constraint and is logged as such |
| F10 | Gates presented per-repo instead of per-class; trivia gated on the user (naming) | Ask once, for the class; low-priority decisions are delegated | Class-level approval rule. Kill: presenting the same class twice as separate decisions is itself a process refusal — counted |

Meta-lesson of the curriculum: **only a memory-holder can have a
curriculum at all.** A stateless model cannot accumulate a failure
record, cannot notice its own claim-accuracy drifting, cannot discover
that its constraints decay. The orchestrator's unique teaching to the
programme is longitudinal self-measurement — including running an
e-process on its *own* claim accuracy (F1) and counting its *own*
refusals (F10). Wonder's failures are data precisely because they were
written down, dated, and not deleted — the fleet's version of settled
questions staying in the index with their results.

## Polyformal lens on the question itself

Applied to "the orchestrator as teacher" (full lens:
`POLYFORMAL-REVIEW-LENS.md`):

1. **Per-class?** Orchestrator memory is aggregated across task classes
   that cannot compensate each other — a verification earned on crates
   says nothing about calendars. Per-class claim-accuracy ledgers (F1
   per lane), not one global trust score.
2. **Typed or checked?** "Verified" is currently a runtime predicate on
   a report. What would make an unverified claim *ungrammatical* — a
   completion type that cannot be constructed without a store reference?
3. **First-hand or inferred?** The orchestrator actuates on inferred
   memory constantly ("that was settled"). Evidential gating applies:
   memory may inform, never trigger — re-derive at point of use.
   (DeepSeek-ZH's meta-evidence exemption is this question, unasked.)
4. **Reversible inside the band?** Trust accumulated inside the deadband
   is spent on irreversible acts (publishes, sends). Russian aspect
   rule: no irreversible completion inside the band.
5. **Voyage-bound?** Standing rulings are assumed permanent; the record
   shows they rot (stale ruling, F4). Per-regime re-declaration of
   rulings, with the dumb stateless re-read as the control arm.
6. **Hysteresis in one document?** Claim and retraction thresholds for
   a lane's "verified" status are nowhere declared together.
7. **Does refusal actuate?** The orchestrator's own process refusals
   (F10) should move its thresholds, not just be logged.
8. **Coupled bounds?** When claim volume rises, verification budget
   doesn't move. Couple them: claims-per-week ↑ ⇒ audit rate ↑.
9. **Named states?** Failure modes not in the friction list are unnamed
   states; the orchestrator actuates in them silently. The UFC design
   (round 2) applies to the orchestrator first.
10. **Who announces a crossing?** The builder reports its own crossings.
    Exposure-weighting: a lane's completion claim about its own work is
    the least exposed report in the system — hence F1's external store.
11. **Self-checking representation?** State files and push-often are the
    tonal encoding: an agent's death loses nothing because the record
    is checkable without the agent.
12. **Certified by refusal?** Which orchestrator constraints have never
    refused anything? The proactive-stop has (Dec 26, and it held);
    most standing rulings have never refused — by the polyformal
    standard they are uncertified, and the papers should say so.

## Candidate primitives (into OPEN-QUESTIONS, with smallest tests)

- **W1 Feasible-set trajectory ledger.** Log (refusals, feasible-set
  measure, φ̂) per constraint class over time; drift rate is a budget.
  Test: 4-week governor run; kill if drift-corrected refusal prediction
  doesn't beat static-set prediction by ≥20%.
- **W2 Corrected refusal count R̂ = Σ_c R_c / (1 − φ̂_c) (≈ R + Σ_c φ̂_c·R_c
  for small φ̂).** False accepts hide refusals, so the correction inflates
  the observed count, and the rate applies to violating proposals, not
  all proposals. (Correction, 2026-12-27: sign error caught by Duet P1,
  verified locally.) Test at
  T=10/100/1000 (DeepSeek-formal); kill if correction never improves
  absolute error by >2% of true count, or φ̂ ≈ 0.
- **W3 Constraint decay registry.** Each declared constraint gets a
  measured half-life and a scheduled stateless re-read (the dumb
  control). Test (Seed-pro-ZH): 42 days, orchestrator vs 12 stateless
  planners, metric = legal work executed; kill the long-horizon
  direction if gain <12%.
- **W4 Commit-log re-derivation.** All budget checks run against the
  cumulative log, never declared constants. Test (Hy4-EN): 40×14-day
  workflows with injected slack-eaters; kill if late infeasible
  approvals ≥8% absolute or treatment/control ratio >0.40.
- **W5 Workaround-loop detector.** Track rephrase/split/route-around
  within 72h of a refusal. Test (Seed-pro-EN): kill the ≥55% claim if
  treatment overspend is <35% lower than control.
- **W6 Memory entries carry e-value + decay half-life** (mcode-M4).
  No inherited trust. Test: corrupt 5% of record entries; kill if
  downstream decisions don't flag ≥80% via entry-level e-values.
- **W7 Orchestrator self-e-process (F1/F4).** Anytime-valid monitor on
  the orchestrator's own claim accuracy and asks-per-deliverable.
  Test: run 4 weeks; the practice is falsified if the monitor stays
  green through a week containing a known F1/F7 event.
- **W8 Erratum-chain bound.** Verification chains capped at k=3,
  remainder hash-committed (Hy4-EN). Test: kill if bounded chains miss
  ≥1 deadline class that unbounded chains catch, at equal compute.
- **W9 Lagged refusal prior Δ_ℓ** (Hy4-formal). Test: N=400, T=200,
  injected claim; kill if net re-proposal drop ≤4.83pp at α=0.01.
- **W10 Collusion correlation monitor** (Seed-code-formal). Full M×T
  failure matrix, ρ(C,H) alarms. Test: synthetic collusion 5/100
  agents, T=10⁴; kill if orchestrator E_T <100 at α=0.01.
- **W11 Binder prediction** (mcode-M4). Pre-register predicted binding
  constraint per episode. Test: 200 episodes; kill if cross-episode
  e-value <3 by ep.150 or snap-miss improvement <10pp in eps 100–200.
- **W12 Memory-wipe control** (Qwen4). Any claimed memory advantage
  must mostly vanish under a k=20 memory wipe. Test: kill the claim
  if wiping erases <70% of the advantage (the advantage wasn't memory).

## Bottom line

What can Muse Wonder teach? Three things no stateless panel or small
local model can supply: **(1) trajectories** — the feasible set drifts,
decays, is consumed and worked around, and only a memory-holder sees it
move; **(2) a measured failure curriculum** — F1–F10 are not hypotheses,
they happened, were dated, and each converts to a test; **(3) the
warning about itself** — memory is the least audited constraint in any
constraint-native system, its failure modes are monotone and
metric-invisible, and the only known counterweights are external
stores, stateless re-reads, and refusal counts that are corrected,
per-class, and allowed to actuate. The orchestrator teaches best when
it is also the experiment's most-suspect instrument.

*Filed: papers-programme (this file) + synergy NOTES
`2026-12-27-deeper-wonder.md`. Panel raw outputs and costs:
`~/workspace/deepinfra-wonder/`. Programme total DeepInfra spend today:
~$0.29.*
