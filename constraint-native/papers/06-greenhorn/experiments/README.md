# Experiment package — Paper 06

## One-command rerun

```
python3 rerun.py     # stdlib only, no network, no model, ~1 s
```

Re-derives: catalog counts (781 parts, 27 ready, 15 recipes, 24-brick
prompt catalog); selector decisions on tuned sets (original 5,
paraphrases 15, no-match 4) and blind held-out set (match 15, traps 2,
no-match 4) — checked for *exact* match against the recorded held-out
selector decisions; and every model-cell mean in PAPER.md from raw
`results/*.json`. Writes `rerun-output.json`, exit 0 on exact match.

## Scoring rubric (deterministic, /10 per task)

5·selection-F1 vs expected core slots (named alternates accepted) +
3·wiring (core bricks named in WIRING, coverage × order) + 1 correct
REJECTED near-miss not also selected + 1 format (BRICKS/WIRING/REJECTED
sections present, no invented bricks, sparse). Verbatim harness:
`run_and_score.py.orig` (2026-12-27 lane code, paths as-run).

## Layout

- `selector.py` — deterministic TF-IDF recipe selector + guard
  (REJECT < 0.12, PARTIAL clause coverage, routed REJECTED hint).
  Note: its module docstring still describes the When-NOT penalty/VETO
  that measurement killed (weight set to 0 in code) — docstring lag,
  logged, code is truth.
- `recipes/` — the 15 assembly recipes, snapshot as tested.
- `data/catalog-24.txt` — 24-brick prompt catalog; `data/PARTS-781.jsonl`
  — full catalog snapshot; `data/tasks-tuned.json`,
  `data/tasks-heldout.json` (blind, sha256 eaa03176… frozen pre-run);
  `data/prompts-*.json` — exact prompts for retest/held-out cells.
- `results/` — raw per-task results incl. model outputs:
  retest (tier ablation), twostage, guard v1/v2 + wrong-recipe,
  heldout (selected / +hint / oracle-rescue / REJECT), selector evals.

## Model-cell replay (not in rerun.py) and limits

Recorded cells: Qwen3-0.6B Q8 GGUF, Thor CPU `llama-server -ngl 0 -t 8`,
temp 0, `/no_think`, max 420 tok; qwen3.5:9b and qwen4:35b-a3b via
Thor ollama, think off, sequential slices under fleet GPU load,
stopped after. Single greedy run per cell — no variance estimate.
Model cells were not re-run for the paper (shared GPU); replay needs
a Thor seat with those models + the packaged prompts/harness.
Coordinate GPU before replay; 0.6B CPU cells are the cheap path.
No training anywhere in this package.
