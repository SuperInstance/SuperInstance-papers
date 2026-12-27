# 07 — freecps on GPU, incl. the I4 negative

**Headline (honest negative, then the correction):** the freecps E10 invariant
**I4 as stated — bias ∝ N⁻¹ — is false for this ensemble, not merely
undemonstrated.** Exact Wick enumeration (rational arithmetic, no Monte Carlo)
gives bias exactly `0` for m₂, `w²/N²` for m₄, and `(15a²w²+10w³)/N²` for m₆.
The recorded sign-flipping 1e-4 "biases" are Monte-Carlo noise 10–40× larger
than the true bias at the recorded budgets. Second result: for spectral
moments the full two-Haar-QR pipeline is distributionally identical to
`D + GUE` (no QR at all), which measured **2.5–3.7× faster** on the ProArt
RTX 4050 and 2.3–5.1× on a contended Thor slice. QR was never the bottleneck
of the mathematics; it was a bottleneck of the representation.

Near-miss: paper **01** (constraint-native umbrella) for the frame, **04**
(constraint-native models) for model classes. This paper is the measurement
record for one brick: `freecps-core`/`freecps-cli` (1.0.5 per programme notes;
crates.io search snapshot 2026-12-27 still showed 1.0.4 — registry state to
re-verify before citing a version externally).

## Contents
- `PROPOSAL.md` — question, prior art, hypothesis, falsification stated in
  advance of the MC/GPU arms (chronology note inside: the exact derivation
  came first, and we say so).
- `PAPER.md` — draft with numbers re-derived from `experiments/`.
- `OPEN-QUESTIONS.md` — ranked, falsifiable, smallest settling test each.
- `experiments/` — seeded, checksummed, one-command rerun (`run_all.sh`).
- `reviews/` — ≥3 adversarial reviews from different models + responses.

## Rerun
```bash
cd experiments && ./run_all.sh          # exact (stdlib) + MC --quick (numpy)
python3 mc_validate.py                  # full MC (~8 s on Thor CPU, 4 threads)
python3 gpu_bench.py                    # GPU full-vs-reduced (torch, CUDA)
sha256sum -c CHECKSUMS                  # recorded outputs
```
Licence: paper CC-BY-4.0, code MIT (programme default). No git push from this lane.
