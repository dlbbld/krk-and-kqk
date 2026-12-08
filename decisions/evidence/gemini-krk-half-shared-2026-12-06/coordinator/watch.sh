#!/bin/zsh
# Watch one Gemini request: new workspace files, tool errors, the result event, and a stall
# (no stream growth and no new model request in the CLI log for STALL seconds).
# usage: watch.sh STREAM_FILE STALL_SECONDS
S=$1; STALL=${2:-1800}; last=0; lastlog=""; quiet=0; seen=""; pn=0
W=/Users/reviewer/review-2026-12-06/gemini/krk-half
while true; do
  sz=$(stat -f %z $S 2>/dev/null || echo 0)
  lg=$(cd / && sudo -n -u reviewer /usr/bin/grep -c streamGenerateContent /Users/reviewer/.gemini/antigravity-cli/cli.log 2>/dev/null)
  if [[ $sz == $last && $lg == $lastlog ]]; then quiet=$((quiet+30)); else quiet=0; last=$sz; lastlog=$lg; fi
  (( quiet >= STALL )) && { echo "STALL: no stream growth and no new model request for ${quiet}s"; quiet=0; }
  files=$(cd / && sudo -n -u reviewer /bin/ls -R $W 2>/dev/null | tr '\n' ' ')
  [[ $files != $seen ]] && { echo "files: $files" | cut -c1-600; seen=$files; }
  errs=$(grep -o '"error":{"type":"[A-Z_]*","message":"[^"]\{0,140\}' $S 2>/dev/null | grep -v -e 'path is a directory' -e 'fts_read' )
  n=$(printf '%s' "$errs" | grep -c .)
  (( n > pn )) && { printf '%s\n' "$errs" | tail -n $((n-pn)) | sed 's/^/ERR /'; pn=$n; }
  grep -q '"event":"result"' $S 2>/dev/null && { echo "RESULT event present"; exit 0; }
  sleep 30
done
