# Open questions — 08 ESP32 constraint (seed, 2026-12-27)

Ranked by expected value to the programme. Each: falsifiable form,
why it matters, smallest settling test sized for a minimal agent,
touches (papers/crates/projects), status. Reviewers add questions here
(marked with round). Updated each iteration.

**Build status (context for several questions):** the csi-snap and
deadband-link build lanes are **in flight** — no numbers from them are
results yet; every figure they produce is owed to the E1/E2 package
before it can be cited here.

## Q1. Does the preliminary byte saving survive a proper rerun?
- Falsifiable: the seeded E1 package (≥30 paired seeds, proper
  detection-latency detector) reproduces a snap + deadband byte saving
  ≥5× at equal event fidelity on dwell-and-event streams; if the
  rerun lands <2×, H1 fails per the proposal's criteria.
- Why: the only existing number (11,750 B vs 134,400 B, 11.4×) is one
  synthetic 120 s trace with a crude detector — motivation, not evidence.
- Smallest test: build the E1 package and run it. ~half a day.
- Touches: 02, sensor-geometry, csi-snap lane. Status: open.

## Q2. What is snap's real detection latency on-device?
- Falsifiable: on ESP32-S3 hardware (E3), snap-event detection latency
  for a step change in CSI energy is measured end-to-end (physical
  change → uplink packet queued); claim to test: ≤½ the fixed 10 Hz
  baseline's mean latency at equal fidelity.
- Why: latency is the preliminary sim's known void, and it is the
  number a presence/alarm user actually feels.
- Smallest test: scripted physical stimulus (metronome-driven moving
  reflector) + timestamped logs, 50 trials. ~half a day once E3 builds.
- Touches: 02 (Q10 detector noise), sensor-geometry. Status: open.

## Q3. (cross-topic, negative space) Who pays for the watcher on a node?
- Falsifiable: the snap detector's always-on current draw, measured
  separated from TX/RX on ESP32-S3, either is or is not <10% of the
  hourly energy the uplink saving buys; if it exceeds the saving in
  any tested scene, H3 fails there.
- Why: paper 02's Q3 asks who prices the tell channel in the abstract;
  on a battery node the question is literal and in milliamps. Nobody
  in the programme has measured a watcher's power yet.
- Smallest test: E3 current-draw separation (detector-only firmware
  variant, 1-hour soak). ~2 hours of bench time.
- Touches: 02×08, 01 (budget in what units?). Status: open.

## Q4. Can an 80-byte MTU carry a ledger, or only events?
- Falsifiable: an evolving-state ledger entry sufficient for a receiver
  to audit one suppressed interval fits in ≤2 NoModem-class packets
  (≤160 B) for the E1 stream classes; if faithful audit needs more,
  H5's on-node ledger is dead at this MTU and audit moves off-node.
- Why: H5's ≤10%-of-saving budget and the 80 B MTU interact; the
  negative space between papers 04 (ledger) and 08 (thinnest link) is
  exactly this fit.
- Smallest test: define the minimal ledger entry from paper 04's
  schema, serialise, count bytes per stream class in E2 emulation.
  ~2 hours.
- Touches: 04×08, deadband-link lane, NoModem envelope. Status: open.

## Q5. Breathing recovery: does snap keep the peak on real CSI?
- Falsifiable: on recorded human-subject CSI (E3), snap-event stream
  recovers breathing peak within 0.05 Hz of the full-rate reference in
  ≥90% of 120 s windows; synthetic success (0.24 vs 0.25 Hz) does not
  count.
- Why: this is the external-validity gate for the whole sensing side;
  RuView-class claims live or die on real multipath and real bodies.
- Smallest test: one seated subject, one room, simultaneous full-rate
  reference + snap stream, 10 windows. ~half a day incl. setup.
- Touches: RuView (prior art), sensor-geometry. Status: open.

## Q6. (cross-topic) tells backhaul: when is NoModem-class the right link?
- Falsifiable: for a tells deployment (leaderless ESP-NOW sensor
  neurons), there exists a stated regime (node count, event rate,
  WiFi absence) where a NoModem-class backhaul beats store-and-forward
  WiFi opportunism on delivery latency at equal energy — or there
  doesn't, and the cousin relationship is architectural only.
- Why: tells and RuView CSI nodes are cousins (event-valued ESP32
  nodes); NoModem-class linking is the candidate backhaul where WiFi
  is absent, but ~60 s link establishment may dominate everything.
- Smallest test: host sim, tells event model × both backhauls, sweep
  event rate × WiFi-absence duration. ~2 hours.
- Touches: tells, 02, 05. Status: open.

## Q7. Deadband width on CSI: is δ a property of the room?
- Falsifiable: the deadband width δ that holds event recall ≥ the
  fixed baseline differs by >2× across two ordinary rooms with the
  same node hardware; if so, δ must be calibrated per deployment and
  any single-δ claim in the paper is scoped accordingly.
- Why: sensor-geometry already showed noise chatter at σ > δ/3 on
  host; rooms are the noise distribution here.
- Smallest test: E3 in two rooms, δ sweep, recall curves. ~half a day.
- Touches: sensor-geometry, deadband-filter. Status: open.

## Q8. SRAM envelope: what actually crowds out first?
- Falsifiable: in the E3 firmware, the binding SRAM consumer is named
  and measured (CSI buffers, ledger, network stack, or snap state);
  prediction, stated to be tested: CSI frame buffering, not our
  constraint machinery, is >50% of the non-stack footprint. If the
  ledger/snap state is the crowd-out, H5's cost concern returns in
  memory form.
- Why: 520 KB is the hard wall; "fits" claims without a memory map
  are vibes.
- Smallest test: linker map + runtime heap high-water marks per
  subsystem in E3. ~1 hour once it builds.
- Touches: 01 (budgets in every unit, not just bytes-on-link).
  Status: open.

## Q9. Link establishment as a budget event: who pays the 60 s?
- Falsifiable: with ~60 s link establishment, there is a session-length
  threshold below which a NoModem-class link is never worth opening
  for snap events (store-and-carry wins); locate it in E2 emulation
  as a function of event urgency distribution.
- Why: establishment cost is a fixed bet against an uncertain event
  stream — the deadline-as-bet pattern (02) at link scale.
- Smallest test: E2 sweep of session length × event rate. ~1 hour.
- Touches: 02×08, tells backhaul (Q6). Status: open.

## Q10. (cross-topic, negative space) Refusals on a node that cannot speak?
- Falsifiable: when the thin link is down, a node's refusal/ledger
  record (what it chose not to send, per paper 01's refusal stream)
  either survives to eventual delivery with its audit value intact,
  or gaps in the refusal stream are indistinguishable from detector
  failure — testable by injecting link outages in E2 and asking a
  blinded receiver-side checker to classify gap causes.
- Why: papers 01/05 assume the refusal record arrives; at the edge it
  may not, and silent absence is the undeclared-failure shape the
  programme elsewhere worries about.
- Smallest test: E2 outage injection + receiver classifier. ~2 hours.
- Touches: 01×05×08. Status: open.
