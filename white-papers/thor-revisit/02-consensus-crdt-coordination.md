# Thor Revisit 02 — Distributed Consensus (Paper 12) and CRDT-Enhanced Coordination (Paper 41), Re-Experimented at Thor Scale

**Date:** 2026-12-27 · **Box:** Jetson AGX Thor (14-core ARM, 122 GiB unified
memory; CPU/RAM only for these runs, ≤4 threads, ≤6 GiB, GPU seat untouched) ·
**Originals:** `papers/12-distributed-consensus` and
`papers/41-crdt-superinstance` (both March 2026) ·
**Code + raw results:** `white-papers/thor-revisit/code/consensus_sim.py`,
`white-papers/thor-revisit/code/hybrid_sim.py`,
`white-papers/thor-revisit/code/sim_e_consensus_results.json`,
`white-papers/thor-revisit/code/sim_f_hybrid_results.json` ·
**Claims as data:** `papers/12-distributed-consensus/CLAIMS.jsonl` (11 claims),
`papers/41-crdt-superinstance/CLAIMS.jsonl` (10 claims), format per
`white-papers/thor-revisit/CLAIMS-FORMAT.md` ·
**Booking:** Thor box seat (CPU only), lane `thor-revisit-02`, booked
2026-12-28 01:01 UTC in `schedule/thor.md` of the agent-inbox board,
planned ~1 h, check-by 2026-12-28 03:01 UTC. Resident services, the
Coder-Next pull/blob store, and Dory downloads were not touched.
**Programme:** revisit 01 (`01-crdt-thor-revisit.md`) re-ran the CRDT
research package at up to 4,096 replicas and crossed it with the
constraint-native machinery (escrow, deadband, e-processes). This entry
does the same for the two packages the inventory queued next: Paper 12's
consensus claims and Paper 41's hybrid CRDT/consensus coordination
claims, on the same harness patterns — gossip, quorum counting, escrow
budgets, and an e-process on a vote stream. Process is documented in the
body, per fleet doctrine; honest negatives are kept, including three
bugs in our own first sim draft caught before the Thor run (§7).

---

## 1. What the originals claimed, and what they actually measured

Paper 12 is a seven-section dissertation. Its load-bearing claims:
safety and liveness at n ≥ 3f+1; O(n log n) hierarchical-gossip message
complexity against PBFT's O(n²); O(log n) convergence under thermal
regulation; 99.97% consensus accuracy under 30% Byzantine nodes;
15,000 TPS and 2.3× PBFT throughput at 100 nodes rising to 820× at
10,000; confidence-weighted quorums cutting false commits 26.7×;
thermal regulation throttling a spam flood 95% while keeping honest
availability at 99.2%; 100% origin-chain forgery detection. Its actual
evidence in-package: TLA+ model checking at n ∈ {4, 7, 10} and
benchmark tables with no code, no seeds, and no raw data. The 10,000-node
tables were produced on 100 physical nodes.

Paper 41 is a single paper. Its load-bearing claims: 98.8% of AI-workload
operations can take a 2-cycle CRDT fast path while 1.2% take a 177-cycle
consensus slow path, giving expected latency 4.05 cycles (97.7% below
pure consensus); an ML path predictor with 98.8% accuracy, 99.2%
fast-path precision, 98.1% slow-path recall; zero safety violations
across 1M operations in each of six AI workloads; and a corollary that
misclassification below 1% maintains safety. Its actual evidence
in-package: tables only. No traces, no training data, no model, no code.
Two of its claims are decided by arithmetic alone (§5.4, §5.5) — one of
them fails its own arithmetic.

Neither package had ever been run at the scale this entry uses:
N up to 4,096 replicas for consensus/gossip, 200,000 operations per
hybrid workload, 50,000-operation predictor test sets.

## 2. Kill criteria (stated before the new runs)

Kill criteria were written into both `CLAIMS.jsonl` files and committed
**before** any experiment ran — commit `604ded1` ("kill criteria
pre-stated, all untested") precedes the run commit in this repo's
history, so the order is auditable, not asserted. The criteria in brief:

- **K1 (P12 safety bound):** any split commit at f/n ≤ 1/3 in seeded
  equivocation trials kills sufficiency; no splits well above 1/3
  weakens tightness.
- **K2 (P12 complexity):** hierarchical messages per decision must fit
  n log n and beat PBFT at N=4096.
- **K3 (P12 convergence):** median gossip rounds to 99% informed,
  divided by log₂n, must not rise >50% from N=64 to N=4096.
- **K4 (P12 accuracy):** split or no-honest-proposer commits above 0.1%
  of decisions at f/n ≤ 0.30 kill the 99.97% accuracy claim.
- **K5 (P12 confidence quorum):** if confidence weighting fails to help
  — or only helps when Byzantine confidence is assumed low — under
  confidence inflation (an attack in the paper's own taxonomy), the
  26.7× claim is refuted or narrowed.
- **K6 (P12 thermal):** throttling must raise honest delivery to ≥90%
  without throttling honest traffic below 90%.
- **K7 (P12 origin chains):** any accepted forgery in fresh HMAC-chain
  code kills the 100% detection claim. (Cryptographic, not scale-shaped;
  expected to survive by construction.)
- **K8 (P12 partition):** any conflicting commits across a 50/50
  partition under the global quorum rule kills the partition-safety
  claim.
- **K9 (P41 fast fraction / latency):** recompute fast fraction and
  E[L] = p_fast·2 + (1−p_fast)·177 at true critical fractions
  {1.2%, 5%, 20%, 50%}; the 98.8% / 97.7% figures must hold beyond the
  1.2% regime or be narrowed to it.
- **K10 (P41 zero violations):** a critical op routed fast that meets a
  conflicting op on the same key in the same concurrent batch is a
  violation (the paper's own stress-test definition). Any systematic
  violation rate above zero at the paper's own predictor error rates
  kills "zero" as a system property.
- **K11 (P41 predictor):** a fresh classifier trained on the paper's
  stated feature families must reach the paper's simultaneous accuracy /
  recall / fast-fraction figures at realistic feature noise, or the
  claim narrows to the noise regime where it can.
- **K12 (P41 Corollary 2.1):** decided by recomputation, no experiment.

## 3. Method

Fresh seeded Python (numpy), written for this revisit against the claim
sentences only — no legacy package code was run or imported; both
packages in fact contain no runnable code, which is itself a finding
about their evidence base.

- **Sim E (Paper 12)** — message counting for PBFT vs hierarchical
  consensus at N ∈ {64, 256, 1024, 4096}; equivocation trials
  (N ∈ {256, 1024}, 120 trials per arm): a Byzantine proposer sends
  value A to a random half of honest nodes and B to the rest, Byzantine
  nodes vote both ways to their targets; arms are vote-only quorum
  (⌈2n/3⌉), vote+confidence quorum with Byzantine confidence inflated
  (1.0), and with Byzantine confidence low (0.2); honest confidence
  U(0.6, 1.0), confidence quorum 2N/3 of nominal capacity as the paper
  specifies. Thermal arm: shared capacity 1,000 msg/round, honest
  100/round, spam 10,000/round, regulation = the paper's own 90×
  throttle for low-confidence traffic. Partition arm: 50/50 split,
  global-quorum vs local-majority rules. Gossip arm: push gossip,
  fanout 1, rounds to 99% and 100% informed, 30 trials per N.
  Origin-chain arm: 20-link HMAC-SHA256 chains, 2,000 honest and
  2,000 forged trials.
- **Sim F (Paper 41 + crosses)** — hybrid routing: 200,000 ops per
  workload in concurrent batches of 32 over K=256 Zipf(1.1) keys
  (measured batch key-collision rate 52.0–52.2% — see the caveat in
  §5.2); predictor arms at the paper's own error rates (critical→fast
  1.9%, non-critical→slow 0.8%), plus oracle. Trained predictor:
  logistic model (numpy gradient descent, class-balanced) on noisy
  observations of latent criticality and conflict propensity
  (Beta(1.5, 8) latents, matching the paper's Table D.3 means; slow
  needed iff criticality > 0.95 or conflict > 0.5, the paper's own slow
  rules), noise σ ∈ {0.05, 0.25, 0.5, 1.0}, 10,000 train / 50,000 test;
  static comparator = best single threshold on observed criticality.
  Escrow cross: budget 10,000, 50/50 partition, excess demand 14,000
  (9,000 / 5,000 per side) and a sub-supply skewed arm (5,600 / 400);
  ungoverned vs escrow vs hybrid arms where a fraction m of allocation
  demand is misrouted to the ungoverned fast path. E-process cross:
  vote-conflict stream, honest equivocation rate 0.02, one peer at
  0.30 from t=2500, likelihood-ratio e-process vs window-200 z-test
  peeked every event, 40 trials.

Wall times on Thor: Sim E 0.36 s, Sim F 0.45 s of compute — the runs
are small; the scarce resource was the Thor's loaded SSH door, not CPU.

## 4. Results — Paper 12

### 4.1 Messages: the complexity claim survives, and is understated (K2)

| N | PBFT msgs/decision | Hierarchical (tree) | Hierarchical (paper's T4 bound, n·⌈log₂n⌉) | PBFT ÷ paper bound |
|---|---|---|---|---|
| 64 | 8,127 | 189 | 384 | 21× |
| 256 | 130,815 | 765 | 2,048 | 64× |
| 1,024 | 2,096,127 | 3,069 | 10,240 | 205× |
| 4,096 | 33,550,335 | 12,285 | 49,152 | **683×** |

**p12-002 SURVIVES; p12-009 SURVIVES.** A tree aggregation
(propose down, votes up, commit down) is 3(n−1) messages — O(n), better
than the paper's own O(n log n) construction, whose bound also holds
exactly (n log n column is the bound by construction). The paper's
"9× fewer messages at n=10,000" (p12-009) counted a single one-to-all
dissemination (10,000 messages), not a decision; counted properly for
a full decision the advantage is two orders of magnitude larger than
claimed. This is the rare case of a paper underselling its mechanism.

**p12-005 NARROWED.** The message mechanism can support very large
throughput ratios (683× at N=4096 on the paper's own bound), so the
direction of the TPS claims is not refuted. But the absolute figures
(15,000 TPS; 820× at 10,000 nodes) are not reproducible from the
package — no code, no latency model, no raw data — and throughput is
not a message count. The claim is narrowed to: *message complexity
supports a large and growing throughput advantage; the specific TPS
numbers are untested.*

### 4.2 The 3f+1 bound is sharp; "accuracy" hides a liveness collapse (K1, K4)

Split-commit rate, vote-only quorum, 120 trials per cell:

| f/n | N=256 split | N=1024 split | N=1024 any-commit |
|---|---|---|---|
| 0.00 | 0.0 | 0.0 | 1.00 (honest proposer) |
| 0.10 | 0.0 | 0.0 | **0.00** |
| 0.20 | 0.0 | 0.0 | 0.02 / 0.00 (N=256 / N=1024) |
| 0.30 | 0.0 | 0.0 | 0.54 / 0.13–0.29 |
| 0.33 | 0.0 | 0.0 | 0.95 / 0.92 |
| 0.40 | 0.88 | 1.0 | 1.0 |
| 0.50 | 1.0 | 1.0 | 1.0 |

**p12-001 SURVIVES.** No split commit at or below f/n = 0.33 in any
arm at either scale (0/120 trials per cell); splits become systematic
at 0.40. The bound is empirically sharp in this model, matching the
theorem.

**p12-004 NARROWED.** Safety-accuracy — no split commits, no
no-honest-proposer commits (0 in all cells at f/n ≤ 0.33) — is
consistent with 99.97%. But the same table shows what the accuracy
figure conceals: under an equivocating proposer at f/n = 0.10–0.20,
the protocol commits *nothing at all* in 98–100% of single-round
trials, because the honest vote splits evenly and neither value
reaches 2n/3. The paper's accuracy counts committed decisions only;
stalled decisions are not errors in its accounting. A real deployment
recovers by view change, which the paper specifies but its validation
never measures under equivocation. Narrowed to: *accuracy over
committed decisions survives; liveness under an equivocating proposer
is unproven by the paper and fails in the single-round model.*

### 4.3 Confidence quorums: they work by being stricter, and they cost liveness (K5)

At N=1024, adding the paper's confidence quorum (votes ≥ 2n/3 AND
summed confidence ≥ 2N/3 of nominal capacity):

| Arm | Split at f/n=0.40 | Split at f/n=0.50 | Any-commit at f/n=0.30 / 0.33 |
|---|---|---|---|
| Vote only | 1.0 | 1.0 | 0.13–0.29 / 0.92 |
| + confidence, Byzantine inflated (1.0) | 0.0 | 1.0 | 0.0 / 0.0 |
| + confidence, Byzantine low (0.2) | 0.0 | 0.0 | 0.0 / 0.0 |

**p12-006 NARROWED.** The confidence quorum does suppress split
commits — the split threshold moves from f/n ≈ 0.40 to ≈ 0.50 — and
it does so even when Byzantine nodes inflate their confidence to the
maximum, which refutes the obvious objection. But the mechanism is
not discrimination between honest and Byzantine confidence: it is
that honest confidence averages ≈0.8 of nominal capacity, so a value
backed by only half the honest nodes cannot reach 2N/3 of *nominal*
capacity no matter who inflates what. The same strictness destroys
liveness in the tested range: at f/n = 0.30–0.33 the confidence arms
commit in 0% of trials where vote-only commits in up to 92%. The
paper's specific figures (false commits 0.8% → 0.03%) were not
reproduced — in this model the vote-only false/split rate below the
bound is already zero, so there was no 0.8% to reduce. Narrowed to:
*a confidence quorum at 2/3 of nominal capacity raises the effective
split threshold by roughly 10 points of f/n, at a large liveness
cost the paper does not report.*

### 4.4 Thermal regulation works exactly when the adversary lets it (K6)

Honest delivery rate, shared processor, spam at 100× honest volume:

| Arm | Honest delivery |
|---|---|
| Unregulated | 9.9% |
| Regulated (90× throttle), spam confidence low | **100%** |
| Regulated, spam confidence inflated to honest levels | 9.9% |

**p12-007 NARROWED.** With low-confidence spam, the paper's own 90×
throttle restores honest delivery completely (our unregulated
baseline, 9.9%, is worse than the paper's 45% — the magnitudes are
model parameters, the direction is not). But thermal regulation as
specified keys on self-reported confidence, and a spammer who reports
high confidence is indistinguishable from honest traffic: regulation
then does nothing at all. The paper's attack taxonomy lists
confidence inflation separately (89.3% detection claimed, via
cross-validation that the thermal mechanism itself does not use).
Narrowed to: *thermal throttling survives against honestly-labelled
low-confidence floods, and is void against confidence-inflating
floods unless an independent confidence-validation layer works —
which is a different claim, tested nowhere in the package.*

### 4.5 Convergence, partition, origin chains (K3, K8, K7)

**p12-003 SURVIVES.** Push-gossip rounds to 99% informed, median of
30 trials: 11 (N=64) → 13.5 (256) → 15 (1,024) → 17 (4,096).
Rounds/log₂n *falls* from 1.83 to 1.42 across the range — convergence
is O(log n) in this model with room to spare. Full (100%) convergence:
11 → 14 → 18 → 21.5 rounds.

**p12-010 SURVIVES, with a defect in the paper's own scenario.**
Under the global quorum rule a 50/50 partition produced zero
conflicting commits in 120/120 trials — and zero commits at all:
safety is preserved by silence, exactly as quorum arithmetic requires.
Under a local-majority rule the same partition split in 120/120
trials. The paper's validation scenario, however, states quorum = 334
with 500 nodes on *each* side of a 1,000-node partition and claims one
side progresses while the other is blocked; on its own numbers both
sides exceed 334, so if the sides held different values both could
commit — the scenario as printed does not establish the safety it
reports. Our verdict rests on the quorum rule, not on that scenario.
Recovery after healing was not modelled (a healed network with a
global quorum commits trivially); that part of the claim is untested
here.

**p12-008 SURVIVES (by construction, as pre-registered).** HMAC
origin chains, 20 links: honest chains accepted 2,000/2,000, forged
links detected 2,000/2,000. This is what signature verification is;
its value in the record is that it is the one Paper 12 claim whose
truth does not depend on N, workload, or adversary fractions — only
on actually verifying, every time.

**p12-011 UNTESTED.** The 450 ms / latency-growth figures come with
no latency model in the package; any fresh number would test our
model, not the paper. Left untested with that reason, per the
pre-stated criterion.

## 5. Results — Paper 41

### 5.1 The fast fraction is a workload, not a system property (K9)

Hybrid routing at the paper's own predictor error rates, 200,000 ops
per row (oracle = perfect routing, for contrast):

| True critical fraction | Fast fraction | E[L] (cycles) | Reduction vs 177 | Oracle E[L] |
|---|---|---|---|---|
| 1.2% (paper's workloads) | 98.1% | 5.32 | 97.0% | 4.10 |
| 5% | 94.4% | 11.86 | 93.3% | 10.75 |
| 20% | 79.7% | 37.48 | 78.8% | 37.0 |
| 50% | 50.6% | 88.45 | 50.0% | 89.5 |

**p41-001 NARROWED; p41-002 NARROWED.** At the paper's critical
fraction the machinery reproduces its regime (fast 98.1% vs claimed
98.8%; E[L] 5.32 vs claimed 4.05 — the gap is our assumed 0.8%
false-slow rate on non-critical ops; the paper's own proof derives
4.10, not its table's 4.05). But nothing in the system holds the
fast fraction up when the workload changes: at 20% critical —
checkpoint-heavy training, contended allocation, the exact operations
§5.3 below is about — the headline latency reduction falls from
97.7% to 78.8%, and at 50% it halves. Both claims survive only as
statements about workloads whose critical fraction is ≈1–2%, which
is p41-010's asserted workload characterisation — a claim for which
the package contains no traces. The load-bearing claim of Paper 41
is the one it never measured.

### 5.2 Zero safety violations is killed — by the paper's own error rates (K10)

Violations = critical ops routed fast that met a conflicting op on
the same key in the same concurrent batch, at the paper's own
predictor rates (1.9% of critical ops misrouted):

| Critical fraction | Misrouted critical ops | Violations per 200k ops | Per 100k ops |
|---|---|---|---|
| 1.2% | 57 | **39** | 19.5 |
| 5% | 195 | 102 | 51 |
| 20% | 783 | 400 | 200 |
| 50% | 1,861 | 987 | 493.5 |

**p41-004 KILLED.** Zero does not survive contact with the paper's
own numbers: a 98.1% slow-path recall means 1.9% of critical ops take
the fast path, and any positive conflict rate converts a fixed
fraction of those into linearizability breaks. Our batch model's
conflict rate is high (52% of ops share a key with a batchmate over
256 Zipf keys); the conclusion does not depend on it — expected
violations scale linearly in conflict probability, so even at the
paper's stated conflict probabilities (< 0.15) the 1.2% row predicts
≈ 57 × 0.15 ≈ 9 violations per 200k ops, not zero. Zero violations
across 6M ops is only consistent with a predictor that never
misrouted a conflicting critical op in those runs — i.e. with the
evaluation's conflict model, not with the system's stated error
rates. Notably, the paper's own stress test agrees with us: at 5%
deliberate misclassification it reports 4.8% temporary
inconsistencies. The abstract's zero and the stress test cannot both
be system properties.

**p41-005 KILLED as stated.** Corollary 1.1 claims safety is
*maintained* when misclassification is below 1%, because violations
are repaired next round with a window under 200 cycles. Our
violations are exactly those windows: intervals in which two
replicas hold conflicting views of a key that a critical op was
supposed to order. Bounded temporary inconsistency is a real and
usable property — revisit 01's whole freshness result is that CRDT
systems trade in it — but it is not linearizability maintained, and
a corollary that renames the violation as safety makes the parent
theorem unfalsifiable. The honest claim, which our numbers support,
is: *violation rate ≈ misroute rate × conflict rate, with windows
bounded by the next consensus round.*

### 5.3 What misrouted critical ops cost when the critical op is money (Sim F, escrow cross)

Paper 41 lists resource allocation as a paradigmatic critical op.
Routing it through the revisit-01 escrow machinery under a 50/50
partition (budget 10,000; demand 14,000 split 9,000/5,000):

| Arm | Total spent | Overspend |
|---|---|---|
| Ungoverned (each side, stale full-budget view) | 14,000 | **+4,000 (+40%)** |
| Escrow (static or rebalanced) | 10,000 | 0 (unmet demand 4,000 — scarcity, not leakage) |
| Hybrid, 1.9% of allocation misrouted fast | 10,266 | **+266** |
| Hybrid, 5% misrouted | 10,700 | +700 |
| Hybrid, 20% misrouted | 12,800 | +2,800 |

(Sub-supply skewed arm, demand 5,600/400: static escrow strands 600
unmet; gossip-rebalanced escrow strands 0 — replicating revisit 01's
K3 on this entry's code.)

The pattern is exact: **overspend equals the fast-path spend.** The
governor holds the invariant only over the ops it sees; every
misrouted critical allocation leaks its full amount past the budget,
because the fast path and the escrow pool are not reconciled until
the partition heals. This is the concrete form of §5.2's abstract
violation count, and it is the strongest argument in either paper's
territory for the constraint-native position: path selection for
invariant-bearing ops is a safety mechanism, and its error rate is
an overspend rate.

### 5.4 The predictor: accuracy is the wrong number, and the right numbers need quiet features (K11)

Fresh logistic predictor, paper's feature families and slow rules,
50,000-op test sets (slow-needed prevalence ≈ 1.0%):

| Feature noise σ | ML accuracy | ML slow recall | ML fast fraction | ML misrouted (of ~500 slow-needed) | Best static threshold: accuracy / misrouted |
|---|---|---|---|---|---|
| 0.05 | 95.3% | **100%** | 94.3% | 0 | 99.0% / 487 |
| 0.25 | 78.6% | 79.2% | 77.9% | 109 | 98.9% / 524 |
| 0.5 | 68.2% | 62.4% | 67.9% | 183 | 98.6% / 486 |
| 1.0 | 59.5% | 58.5% | 59.4% | 191 | 90.0% / 423 |

**p41-003 NARROWED.** No arm reaches the paper's simultaneous
98.8% accuracy + 98.1% recall + 98.8% fast fraction. At near-noiseless
features (σ=0.05) recall is perfect and misrouting is zero, but the
class-balanced model pays for it by sending 5.7% of all ops to the
slow path (fast fraction 94.3%, accuracy 95.3%). At σ ≥ 0.25 the
trade-off collapses: recall falls to 58–79% *or* (static threshold)
accuracy stays ≈99% by routing essentially everything fast and
misrouting nearly every slow-needed op. Two structural findings:

1. **Accuracy at 1% prevalence certifies nothing.** An unweighted
   first training run of our own model (kept in §7) scored 99.0%
   accuracy with slow recall 0.0 — it had learned to always predict
   "fast". The paper's headline metric would pass that model.
2. **The static-threshold comparison inverts.** The paper reports ML
   beating static thresholds on fast fraction and latency (98.8% /
   4.05 vs 97.1% / 7.1). In our runs ML's advantage over static is on
   the *safety* axis (109 vs 524 misrouted at σ=0.25), bought with
   fast fraction (77.9% vs 99.96%). **p41-008 NARROWED** accordingly:
   learned routing buys safety at latency cost — the opposite of the
   paper's framing — in every noise regime we could construct.

### 5.5 Corollary 2.1 fails its own arithmetic (K12)

**p41-009 KILLED (by recomputation).** The corollary states that
p_fast ≥ 0.95 guarantees ≥ 96.8% latency reduction. With the paper's
own L_fast = 2, L_slow = 177: E[L] at p_fast = 0.95 is
2(0.95) + 177(0.05) = 10.75 cycles — the paper itself derives this
number — and 10.75/177 is a **93.9%** reduction, not 96.8%. A 96.8%
reduction requires p_fast ≥ 0.979. No experiment was needed; the
claim is refuted by the numbers printed around it.

### 5.6 The remaining Paper 41 claims

**p41-006 NARROWED.** "Constant 4.0–4.2 cycle latency, 2–64 cores"
is, as in revisit 01, the local-operation cost restated: true by
construction and silent about the price, which is convergence and
freshness. On this entry's gossip arm, full convergence grows from
11 rounds at N=64 to 21.5 at N=4096, and revisit 01 measured the
fresh-read fraction falling to 2.8% at that scale. Narrowed to
local-operation latency, exactly as crdt-003 was narrowed.

**p41-007 SURVIVES.** Convergence in O(d log n) rounds, "O(100)
rounds at n=1024": measured full convergence at N=1024 is a median
18 rounds, and rounds/log²₂n falls across the range (0.31 → 0.12).
The bound survives — it is loose by ~5×, which for an upper bound is
a pass, not a blemish.

**p41-010 UNTESTED.** The workload characterisation (all six
workloads: criticality < 0.2, conflict < 0.15, 70–85% reads) has no
traces in the package, and a synthetic workload of our choosing would
test our choice. Untested, with its load-bearing role for p41-001
and p41-002 recorded here and in its claim record.

## 6. Cross-cutting: monitoring the vote stream (e-process)

Both papers generate streams — merge conflicts in revisit 01, votes
here — that need an alarm which means something under continuous
looking. Sim F's vote stream (honest equivocation 0.02; one peer
equivocating at 0.30 from t=2500; 40 trials):

| Detector (α=0.05 nominal) | False alarms on honest prefix | Detection after onset | Median delay |
|---|---|---|---|
| Window-200 z-test, peeked every event | **77.5%** of trials | (meaningless — most trials already alarmed) | — |
| Likelihood-ratio e-process | **0%** | 100% | 1,202 events |

This replicates revisit 01's K5 in the vote-stream setting, including
its honest blemish: the plain LR e-process is slow here (median
1,202 events to alarm) because its log-wealth drifts far negative
under the honest rate before the onset — the betting-style e-process
in the `e-process` crate was an order of magnitude faster in revisit
01 (164 events). The z-test's 77.5% is lower than revisit 01's
98–100% (different window and base rate) and the conclusion is the
same: a peeked classical test alarms on honest traffic most of the
time; an e-process does not, and pays for it in delay unless it bets
well.

## 7. Our own errors, kept

1. **First hybrid draft inverted the misroute probability**
   (`u > fp` instead of `u < fp`), routing 98.1% of *critical* ops to
   the fast path and producing violation counts ~30× too high. Caught
   in a local sanity run before anything reached Thor, by checking
   the fast fraction at critical fraction 0.5 (it printed 98.7%,
   which is impossible under the intended model). The Thor runs use
   the fixed code; the local pre-runs are not cited anywhere.
2. **First predictor draft used uniform latents**, making 52.6% of
   ops "slow-needed" — a workload nothing like the paper's Table D.3
   or its own slow rules imply. Fixed to Beta(1.5, 8) latents
   (prevalence ≈1.0%). The uniform-latent runs are not cited.
3. **First escrow draft used sub-supply demand only**, under which
   ungoverned allocation cannot overspend (each side's demand was
   below the budget) and the governor contrast is invisible. The
   shipped Sim F uses an excess-demand arm for the invariant contrast
   and keeps a sub-supply arm for stranding, mirroring revisit 01's
   B/B2 split — a design error we had already made and documented
   once, and made again in miniature.
4. **First Thor stage failed operationally, twice**: an SSH session
   held open for the whole stage broke (broken pipe) after the git
   clone inside it died on a flaky fetch (`fetch-pack: early EOF`).
   The successful run detached the stage script with `nohup` and the
   clone succeeded on retry inside a 5-attempt loop. No results were
   affected; the failed stage's log is the reason this paragraph
   exists.
5. **The unweighted-predictor collapse** (§5.4, finding 1) was our
   bug before it was our finding: the first class-balanced fix was
   applied because the unweighted model's recall printed 0.0. We
   kept the collapsed run's numbers in §5.4 because they are the
   cleanest demonstration that the paper's headline metric is
   uninformative at its own prevalence.

## 8. Model caveats (ours)

These are stylised models, as the originals' were. PBFT message
counts are protocol-step counts, not measurements of a running PBFT;
the equivocation model is a single-round tally (view change is
discussed, not simulated); the hybrid conflict model (batch key
collision over 256 Zipf keys) is more adversarial than the paper's
stated conflict probabilities, and §5.2 shows the conclusion survives
rescaling to the paper's probabilities; predictor latents are
Beta-distributed by our choice to match the paper's reported means.
The verdicts that matter are the ones robust to these choices: the
threshold sharpness at f/n = 1/3, the sign of the confidence-quorum
liveness cost, violations scaling as misroute × conflict, overspend
equalling fast-path spend, and a corollary that fails arithmetic.
Real-trace validation remains undone — for Paper 41 it is not even
clear what a trace would be traced *from*, since no implementation
exists in the package.

## 9. Verdict summary

Paper 12 (11 claims): **survives 6** (p12-001 bound, p12-002
complexity, p12-003 convergence, p12-008 origin chains, p12-009
message reduction, p12-010 partition safety — the rule survives,
its printed scenario does not), **narrowed 4** (p12-004 accuracy,
p12-005 TPS, p12-006 confidence quorums, p12-007 thermal),
**untested 1** (p12-011 latency, no model in package). The dissertation's theorems are
better than its validation: every derived claim we could test held,
and every measured claim needed a condition the paper didn't state.

Paper 41 (10 claims): **survives 1** (p41-007 convergence bound),
**narrowed 5** (p41-001 fast fraction, p41-002 latency, p41-003
predictor, p41-006 constant latency, p41-008 ML-vs-static),
**killed 3** (p41-004 zero violations, p41-005 misclassification
corollary, p41-009 Corollary 2.1 arithmetic), **untested 1**
(p41-010 workload characterisation — the claim the other nine rest
on). Paper 41's system is a good idea whose paper overclaims it at
exactly the joints where revisit 01's machinery has something to
say: freshness is a cost, misrouting is a leak, and an invariant is
only held over the operations a governor actually sees.

## 10. Next packages to revisit (ranked)

Unchanged queue from `INVENTORY.md` after this entry: (1)
`papers/10-gpu-scaling-architecture` — first GPU-seat revisit;
(2) federated learning (`papers/34`, `simulations/federated`) —
Sim F's escrow-per-round framing transfers directly; (3) geometric
encoding (`papers/51–52`, `papers/04`); (4) cellular scale
(`papers/45`) at 100k agents. A new candidate surfaced by this
entry: Paper 12's view-change path under equivocation (§4.2) is a
self-contained liveness experiment — recovery rounds as a function
of f/n — that neither paper measured and this entry only bounded
from below.
