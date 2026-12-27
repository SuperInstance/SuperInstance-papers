# 08 — Constraint-native edge sensing and linking on ESP32-class hardware

**STUB — proposal stage only (seeded 2026-12-27).** There is no paper
here yet, deliberately: under this programme's rules a draft is
legitimate only after its pre-registered experiment package exists and
its numbers can be re-derived from that package.

What exists: `PROPOSAL.md` (question, prior art, hypotheses H1–H6,
experiment designs E1–E4, falsification criteria, and one clearly
marked piece of preliminary host-sim evidence with its rerun owed).

What is owed before this stub may grow into a draft:

1. E1/E2 experiment package in `experiments/` (seeded, checksummed,
   one-command rerun) replacing the preliminary sim — including a
   proper detection-latency detector.
2. E3 on-device envelope measurements (SRAM, soak, separated current
   draw) or an explicit statement of which gates were not attempted.
3. At least three adversarial review rounds in `reviews/`, different
   models/seats, with author responses.

Deficits, stated up front: detection latency unmeasured (crude
detector in the preliminary sim); all evidence so far is synthetic;
thin-link transmit is lab-only in the prior art, so H2 may rest on
emulation permanently; no human-subject CSI has been recorded.
