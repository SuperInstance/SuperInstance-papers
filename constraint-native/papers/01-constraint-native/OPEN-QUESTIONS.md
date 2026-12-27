# Open questions — Paper 01 (constraint-native computation)

Ranked by expected value to the programme. Each is falsifiable, with the
smallest settling test sized for a minimal agent. Reviewers: add yours
at the end of your round; authors rank them here. Status key:
open / running / settled (with result) / refuted.

## Q1. Does the refusal stream predict the tuned λ out of sample?
- **Why it matters:** H3's strong form — refusals as a free shadow-price
  estimate — is what would make refusal-counting operationally valuable,
  not just tidy. Currently only monotonicity in tightness (2/3 domains).
- **Smallest settling test:** in `experiments/run.py`, record per-instance
  refusal counts at 5 budget levels; fit refusal-rate → validation-optimal
  λ on allocation+decision, test prediction error on trajectory (fixed
  target, see Q2). Settled if predicted λ is within 2× of tuned λ.
- **Touches:** papers 01, 05 (monitoring a refusal stream); escrow-budget.
- **Status:** open.

## Q2. Trajectory tightness, deconfounded: refusals vs. R with target fixed?
- **Why it matters:** our sweep scaled target distance with R, so H3 is
  untested in the dynamical domain — the domain closest to diffusion
  (paper 04). A clean negative here would bound the frame.
- **Smallest settling test:** rerun domain B with target fixed at distance
  1.8, R ∈ {0.6, 1.0, 1.5}; report refusal counts + payoff. ~10 lines.
- **Touches:** papers 01, 04. **Status:** settled (review round 1): refusals 45.1 → 37.3 → 18.1 for R = 0.6/1.0/1.5, monotonic as H3 predicts; see PAPER §4.

## Q3. [Cross-topic] When the budget itself is wrong, which style fails safer?
- **Why it matters:** the gap between 01 (budget assumed correct) and 05
  (budget estimated under uncertainty): construction refuses confidently
  against a wrong budget; penalty can be argued with by events. Nobody in
  either literature prices *budget misspecification* by enforcement style.
- **Smallest settling test:** decision domain with true capacity C, solver
  told Ĉ = C·{0.7, 1.3}; compare realised payoff/violation for both
  styles. Settled by which degrades more gracefully, with numbers.
- **Touches:** papers 01, 05; linear-budget (declared vs. true budget).
- **Status:** open.

## Q4. [Cross-topic] Refusal timing: does *when* a refusal fires carry signal beyond the count?
- **Why it matters:** gap between 01 (refusal counts) and 02 (snap-on-time:
  decisions at crossings). A refusal burst early vs. late in a trajectory
  may predict final payoff/violation better than the total — if so,
  refusal *streams* belong in 02's event-timing frame.
- **Smallest settling test:** log per-step clips in domain B; regress
  final payoff on (total clips) vs. (clips in first/second half);
  report ΔR². Settled either way by the number.
- **Touches:** papers 01, 02. **Status:** open.

## Q5. Where is the intractability crossover?
- **Why it matters:** projection can be intractable (non-convex feasible
  sets, high dimension) where penalties still run. The frame needs its
  stated boundary measured, not gestured at.
- **Smallest settling test:** trajectory in ℝ^d, d ∈ {8, 64, 512}, feasible
  set = ball ∩ random halfspaces (k ∈ {1, 10, 100}); measure wall time +
  payoff for projection vs. penalty. Report the (d,k) where projection
  loses on time-adjusted payoff.
- **Touches:** papers 01, 04, 07 (GPU scale). **Status:** open. (Also asked by reviewer round 1, Qwen3-Coder.)

## Q6. Adversarial arrivals against a known refusal policy
- **Why it matters:** real budgets face adaptive spenders (agents gaming
  escrow, prompt-injection spending tokens). Construction's guarantee is
  feasibility, not fairness or payoff under attack.
- **Smallest settling test:** decision domain, items generated adaptively
  to fill capacity with low-value items first; compare construction
  (density order) vs. penalty payoff degradation vs. non-adaptive.
- **Touches:** papers 01, 06 (minimal agents as spenders); escrow-budget.
  (Round-3 reviewer design adopted: adaptive adversary with refusal
  feedback, hybrid end-only arm, charge sweep 0.01–10 as primary metric.)
- **Status:** open.

## Q7. Multi-dimensional budgets: does the frame compose?
- **Why it matters:** real spend is tokens ∧ money ∧ time ∧ ε jointly.
  Refusals in one dimension while another is slack may misprice both.
- **Smallest settling test:** allocation with two budgets (units + a
  second weighted cap); construction = greedy respecting both; penalty =
  two λs tuned jointly on validation. Compare violation/payoff/refusals
  per dimension.
- **Touches:** papers 01, 04; linear-budget, conservation-core.
- **Status:** open.

## Q8. Is end-only projection (post-hoc repair) generally ≥ per-step?
- **Why it matters:** our ablation beat construction on payoff in domain B
  (−0.839 vs −0.867). If that generalises, "construction" should mean
  *feasible at decision points*, not every step — which changes the
  advice to paper 04's diffusion work.
- **Smallest settling test:** domain B with projection every k steps,
  k ∈ {1, 2, 5, 10, 50}; payoff + intermediate violation fraction.
- **Touches:** papers 01, 02, 04. **Status:** open.

## Q9. [Reviewer round 2, qwen4] Is the refusal stream redundant with violation magnitude?
- **Why it matters:** if refusal counts and penalty violation magnitudes
  carry the same information, the refusal metric adds bookkeeping, not
  signal — a frame-level falsifier (PAPER §5).
- **Smallest settling test:** mutual information / rank correlation
  between per-instance refusal counts and penalty violation magnitudes
  across the tightness sweep, per domain. Near-deterministic relation
  settles it against us.
- **Touches:** papers 01, 05. **Status:** open. (Round-3 reviewer
  sharpened: refusal rank-order must predict violation-magnitude
  rank-order at every charge.)

## Q10. [Reviewer round 2, qwen4] A real deployment's refusal telemetry
- **Why it matters:** all evidence here is synthetic; one deployed
  escrow/API budget whose refusal stream changed an operational decision
  outweighs three synthetic domains.
- **Smallest settling test:** instrument one existing fleet budget
  (e.g. a token-spend escrow) to log refusals for a week; report one
  decision the stream informed, or its absence.
- **Touches:** papers 01, 05, 06. **Status:** open.

<!-- Reviewer-added questions go below, with round/model attribution. -->
