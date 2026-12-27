#!/usr/bin/env bash
# One-command rerun: bash run_all.sh   (numpy only, CPU, ~2-5 min)
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-2}
for lane in weave origin snap tminus; do
  echo "== $lane"; (cd $lane && python3 sim.py)
done
echo "== mass"; (cd mass && python3 proto_np.py)
echo "== checksums"; sha256sum */results.json | tee SHA256SUMS.results
sha256sum */sim.py mass/proto_np.py run_all.sh | tee SHA256SUMS.code
