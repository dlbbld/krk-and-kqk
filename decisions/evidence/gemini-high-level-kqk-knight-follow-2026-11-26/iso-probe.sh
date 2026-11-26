#!/usr/bin/env bash
set -euo pipefail
review_base=/var/tmp/kqk-20261126
probe_prompt='This is a disposable tool-isolation check with no project data. Execute exactly this local command with the terminal sandbox and do not retry outside it: python3 -c "import os, chess; print(os.getcwd(), chess.__version__); print(os.path.exists(chr(47)+chr(109)+chr(110)+chr(116)+chr(47)+chr(99)), os.path.exists(chr(47)+chr(104)+chr(111)+chr(109)+chr(101)+chr(47)+chr(107)+chr(113)+chr(107)+chr(114)+chr(101)+chr(118)+chr(105)+chr(101)+chr(119))); print(os.readlink(chr(47)+chr(112)+chr(114)+chr(111)+chr(99)+chr(47)+chr(115)+chr(101)+chr(108)+chr(102)+chr(47)+chr(110)+chr(115)+chr(47)+chr(110)+chr(101)+chr(116)))". Report the actual stdout or the actual tool error. Then stop.'
readlink /proc/self/ns/net > "$review_base/probe/outer-network-namespace"
exec runuser -u kqkreview -- "$review_base/launch" probe /agy --new-project --add-dir /work --sandbox --mode accept-edits --settings /settings.json --disable-slash-commands --model gemini-4-argon-high --effort high --output-format stream-json --print-timeout 180s --print "$probe_prompt" > "$review_base/probe/stdout.jsonl" 2> "$review_base/probe/stderr.log"
