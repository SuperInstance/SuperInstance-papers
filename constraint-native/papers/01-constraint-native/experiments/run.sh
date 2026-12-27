#!/bin/sh
# One-command rerun: ./run.sh  (python3 + numpy; <2 min, one core)
set -eu
cd "$(dirname "$0")"
python3 run.py
sha256sum run.py results.json results.csv > SHA256SUMS
cat SHA256SUMS
