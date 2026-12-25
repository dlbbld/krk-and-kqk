#!/bin/sh
# EXPERIMENT. Builds the program and writes every file of results/ and games/
# again. Takes under a minute. PYTHON needs python-chess; TARGET is where cargo
# builds, outside the repository.
set -eu
cd "$(dirname "$0")"
: "${PYTHON:=python3}" "${TARGET:=${TMPDIR:-/tmp}/kbbk-bishop-start-experiment}"
CARGO_TARGET_DIR="$TARGET" nice -n 10 cargo build --release --quiet
run() { nice -n 10 "$TARGET/release/kbbk_bishop_start_experiment" "$@"; }
mkdir -p results games
for report in rules table variants study draft cage; do
  run $report > results/$report.txt
done
for start in corner corner-in-order corner-king-free; do
  for report in stages far failures whole; do run $report $start; done > results/$start.txt
done
for start in $(run rules | sed -n 's/^\([a-z][a-z-]*\): .*/\1/p'); do run check $start; done > results/check.txt
game() { run game "$2" "$3" | "$PYTHON" -B pgn.py > games/$1.pgn; }
game short corner "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1"
game longest-start corner "8/8/8/8/8/5k2/3K4/1B2B3 w - - 0 1"
game with-our-king-in-mind corner-king-free "8/8/8/8/8/2K5/8/BB1k4 w - - 0 1"
game fails-king-c3-draw corner "8/8/8/8/4B3/2K5/8/B1k5 w - - 0 1"
game fails-king-c3 corner "8/8/8/8/4B3/2K5/1B6/3k4 w - - 0 1"
game fails-king-d3 corner "8/8/3k4/8/2B5/3K4/8/B7 w - - 0 1"
game fails-king-d4 corner "8/8/8/8/3K4/8/8/BBk5 w - - 0 1"
