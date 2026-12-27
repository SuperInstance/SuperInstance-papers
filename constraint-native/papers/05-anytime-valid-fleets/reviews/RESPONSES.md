# Author responses — round 1 (2026-12-27)

Seat note (deficit): brief asked Thor thor-ask / ProArt claude-mcode-zcode /
cf-ask. Attempted: ProArt claude -p (weekly limit, resets 2027-01-01),
ProArt zcode (429), Thor kimi (monthly quota), Thor nemotron-3-nano:30b
and qwen3.5:9b (ollama timeouts under contention), cf-ask route not found
in-tree. Delivered: 3 distinct models, all Thor ollama — qwen4:35b-a3b
(full draft), qwen3-coder (condensed), llama3.2:3b (condensed). Distinct
models ✓, distinct seats/families only partially (two Qwen-family).
Re-run with Claude/GLM seats when quotas reset is an open item.

## Review 1 (qwen4, Reject)
1. e-BH under-diagnosed — **accepted, fixed**: added log-wealth diagnosis
   (median 2.39 vs bar 4.71, 21% clear; mean-e heavy tail) to PAPER §E2.
   Trying LR/mixture e-values remains open (would be a new experiment,
   not a wording fix).
2. Naive strawman / uncalibrated budget — **partially accepted**: naive
   peeking is retained because it is what dashboards do, but the load-
   bearing comparison is batching; fleet realised FWER was equal (0.035
   both), now stated explicitly. Calibrated comparison = Q1.
3. Toy fleet — **accepted as limitation, rejected as fatal**: numbers are
   labelled synthetic with non-transfer stated; correlation = Q5.
4. Proof-carrying hand-waved — **accepted**: abstract now says
   "specified, verifier not yet implemented — Q3".
5. Supermartingale hypotheses unchecked — **rejected with proof**:
   shrinkage is deterministic in s; clipping/trailing window are
   past-measurable; exact test martingale. Proof line added to §1.
   (Reviewer misread shrinkage as data-dependent.)
6. Budget framing = jargon — **noted, not conceded**: refusal-counting
   under a typed observation budget is the operational content; Q4 tests
   whether the joint budget frontier buys anything. If Q4 falsifies,
   framing gets cut.

## Review 2 (qwen3-coder, Revise)
1. e-BH conservatism is a feature — **misreads the claim**: validity was
   never disputed; the brief claimed discovery *power* 2–10× Holm, which
   failed. Conservatism explains the failure; it does not rescue the claim.
2. Baseline unfair (naive not Bonferroni) — **factually wrong**: naive
   baseline *is* Bonferroni (exact threshold at α/M); it still hits 0.934
   FWER from peeking alone. That is the point.
3. Power vs median stop conflated — **partially accepted**: both are
   reported separately in E1 table (power 0.9997, median stop 177);
   wording checked.
4. Proof-carrying needs public λ + hash — **accepted**, now explicit.
5. e-BH contradiction = reporting error — **rejected**: contradiction
   with the brief is the finding; F4 fired and paper narrowed. Reporting
   it as a negative is the programme standard.
6–9. CS width context / 1.65× scope / λ sensitivity / "brief" —
   **accepted in part**: 1.65× already scoped to "with this CS"; λ
   sensitivity is in E1 ablation (117 oracle / 177 shrunk); "brief" =
   lane brief claims, defined in abstract.

## Review 3 (llama3.2:3b)
Mostly precision-of-language points, several based on the condensed
draft (prior art, WSR gap, and CS context are in the full text/PROPOSAL).
Accepted: avoid "only/first" phrasing — paper claims fleet-as-unit as
negative space in cited literature, not priority over all monitoring.
CUSUM auditable-alert point noted: CUSUM path is auditable, but carries
no peeking-valid false-alarm bound; that distinction is the claim.
