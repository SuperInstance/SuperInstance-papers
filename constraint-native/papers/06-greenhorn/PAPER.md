# Greenhorn bootstrapping: progressive disclosure works only with assembly recipes

*Paper 06, Constraint-Native Papers. Experiments 2026-12-27, four
sequential lanes; every number below is re-derived by
`experiments/rerun.py` from the packaged raw results. No training
anywhere. Licence CC-BY-4.0 (paper), MIT (code).*

> "You are the new hand aboard. Nobody stops the boat to train you."
> — `GREENHORN.md`, SuperInstance/superinstance. The charm is the
> design: load in tiers, stop as soon as you can work. This paper
> measures which tier a minimal agent can actually work from.

## Abstract

A 781-part library offers a minimal agent three disclosure tiers: a
one-line catalog (PARTS), per-part contracts, and 15 assembly recipes.
On sparse-assembly tasks scored deterministically /10, a Qwen3-0.6B
greenhorn scores **3.79 with the catalog alone** (27 bricks picked for
13 core slots, precision 0.35), **4.48 with the contract standard
added**, and **8.20 with the matching recipe** — the recipe tier, not
the catalog or the contract, is load-bearing (+4.4). Model-driven
two-stage pick-then-fetch retrieval *loses* at both 0.6B (3.75) and
35B-A3B (7.80 vs 8.80): stage-1 commitment anchors. A wrong recipe
anchors the 0.6B almost completely (8.20 → 3.40) and no prompt fence
un-anchors it; the guard that fires is deterministic code before the
prompt — a ~150-line field-weighted TF-IDF selector (15/15 paraphrase
top-1, REJECT 4/4 no-match) plus a routed near-miss hint. On a blind
held-out set frozen before the selector ran, ranking generalizes
(15/15 top-1) but the absolute REJECT threshold false-withholds 2/15
correct recipes, and REJECT fence text does not make the 0.6B refuse
(0/4; it invents assemblies). Thesis: **progressive disclosure works
for minimal agents only when the disclosed unit is an assembly, chosen
by deterministic code; catalog alone drowns them, and self-directed
disclosure anchors them.**

## 1. The library and the tiers

`SuperInstance/superinstance` at 2026-12-27 (re-derived from the
packaged snapshot, `experiments/data/PARTS-781.jsonl`): **781 parts**
(381 canonical, 382 experimental, 18 deprecated; only **27
`ready_for_agent`** — the stamp means executed checks passed, `false`
usually means unstamped, not failed), **15 recipes**, **45
contract-stamped crates** (16 ready; note `contracts/` itself holds 20
contract files — stamped-crate count and contract-file count are
different quantities and the docs do not yet say so plainly; deficit
logged in OPEN-QUESTIONS Q7). GREENHORN.md prescribes: Tier 1 catalog,
Tier 2 contract, Tier 3 source, recipes checked before assembling from
loose parts. The prompt catalog in the experiments is a 24-brick
subset (~40 tok/entry) — the full 781 cannot usefully share a minimal
context with a task, which is the premise under test, but the full-781
cell is unmeasured (§6).

## 2. Method

Tasks: assemble sparse bricks + wiring + name a REJECTED near-miss.
Scorer /10, deterministic: 5·selection-F1 vs expected core slots
(named alternates accepted) + 3·wiring (core bricks in WIRING,
coverage×order) + 1 correct REJECTED not also selected + 1 format
(sections present, no invented bricks, sparse). Models: Qwen3-0.6B Q8
CPU (temp 0, `/no_think`), qwen3.5:9b, qwen4:35b-a3b (ollama, think
off) as scale controls. Single greedy run per cell; no variance
estimate. Four lanes: (i) tier ablation, 5 tasks; (ii) two-stage
retrieval + near-miss fields, same 5; (iii) deterministic selector +
wrong-recipe guards, same 5 + 15 paraphrases + 4 no-match; (iv) blind
held-out: 15 fresh-scenario match tasks (one per recipe), 2 near-miss
traps, 4 no-match, frozen and hashed (sha256 `eaa03176…`) before the
selector ran on them.

## 3. Which tier carries (lane i)

0.6B, mean /10 over 5 tasks:

| condition | mean | precision | recall | bricks/120 slots | REJECTED ok |
|---|---|---|---|---|---|
| a PARTS alone | 3.79 | 0.35 | 0.63 | 27 | 0/5 |
| b PARTS + contract standard | 4.48 | 0.37 | 0.77 | 27 | 0/5 |
| c PARTS + recipe (oracle) | **8.20** | 0.90 | 0.87 | 12 | 1/5 |
| d all tiers | 8.00 | 0.90 | 0.87 | 12 | 0/5 |

Scale controls, condition c: 9B **8.66**, Qwen4-35B-A3B **8.80**. The
telling task is T5, whose closest recipe (08) lacks two required
bricks: 0.6B copies it (recall 0.33, score 5.0); 9B/Qwen4 adapt it
(recall 1.00, 8.29/9.0). **Scale buys recipe adaptation, not catalog
navigation** — and the contract standard reads as permission to pick
more (recall up, precision flat, same 27 bricks), not as a fence.
Caveat: b tests the contract *standard* excerpt, not per-brick
contracts; lane ii tests those and they do worse (§4), confounded by
8/24 bricks having no CONTRACT.md at all, including core bricks
(deadband-filter, fuel-meter, certified-spectral-gap).

Failure shape, catalog alone: over-selection with catalog-order
conveyor-belt wiring ("conservation-core: receives real change, hands
on to deadband-filter"), one invented misspelling as a brick
("spectal-gap"), REJECTED naming a selected brick or deadband-filter
by reflex (19/20 runs across conditions). Even at 9/10, wiring
*semantics* lag selection — the scorer credits naming+order, and a
9.0 answer describes conservation-core doing deadband-filter's job.
Scores are assembly-naming scores, not working-system scores.

## 4. Self-directed disclosure anchors (lane ii)

| cell | 0.6B | Qwen4 | REJECTED ok (0.6B) |
|---|---|---|---|
| c recipe in context (prior) | 8.20 | 8.80 | 1/5 |
| e two-stage: pick, fetch contracts, revise | 3.66 | 8.50 (n=1) | 0/5 |
| f two-stage: pick, fetch best-overlap recipe | 3.75 | 7.80 | 1/5 |
| e/f stage-1 capped ≤4 bricks | 3.81 / 3.81 | — | 1/5 |
| g1 near-miss `close_but_not_this` catalog | 4.66 | — | 0/5 |
| g2 g1 + recipe | 8.20 | — | 1/5 |
| h near-miss two-stage recipe | 4.65 | — | 0/5 |

Two-stage costs *more* prompt tokens (f ≈3041, e ≈5945 vs g2 ≈2495
mean) for a worse answer. Mechanisms: pick-only elicitation
degenerates at 0.6B (catalog-order laundry lists, 53–59 bricks over 5
tasks; capping fixes count, not choice — a repeated template
regardless of task); stage 2 almost never revises, so retrieval by
pick-overlap inherits the poison (one recipe retrieved for all 5
tasks); at Qwen4 the anchor is subtler — stage-1 *rejections* lock in
(T2 rejected spectral-gap, never re-added). The wiring requirement in
single-stage was load-bearing scaffolding for selection itself.
Near-miss fields genuinely help *choosing* (g1: bricks 27→18, format
0/5→4/5, +0.87) but the 0.6B copies the routing text verbatim into
REJECTED, naming a selected brick: routing fields teach selection,
not rejection-naming. REJECTED stays 0–1/5 in every model-named cell
ever run; at Qwen4 that partly measures scorer-list narrowness
(semantically sound near-misses outside the expected list).

This is the negative result against the tool-retrieval default
(Gorilla/ToolLLM pattern: model + retriever over individual tools):
at minimal scale, and for assemblies rather than single tools,
letting the model drive disclosure is the failure, not the fix.

## 5. Deterministic selection, wrong-recipe anchoring, blind test (lanes iii–iv)

**Selector.** Field-weighted TF-IDF cosine (title+Task ×3, brick names
+ catalog `does` ×2, body ×0.5), light stemming, small synonym
lexicon; REJECT if top score < 0.12 (inject no recipe); PARTIAL if a
task clause is uncovered by the chosen recipe's bricks; routed
REJECTED = nearest non-chosen catalog brick. No model in the loop.
When-NOT overlap penalty measured harmful (NOT clauses name positive
conditions negated) — weight 0. Tuned sets: original 5/5, paraphrases
**15/15 top-1**, no-match **REJECT 4/4**. Pre-tuning it was 13/15; the
fixes were generic synonyms + dropping the NOT penalty. Selector
top-1 = oracle on the 5 tasks, so selector prompts are byte-identical
to oracle — the +4.4 recipe advantage is recoverable by ~150 lines of
TF-IDF, no training.

**Wrong recipe + guards** (plausible near-wrong recipes, 5 tasks):

| cell | 0.6B | Qwen4 |
|---|---|---|
| oracle (= selector) | 8.20 | 8.80 |
| selector + guard v1 (fence + routed hint) | 8.50 | 8.76 |
| wrong recipe | 3.40 | 7.42 |
| wrong + guard v1 | 3.70 | 6.81 |
| selector + guard v2 (SWAP-not-add + cap) | 7.53 | 8.76 |
| wrong + guard v2 | 3.40 | 6.46 |

A wrong recipe anchors the 0.6B completely and **fence text is not a
guard**: "add/swap bricks for uncovered requirements" licenses
over-selection at both scales and makes Qwen4 *worse* (it adapts
unaided, 7.42). The one guard component that pays is the routed
REJECTED hint (T1 9→10 at both scales; REJECTED ok 1/5→2/5). PARTIAL
diagnosis without a selection budget is a net loss at 0.6B (recall
0.33→0.67, bricks 2→5, net 5.0→4.5); v2's cap fixed count, broke
wiring. Ship rule from lane iii: selector + REJECT-withholding +
routed hint, no PARTIAL fence text (PARTIAL logged only).

**Blind held-out** (lane iv; fresh scenarios — tide-gate, clinic
trial, buoy, warehouse, committees):

| set | top-1 | top-3 | guard |
|---|---|---|---|
| match 15 | **15/15** | 15/15 | REJECT 2 (false), PARTIAL 13 |
| traps 2 | 1/2 | 2/2 | PARTIAL 1, ACCEPT 1 |
| no-match 4 | — | — | REJECT 4/4 (scores 0.046–0.093) |

Ranking generalizes; **the absolute threshold does not**: correct-match
scores 0.0945/0.1116 fall under the 0.12 cut while no-match reaches
0.0926 — the distributions overlap, no clean cut in this sample.
False-withholding costs real points (oracle-rescue H04 4.54→6.50, H06
2.54→7.00 at 0.6B; Qwen4 recovers from one of two). Model cells on
17 match+trap tasks: 0.6B+selected 7.24, 0.6B+selected+hint **7.65**
(REJECTED 1→7/17), Qwen4+selected **8.06**. Trap X1 (when-to-look job
in sensor wording) selects recipe 08 over oracle 14 (0.462 vs 0.190),
and even oracle injection does not rescue the 0.6B (5.0) — anchoring
to surface vocabulary beats the recipe text. On no-match tasks the
REJECT fence does not make the 0.6B refuse: **0/4 refusals**, 5–13
spurious bricks each (31 total). Withholding is necessary, not
sufficient — REJECT must short-circuit in code (don't call the model,
or discard its BRICKS). PARTIAL over-fires held-out (14/17 vs 7/15
tuned): clause coverage is crude. Doc hole: 9/15 recipes ship bricks
absent from the 24-brick prompt catalog, so faithful recipe-copying is
scored "invented" (0.6B 9/17 tasks); in PARTS-781 those bricks exist
but 8/9 are `ready_for_agent=false` while the prompt catalog marks all
24 true — the tiers disagree with each other.

## 6. Deficits and limits (perfect minus fuck-ups)

1. **Single greedy run per cell, temp 0, no variance.** Every mean is
   n=5 or n=17 tasks × 1 run. Differences < ~0.5 (d vs c, guard v1 at
   Qwen4) are within plausible run noise and are reported as such.
2. **Scorer credits naming+order, not wiring semantics or working
   code.** No assembly was compiled or run. A 9/10 can misdescribe
   what a brick does.
3. **24-brick prompt catalog, not 781.** The drowning claim at full
   catalog size is extrapolated, not measured; nor is selector
   behaviour when recipes number 100+, where TF-IDF saturation is
   expected to break first.
4. **Task author = system author.** The blind set freezes wording
   before selection but shares authorship and scenario style; a truly
   external task set (another person/model, blind to recipes) is the
   settling test (OPEN-QUESTIONS Q1).
5. **Threshold tuned on paraphrases, failed blind.** The 0.09–0.12
   inject-with-fence band is proposed, not adopted — tuning it on the
   held-out set would repeat the original sin.
6. **Contract tier confounded by holes** (8/24 missing CONTRACT.md;
   standard-excerpt vs per-brick variants both weak but neither is a
   clean test of a complete contract tier).
7. **REJECTED scorer narrow at scale**; hint gains partly measure
   "any routed name earns the point," including semantically weak
   routed candidates.
8. Model cells were **not re-run for this paper** (shared fleet GPU);
   the package re-derives all numbers from raw outputs and re-runs
   the selector exactly (decisions match recorded held-out exactly).
   Prompts + harness are packaged for replay on a Thor seat.

## 7. What to build instead (the greenhorn stack that measured well)

1. Catalog for *code*, recipes for *models*: deterministic selector
   over recipe text picks the assembly; the minimal agent receives
   catalog + chosen recipe + routed near-miss hint, single-stage,
   wiring required in the same breath as selection.
2. Guards in code, never in prompt text: REJECT = short-circuit
   (no model call / discard output), PARTIAL = log for a bigger
   model or human, wrong-recipe prevention over cure.
3. `close_but_not_this` fields in catalog entries (selection sparsity,
   ~500 tokens) — without expecting them to teach rejection.
4. Tier consistency as a build gate: every recipe brick present in
   the prompt catalog with honest `ready_for_agent`; contract files
   for core bricks before any further contract-tier claims.
5. Scale where it pays: adaptation of near recipes and recovery from
   false REJECT are what 9B/35B buy; selection is already solved
   deterministically at this catalog size.

## Near-miss: if this isn't it, look at

- **Paper 05 (anytime-valid monitoring)** — if your problem is knowing
  whether a fleet of greenhorns is *actually* succeeding while you
  peek continuously, not how one greenhorn assembles parts.
- **Paper 01 (constraint-native computation)** — if your problem is
  the budget/law/floor frame the recipes encode, not disclosure.
- Tool-retrieval literature (Gorilla, ToolLLM) — if your agent is
  7B+, trained, and selecting individual APIs rather than assemblies;
  there the retriever pattern this paper rejects is the right tool.

## Goes with

- `SuperInstance/superinstance` — PARTS.jsonl (781), recipes (15),
  contracts, GREENHORN.md (the tiers under test).
- `SuperInstance/synergy-brainstorming` — RECIPES source, STANDARDS.md
  (contract standard), working notes.
- Papers 01 (frame) and 05 (fleet monitoring of the greenhorns this
  paper bootstraps).

## Help improve / expand (sized for a minimal agent)

Each is one bounded job; full list with falsification criteria in
`OPEN-QUESTIONS.md`. Pick one, run it, commit result + checksum.
Refutations credited.

1. **External blind tasks** (Q1): write 15 tasks from job scenarios
   without reading the recipes; run `experiments/rerun.py` selector
   path on them; report top-1 + REJECT behaviour. ~1 hour, no GPU.
2. **Variance cell** (Q2): re-run condition a vs c at temp 0.7, 5
   seeds, 0.6B CPU; report spread. One Thor CPU seat, sequential.
3. **Catalog-size sweep** (Q3): selector top-1 as recipes are padded
   with synthetic near-duplicates to 50/100/200; find where TF-IDF
   breaks. Pure CPU, deterministic.
4. **Semantic REJECTED scorer** (Q5): widen expected lists / judge
   near-misses semantically; re-score packaged outputs; report how
   much of the 1/5 was scorer narrowness.
