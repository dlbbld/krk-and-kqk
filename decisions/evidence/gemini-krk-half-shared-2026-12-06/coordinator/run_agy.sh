#!/bin/zsh
# Run one Antigravity CLI request as the reviewer account inside the outer sandbox, behind the proxy.
# usage: run_agy.sh WORKSPACE PROMPT_FILE OUT_PREFIX [CONVERSATION_ID]
set -u
R=/Users/claudecode/review-krk-half-gemini-2026-12-06
WS=$1; PROMPT=$(cat "$2"); OUT=$3; CONV=${4:-}
args=(--model gemini-4-carbon-high --effort high --dangerously-skip-permissions --output-format stream-json)
[[ -n $CONV ]] && args+=(--conversation "$CONV")
cd /
# The profile as sent, and the loopback servers listening at the start of this request.
PROFILE="$OUT.profile.sb"
cp $R/bin/agy_sandbox.sb "$PROFILE"
netstat -an | awk '/LISTEN/' > "$OUT.listeners.txt"
date -u +%Y-%m-%dT%H:%M:%SZ > "$OUT.start"
sudo -n -u reviewer /usr/bin/sandbox-exec -D WORKSPACE="$WS" -p "$(cat $PROFILE)" \
  /usr/bin/env -i HOME=/Users/reviewer USER=reviewer LOGNAME=reviewer SHELL=/bin/zsh \
  PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin TMPDIR=/private/var/folders/wq/p2sl0kkx70qc6n43c9548r980000gv/T/ \
  LANG=en_US.UTF-8 HTTPS_PROXY=http://127.0.0.1:18443 HTTP_PROXY=http://127.0.0.1:18443 NO_PROXY= \
  /bin/zsh -c "cd '$WS' && exec /opt/homebrew/bin/agy -p \"\$0\" ${args[*]}" "$PROMPT" \
  > "$OUT.stream.jsonl" 2> "$OUT.stderr.txt"
echo $? > "$OUT.exit"
date -u +%Y-%m-%dT%H:%M:%SZ > "$OUT.end"
