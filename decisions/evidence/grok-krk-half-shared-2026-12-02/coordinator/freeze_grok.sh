#!/bin/zsh
# usage: freeze_grok.sh <stage> <prompt text> [note]
set -e
. ${0:A:h}/common.sh
s=$1; prompt=$2; note=${3:-}
F=$OUT/$s-frozen; [ -e $F ] && { echo "already frozen: $F"; exit 1; }
sid=$(cat $OUT/session-id.txt)
mkdir -p $F/workspace $F/grok-session; cd /tmp
sudo -n -u reviewer /usr/bin/tar -C $W --exclude target -cf - . | tar -C $F/workspace -xf -
sudo -n -u reviewer /usr/bin/tar -C /Users/reviewer/.grok/sessions -cf - . | tar -C $F/grok-session -xf -
cp $OUT/$s-launch.txt $OUT/$s-stream.jsonl $OUT/$s-stderr.log $OUT/$s-summary.log $F/
[ -f $OUT/$s-given.txt ] && cp $OUT/$s-given.txt $F/
for x in $OUT/$s-retry*-*(N); do cp $x $F/; done
cd $F && find . -type f -not -name SHA256SUMS | sort | xargs shasum -a 256 > SHA256SUMS
{ echo "frozen: $(date -u +%FT%TZ)"; echo "reviewer: grok grok-4.7 effort high"; echo "session: $sid"; echo "prompt: $prompt"; echo "other inputs: $([ -f $s-given.txt ] && echo "see $s-given.txt" || echo none)"; [ -n "$note" ] && echo "note: $note"; echo "excluded: Rust target/ build directories"; } > FREEZE.txt
chmod -R a-w $F
echo "frozen grok $M $s: $(wc -l < SHA256SUMS) files"
