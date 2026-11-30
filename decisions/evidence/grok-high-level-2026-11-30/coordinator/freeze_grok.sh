#!/bin/zsh
# usage: freeze_grok.sh <method> <prompt text> [note]
set -e
m=$1; prompt=$2; note=${3:-}
R=/Users/claudecode/review-high-level; out=$R/$m/grok; F=$out/frozen; [ -e $F ] && { echo "already frozen: $F"; exit 1; }
sid=$(cat $out/session-id.txt); W=/Users/reviewer/high-level/grok/$m
mkdir -p $F/workspace $F/grok-session; cd /tmp
sudo -n -u reviewer /usr/bin/tar -C $W --exclude target --exclude __pycache__ -cf - . | tar -C $F/workspace -xf -
sudo -n -u reviewer /usr/bin/tar -C /Users/reviewer/.grok/sessions -cf - . | tar -C $F/grok-session -xf -
for x in $out/*-launch.txt $out/*-stream.jsonl $out/*-stderr.log $out/*-summary.log; do cp $x $F/; done
cd $F && find . -type f -not -name SHA256SUMS | sort | xargs shasum -a 256 > SHA256SUMS
{ echo "frozen: $(date -u +%FT%TZ)"; echo "reviewer: grok grok-4.7 effort high"; echo "session: $sid"; echo "prompt: $prompt"; echo "other inputs: none"; [ -n "$note" ] && echo "note: $note"; echo "excluded: Rust target/ and Python __pycache__ directories"; } > FREEZE.txt
chmod -R a-w $F
echo "frozen grok $m: $(wc -l < SHA256SUMS) files"
