# Experiments — 08 ESP32 constraint

No package yet (seed, 2026-12-27). The first package (E1/E2, see
`../PROPOSAL.md`) must contain, before any number is cited from it:

- a seeded simulator (host, stdlib-only preferred), synthetic CSI-like
  streams plus recorded-trace replay when available;
- strategies: fixed 10 Hz full-frame, snap, snap + deadband,
  snap + deadband + deadline, oracle-event bound;
- a proper event-detection-latency detector (the preliminary sim's
  detector was crude — its latency numbers are void);
- thin-link emulation mode: 80 B MTU, 0.4–2 s/packet, 60 s link
  establishment charged per session;
- `run.sh` one-command rerun, `results.json`, `SHA256SUMS`,
  ≥30 paired seeds with variance reported.

The preliminary host sim summarised in `../PROPOSAL.md` (synthetic CSI,
120 s; 11,750 B vs 134,400 B; breathing 0.24 Hz vs 0.25 Hz truth) is
**not** this package and must not be cited as a result until re-derived
here.
