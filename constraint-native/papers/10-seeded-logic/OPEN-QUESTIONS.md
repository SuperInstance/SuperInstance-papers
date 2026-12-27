# Paper 10 — open questions (seeded logic)

Format per master index: Q / why it matters / smallest falsifiable
test / touches / status. Ranked.

1. **Q:** Does geometric distance (ternary/Eisenstein) predict
   behavioural distance better than Euclidean parameter distance,
   out of sample, on a *real* seed family (ESP32 crews or splat
   scenes)?
   **Why:** H3 — if not, the geometry is decorative and the paper
   narrows to certificates only.
   **Test:** take one existing seeded generator with ≥200 evaluated
   seeds; fit both predictors on half, compare out-of-sample R² on
   the rest. One afternoon, CPU only.
   **Touches:** 03 (splat weave), 08 (ESP32), 09 (exact training).
   **Status:** open. (Synthetic version run 2026-12-27 — geometry
   world vs scrambled control; real-family version owed.)

2. **Q:** Can a picker whose only cross-season state is its
   refusal/certificate trace beat 1.5× random's
   certified-success-per-budget within two seasons?
   **Why:** H2, the learnability claim, with the panel's kill
   number attached.
   **Test:** Hy4's ESP32 protocol — frozen rosters, budget 20
   births/agent, e-process scoring, trace-only carry-over. 30 crews.
   **Touches:** 05 (anytime-valid), 08 (ESP32), 01 (refusals).
   **Status:** open.

3. **Q:** Does refusal-region covering predict a seed population's
   season performance better than its best single seed?
   **Why:** H4 — decides whether ecological judging gets a metric
   or stays a posture.
   **Test:** re-score one completed season both ways; compare
   against next-season outcomes. Data already exists in the box
   league receipts.
   **Touches:** 01, 06 (greenhorn selector is a degenerate picker).
   **Status:** open.

4. **Q:** Is a seed better modelled as a lattice *point* or as an
   idempotent *projection operator* (Seed-Pro's form)?
   **Why:** the two forms predict different continuity structure;
   picking the wrong one wastes the embedding work.
   **Test:** on the synthetic world, fit both; whichever predicts
   held-out behaviour divergence with fewer breaches wins the
   paper's definition section.
   **Touches:** 04 (constraint-native models, diffusion projection).
   **Status:** open.

5. **Q:** What does a seed certificate cost, and when is it cheaper
   to just evaluate? (Certificate-vs-evaluation frontier.)
   **Why:** certificates are the surplus over HPO only if they
   prune more budget than they consume.
   **Test:** instrument the micro-picker: log certificate compute
   vs evaluations saved across budgets B ∈ {4, 12, 48}. 
   **Touches:** 01 × 05 (joint budget frontier).
   **Status:** open.

6. **Q:** Can seed-picking skill transfer across laws — a picker
   trained on one `L` picking for a neighbouring `L'`?
   **Why:** transfer is what would make picking a *skill* rather
   than a memorised table; negative-space question between papers
   09 and 10.
   **Test:** two synthetic laws sharing an embedding; picker
   experience from L only; measure first-season performance on L'
   vs cold picker.
   **Touches:** 09 (exact training), 06 (recipes as transferred
   seeds?).
   **Status:** open.

7. **Q:** Does the Underfill → Pruning → Craft arc appear in
   picker behaviour traces (evaluation spread → certificate
   pruning → off-grid seed proposals)?
   **Why:** Casey's 2026-10-26 prediction was about builders in a
   box; if it also describes pickers in a lattice, it is a law of
   seeded systems, not of one league.
   **Test:** classify picker actions per season in the Q2 test;
   check the ordering appears without being programmed in.
   **Touches:** 08, 06.
   **Status:** open.
