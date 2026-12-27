# Constraint-Native Papers

Research proposals, repeatable experiment packages, and papers on
constraint-native computation: **declare the budget, put the feasible set in
the construction, count refusals.**

This is not a one-shot writing exercise. Every paper here is worked like a
postgraduate research programme:

1. **Proposal first** — question, prior art with citations, hypothesis,
   experiment design, falsification criteria stated *before* results.
2. **Repeatable experiment package** — seeded, scripted, checksummed,
   one-command rerun. Numbers in the paper are re-derived from the package,
   never copied from a report.
3. **Honest negatives** — where the idea loses, the paper says so with
   numbers. A clean negative is a result.
4. **Adversarial review iterations** — at least three rounds from different
   models/seats; reviewer comments and author responses are committed in the
   paper's directory. The process is in the body of the work.
5. **Claims tied to artefacts** — crates with registry versions, experiment
   packages with checksums, so a reader (human or minimal agent) can check
   every number.

Licence: papers CC-BY-4.0, code MIT.

## The papers

| # | Paper | One line | If this isn't it, look at |
|---|-------|----------|---------------------------|
| 01 | Constraint-native computation | The umbrella: budget/law/floor, feasible set in the construction | 04 for model classes, 02 for time |
| 02 | Snap-on-time | When is a decision with a budget: sampling, rendering, checking at crossings | 01 for the frame, 03 for rendering |
| 03 | Splat weave | Mass budget + error countdown + origin frames in Gaussian splatting | 02 for event timing, 01 for budgets |
| 04 | Constraint-native models | LiquidAI ledger, liquid dynamics, diffusion projection, proof-carrying decisions | 01 umbrella, 05 monitoring |
| 05 | Anytime-valid monitoring | E-processes for agent fleets: peek continuously, stay valid | 04 decisions, 06 bootstrapping |
| 06 | Greenhorn bootstrapping | PARTS/CONTRACT/recipes: minimal agents growing capable on the library | 05 fleet monitoring, 01 frame |
| 07 | freecps on GPU | Free-probability constraint computation at scale, incl. the I4 negative | 01 umbrella, 04 models |

## What goes with this

- Crates: the SuperInstance library on crates.io (780+ owned); each paper
  names its bricks with versions.
- Working notes: `SuperInstance/synergy-brainstorming` (standards,
  combinations, scouting, dated notes).
- Catalogue: `SuperInstance/superinstance` — `parts/PARTS.jsonl`,
  contracts, recipes (paper 06 is about exactly this).

## Help improve / expand

Each paper directory ends with open problems sized for a minimal agent:
a bounded experiment, a missing baseline, a claim that needs a stronger
test. Pick one, run it, commit the result with its checksum. Refutations
are welcome and will be credited — a falsified claim with numbers improves
the programme more than agreement does.
