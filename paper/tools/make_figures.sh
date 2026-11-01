#!/bin/zsh
# Render the paper's figures from the illustrated companions' SVG diagrams.
# macOS only (Quick Look). The SVGs come from tools/build_illustrated_guides.py;
# this script changes no diagram content. Usage: zsh paper/tools/make_figures.sh
set -e
ROOT=${0:A:h:h:h}
I=$ROOT/docs/methods/illustrated/images
OUT=$ROOT/paper/figures
TMP=$(mktemp -d)
mkdir -p $OUT
render() {  # <svg> <png name>
  qlmanage -t -s 900 -o $TMP $1 >/dev/null 2>&1
  mv $TMP/${1:t}.png $OUT/$2.png
}
for m in krk-half-board krk-quarter-board kqk-knight-push; do
  for n in 1 2 3; do render $I/$m/overview-$n.svg $m-overview-$n; done
done
for n in 06 07 08 12; do render $I/krk-half-board/krk-half-illustrated-rank-$n.svg krk-half-rank-$n; done
for n in 04 05 06 07; do render $I/kqk-knight-push/kqk-knight-push-illustrated-rank-$n.svg kqk-knight-push-rank-$n; done
rmdir $TMP
ls $OUT | wc -l
