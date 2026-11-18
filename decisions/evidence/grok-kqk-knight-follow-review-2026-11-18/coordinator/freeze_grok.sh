#!/bin/zsh
# usage: freeze_grok.sh <n-method> <stage> <prompt text> [note]
set -e
m=$1; s=$2; prompt=$3; note=${4:-}
R=/Users/claudecode/review-knight-follow-2026-11-18; out=$R/$m/grok; F=$out/$s-frozen; [ -e $F ] && { echo "already frozen: $F"; exit 1; }
sid=$(cat $out/session-id.txt); W=/Users/reviewer/gate-2026-11-18/grok/$m
mkdir -p $F/workspace $F/grok-session; cd /tmp
sudo -n -u reviewer /usr/bin/tar -C $W --exclude target -cf - . | tar -C $F/workspace -xf -
sudo -n -u reviewer /usr/bin/tar -C /Users/reviewer/.grok/sessions -cf - . | tar -C $F/grok-session -xf -
cp $out/$s-launch.txt $out/$s-stream.jsonl $out/$s-stderr.log $out/$s-summary.log $F/
for x in $out/$s-retry*-*(N); do cp $x $F/; done
cd $F && find . -type f -not -name SHA256SUMS | sort | xargs shasum -a 256 > SHA256SUMS
{ echo "frozen: $(date -u +%FT%TZ)"; echo "reviewer: grok grok-4.7 effort high"; echo "session: $sid"; echo "prompt: $prompt"; echo "other inputs: none"; [ -n "$note" ] && echo "note: $note"; echo "excluded: Rust target/ build directories"; } > FREEZE.txt
chmod -R a-w $F
echo "frozen grok $m $s: $(wc -l < SHA256SUMS) files"
