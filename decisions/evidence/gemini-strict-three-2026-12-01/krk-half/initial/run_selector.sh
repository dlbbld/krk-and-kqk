#!/usr/bin/env bash
# Short command wrapper for exercising the independent KRK half-board selector.
#
# Examples:
#   /work/run_selector.sh --self-check
#   /work/run_selector.sh --fen "k7/1R6/K7/8/8/8/8/8 w - - 0 1"
#   /work/run_selector.sh --fen "k7/1R6/K7/8/8/8/8/8 w - - 0 1" --moves b7c7 a8b8 c7c6 b8a8 c6c8
exec python3 /work/selector.py "$@"
