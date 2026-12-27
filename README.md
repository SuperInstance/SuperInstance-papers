# SuperInstance Papers

<p align="center">
  <img src="assets/images/hero-papers.jpg" alt="The chart desk where the fleet's proofs are drafted — brass instruments over cream-ink equations on navy charts, one amber lamp" width="720">
</p>

> *The mathematics under the waterline: intelligence conservation, optimal creative distance, and hex shells — proven at the desk the fleet navigates by.*

Research papers on the mathematical foundations of the SuperInstance fleet.

<!-- FIND:BEGIN (generated finding map) -->

## How to find things in this repo

This repo is the consolidated library. Three ways in:

**By topic:**
- Conservation law / intelligence accounting → `01-conservation-law-of-intelligence.md`
- Creative distance, hermit-crab topology, objective intelligence, System Three → root papers `02`–`05`
- The constraint-native programme (2026-12: construction-over-tuning, snap, e-processes, exact training, seeded logic, tiny companions) → `constraint-native/` — start at `constraint-native/README.md`
- Quilt, cell architecture, tile algebra, SMP → `white-papers/` (index: `white-papers/README.md`)
- CRDT intra-chip communication → `white-papers/CRDT_Research_Package/` (pre-Thor work; Thor-scale revisit queued 2026-12-27)
- Audience editions (high-school / senior-engineer rewrites) → `audiences/`

**By status — read before citing:**
- Root papers 01–05 and most `white-papers/`: theoretical papers, asserted proofs, NOT independently replicated. Treat as claims with derivations, not measured results.
- `constraint-native/`: every paper folder README carries a status line — measured / narrowed or partly refuted / proposal-only. That section is the repo's measured core; its refuted claims (e-BH superiority, freecps I4, rationals-as-substrate) are labelled in place.
- Machine-readable catalogue of everything: `papers-index.json`; narrative index: `INDEX_RESEARCH.md`; full library list: `LIBRARY-INDEX.md`.

**By substrate (where the work was proven):**
- Thor (AGX, ARM + big GPU): constraint-native papers 07 (freecps GPU), 09 (exact training, bit-identity leg)
- Oracle (Ampere CPU): papers 01/05 decision benchmarks, 09 bit-identity leg
- ProArt RTX 4050: crate proving grounds; paper 11's substrate split is designed, not yet run
- Simulation only: papers 02, 03, 08 (08 has NO on-device results — do not cite as hardware)

**Start here:**
- Human: this map → the section for your topic → that section's README.
- Agent: `papers-index.json` for the full catalogue; per-folder README Navigation blocks inside `constraint-native/papers/` for status + near-miss routing.

**Near-miss routing:**
- Working (unconsolidated) home of the constraint-native programme → SuperInstance/constraint-native-papers on GitHub; this repo's `constraint-native/` is the consolidated copy, kept in sync by copy, never by move.
- Code/crates → SuperInstance GitHub + crates.io, not this repo (papers cite code; they don't hold it).
- Casey's raw muse-seed files → not in any repo; archived locally only.

<!-- FIND:END -->

## Papers

### 1. The Conservation Law of Intelligence in Multi-Agent Systems
**File:** `01-conservation-law-of-intelligence.md`

Formalizes the principle γ + η = C (crystallized + liquid intelligence ≈ constant) in the Permutation Tensor Transformer. Proves the conservation law emerges from the layer removal mechanism, connects it to the BattenSpline router's Nadaraya-Watson kernel regression, and shows exact conservation via Eisenstein integer norm multiplicativity.

**Key results:**
- Theorem 2.3: γ + η ∈ [3/4, 1] under quadratic layer removal
- Theorem 5.1: Eisenstein norm multiplicativity provides exact conservation
- Theorem 7.1: Fleet-wide conservation with M agents

### 2. Semantic Distance and Creative Breakthrough: An Optimal Δ Theory
**File:** `02-semantic-distance-creative-breakthrough.md`

Derives the optimal creative zone 0.4 ≤ Δ ≤ 0.6 from three independent frameworks: Gaussian kernel gradient analysis, information-theoretic optimization of the surprise-comprehensibility product, and the triangular (Catan 2d6) distribution of summed random sources. Connects to ECN/DMN neuroscience.

**Key results:**
- Theorem 2.1: Maximum kernel sensitivity at Δ = e^(-1/2) ≈ 0.607
- Theorem 3.1: Optimal creative distance from information theory
- Theorem 9.1: The 0.4 ≤ Δ ≤ 0.6 bound, proven from first principles

### 3. The Hermit Crab Protocol: Formal Properties of Agent-Shell-Room Topology
**File:** `03-hermit-crab-protocol.md`

Formalizes the nested agent ⊂ harness ⊂ room ⊂ SuperInstance topology as a Kan extension in category theory. Proves agent identity preservation under molting, shows D₆ hexagonal symmetry of shell space via Eisenstein integers, and connects Heidegger's ready-to-hand to the encoding pathway strength.

**Key results:**
- Theorem A: Agent identity preserved under arbitrary molting sequences
- Theorem B: Shell automorphism group is D₆ (dihedral order 12)
- Theorem C: Hermit crab pattern is the universal Kan extension

### 4. Objective Intelligence: Coherence No One Owns
**File:** 

Defines intelligence by elimination — not rendering (the calculator), not using (the clock network), not being affected (the alarm clock) — leaving the originating act of conceptualisation, and identifies its second mode: objective intelligence, integration into coherence performed by a configuration itself, owned by no party, with the rainbow and the tuned chord as type specimens. Perspective is argued to be a different kind of thing from a dichotomy, and shared state between sovereign observers is located in ledger agreements, never in a common store. All eight sections are drafted and have passed two referee passes; one definitional fork in section 2 - whether a rendering requires an occupied station or only a possible one - awaits the authors ruling. The running reference implementation the papers claims are gated on is [quilt-engine](https://github.com/SuperInstance/quilt-engine).

**Key results:**
- Intelligence located by elimination: the minting of concepts, not their spending
- Objective intelligence defined: coherence computed by a configuration, rendered at a station, owned by none
- Agreements with handles: words and memes as compression keys into two logs at once

### 5. System Three: External Processing, Attestation Chains and the Forecast as Predictive Attestation
**File:** `05-system-three.md`

Defines a third layer of an agent's processing by locus, latency and function: external production whose outputs reach action only through adjudication and compilation. Reliance on executing parties that cannot be inspected is made sound by a three-party attestation architecture — a certifier, desireless executing parties, and attestation chains under which a relying party's obligations are invariant to attestation failure. Its central instrument is the predictive attestation, the executing party's scored forecast of scope, cost and duration, on which every exposure is sized; because elapsed lateness against a relied-upon forecast cannot be recovered, conformance is tested continuously against the forecast as well as terminally against the specification. Process record, research packs, outlines, adjudication and adversarial review: `system-three-process/`.

**Key results:**
- Definitions 1–8, Propositions 1–6: the three-layer arrangement, with System 3 fixed by a mediation condition
- Definitions 9–15, Propositions 7–11: certification, desireless execution and attestation chains; obligations invariant to attestation failure
- Definitions 16–17, Propositions 12–15: the predictive attestation — the forward-looking counterpart of the receipt
- Definitions 18–20, Propositions 16–18: the two-test conformance requirement (forecast-relative and specification-relative)

## Constraint-Native Programme (consolidated 2026-12-27)

The constraint-native papers programme — *declare the budget, put the feasible set in the construction, count refusals* — is consolidated here under `constraint-native/`, with each paper's full tree intact: proposal, experiment package, results and adversarial reviews. Programme home: `constraint-native/README.md`. It also continues to live in its own repo, [constraint-native-papers](https://github.com/SuperInstance/constraint-native-papers).

### 6. Constraint-Native Computation (Umbrella)
**File:** `constraint-native/papers/01-constraint-native/PAPER.md`

The frame for the whole programme: budget, law and floor as one construction across allocation, sensing, training and decisions — feasible by construction, with refusals counted as the primary signal.

### 7. Snap-on-Time
**File:** `constraint-native/papers/02-snap-on-time/PAPER.md`

Decide, sample and check at boundary crossings instead of at a fixed rate; where it wins (bursty worlds, level-triggered tells) and where it loses (uniform, smooth worlds).

### 8. Splat Weave
**File:** `constraint-native/papers/03-splat-weave/PAPER.md`

Mass budget, error countdown (t-minus), origin frames and snap woven into one dynamic Gaussian-splat pipeline, measured at equal bytes and equal updates.

### 9. Constraint-Native Models
**File:** `constraint-native/papers/04-constraint-native-models/PAPER.md`

The umbrella frame applied to models themselves: LiquidAI state ledgers, liquid dynamics, diffusion projection and proof-carrying decisions.

### 10. Anytime-Valid Fleets
**File:** `constraint-native/papers/05-anytime-valid-fleets/PAPER.md`

E-process monitoring for agent fleets: peek continuously, stay valid, carry the proof — with a shared family false-alarm budget and budget-typed stopping.

### 11. Greenhorn Bootstrapping
**File:** `constraint-native/papers/06-greenhorn/PAPER.md`

Progressive disclosure works for minimal agents only when the disclosed unit is an assembly recipe chosen by deterministic code, not a document chosen by a model.

### 12. freecps on GPU, Including the I4 Negative
**File:** `constraint-native/papers/07-freecps-gpu/PAPER.md`

Exact Wick enumeration shows the I4 bias claim is false for this ensemble, not merely under-budgeted; the reduced pipeline without Haar QR runs 2.5–3.7× faster.

### 13. Constraint-Native Edge Sensing on ESP32-Class Hardware
**File:** `constraint-native/papers/08-esp32-constraint/PAPER.md`

Deadband, snap and ledger pipelines for CSI sensing and low-bandwidth linking on ESP32-class hardware; seed stage, with host-simulation results and an on-device ladder still owed.

### 14. Exact Training
**File:** `constraint-native/papers/09-exact-training/README.md`

Training on exact integer lattices: bit-identical runs across x86 and ARM, counted refusals, and the Adam second-moment underflow wall found and fixed in the Q2 experiment.

### 15. Seeded Logic
**File:** `constraint-native/papers/10-seeded-logic/README.md`

The seed as a constraint object; seed-picking as a learned, budgeted, refusal-counted skill that improves season over season only when the seed space has real geometry.

### 16. Tiny Companion Models
**File:** `constraint-native/papers/11-tiny-companions/PROPOSAL.md`

Small constraint-holding, t-minus-native shadow models that check a big model's proposed moves before they commit and refuse with certificates; seed proposal with a working toy prototype.

### 17. Deeper Wonder: The Feasible Set Is Not the Declared Set
**File:** `constraint-native/DEEPER-WONDER.md`

Refusal trajectories, four drift mechanisms, and memory as the least audited constraint in any constraint-native system — with counterweights and a wipe test.

### 18. Polyformal Review Lens
**File:** `constraint-native/POLYFORMAL-REVIEW-LENS.md`

A review checklist that reinvents the programme's ideas in distant languages and traditions, exposing what the home formalism hides; candidate primitives from twelve traditions.

### 19. Open Questions — Master Index
**File:** `constraint-native/OPEN-QUESTIONS.md`

Every open question across the programme, per paper and cross-cutting, each stated with the experiment or kill criterion that would settle it.

## Repositories Analyzed

How the proofs reach the fleet — each paper draws on repos that implement its math:

```mermaid
graph LR
    P1[Paper 1: Conservation γ+η=C]
    P2[Paper 2: Optimal Δ]
    P3[Paper 3: Hermit Crab]

    P1 --> M[murmur<br/>layer removal]
    P1 --> B[batten-spline<br/>kernel router]
    P1 --> E[eisenstein<br/>exact hex arithmetic]
    P2 --> PL[platonic-randomness<br/>distributions]
    P2 --> B
    P3 --> BS[base60-lattice<br/>navigational foundation]
    P3 --> CC[confidence-cascade<br/>confidence composition]
    P3 --> E
```

| Repo | Files | Role in Papers |
|------|-------|----------------|
| `base60-lattice` | 5 src, 3 tests | Navigational foundation (Paper 3) |
| `murmur` | 45 src, 8 tests | Tensor architecture, layer removal (Papers 1, 2) |
| `batten-spline` | 4 src, 8 tests | Kernel regression router (Papers 1, 2, 3) |
| `platonic-randomness` | 1 src, 2 tests | Probability distributions (Paper 2) |
| `confidence-cascade` | 2 src, 1 test | Confidence composition (Papers 1, 3) |
| `eisenstein` | README + ecosystem | Exact hex arithmetic (Papers 1, 3) |

## Mathematical Frameworks Used

- **Information theory** — mutual information, entropy, KL divergence
- **Category theory** — functors, Kan extensions, adjunctions
- **Algebraic number theory** — Eisenstein integers, norm multiplicativity
- **Kernel regression** — Nadaraya-Watson estimator, Gaussian kernels
- **Probability theory** — triangular distributions, Box-Muller transform
- **Topology** — product topology, fundamental groups, Hausdorff spaces
- **Lie theory** — D₆ Weyl group, A₂ root system
- **Fluid dynamics** — Reynolds number analogy for creative transitions

## Experimental Proposals

Each paper proposes 2-3 experiments that are implementable in the current fleet:
1. **Conservation:** Measure γ + η across training, routing distribution shift, Eisenstein constraint propagation
2. **Creative Δ:** Kernel gradient measurement, creative quality vs distance, Catan prior sampling
3. **Hermit Crab:** Molting fidelity test, hexagonal shell equivalence, molting chain degradation

## License

MIT
