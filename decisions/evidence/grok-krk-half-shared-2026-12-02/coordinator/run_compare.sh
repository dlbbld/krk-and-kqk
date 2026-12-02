#!/bin/zsh
# usage: run_compare.sh [<blind result name> <comparison name>]   default: blind-original paired-original
# Stage three, coordinator: paired comparison and board comparison with the author's graph.
# Runs only after the reviewer's blind assessment is frozen. The graph is in the reviewer account only for this run.
set -e
. ${0:A:h}/common.sh
name=${1:-blind-original}; qn=${2:-paired-original}; B=$R/$M/$name; Q=$R/$M/$qn
[ -f $OUT/stage2-frozen/SHA256SUMS ] || { echo "stage two not frozen"; exit 1; }
[ -f $B/SHA256SUMS ] || { echo "blind result not frozen: $B"; exit 1; }
[ -e $Q ] && { echo "comparison exists: $Q"; exit 1; }
mkdir -p $Q; cd /tmp
sudo -n -u reviewer /bin/rm -rf $C/$qn $C/author $C/programs; sudo -n -u reviewer /bin/mkdir -p $C/$qn $C/author $C/programs
for f in review_checker.py review_paired_compare.py high_level_review_compare.py; do sudo -n -u reviewer /usr/bin/tee $C/programs/$f < $PROGRAMS/$f >/dev/null; done
sudo -n -u reviewer /usr/bin/tee $C/author/graph.tsv < $G >/dev/null
{ echo "start: $(date -u +%FT%TZ)"; shasum -a 256 $G $B/summary.json $PROGRAMS/review_paired_compare.py $PROGRAMS/high_level_review_compare.py; sudo -n -u reviewer /usr/bin/shasum -a 256 $C/in-$name/selector.py $C/author/graph.tsv $C/$name/summary.json; head -2 $G; echo "sandbox: $NONET"; } > $Q/run.txt
set +e
sudo -n -u reviewer "${E[@]}" /usr/bin/sandbox-exec -p "$NONET" /bin/zsh -c 'cd "$1" && exec "$2" -E -s programs/review_paired_compare.py --selector "in-$4/selector.py" --piece "$3" --graph author/graph.tsv --blind-summary "$4/summary.json" --output "$5/paired.json" --states "$5/comparison-states.jsonl" --differences "$5/differences.jsonl"' _ $C $PY $PIECE $name $qn > $Q/paired-stdout.txt 2> $Q/paired-stderr.txt
code=$?
echo "paired exit: $code" >> $Q/run.txt
sudo -n -u reviewer "${E[@]}" /usr/bin/sandbox-exec -p "$NONET" /bin/zsh -c 'cd "$1" && exec "$2" -E -s programs/high_level_review_compare.py --graph author/graph.tsv --per-start "$3/per-start.tsv" --reached "$3/reached.tsv" --output "$4/by-board.json"' _ $C $PY $name $qn > $Q/by-board-stdout.txt 2> $Q/by-board-stderr.txt
echo "by-board exit: $?" >> $Q/run.txt
set -e
echo "end: $(date -u +%FT%TZ)" >> $Q/run.txt
sudo -n -u reviewer /usr/bin/tar -C $C/$qn -cf - . | tar -C $Q -xf -
sudo -n -u reviewer /bin/rm -rf $C/author $C/programs
cd $Q && find . -type f -not -name SHA256SUMS | sort | xargs shasum -a 256 > SHA256SUMS
chmod -R a-w $Q
[ -f $Q/paired.json ] || { echo "paired.json missing: program error"; exit 5; }
$PY -I - $Q/paired.json $code <<'PY'
import json, sys
p = json.load(open(sys.argv[1])); code = int(sys.argv[2])
print('paired: exit', code, '; complete:', p.get('comparison complete'), '; equivalence:', p.get('complete equivalence on every paired state'),
      '; states', p.get('paired states'), '; established', p.get('established'))
sys.exit(0 if code in (0, 1) and p.get('comparison complete') else 6)
PY
