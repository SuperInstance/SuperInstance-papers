# Author response — round 2 (qwen4:35b-a3b, Thor)

- **M1 tautology**: accepted as a framing demand, answered with data.
  The claim is about the feasibility/payoff frontier, not the invariant.
  Added oracle-λ sweep (λ tuned on test seeds): allocation/trajectory
  never reach 0 violations on-grid; decisions reach 0 only at payoff
  33.3 vs. construction 179.7. §4 now states this as the empirical claim.
- **M2 decision baseline straw man**: partly rejected — the baseline
  *can* achieve feasibility (λ≥2, 0 violations), contrary to the review;
  it just pays catastrophically for it, which is the finding. Accepted
  that "ignoring capacity" phrasing invited the reading; §3/§4 clarified
  via the oracle sweep. A Lagrangian-relaxation baseline with per-instance
  dual adjustment is a stronger competitor we have not run — added to
  OPEN-QUESTIONS via Q1's test design note; not claimed as done.
- **M3 end-only projection dominates**: accepted in the abstract (now
  stated there) and §4. Intermediate-violation charging: penalty
  viol-step fraction 0.728 is reported; a per-step charge would widen
  construction's adjusted lead, so omitting it is conservative for our
  thesis, not favourable. Stated explicitly now.
- **M4 prior art (COCO, Deb 2000)**: accepted, cited in §2 with the
  distinction (refusals = blocked crossings vs. realised violations).
  Reviewer's "Mezura-Murakawa & Sakamoto 2023" not verifiable as stated;
  not cited.
- **M5 frame unfalsifiable**: accepted. §5 now lists frame-level
  falsifiers (refusal redundancy Q9, charge dominance, wrong-budget Q3).
- **M6 charge dependence**: accepted in presentation — abstract now
  states the charge dependence symmetrically. No external charge
  justification exists yet; Q10 (real deployment) is where one would come
  from.
- **Minors**: temporal ordering of grid fixes disclosed (after first
  test output; λ selection stayed validation-only); Spearman ρ dropped
  (monotonicity only); conservation demoted to sanity check, not
  evidence; Dhariwal & Nichol citation corrected to classifier guidance;
  abstract selective reporting fixed; domain problem-classes (concave
  allocation vs. NP-hard knapsack) — accepted, §5 limitations already
  bound the claim, and the heterogeneity is arguably the point of an
  umbrella protocol, but we no longer imply the domains are comparable
  in difficulty.
- **Reviewer Q1 (oracle tuning)**: settled by the oracle sweep above.
  **Q2 (refusal redundancy)**: added as OPEN-QUESTIONS Q9. Real-world
  deployment demand: Q10.
