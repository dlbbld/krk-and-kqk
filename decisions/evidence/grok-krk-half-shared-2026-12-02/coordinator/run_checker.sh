#!/bin/zsh
# usage: run_checker.sh <frozen stage> <selector file> <result name>
#   run_checker.sh stage1 selector.py blind-original          the reviewer's main reading
#   run_checker.sh stage1 selector-<name>.py blind-<name>     a second reading saved at stage one
#   run_checker.sh stage2 selector-corrected.py blind-corrected   a corrected selector: a separately identified run
# The selector is the reviewer's code, so it runs under the reviewer account, outside Grok's workspace, with the network denied.
set -e
. ${0:A:h}/common.sh
F=$OUT/$1-frozen; sel=$2; name=$3; B=$R/$M/$name
[ -f $F/SHA256SUMS ] || { echo "$1 not frozen"; exit 1; }
[ -e $B ] && { echo "result exists: $B"; exit 1; }
[ -f $F/workspace/$sel ] || { echo "NO $sel in the $1 freeze"; exit 3; }
mkdir -p $B; cd /tmp
sudo -n -u reviewer /bin/rm -rf $C/$name $C/in-$name $C/programs; sudo -n -u reviewer /bin/mkdir -p $C/in-$name $C/programs
sudo -n -u reviewer /usr/bin/tee $C/in-$name/selector.py < $F/workspace/$sel >/dev/null
for f in review_checker.py review_paired_compare.py high_level_review_compare.py; do sudo -n -u reviewer /usr/bin/tee $C/programs/$f < $PROGRAMS/$f >/dev/null; done
{ echo "start: $(date -u +%FT%TZ)"; echo "selector: $1 freeze, $sel"; shasum -a 256 $F/workspace/$sel $PROGRAMS/review_checker.py; sudo -n -u reviewer /usr/bin/shasum -a 256 $C/in-$name/selector.py $C/programs/review_checker.py; echo "python: $(sudo -n -u reviewer "${E[@]}" $PY -E -s -c 'import sys,chess;print(sys.version.split()[0], "python-chess", chess.__version__)')"; echo "sandbox: $NONET"; } > $B/run.txt
set +e
sudo -n -u reviewer "${E[@]}" /usr/bin/sandbox-exec -p "$NONET" /bin/zsh -c 'cd "$1" && exec "$2" -E -s programs/review_checker.py --selector "in-$4/selector.py" --piece "$3" --output "$4"' _ $C $PY $PIECE $name > $B/checker-stdout.txt 2> $B/checker-stderr.txt
code=$?
set -e
{ echo "exit: $code"; echo "end: $(date -u +%FT%TZ)"; } >> $B/run.txt
sudo -n -u reviewer /usr/bin/tar -C $C/$name -cf - . | tar -C $B -xf -
sudo -n -u reviewer /bin/rm -rf $C/programs
cd $B && find . -type f -not -name SHA256SUMS | sort | xargs shasum -a 256 > SHA256SUMS
chmod -R a-w $B
$PY -I - $B/summary.json <<'PY'
import json, sys
s = json.load(open(sys.argv[1]))
print('blind:', s['starts'], 'starts,', s['starts that mate under every option and reply'], 'mate; maximum', s.get('maximum'), 'mean', s.get('mean'),
      '; complete:', s['exploration complete'], '; findings:', s['findings recorded in findings.jsonl'])
sys.exit(0 if s['exploration complete'] else 4)
PY
