# Proposal — Paper 06: Greenhorn bootstrapping

*Process honesty: the experiments ran as four sequential fleet lanes on
2026-12-27 (retest → two-stage → selector → blind held-out), each lane's
design answering the previous lane's deficit. This proposal reconstructs
that sequence in template form; the falsification criteria below are the
ones each lane actually stated before its run, preserved in its notes.
It is not a pre-registration filed before all data existed.*

## Question

A minimal ("greenhorn") agent — here a 0.6B model with a small context —
must become capable on a large parts library (781 catalogued parts in
`SuperInstance/superinstance`) without training. The library offers
progressive disclosure in tiers: a one-line-per-part catalog
(`parts/PARTS.jsonl`), per-part contracts (`contracts/`), and assembly
recipes (`recipes/`, 15 compile-verified kits). Which tier actually
carries a minimal agent from "drowning in catalog" to a correct sparse
assembly — and what breaks when the tier is wrong, missing, or must be
retrieved rather than handed over?

## Prior art

- **Progressive disclosure (UX).** Nielsen (2006, Nielsen Norman Group):
  defer advanced features to a secondary screen; improves learnability,
  efficiency, error rate; more than two levels loses users. Establishes
  the pattern for humans; says nothing about whether a *model* can
  operate the disclosure mechanism itself (decide what to fetch next).
- **Tool retrieval / API recommendation.** Gorilla (Patil et al.) pairs a
  fine-tuned model with a document retriever over ~1,645 APIs; ToolLLM /
  ToolBench (Qin et al., 2024) train a neural API retriever over 16,464
  APIs. Both establish that retrieval beats stuffing the catalog into
  context — at 7B+ scale, with training, and selecting *individual*
  tools, not assemblies. Neither tests a sub-1B untrained agent, nor
  whether a pre-assembled recipe beats retrieved parts.
- **Learned tool invocation.** Toolformer (Schick et al., 2023), ReAct
  (Yao et al., 2023): the model itself decides when/what to call. The
  open question here is exactly where that self-direction collapses as
  model size shrinks.
- **Seed/starter agents (internal lineage).** SuperInstance's own
  greenhorn/seed line (starter-agent, greenhorn dojo, embryo/egg,
  quilt-seed; scouted 2026-10-10) asks how an agent begins and equips
  itself. Those are designs; none measured which disclosure tier carries
  a minimal model. This paper is that measurement.
- **Negative space:** nobody in the above asks (a) whether the
  *assembly* (recipe) rather than the *part* is the right unit of
  disclosure for a minimal agent, (b) what a wrong-but-plausible
  disclosure does to a small model (anchoring), or (c) whether the
  guard against wrong disclosure can live in prompt text at all, vs.
  deterministic code before the prompt.

## Hypothesis

H1. Catalog alone fails at 0.6B (over-selection, precision < 0.5);
adding the matching assembly recipe recovers most of the gap
(predicted +3 or more /10), while the contract-standard tier adds
< 1/10. H2. Model-driven two-stage pick-then-fetch does *not* recover
the recipe advantage (stage-1 commitment anchors). H3. A deterministic
TF-IDF selector over recipe text recovers oracle recipe choice, and a
wrong recipe anchors a 0.6B almost completely, unfixable by prompt
fences. H4 (blind test): selector ranking generalizes to fresh
scenario wording; its absolute REJECT threshold may not.

## Experiment design

- **System:** 24-brick prompt catalog (subset of the 781, ~40 tok/entry)
  + 15 recipes; tasks requiring sparse brick selection + wiring +
  a REJECTED near-miss. Deterministic scorer /10 = 5·selection-F1
  (named alternates accepted) + 3·wiring (coverage×order) + 1 correct
  REJECTED + 1 format. Rubric in `experiments/README.md`.
- **Models:** Qwen3-0.6B Q8 (Thor CPU, temp 0), qwen3.5:9b and
  qwen4:35b-a3b (Thor ollama, think off) as scale controls. No training.
- **Baselines:** PARTS alone; PARTS+contract-standard; PARTS+recipe
  (oracle); all tiers; two-stage contract/recipe retrieval; near-miss
  catalog fields; wrong-recipe; guard fences v1/v2; deterministic
  selector; blind held-out set (15 match + 2 traps + 4 no-match,
  frozen+hashed before the selector saw it).
- **Budgets:** same tasks/rubric per lane; prompt-token cost recorded
  for two-stage cells. Single greedy run per cell — variance *not*
  estimated (stated deficit, see PAPER §6).
- **Ablations:** tier ablation (a/b/c/d), retrieval-vs-oracle,
  fence on/off, hint on/off, scale (0.6B/9B/35B-A3B).

## Falsification criteria

- H1 falls if PARTS-alone ≥ 6/10 at 0.6B or recipe adds < 1.5/10.
- H2 falls if two-stage ≥ single-stage recipe − 0.5 at either scale.
- H3 falls if selector top-1 < 12/15 on paraphrases, or a prompt fence
  recovers ≥ half the wrong-recipe loss at 0.6B.
- H4 falls (narrowing the claim to "ranking only") if blind top-1
  < 13/15 or REJECT false-withholds ≥ 1 correct recipe.
- Thesis narrows to "recipes help only when oracle-matched" if the
  blind selected-recipe cell scores within 1/10 of PARTS-alone.

## Artefacts

`experiments/` in this directory: selector, recipes, catalog snapshots,
tasks (tuned + blind, hashed), prompts, raw results with model outputs,
`rerun.py` (one command; re-derives every number, re-runs the selector
exactly), `SHA256SUMS`. Library: `SuperInstance/superinstance`
(PARTS 781, recipes 15, contract-stamped crates 45 at 2026-12-27).

## Risks / limitations known in advance

Synthetic assembly tasks, scorer credits naming+order not wiring
semantics; 24-brick prompt catalog ≠ full 781 in context (untested —
a 0.6B cannot hold 781 lines + task usefully, which is itself part of
the claim but unmeasured); single greedy run/cell; task author = system
author (blind set mitigates wording, not authorship); REJECTED scorer
list narrow at scale.

## Review log

| Round | Reviewer (model/seat) | Date | Verdict | File |
|---|---|---|---|---|
| 1 | cf-ask, Workers AI llama-3.3-70b | 2026-12-27 | reject | reviews/review-1-cf-llama70b.md |
| 1 | thor-ask, Thor qwen3-coder | 2026-12-27 | reject | reviews/review-2-thor-qwen3coder.md |
| 1 | thor-ask --local, ProArt qwen2.5-coder:7b (claude/zcode seats limit/balance-blocked) | 2026-12-27 | narrow claim | reviews/review-3-proart-qwen25coder7b.md |
| — | author responses + new Q11/Q12 | 2026-12-27 | claim narrowed in scope | reviews/RESPONSES.md |
