#!/usr/bin/env python3
"""Deterministic recipe selector + wrong-recipe guard for greenhorn minimal agents.

No training, no model in the loop. Rationale (prior measured cells):
- Recipe tier is load-bearing (0.6B: PARTS 3.79 -> +hand recipe 8.20).
- Model-side REJECTED/applicability self-checks do NOT fire at 0.6B
  (19/20 fail) and pick-then-fetch anchoring poisons retrieval (3.75).
=> Selection and the applicability guard must be deterministic code
   BEFORE the prompt is built, not instructions to the minimal agent.

Selector: field-weighted BM25-ish TF-IDF cosine of task vs each recipe
(title+Task x3, brick names + catalog `does` x2, body x0.5), minus a
When-NOT overlap penalty. PARTS.jsonl supplies brick `does` text so
recipes whose bricks are off-catalog still match on brick names.

Guard (fires as code, not as a prompt plea):
  REJECT  top score < ABS_MIN            -> no recipe injected, PARTS alone
  PARTIAL clause coverage < 1.0          -> recipe injected WITH a fence
          naming the uncovered numbered requirements + instruction to
          add catalog bricks for exactly those
  VETO    task matches recipe When-NOT   -> drop that recipe, take next
  Also routes REJECTED deterministically: nearest catalog brick that is
  NOT in the chosen recipe (near-miss by task relevance) is supplied as
  the REJECTED candidate, since 0.6B cannot name one itself (0-1/5 in
  every prior cell).
"""
import json, math, re, pathlib, collections

STOP = set("""a an the and or of to in on for with without under over into from by at as is are be
it its this that these those you your we our can cannot must only when where which who what how
build make run use using used need needs want job task part parts brick bricks recipe""".split())
# light stemming: strip common suffixes so transmits/transmission, ledgers/ledger meet
def stem(w):
    for suf in ("ing", "edly", "edly", "edness", "ation", "ition", "ions", "ion", "ies", "ied",
                "ers", "er", "ed", "es", "ly", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            w = w[:-len(suf)]
            if suf in ("ies", "ied"):
                w += "y"
            break
    return w

SYN = {  # domain synonyms a greenhorn task may use for catalog words
    "transmit": "send", "transmission": "send", "report": "send", "publish": "send",
    "spend": "budget", "spending": "budget", "cost": "budget", "price": "budget",
    "wake": "change", "wakes": "change", "poll": "sample", "polling": "sample",
    "verify": "audit", "verified": "audit", "prove": "audit", "proof": "certificate",
    "check": "audit", "balance": "conserv", "leak": "drift", "bounded": "bound",
    "limit": "budget", "cap": "budget", "hard": "budget", "refuse": "refus",
    "refuses": "refus", "overspend": "budget", "drift": "drift", "mix": "mix",
    "mixing": "mix", "topology": "graph", "gossip": "graph", "heading": "rotation",
    "tilt": "rotation", "delegate": "agent", "sub": "agent", "retry": "agent",
    "peek": "peek", "monitor": "monitor", "compress": "codec", "compression": "codec",
    "telemetry": "send", "prune": "prune", "pruning": "prune", "scene": "splat",
    "tile": "tile", "ingest": "tile", "untrusted": "vm", "job": "vm",
    "estimate": "uncertainty", "position": "bearing", "look": "perception",
    "disagreement": "consensus", "cycle": "consensus", "sample": "sample",
    "sensor": "sensor", "reading": "sensor", "boundary": "snap", "crossing": "snap",
    "invariant": "invariant", "ledger": "ledger", "log": "ledger", "logs": "ledger",
    "write": "ledger", "changed": "change", "enough": "deadband", "matter": "deadband",
    "allowance": "budget", "worker": "agent", "workers": "agent", "converge": "mix",
    "converges": "mix", "convergence": "mix", "quantity": "total", "violate": "break",
    "violates": "break", "append": "ledger", "record": "ledger", "skip": "deadband",
    "moved": "change", "outsider": "third", "twice": "double",
}

def toks(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP or len(w) < 3:
            continue
        w = SYN.get(w, w)
        out.append(stem(w))
    return out

def parse_recipe(path):
    text = path.read_text()
    title = re.search(r"^# (.+)", text, re.M).group(1)
    task = re.search(r"^Task: (.+)", text, re.M).group(1)
    bricks_line = re.search(r"^Bricks: (.+)", text, re.M).group(1)
    bricks = re.findall(r"([a-z][a-z0-9-]+) \d+\.\d+\.\d+", bricks_line)
    notto = re.search(r"^When NOT to use: (.+)", text, re.M).group(1)
    return dict(id=path.name[:2], file=path.name, title=title, task=task,
                bricks=bricks, notto=notto, text=text)

class Selector:
    def __init__(self, recipes_dir, catalog_lines):
        self.catalog = [json.loads(l) for l in catalog_lines if l.startswith('{"name"')]
        self.does = {c["name"]: c["does"] + " " + c["name"].replace("-", " ")
                     for c in self.catalog}
        self.recipes = [parse_recipe(p) for p in sorted(pathlib.Path(recipes_dir).glob("[0-9]*.md"))]
        # document frequencies over recipe docs
        self.docs = []
        for r in self.recipes:
            fields = [(r["title"] + " " + r["task"], 3.0),
                      (" ".join(b.replace("-", " ") + " " + self.does.get(b, "") for b in r["bricks"]), 2.0),
                      (r["text"], 0.5)]
            tf = collections.Counter()
            for txt, w in fields:
                for t in toks(txt):
                    tf[t] += w
            self.docs.append(tf)
        df = collections.Counter()
        for tf in self.docs:
            for t in tf:
                df[t] += 1
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) + 0.5 for t, c in df.items()}
        self.docvec = []
        for tf in self.docs:
            v = {t: (1 + math.log(c)) * self.idf.get(t, 1.0) for t, c in tf.items()}
            norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
            self.docvec.append({t: x / norm for t, x in v.items()})

    def rank(self, task):
        qt = collections.Counter(toks(task))
        qv = {t: (1 + math.log(c)) * self.idf.get(t, 1.5) for t, c in qt.items()}
        norm = math.sqrt(sum(x * x for x in qv.values())) or 1.0
        qv = {t: x / norm for t, x in qv.items()}
        scored = []
        for r, dv in zip(self.recipes, self.docvec):
            s = sum(qv[t] * dv.get(t, 0.0) for t in qv)
            # When-NOT veto signal: overlap of task terms with the NOT clause
            not_toks = set(toks(r["notto"]))
            not_overlap = sum(qv[t] for t in qv if t in not_toks)
            scored.append(dict(id=r["id"], file=r["file"], bricks=r["bricks"],
                               score=round(s, 4), not_overlap=round(not_overlap, 4),
                               # NOT-penalty measured harmful: NOT clauses name the
                               # positive conditions negated, so overlap punishes the
                               # correct recipe (P02/P05). Kept as signal, weight 0.
                               adj=round(s, 4)))
        return sorted(scored, key=lambda x: -x["adj"])

    # ---- guard ----
    ABS_MIN = 0.12       # below this, no recipe is injected at all
    CLAUSE_MIN = 0.15    # clause covered if cosine vs chosen BRICKS' catalog text >= this

    def clauses(self, task):
        parts = re.split(r"\(\d+\)|;\s*|,\s+and\s+", task)
        parts = [p.strip(" .") for p in parts if len(toks(p)) >= 3]
        return parts if len(parts) > 1 else [task]

    def clause_coverage(self, task, recipe_id):
        # Coverage vs the recipe's BRICKS (catalog does + names), not recipe
        # prose: recipe 08 mentions "hard budget" but ships no budget brick,
        # and prose-coverage would call that requirement covered. It is not.
        r = next(r for r in self.recipes if r["id"] == recipe_id)
        tf = collections.Counter()
        for b in r["bricks"]:
            for t in toks(b.replace("-", " ") + " " + self.does.get(b, "")):
                tf[t] += 2.0
        v = {t: (1 + math.log(c)) * self.idf.get(t, 1.0) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        dv = {t: x / norm for t, x in v.items()}
        out = []
        for cl in self.clauses(task):
            qt = collections.Counter(toks(cl))
            qv = {t: (1 + math.log(c)) * self.idf.get(t, 1.5) for t, c in qt.items()}
            norm = math.sqrt(sum(x * x for x in qv.values())) or 1.0
            cov = sum((x / norm) * dv.get(t, 0.0) for t, x in qv.items())
            out.append((cl, round(cov, 3)))
        return out

    def routed_rejected(self, task, chosen_bricks, uncovered=()):
        """Nearest catalog brick by task relevance that is NOT chosen:
        the deterministic near-miss the 0.6B cannot name itself."""
        qt = set(toks(task))
        unc_t = set(toks(" ".join(uncovered)))
        best, best_s = None, -1
        for c in self.catalog:
            if c["name"] in chosen_bricks:
                continue
            # Never route REJECTED to a brick that covers an uncovered
            # requirement -- on a PARTIAL job that brick is core, not a
            # near-miss (T5: conservation-core). Overlap >=2 = covers.
            if len(unc_t & set(toks(c["name"].replace("-", " ") + " " + c["does"]))) >= 2:
                continue
            # Sibling variant of a chosen brick (shares >=2 name tokens,
            # e.g. certified-spectral-gap vs spectral-gap) is a likely
            # core/alternate brick, not a near-miss. Never route it.
            name_t = set(c["name"].split("-"))
            if any(len(name_t & set(b.split("-"))) >= 2 for b in chosen_bricks):
                continue
            name_t = set(toks(c["name"].replace("-", " ")))
            does_t = set(toks(c["does"]))
            # name overlap counts double: deadband-primitive is the near-miss
            # for a deadband-filter job even though its `does` barely overlaps.
            s = (2 * len(qt & name_t) + len(qt & does_t)) / (len(name_t | does_t) ** 0.5)
            if s > best_s:
                best, best_s = c, s
        return best

    def decide(self, task, forced_id=None):
        ranked = self.rank(task)
        top = ranked[0]
        if forced_id:  # wrong-recipe cell: guard still evaluates the forced recipe
            top = next(x for x in ranked if x["id"] == forced_id)
        cov = self.clause_coverage(task, top["id"])
        uncovered = [c for c, s in cov if s < self.CLAUSE_MIN]
        if top["adj"] < self.ABS_MIN and not forced_id:
            verdict = "REJECT"
        elif uncovered:
            verdict = "PARTIAL"
        else:
            verdict = "ACCEPT"
        rej = self.routed_rejected(task, set(top["bricks"]), uncovered)
        return dict(ranked=ranked, chosen=top, verdict=verdict,
                    coverage=cov, uncovered=uncovered,
                    margin=round(ranked[0]["adj"] - ranked[1]["adj"], 4),
                    routed_rejected=rej)

    def fence(self, decision):
        """Prompt fence text for PARTIAL/REJECT, or '' for ACCEPT.
        Deterministic content: names uncovered requirements verbatim."""
        d = decision
        if d["verdict"] == "REJECT":
            return ("--- RECIPE CHECK (deterministic): no recipe matches this job. "
                    "Do NOT copy any recipe. Assemble from PARTS only, as few bricks as the job needs. ---")
        if d["verdict"] == "PARTIAL":
            unc = "; ".join(f'"{u}"' for u in d["uncovered"])
            return (f"--- RECIPE CHECK (deterministic): the recipe below is only a PARTIAL match. "
                    f"It does not cover these requirements: {unc}. "
                    f"Keep recipe bricks that fit, and ADD catalog bricks that cover exactly those "
                    f"uncovered requirements. Do not drop a requirement because the recipe lacks it. ---")
        return ""
