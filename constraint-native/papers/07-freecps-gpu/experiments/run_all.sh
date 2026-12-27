#!/bin/sh
# One-command rerun: exact enumeration + quick MC. Full MC: python3 mc_validate.py
# GPU arm (needs CUDA torch): python3 gpu_bench.py
set -e
cd "$(dirname "$0")"
python3 exact_wick.py > /tmp/paper07_exact_rerun.json
sha256sum /tmp/paper07_exact_rerun.json
python3 mc_validate.py --quick
