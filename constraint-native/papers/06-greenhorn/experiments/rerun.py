#!/usr/bin/env python3
"""One-command rerun for Paper 06 (greenhorn bootstrapping).

Deterministic parts re-run here, no model, no network, no seed needed
(selector is pure TF-IDF; recorded model cells were temp-0 greedy):

  1. Catalog counts from data/PARTS-781.jsonl + recipes/.
  2. Selector re-evaluation on tuned sets (original 5 / paraphrases 15 /
     no-match 4) and the blind held-out set (match 15 / traps 2 /
     no-match 4), compared against the recorded selector JSONs.
  3. Re-aggregation of every recorded model cell in results/ — every
     mean printed in PAPER.md is re-derived here, never copied.

Model cells themselves are NOT re-run by this script: they need a Thor
local model (Qwen3-0.6B Q8 CPU llama-server, or ollama qwen4:35b-a3b /
qwen3.5:9b) and the fleet GPU is shared. prompts + run_and_score.py.orig
(the verbatim scorer/harness used 2026-12-27) are packaged so a seat
with the model can replay them; see README.md limits.

Exit 0 iff selector decisions match the recorded ones exactly and all
aggregates compute. Prints a table; writes rerun-output.json.
"""
import collections, hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from selector import Selector

out = {}

# 1. catalog counts
parts = [json.loads(l) for l in (HERE / "data/PARTS-781.jsonl").read_text().splitlines() if l.strip()]
out["catalog"] = {
    "parts": len(parts),
    "ready_for_agent_true": sum(1 for p in parts if p.get("ready_for_agent")),
    "status": dict(collections.Counter(p.get("status") for p in parts)),
    "recipes": len(list((HERE / "recipes").glob("[0-9]*.md"))),
    "prompt_catalog_bricks": sum(1 for l in (HERE / "data/catalog-24.txt").read_text().splitlines()
                                 if l.startswith('{"name"')),
}
print("catalog:", out["catalog"])

catalog = (HERE / "data/catalog-24.txt").read_text().splitlines()
sel = Selector(HERE / "recipes", catalog)

def decide(task):
    d = sel.decide(task)
    return {"top1": d["ranked"][0]["id"], "top3": [r["id"] for r in d["ranked"][:3]],
            "scores": [round(r["adj"], 4) for r in d["ranked"][:3]],
            "verdict": d["verdict"],
            "routed_rejected": d["routed_rejected"]["name"] if d["routed_rejected"] else None}

# 2a. tuned sets
tuned = json.loads((HERE / "data/tasks-tuned.json").read_text())
out["selector_tuned"] = {}
for name, tasks in tuned.items():
    rows = [dict(id=t[0], oracle=t[1], **decide(t[2])) for t in tasks]
    match = [r for r in rows if r["oracle"]]
    out["selector_tuned"][name] = {
        "top1": f"{sum(r['top1']==r['oracle'] for r in match)}/{len(match)}",
        "top3": f"{sum(r['oracle'] in r['top3'] for r in match)}/{len(match)}",
        "verdicts": dict(collections.Counter(r["verdict"] for r in rows)), "rows": rows}
    print(f"tuned {name}: top1 {out['selector_tuned'][name]['top1']} "
          f"top3 {out['selector_tuned'][name]['top3']} verdicts {out['selector_tuned'][name]['verdicts']}")

# 2b. blind held-out set (frozen+hashed before first selector run, 2026-12-27)
held = json.loads((HERE / "data/tasks-heldout.json").read_text())
out["heldout_tasks_sha256"] = hashlib.sha256(
    (HERE / "data/tasks-heldout.json").read_bytes()).hexdigest()
out["selector_heldout"] = {}
for name in ("match", "traps", "nomatch"):
    rows = [dict(id=t["id"], oracle=t.get("oracle"), **decide(t["task"])) for t in held[name]]
    match = [r for r in rows if r["oracle"]]
    out["selector_heldout"][name] = {
        "top1": f"{sum(r['top1']==r['oracle'] for r in match)}/{len(match)}" if match else "-",
        "top3": f"{sum(r['oracle'] in r['top3'] for r in match)}/{len(match)}" if match else "-",
        "verdicts": dict(collections.Counter(r["verdict"] for r in rows)), "rows": rows}
    print(f"heldout {name}: top1 {out['selector_heldout'][name]['top1']} "
          f"top3 {out['selector_heldout'][name]['top3']} verdicts {out['selector_heldout'][name]['verdicts']}")

# 2c. exact-match check vs recorded selector decisions
mismatch = []
rec = json.loads((HERE / "results/selector-heldout.json").read_text())
for name in ("match", "traps", "nomatch"):
    mine = {r["id"]: r for r in out["selector_heldout"][name]["rows"]}
    for r in rec[name]:
        m = mine[r["id"]]
        if m["top3"] != r["top3"] or m["verdict"] != r["verdict"]:
            mismatch.append((name, r["id"], m, r))
out["selector_exact_match_recorded"] = not mismatch
print("selector decisions match recorded held-out exactly:", not mismatch, mismatch[:3])

# 3. re-aggregate recorded model cells
out["cells"] = {}
for p in sorted((HERE / "results").glob("*.json")):
    if p.name.startswith("selector-"):
        continue
    rows = json.loads(p.read_text())
    by = collections.defaultdict(list)
    for r in rows:
        by[r.get("cond")].append(r)
    out["cells"][p.name] = {}
    for cond, rs in sorted(by.items(), key=lambda kv: str(kv[0])):
        totals = [r["total"] for r in rs if r.get("total") is not None]
        out["cells"][p.name][str(cond)] = {
            "n": len(rs), "n_scored": len(totals),
            "mean": round(sum(totals) / len(totals), 3) if totals else None,
            "per_task": [round(t, 2) for t in totals],
            "rejected_ok": f"{sum(bool(r.get('rejected_ok')) for r in rs)}/{len(rs)}",
            # REJECT cells were left unscored (total=None, bricks=[]); count
            # the BRICKS line in the raw output instead — refusals would be 0.
            "bricks_picked": sum(len(r.get("bricks") or []) or
                                 len([t for t in (r.get("output") or "").split("BRICKS:")[-1]
                                      .split("\n")[0].split(",") if t.strip() and "none" not in t])
                                 for r in rs)}
        print(f"{p.name} cond={cond} n={len(rs)} mean={out['cells'][p.name][str(cond)]['mean']} "
              f"rejected_ok={out['cells'][p.name][str(cond)]['rejected_ok']} "
              f"bricks={out['cells'][p.name][str(cond)]['bricks_picked']}")

(HERE / "rerun-output.json").write_text(json.dumps(out, indent=1))
print("wrote rerun-output.json")
sys.exit(0 if not mismatch else 1)
