# Author response — round 1 (Qwen3-Coder-30B, Thor)

- **Trajectory confound "refused to correct"**: partly fair. We had parked
  it as an open question; the reviewer is right that a 10-line rerun beats
  an admission. **Done**: deconfounded sweep added to `experiments/run.py`
  as a labelled post-review addition (target fixed 1.8, R varied):
  refusals 45.1 → 37.3 → 18.1, monotonic. Paper §4 updated; original
  confound retained as process record. OPEN-QUESTIONS Q2 → settled.
- **F2 "triggered but ignored"**: not triggered as pre-stated — the
  charge (1×) was fixed in the proposal before the run, and at that
  charge construction adjusted payoff leads in all domains. The reviewer
  is right that the *dependence* on the charge is the real finding; §4
  already reports charge 0.1 reversing the decision ranking, and §3 now
  states the charge's provenance explicitly.
- **"Same λ across domains"**: rejected, with reason. λ units genuinely
  differ (a value-per-weight price vs. a radial pull strength); forcing
  one numeric λ would be the unfair comparison. Fairness is per-domain
  tuning on validation under an identical protocol, which is what we do.
- **Missing constrained-RL prior art**: accepted. Altman (1999) CMDPs and
  Achiam et al. (2017) CPO added to §2/references, noting expected-cost
  vs. per-trajectory feasibility. (Reviewer's specific citations
  "Duan et al. 2020; Wang et al. 2021" were not verifiable as stated; we
  cited the canonical sources instead of copying unverified references.)
- **Overgeneralisation ("free where smooth")**: accepted in part — §5
  now reads as a hypothesis from one domain, and Q5 (intractability
  crossover) is the settling test. Wording softened.
- **Refusal/violation "used interchangeably"**: rejected — §1 defines
  them as opposites (blocked crossing vs. realised crossing); no instance
  cited. No change.
- **Reviewer open questions**: Q2 (fixed-target sweep) settled by the
  rerun above; the non-convex scaling question duplicates Q5 — credited
  there.
