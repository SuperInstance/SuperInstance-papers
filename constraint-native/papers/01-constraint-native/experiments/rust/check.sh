#!/bin/sh
# Records SKIP honestly if rustc absent. Expected: single compiles+runs,
# double fails with E0382 (use of moved value).
cd "$(dirname "$0")"
if ! command -v rustc >/dev/null; then echo "SKIP: rustc not found"; exit 0; fi
rustc --version
rustc -O single_spend.rs -o /tmp/single_spend && /tmp/single_spend && echo "single_spend: OK"
if rustc -O double_spend.rs -o /tmp/double_spend 2>double_spend.stderr; then
  echo "double_spend: COMPILED (claim FALSIFIED)"
else
  echo "double_spend: compile failed as claimed"; grep -m1 "error" double_spend.stderr
fi
