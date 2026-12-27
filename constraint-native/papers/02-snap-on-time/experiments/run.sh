#!/bin/sh
# One-command rerun: seeded, deterministic, stdlib only.
set -e
cd "$(dirname "$0")"
python3 sim.py
python3 phase.py
sha256sum sim.py phase.py results.json phase.json > SHA256SUMS
cat SHA256SUMS
