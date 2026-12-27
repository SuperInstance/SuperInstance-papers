# Author responses — round 1 (2026-12-27)

Verdicts: llama-3.3-70b **reject**, Thor qwen3-coder **reject**,
qwen2.5-coder:7b **narrow claim**.

**Method deficit owned first:** reviewers received a condensed brief
that included the authors' stated deficits, so most objections restate
§6 rather than independently discovering weaknesses. Round 2 should
send PAPER.md without §6 (or full text) to a seat that has not seen
the deficit list. Reviewer quality also varied: review 3 misreads
35B-A3B as "43B" and calls 3.79/10 "performed well"; review 2's
"inconsistent numbers" (8.00 all-tiers vs 8.66 9B) compares different
models — conditions were labelled in the brief. Those points are
dismissed with reasons, not silently.

## Points accepted (already in paper / open questions)

Variance (Q2), narrow scorer (Q5/Q10), 24-vs-781 catalog (§6.3, Q3),
contract confound (Q6), author=author (Q1), threshold overlap (Q4).
Reviewers converging on these confirms §6 is the right deficit list;
none is new evidence.

## Points accepted as new → added to OPEN-QUESTIONS

- **Q11 (Thor review): TF-IDF top-K *parts* baseline.** The selector
  retrieves recipes; nobody tested deterministic top-K part retrieval
  (no recipe) as the boring alternative. If top-K parts + catalog
  matches recipe injection, the thesis narrows from "assembly unit"
  to "deterministic narrowing." This is the strongest objection in
  round 1 and should have been a baseline.
- **Q12 (Thor review): multi-step discovery agent.** Pick-then-fetch
  in one conversation is one shape of self-direction; a multi-turn
  agent with tool calls (search catalog, fetch contract, revise in
  fresh context) is untested. Claim narrowed in PAPER §4 wording
  already ("in one conversation" in lane notes); abstract thesis
  stands for single-context disclosure, flagged here.
- **Recipe-only ablation (cf review):** recipe without catalog, and
  contracts-only single-stage, were not run. Folded into Q11's cell
  design.

## Points rejected with reasons

- "Retrain REJECT filter on blind cases" (Thor): that is tuning on
  the test — the exact sin lane iv refused. Q4 requires a fresh set.
- "Human / rule-based baseline" (Thor): human baseline doesn't bear
  on a claim about minimal models; the rule-based baseline that does
  bear is Q11, accepted above.
- "PARTS/contracts/near-miss also performed well" (review 3): 3.79,
  4.48, 4.66 vs 8.20 is the result, not an inconsistency.
- Tier ablation "should have run" (cf): a/b/c/d ablation *was* lane i;
  only recipe-only/contracts-only cells are missing (accepted above).

## Claim status after round 1

Thesis narrowed in scope, not in magnitude: "only with assembly
recipes" is established against catalog, contract-standard, near-miss
fields, and one-conversation two-stage retrieval at 0.6B–35B-A3B on
author-written tasks. It is *not* established against deterministic
top-K part retrieval (Q11), multi-turn tool-using agents (Q12), or
external task authorship (Q1). PAPER.md §6 + OPEN-QUESTIONS carry
these; abstract unchanged because its scope sentence already names
the tested disclosure shapes — round 2 to check that reading.
