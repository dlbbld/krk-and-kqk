#!/bin/zsh
# usage: give_stage.sh stage2|stage3|stage4  -- copy that stage's inputs into the reviewer's workspace, from frozen coordinator results only
set -e
. ${0:A:h}/common.sh
s=$1; cd /tmp; given=()
put() { sudo -n -u reviewer /usr/bin/tee "$W/$2" < "$1" >/dev/null; given+=("$2"); }
case $s in
  stage2) [ -f $OUT/stage1-frozen/SHA256SUMS ] || { echo "stage one not frozen"; exit 1; }
          for B in $R/$M/blind-*(/); do
            [ -f $B/SHA256SUMS ] || { echo "blind result not frozen: $B"; exit 1; }
            name=${B:t}; [[ $name == blind-original ]] && d=blind-result || d=blind-result-${name#blind-}
            sudo -n -u reviewer /bin/mkdir $W/$d
            for f in summary.json per-start.tsv reached.tsv findings.jsonl; do put $B/$f $d/$f; done
          done
          put $X/02-measure.md 02-measure.md ;;
  stage3) Q=$R/$M/paired-original; [ -f $Q/SHA256SUMS ] || { echo "comparison not frozen"; exit 1; }
          [ -f $OUT/stage2-frozen/SHA256SUMS ] || { echo "stage two not frozen"; exit 1; }
          sudo -n -u reviewer /bin/mkdir $W/comparison
          for f in paired.json differences.jsonl by-board.json; do put $Q/$f comparison/$f; done
          put $X/03-compare.md 03-compare.md; put $X/03-author-source.zip 03-author-source.zip ;;
  stage4) [ -f $OUT/stage3-frozen/SHA256SUMS ] || { echo "stage three not frozen"; exit 1; }
          put $X/04-explanations-and-companion.md 04-explanations-and-companion.md
          put $X/04-written-material.zip 04-written-material.zip ;;
  *) echo "unknown stage"; exit 1 ;;
esac
{ echo "given for $s at $(date -u +%FT%TZ), SHA-256 as read back from the workspace:"; for f in $given; do echo "$(sudo -n -u reviewer /usr/bin/shasum -a 256 < $W/$f | cut -d' ' -f1)  $f"; done; } | tee $OUT/$s-given.txt
