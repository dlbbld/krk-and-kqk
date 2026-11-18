#!/bin/zsh
# usage: between_grok.sh <finished n-method>
set -e
m=$1; R=/Users/claudecode/review-krk-quarter-2026-11-18; A=$R/$m/grok-after-method-archive; mkdir -p $A
[ -f $R/$m/grok/stage3-frozen/SHA256SUMS ] || { echo "missing stage3 freeze"; exit 1; }
cd /tmp
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /usr/bin/tar -czf - .grok/sessions .grok/memtrace .grok/logs 2>/dev/null' > $A/grok-state.tgz || true
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /bin/rm -rf .grok/sessions .grok/memtrace; : > .grok/logs/unified.jsonl'
sudo -n -u reviewer /usr/bin/env -i HOME=/Users/reviewer PATH=/usr/bin:/bin /opt/homebrew/bin/grok memory clear --all >/dev/null 2>&1 || true
sudo -n -u reviewer /bin/rm -rf /Users/reviewer/gate-2026-11-18/grok/$m
for d in /private/tmp /private/var/tmp; do sudo -n -u reviewer /usr/bin/find $d -mindepth 1 -maxdepth 1 -user reviewer -exec /bin/rm -rf {} + 2>/dev/null || true; done
T=$(sudo -n -u reviewer /usr/bin/getconf DARWIN_USER_TEMP_DIR)
sudo -n -u reviewer /bin/zsh -c 'grep -rIl -E "krk_daniel|kqk_daniel|half\.rs|quarter\.rs|knight_approach\.rs|knight_push|cage lock square|waiting move target|King approach square" /Users/reviewer /private/tmp /private/var/tmp '"$T"' 2>/dev/null | grep -v -E "/Library/|/\.rustup/|/\.cargo/registry|/\.grok/(bundled|docs)|/\.codex/(cache|plugins|models_cache)" | head -20' || true
