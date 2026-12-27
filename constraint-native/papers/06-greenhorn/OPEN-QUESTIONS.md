# Open questions — Paper 06 (greenhorn bootstrapping)

Ranked by how much each could move the thesis. Each: falsifiable form,
why it matters, smallest settling test sized for a minimal agent,
what it touches, status. Updated each iteration; reviews append here.

## Q1. Does selector ranking survive *external* authorship?
- **Falsifiable:** on 15+ tasks written by someone/some model blind to
  the recipes (job scenarios only), TF-IDF selector top-1 < 12/15.
- **Why:** current blind set shares authorship/style with the system;
  15/15 may measure shared vocabulary, not generalization. This is the
  claim's weakest joint.
- **Smallest test:** one external author (different model seat, given
  only job domains, never recipe text) writes 15 tasks; run selector
  via `experiments/rerun.py` path; report top-1/top-3/REJECT. No GPU.
- **Touches:** §5, ship rule. **Status:** open.

## Q2. How large is run-to-run variance under the headline gaps?
- **Falsifiable:** at temp 0.7, 5 seeds, the a-vs-c gap (3.79 vs 8.20)
  distributions overlap, or d-vs-c / guard-v1 differences flip sign.
- **Why:** every cell is one greedy run; small differences in the
  paper may be noise wearing a table.
- **Smallest test:** 0.6B CPU, conditions a/c/d, 5 tasks × 5 seeds,
  packaged prompts. Sequential, one seat.
- **Touches:** §3, §6.1. **Status:** open.

## Q3. Where does deterministic selection break as recipes multiply?
- **Falsifiable:** padding 15 recipes with synthetic near-duplicates /
  paraphrase-recipes to 50/100/200 drops top-1 below 80% before 100.
- **Why:** "selection is solved deterministically" is claimed at
  catalog size 15; the library has 781 parts and recipes will grow.
  TF-IDF saturation point decides when embeddings/training earn keep.
- **Smallest test:** pure-CPU sweep, deterministic, held-out tasks
  fixed. ~1 hour.
- **Touches:** §5, §7.1. **Status:** open.

## Q4. Is there a REJECT rule that separates match from no-match?
- **Falsifiable:** no threshold/band on (top score, margin, clause
  coverage) achieves ≥14/15 delivered-correct and ≥3/4 no-match
  withheld on a *fresh* blind set.
- **Why:** distributions overlap at 0.09–0.12; false-withholding costs
  2–4.5 points/task at 0.6B, false-delivery anchors wrong recipes.
  The 0.09–0.12 inject-with-fence band is untested and must not be
  tuned on the set that suggested it.
- **Smallest test:** fresh 15+4 blind set (Q1's), pre-registered band
  rule, selector-only first, model cell only for band tasks.
- **Touches:** §5, ship rule. **Status:** open; band proposed, not adopted.

## Q5. How much of REJECTED failure is scorer narrowness?
- **Falsifiable:** semantic re-scoring of packaged outputs lifts Qwen4
  REJECTED from 1/5 to ≥3/5 but leaves 0.6B at ≤1/5.
- **Why:** decides whether near-miss routing "fails at scale" or only
  at 0.6B — opposite build implications.
- **Smallest test:** re-score existing `results/*.json` outputs with
  widened lists + one judge model; no new model cells.
- **Touches:** §4, §6.7. **Status:** open.

## Q6. Does a *complete* contract tier carry anything?
- **Falsifiable:** with CONTRACT.md present for all 24 bricks
  (deadband-filter, fuel-meter, certified-spectral-gap first),
  two-stage-contract still ≤ 4.5 at 0.6B and per-brick contracts in
  single-stage add < 0.5 over recipe alone.
- **Why:** current contract numbers confound tier value with tier
  absence; GREENHORN.md's Tier 2 is either load-bearing or decoration.
- **Smallest test:** fill 8 contracts (owner-reviewed), re-run e + a
  single-stage contracts-only cell, 5 tasks, 0.6B CPU.
- **Touches:** §3 caveat, §4, §7.4. **Status:** open; blocked on contract authoring.

## Q7. Tier consistency: can the tiers be made to agree mechanically?
- **Falsifiable:** a build gate (every recipe brick ∈ prompt catalog,
  `ready_for_agent` consistent across PARTS/prompt/contracts,
  contract-stamped count = contract files) cannot pass without
  flipping ≥1 readiness stamp by hand.
- **Why:** 9/15 recipes ship off-catalog bricks; faithful copying is
  scored as invention; 45 stamped vs 20 contract files. A greenhorn
  cannot tell which tier lies.
- **Smallest test:** write the checker over packaged snapshots; report
  violations. Pure CPU.
- **Touches:** §1, §5 doc hole, §7.4. **Status:** open.

## Q8. (cross-topic, negative space) Do recipes compose — recipe-of-recipes?
- **Falsifiable:** on tasks needing two recipes' bricks jointly, a
  selector injecting top-2 recipes scores ≥1.5/10 below oracle-pair
  injection at 0.6B, i.e. composition reintroduces catalog drowning
  at recipe granularity.
- **Why:** nobody in tool-retrieval or disclosure UX asks whether the
  assembly unit itself composes; Paper 01's frame assumes parts
  compose behind contracts — untested for recipes as parts. Touches
  Papers 01/04 (composition) as much as 06.
- **Smallest test:** author 5 two-recipe tasks, cells: top-1 only /
  top-2 selected / oracle pair, 0.6B. 
- **Touches:** §7, Paper 01. **Status:** open.

## Q9. (cross-topic, negative space) Can fleet monitoring price a greenhorn's disclosure?
- **Falsifiable:** an e-process (Paper 05) over greenhorn task
  outcomes detects a wrong-recipe anchoring regime (score ≤4) within
  10 tasks at α=0.05 without false-alarming on PARTIAL-heavy correct
  regimes.
- **Why:** disclosure failures are silent (confident wrong assembly);
  if monitoring can price them online, REJECT thresholds can be
  adaptive per-fleet instead of absolute — dissolving Q4's overlap
  problem from the other side. Nobody connects bootstrapping to
  anytime-valid monitoring.
- **Smallest test:** simulate outcome streams from packaged per-task
  scores (correct vs wrong-recipe cells), run e-process offline.
- **Touches:** §5, Paper 05. **Status:** open.

## Q10. Does wiring semantics ever catch up with naming?
- **Falsifiable:** compiling/running the named assemblies (or a
  wiring-semantics judge) re-ranks conditions: c's 8.20 drops below
  6 under semantic scoring at 0.6B.
- **Why:** the paper's scores are naming scores; if semantic scoring
  collapses the recipe advantage, the thesis narrows to "recipes
  teach vocabulary," a much weaker claim.
- **Smallest test:** judge-model semantic re-score of packaged c/a
  outputs, blind to condition.
- **Touches:** §3, §6.2. **Status:** open.

## Q11. (from review round 1) Does deterministic top-K *part* retrieval match recipes?
- **Falsifiable:** TF-IDF top-K (K=6) parts from the 24-brick catalog,
  injected without any recipe, scores within 0.5/10 of recipe
  injection (8.20) at 0.6B on the 5 retest tasks.
- **Why:** the boring alternative nobody ran. If narrowing the catalog
  deterministically is enough, the thesis narrows from "assembly is
  the unit" to "deterministic narrowing is the mechanism." Also fold
  in recipe-only (no catalog) and contracts-only single-stage cells.
- **Smallest test:** selector variant over catalog `does` text, same
  prompts/scorer, 0.6B CPU, 5 tasks × 3 cells.
- **Touches:** thesis, §5, §7.1. **Status:** open — highest priority after Q1.

## Q12. (from review round 1) Does a multi-turn tool-using greenhorn escape anchoring?
- **Falsifiable:** a 0.6B–9B agent with catalog-search / contract-fetch
  tools over multiple turns, fresh context per fetch, reaches ≥7/10
  on the 5 retest tasks without recipe injection.
- **Why:** two-stage-in-one-conversation is one shape of
  self-direction; anchoring may be an artifact of commitment-in-history
  rather than self-direction itself.
- **Smallest test:** scripted tool loop around packaged catalog/
  contracts, capped turns/tokens equal to recipe cell, 5 tasks.
- **Touches:** §4, thesis scope. **Status:** open.
