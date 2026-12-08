#!/usr/bin/env bash
# Execute bounded harness controls (without running full-domain enumeration).
set -euo pipefail
cd /work

exec python3 -u /work/test_controls.py "$@"
