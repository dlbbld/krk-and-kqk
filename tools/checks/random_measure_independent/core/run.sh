#!/bin/sh
# Independent verification of decisions/random-measure.md.
# Builds the tablebases and chains (tb), runs the extrapolated series in fixed point (pw),
# and checks the resulting score exactly (certify.py). With --direct it also solves KQK and
# KRK by direct state elimination in double precision (gth; about ten minutes each).
# Needs a C++20 compiler, GMP, MPFR and Python 3.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
CXX=${CXX:-c++}
CXXFLAGS="-O2 -std=c++20 ${MPFR_CFLAGS:-}"
LIBS="${MPFR_LIBS:-} -lmpfr -lgmp -pthread"
if [ -d /opt/homebrew/include ]; then CXXFLAGS="$CXXFLAGS -I/opt/homebrew/include"; LIBS="-L/opt/homebrew/lib $LIBS"; fi
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
$CXX $CXXFLAGS -o "$WORK/tb" "$HERE/tb.cpp" -pthread
$CXX $CXXFLAGS -o "$WORK/pw" "$HERE/pw.cpp" $LIBS
$CXX $CXXFLAGS -o "$WORK/gth" "$HERE/gth.cpp" $LIBS
RUNS=${RUNS:-"KRRK KRRK-safe KQK KRK KBBK KBNK"}
for r in $RUNS; do
  case $r in
    KQK|KRK) it=3000; k=160 ;;
    KBNK) it=6000; k=180 ;;
    *) it=4000; k=160 ;;
  esac
  echo "== $r"
  "$WORK/tb" "$r" "$WORK/$r.chain"
  "$WORK/pw" "$WORK/$r.chain" x "$it" "$WORK/$r.V" "$k" 2>"$WORK/$r.log"
  echo "series: $it iterations, score scaled by 2^$k"
  python3 "$HERE/certify.py" "$WORK/$r.chain" "$WORK/$r.V"
  if [ "${1:-}" = "--direct" ] && { [ "$r" = KQK ] || [ "$r" = KRK ]; }; then
    "$WORK/gth" "$WORK/$r.chain" 53 2>&1 | grep -v eliminated | sed 's/^E = /direct elimination, double precision: E = /'
  fi
done
