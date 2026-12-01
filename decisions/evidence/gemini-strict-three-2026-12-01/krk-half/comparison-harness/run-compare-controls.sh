#!/usr/bin/env bash
# Execute bounded Stage-3 comparison controls (without running the full comparison).
set -euo pipefail
cd /work

exec python3 -u /work/test_compare_controls.py "$@"
