# Proposal — 08 Constraint-native edge sensing and linking on ESP32-class hardware

Status: **SEED, proposal stage only**, written 2026-12-27 before any
hardware experiment in this paper's package. Predictions and
falsification criteria below are pre-registered; deviations found later
are recorded in PAPER.md, not edited back into this file. Approved as a
programme direction by Casey, 2026-12-27.

Working title: *Constraint-native edge sensing and linking: snap,
deadband, and conservation budgets on ESP32-class hardware.*

## Question

An ESP32-class node has 520 KB SRAM, a 240 MHz core, a power budget
that punishes every radio second, and — in the worst deployment we care
about — a link whose MTU is 80 bytes and whose per-packet latency is
measured in seconds. The default engineering response is fixed-rate
streaming: sample the sensor at a clock rate, frame everything, send
everything, and let the receiver sort it out. That default spends the
two scarcest resources (bytes on the link, joules in the radio) in
proportion to *time*, not in proportion to *how much the world changed*.

The constraint-native alternative, assembled from this programme's
earlier work, is: sample and transmit at boundary crossings
(snap-on-time, paper 02), suppress what has not moved beyond a width
(deadband report-on-exception), account every byte and joule against a
declared conservation budget (paper 01), and keep an evolving-state
ledger on the node so a receiver can reconstruct what was *not* sent
and audit what was. The question this paper asks:

**At equal sensing fidelity, how much do snap + deadband + budget-in-
construction reduce uplink bytes and radio energy on ESP32-class
hardware, across (a) a rich local link (WiFi CSI sensing, RuView-class)
and (b) an extremely thin link (software-LTE, NoModem-class) — and
where does the approach lose: which signal regimes, tell failures, or
ledger overheads erase the saving or break the fidelity?**

## Prior art

- **RuView** — github.com/ruvnet/RuView (author: ruvnet; MIT licence;
  created 2025-06, last push 2026-12-22 at time of writing). WiFi
  channel-state-information (CSI) sensing on ESP32-S3: presence,
  motion, and vital-sign-class inference (e.g. breathing rate) from
  radio perturbations, no camera, no wearable. Establishes that an
  ESP32-S3 CSI node is a real sensor, and gives the natural baseline
  architecture: CSI frames produced at a high fixed rate and processed
  downstream. Does *not* establish a byte/power accounting for what
  leaves the node, nor event-driven (snap) uplink: the sensing exists,
  the constraint-native linking does not. That gap is this paper's
  sensing-side opening.
- **NoModem** — github.com/jonathanmuller/NoModem (author:
  jonathanmuller; AGPL-3.0; created 2026-12-17; ~12k stars in its first
  10 days). A software LTE stack on ESP32-S3 — a real cellular bearer
  implemented in software on microcontroller-class hardware. Measured
  envelope as reported by the project: 80-byte MTU, 0.4–2 s per packet,
  ~60 s to establish a link; transmit is lab-only, and the receive side
  works as a cell scanner. Establishes the extreme end of "thin link":
  at 80 B MTU and second-scale packet latency, fixed-rate full-frame
  streaming is not merely wasteful, it is arithmetically impossible for
  CSI-class data rates. Does not establish an application-layer
  discipline for living inside that envelope — which is precisely a
  snap/deadband/budget question. **Licence note:** AGPL-3.0 — this
  paper cites and interoperates at arm's length; no NoModem code is
  vendored into MIT-licensed artefacts.
- **In-house: sensor-geometry** (crate, `no_std`, zero deps) — snap
  sampling measured on host: tilt ZOH RMSE ~0.6× fixed at equal budget,
  snap+confirm range gains 1.5–5×, edge latency ~14 ms vs up to 360 ms;
  losses recorded (offline interpolation, noise chatter at σ > δ/3,
  burst budget blow-up). Establishes the snap mechanism in a
  microcontroller-shaped (no_std) form factor; does not establish it
  on real CSI data or on-device.
- **In-house: agent-perception** (crate, `no_std` core) — the same
  sampling problem from the agent's side: reliable tell → 0 stale
  decisions vs fixed-rate checking's stale flood; missed tells +
  lazy deadline *worse than fixed* (deadline is a bet on world speed).
  Establishes that tell reliability, not snap itself, is the load-
  bearing variable — a result this paper must re-derive on hardware,
  where tells are physical detectors and miss for physical reasons.
- **In-house: tells** — SuperInstance/tells: leaderless ESP-NOW sensor
  neurons, host-sim-first development. Establishes a deployed-shape
  design for many cheap nodes signalling events without a coordinator.
  RuView-class CSI nodes and tells nodes are cousins: both are ESP32
  nodes whose value is an *event*, not a stream. This paper is where
  the two lines are first priced in one accounting.
- **Event-triggered / send-on-delta sampling** (Åström &
  Bernhardsson 2002; Miskowicz 2006; see paper 02 for the full list):
  the mechanism's control-theory ancestry. Paper 02 owns the timing
  doctrine; this paper owns its *physical* instantiation — bytes,
  joules, MTU, SRAM — which the control literature does not price.

**Negative space.** RuView senses but streams; NoModem links but has
no application discipline for its own envelope; the snap literature
prices actions but not radio joules or 80-byte frames; tells signals
events but has never been costed against a cellular-class backhaul.
Nobody asks, in one accounting: *what does a sensing node owe the
link, per true event, when the link is this thin and the node is this
small?*

## Hypotheses

Pre-registered, quantitative, directional. "Fidelity" per experiment is
defined in the experiment design (recovered event set / spectral peak /
reconstruction error against a simultaneously recorded full-rate
reference).

- **H1 (byte saving, bursty worlds).** On CSI-class sensing of
  dwell-and-event scenes (room mostly still, events sparse), snap +
  deadband uplink uses ≥5× fewer bytes than fixed 10 Hz full-frame
  uplink at equal event-recovery fidelity (no true event missed that
  the fixed baseline catches).
- **H2 (thin-link feasibility, not just efficiency).** Over an
  80 B MTU, 0.4–2 s/packet bearer, snap-event uplink sustains a
  breathing-rate + presence estimate within stated error (peak
  frequency within 0.05 Hz of reference) where fixed full-frame
  uplink cannot sustain any estimate (queue grows unboundedly).
  This is a feasibility claim, not a ratio claim.
- **H3 (power follows bytes, roughly).** Radio energy per hour of
  monitoring falls within 2× of the byte-reduction factor (i.e. the
  saving is not eaten by wake/listen overhead of the snap detector);
  if the detector's always-on cost dominates, H3 fails and the paper
  must say where the joules actually went.
- **H4 (missed tells are worse than fixed — hardware edition).**
  As the physical tell (CSI motion/energy detector) miss rate rises,
  pure snap degrades past fixed-rate on fidelity; snap + deadline
  fallback bounds the loss to within 2× of fixed while keeping ≥50%
  of the byte saving (the paper-02 H4 pattern, re-tested where the
  tell is a real detector with real failure modes).
- **H5 (ledger overhead is small or the idea is wrong).** The
  evolving-state ledger needed for a receiver to audit suppressed
  samples costs ≤10% of the bytes snap saved. If faithful audit costs
  more than the saving, conservation accounting is a host-side luxury
  and does not belong on the node.
- **H6 (uniform-motion null).** In continuously active scenes (no
  stillness to harvest), snap + deadband saves ≤20% of bytes and may
  lose on fidelity at equal budget — the honest null regime, stated
  in advance so a win there would falsify our mechanism story rather
  than decorate it.

## Experiment designs

Staged: host simulation first (cheap falsifiers earliest), hardware
only for claims the sim cannot settle.

### E1 — Host sim, CSI-shaped synthetic + replay (first)
- Extend the preliminary sim (see Preliminary evidence) into a seeded,
  checksummed package in `experiments/`: synthetic CSI-like streams
  (dwell-and-event, uniform activity, breathing-modulated) plus, when
  available, a recorded CSI trace replayed offline.
- Strategies: fixed 10 Hz full-frame; snap only; snap + deadband;
  snap + deadband + deadline; oracle-event (upper bound).
- Metrics: uplink bytes, event recall/precision vs ground truth,
  breathing-peak frequency error, detection latency with a *proper*
  detector (the preliminary sim's detector was crude — see below).
- Budgets: same stream, same duration, paired seeds (≥30), variance
  reported.

### E2 — Host sim, thin-link emulation
- E1's winning and losing strategies replayed through an emulated
  bearer: 80 B MTU, packet latency drawn from 0.4–2 s, link-establish
  cost 60 s charged once per session, small loss rate.
- Metrics: estimate fidelity over time, queue depth (does the strategy
  even fit?), bytes, time-to-first-estimate after link-up.
- This is the only ethical order: no radio time is spent on a strategy
  that already drowns in emulation.

### E3 — ESP32-S3 on-device envelopes
- Port the E1/E2 winner to ESP32-S3 firmware (Rust `no_std` where the
  in-house crates already live). Envelope, stated as pass/fail gates:
  total firmware state for snap + deadband + ledger within the
  520 KB SRAM with the CSI pipeline resident; sustained operation at
  240 MHz without thermal or watchdog failure over a 1-hour soak;
  measured current draw (radio TX/RX/idle-detector states separated)
  so H3 is measured, not inferred from bytes.
- Sensing target: RuView-class CSI presence + breathing recovery,
  compared against a simultaneously recorded full-rate reference.

### E4 — Thin-link on-device (conditional, lab-only)
- Only if E2 passes and only within NoModem's own constraints:
  transmit is lab-only; the receive-only cell-scanner mode is the
  field-legal surface. E4 therefore tests (a) scanner/receive path
  with snap-discipline applied to *what the node chooses to process
  and store*, and (b) any TX strictly in a lab/shielded setting under
  the project's own terms. If E4 cannot be run legally and safely, the
  paper publishes E2 as the thin-link result and says so.

## Falsification criteria

Stated in advance; any one narrows or abandons the claim as written:

1. If snap + deadband byte saving in dwell-and-event scenes is <2× at
   equal fidelity, H1 fails and the headline thesis shrinks to "a
   niche optimisation for very still rooms."
2. If, in thin-link emulation, snap-event uplink also fails to sustain
   the breathing/presence estimate, H2 fails: the envelope defeats
   both strategies and the honest paper is about that impossibility.
3. If measured radio energy saving is <½ the byte saving (detector
   overhead dominates), H3 fails and all subsequent design work moves
   to the detector's power, not the uplink's.
4. If snap + deadline cannot bound dead-tell loss within 2× of fixed
   on hardware, H4 fails and paper 02's insurance result does not
   survive contact with physical tells.
5. If ledger overhead exceeds 25% of bytes saved, H5 fails in its
   strong form; the ledger moves off-node and the paper says which
   audit guarantees were given up.
6. If snap wins big (≥1.5×) in uniform-activity scenes, H6 fails: the
   stillness-harvesting mechanism story is wrong and must be replaced.

## Preliminary evidence

**PRELIMINARY — one host simulation, synthetic data, not a result.**
One host sim has been run (synthetic CSI, 120 s trace) ahead of this
proposal, by the csi-snap lane; it is recorded here as motivation, not
evidence, and is owed a full rerun as the E1 package (seeded,
checksummed, proper detector) before any number from it may be cited
as a finding:

- Snap-event uplink: **11,750 B** vs fixed 10 Hz full-frame uplink
  **134,400 B** over the same 120 s — 11.4× fewer bytes. (Consistent
  with H1's direction and above its ≥5× prediction; single trace, no
  variance, no paired seeds.)
- Breathing peak recovered at **0.24 Hz** vs **0.25 Hz** ground truth
  from the snap-event stream. (Within H2's 0.05 Hz tolerance on this
  trace; synthetic modulation, not a human subject, not real CSI.)
- **Detection latency: NOT established.** The detector used for event
  timing in this sim was crude; its latency numbers are not reported
  here and must not be quoted. Rerun owed with a proper detector —
  this is deficit #1 of the seed.

## Artefacts (owed, not yet existing)

- `experiments/` package for E1/E2: seeded sim, one-command rerun,
  results JSON, SHA256SUMS — the preliminary sim above is *not* this
  package until it meets that bar.
- Firmware artefact for E3 named here only when it builds and soaks.
- Crates expected to be named (versions verified against the registry
  before any external claim): sensor-geometry, agent-perception,
  deadband-filter, and the csi-snap / deadband-link lane outputs,
  currently in flight (see OPEN-QUESTIONS.md build status).

## Risks / limitations known in advance

Synthetic CSI is not CSI: real multipath, hardware AGC behaviour, and
human-subject variability are all absent from E1 and only partly
present in E3. NoModem TX is lab-only — the thin-link claim may never
be field-testable end-to-end, and the paper must not blur emulation,
lab, and field. AGPL-3.0 (NoModem) vs MIT (RuView, in-house crates):
interoperation boundaries must keep licences clean. ESP32-S3 CSI
support varies by board/revision. Snap should lose: uniform activity,
dead tells, detector-power-dominated deployments. If it doesn't lose
there, suspect the experiment.

## Review log

| Round | Reviewer (model/seat) | Date | Verdict | Comments + response |
|---|---|---|---|---|
| — | none yet | — | seed | Minimum three rounds, different models, before external claims. |
